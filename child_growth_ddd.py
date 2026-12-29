from dataclasses import dataclass, field
from datetime import date, datetime
from enum import Enum
from typing import Dict, List, Optional, Tuple
from uuid import UUID, uuid4


class DomainEvent:
    def __init__(self) -> None:
        self.occurred_on: datetime = datetime.utcnow()


class ChildSex(Enum):
    MALE = "male"
    FEMALE = "female"


@dataclass(frozen=True)
class ChildId:
    value: UUID


@dataclass(frozen=True)
class HeightCm:
    value: float

    def __post_init__(self) -> None:
        if self.value <= 30.0 or self.value > 230.0:
            raise ValueError("Height must be between 30 and 230 cm")


@dataclass(frozen=True)
class Percentile:
    value: float
    z_score: float

    def __post_init__(self) -> None:
        if not 0.0 <= self.value <= 100.0:
            raise ValueError("Percentile must be between 0 and 100")


@dataclass(frozen=True)
class MeasurementRecorded(DomainEvent):
    measurement_id: UUID
    child_id: ChildId
    height_cm: float
    measured_at: date
    age_months: int
    sex: ChildSex


@dataclass(frozen=True)
class GrowthAnomalyDetected(DomainEvent):
    child_id: ChildId
    percentile: float
    z_score: float
    message: str


@dataclass
class HeightMeasurement:
    measurement_id: UUID
    height: HeightCm
    measured_at: date
    source: str
    is_corrected: bool = False


