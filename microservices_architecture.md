```mermaid
flowchart TB
    Client["Мобільний / Веб клієнт"]
    Gateway["API Gateway"]
    IdP["Identity Provider / JWT"]
    Broker["Брокер повідомлень\nRabbitMQ / Kafka"]
    Monitoring["Моніторинг та логи\nPrometheus / Grafana / ELK"]

    ProfileSvc["Profile Service"]
    ProfileDB[("Profile DB\nPostgreSQL")]

    MeasureSvc["Measurement Service"]
    MeasureDB[("Measurement DB\nTimescaleDB")]

    AnalyticsSvc["Analytics Service"]
    AnalyticsDB[("Analytics DB\nPostgreSQL")]
    Redis[("Redis Cache\nНорми ВООЗ")]

    NotifySvc["Notification Service"]
    NotifyDB[("Notification DB\nMongoDB")]
    ExternalPush["Push / Email Gateway"]

    ReportSvc["Reporting Service"]
    S3[("Object Storage S3")]

    Client --> Gateway
    Gateway --> IdP
    Gateway --> ProfileSvc
    Gateway --> MeasureSvc
    Gateway --> ReportSvc

    ProfileSvc --- ProfileDB
    MeasureSvc --- MeasureDB
    AnalyticsSvc --- AnalyticsDB
    AnalyticsSvc --- Redis
    NotifySvc --- NotifyDB
    ReportSvc --- S3

    MeasureSvc -->|"gRPC / REST запит"| ProfileSvc
    MeasureSvc -->|"Event: HeightMeasured"| Broker
    Broker -->|"Subscribe"| AnalyticsSvc
    AnalyticsSvc -->|"Event: AnomalyDetected"| Broker
    Broker -->|"Subscribe"| NotifySvc
    NotifySvc --> ExternalPush
    ReportSvc -->|"REST read"| MeasureSvc
    ReportSvc -->|"REST read"| AnalyticsSvc

    ProfileSvc -.-> Monitoring
    MeasureSvc -.-> Monitoring
    AnalyticsSvc -.-> Monitoring
    NotifySvc -.-> Monitoring
    ReportSvc -.-> Monitoring
```