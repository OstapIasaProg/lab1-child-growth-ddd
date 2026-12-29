```mermaid
classDiagram
    namespace MeasurementContext {
        class GrowthLogAggregate {
            <<Aggregate Root>>
            +ChildId child_id
            +date birth_date
            +ChildSex sex
            -List~HeightMeasurement~ measurements
            -List~DomainEvent~ domain_events
            +record_height(height, measured_at, source) HeightMeasurement
            +pull_events() List~DomainEvent~
        }

        class HeightMeasurement {
            <<Entity>>
            +UUID measurement_id
            +HeightCm height
            +date measured_at
            +str source
            +bool is_corrected
        }

        class HeightCm {
            <<Value Object>>
            +float value
        }

        class ChildId {
            <<Value Object>>
            +UUID value
        }

        class MeasurementRecorded {
            <<Domain Event>>
            +UUID measurement_id
            +ChildId child_id
            +float height_cm
            +date measured_at
            +int age_months
            +ChildSex sex
        }

        class GrowthLogFactory {
            <<Factory>>
            +create(child_id, birth_date, sex) GrowthLogAggregate
        }

        class InMemoryGrowthLogRepository {
            <<Repository>>
            +save(aggregate)
            +get_by_id(child_id) GrowthLogAggregate
        }

        class MeasurementApplicationService {
            <<Application Service>>
            +register_height(child_id, value_cm, measured_at, source)
        }
    }

    namespace AnalyticsContext {
        class Percentile {
            <<Value Object>>
            +float value
            +float z_score
        }

        class GrowthAnomalyDetected {
            <<Domain Event>>
            +ChildId child_id
            +float percentile
            +float z_score
            +str message
        }

        class WhoNormsAntiCorruptionAdapter {
            <<ACL Adapter>>
            +get_reference_mean_and_sd(age_months, sex) Tuple
        }

        class GrowthAnalyticsDomainService {
            <<Domain Service>>
            +evaluate(height_cm, age_months, sex) Percentile
        }

        class AnalyticsEventHandler {
            <<Application Service>>
            +handle(event) Percentile
        }
    }

    GrowthLogAggregate *-- HeightMeasurement : містить
    GrowthLogAggregate *-- ChildId : має
    HeightMeasurement *-- HeightCm : значення
    GrowthLogAggregate ..> MeasurementRecorded : публікує
    GrowthLogFactory ..> GrowthLogAggregate : створює
    InMemoryGrowthLogRepository --> GrowthLogAggregate : зберігає
    MeasurementApplicationService --> InMemoryGrowthLogRepository : використовує
    AnalyticsEventHandler --> GrowthAnalyticsDomainService : викликає
    GrowthAnalyticsDomainService --> WhoNormsAntiCorruptionAdapter : звертається
    GrowthAnalyticsDomainService ..> Percentile : повертає
    AnalyticsEventHandler ..> GrowthAnomalyDetected : публікує
    AnalyticsEventHandler ..> MeasurementRecorded : обробляє
```