class GrowthLogAggregate:
    def __init__(self, child_id: ChildId, birth_date: date, sex: ChildSex) -> None:
        self.child_id = child_id
        self.birth_date = birth_date
        self.sex = sex
        self._measurements: List[HeightMeasurement] = []
        self._domain_events: List[DomainEvent] = []

    @property
    def measurements(self) -> Tuple[HeightMeasurement, ...]:
        return tuple(self._measurements)

    def _calculate_age_months(self, measured_at: date) -> int:
        days = (measured_at - self.birth_date).days
        if days < 0:
            raise ValueError("Measurement date cannot be before birth date")
        return max(0, days // 30)

    def record_height(self, height: HeightCm, measured_at: date, source: str) -> HeightMeasurement:
        if self._measurements:
            last = max(self._measurements, key=lambda m: m.measured_at)
            if measured_at >= last.measured_at and height.value < last.height.value - 1.0:
                raise ValueError(
                    f"Invariant violation: new height {height.value} cm is lower than previous {last.height.value} cm"
                )
            if measured_at >= last.measured_at and height.value - last.height.value > 25.0:
                raise ValueError("Invariant violation: unrealistic growth jump over 25 cm")

        entry = HeightMeasurement(
            measurement_id=uuid4(),
            height=height,
            measured_at=measured_at,
            source=source,
        )
        self._measurements.append(entry)
        age_months = self._calculate_age_months(measured_at)
        self._domain_events.append(
            MeasurementRecorded(
                measurement_id=entry.measurement_id,
                child_id=self.child_id,
                height_cm=entry.height.value,
                measured_at=entry.measured_at,
                age_months=age_months,
                sex=self.sex,
            )
        )
        return entry

    def pull_events(self) -> List[DomainEvent]:
        events = list(self._domain_events)
        self._domain_events.clear()
        return events


class GrowthLogFactory:
    @staticmethod
    def create(child_id: UUID, birth_date: date, sex: ChildSex) -> GrowthLogAggregate:
        return GrowthLogAggregate(ChildId(child_id), birth_date, sex)


class InMemoryGrowthLogRepository:
    def __init__(self) -> None:
        self._storage: Dict[UUID, GrowthLogAggregate] = {}

    def save(self, aggregate: GrowthLogAggregate) -> None:
        self._storage[aggregate.child_id.value] = aggregate

    def get_by_id(self, child_id: UUID) -> Optional[GrowthLogAggregate]:
        return self._storage.get(child_id)


class WhoNormsAntiCorruptionAdapter:
    def get_reference_mean_and_sd(self, age_months: int, sex: ChildSex) -> Tuple[float, float]:
        base = 50.0 + age_months * 1.15 if sex == ChildSex.MALE else 49.2 + age_months * 1.12
        sd = 2.0 + age_months * 0.08
        return round(base, 2), round(sd, 2)


class GrowthAnalyticsDomainService:
    def __init__(self, norms_adapter: WhoNormsAntiCorruptionAdapter) -> None:
        self._norms_adapter = norms_adapter

    def evaluate(self, height_cm: float, age_months: int, sex: ChildSex) -> Percentile:
        mean, sd = self._norms_adapter.get_reference_mean_and_sd(age_months, sex)
        z_score = round((height_cm - mean) / sd, 2)
        approx_percentile = max(0.1, min(99.9, round(50.0 + z_score * 19.0, 1)))
        return Percentile(value=approx_percentile, z_score=z_score)


class MeasurementApplicationService:
    def __init__(self, repository: InMemoryGrowthLogRepository, event_bus: List[DomainEvent]) -> None:
        self._repository = repository
        self._event_bus = event_bus

    def register_height(self, child_id: UUID, value_cm: float, measured_at: date, source: str) -> None:
        aggregate = self._repository.get_by_id(child_id)
        if aggregate is None:
            raise ValueError("Child growth log not found")

        aggregate.record_height(HeightCm(value_cm), measured_at, source)
        self._repository.save(aggregate)
        events = aggregate.pull_events()
        self._event_bus.extend(events)


class AnalyticsEventHandler:
    def __init__(self, domain_service: GrowthAnalyticsDomainService, event_bus: List[DomainEvent]) -> None:
        self._domain_service = domain_service
        self._event_bus = event_bus

    def handle(self, event: MeasurementRecorded) -> Percentile:
        result = self._domain_service.evaluate(event.height_cm, event.age_months, event.sex)
        print(
            f"[Analytics Service] Child {event.child_id.value} | "
            f"Age: {event.age_months}m | Height: {event.height_cm} cm | "
            f"Z-score: {result.z_score} | Percentile: {result.value}"
        )
        if result.z_score <= -2.0 or result.z_score >= 2.0:
            anomaly = GrowthAnomalyDetected(
                child_id=event.child_id,
                percentile=result.value,
                z_score=result.z_score,
                message="Growth indicator deviates significantly from WHO norms. Pediatrician review recommended.",
            )
            self._event_bus.append(anomaly)
        return result


class NotificationEventHandler:
    def handle(self, event: GrowthAnomalyDetected) -> None:
        print(
            f"[Notification Service] ALERT for child {event.child_id.value} | "
            f"Percentile: {event.percentile} | Message: {event.message}"
        )


def run_demo() -> None:
    repo = InMemoryGrowthLogRepository()
    event_bus: List[DomainEvent] = []

    measurement_app = MeasurementApplicationService(repo, event_bus)
    analytics_handler = AnalyticsEventHandler(
        GrowthAnalyticsDomainService(WhoNormsAntiCorruptionAdapter()),
        event_bus,
    )
    notification_handler = NotificationEventHandler()

    child_uuid = uuid4()
    log = GrowthLogFactory.create(child_uuid, date(2024, 1, 15), ChildSex.MALE)
    repo.save(log)

    print("=== Scenario 1: Normal height measurement ===")
    measurement_app.register_height(child_uuid, 77.5, date(2026, 1, 15), "Home tape")

    print("=== Scenario 2: Invalid decreasing height measurement ===")
    try:
        measurement_app.register_height(child_uuid, 70.0, date(2026, 6, 15), "Home typo")
    except ValueError as err:
        print(f"[Measurement Service] Rejected invalid input -> {err}")

    print("=== Scenario 3: Valid measurement with growth anomaly ===")
    measurement_app.register_height(child_uuid, 95.0, date(2026, 7, 15), "Clinic stadiometer")

    print("=== Processing Domain Events ===")
    idx = 0
    while idx < len(event_bus):
        event = event_bus[idx]
        idx += 1
        if isinstance(event, MeasurementRecorded):
            analytics_handler.handle(event)
        elif isinstance(event, GrowthAnomalyDetected):
            notification_handler.handle(event)


if __name__ == "__main__":
    run_demo()