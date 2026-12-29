```mermaid
sequenceDiagram
    actor Parent as Батько або мати
    participant GW as API Gateway
    participant MS as Measurement Service
    participant PS as Profile Service
    participant MQ as Message Broker
    participant AS as Analytics Service
    participant Cache as Redis норми ВООЗ
    participant NS as Notification Service
    participant Ext as Push сервіс

    Parent->>GW: POST /measurements значення зросту
    GW->>GW: Перевірка JWT токена
    GW->>MS: Передача команди реєстрації
    MS->>PS: GET /children/id вік і стать
    PS-->>MS: Дата народження та стать
    MS->>MS: Валідація у корені агрегату GrowthLog
    MS->>MS: Збереження у Measurement DB
    MS->>MQ: Publish HeightMeasuredEvent
    MS-->>GW: 201 Created підтвердження
    GW-->>Parent: Замір збережено

    MQ-->>AS: Deliver HeightMeasuredEvent
    AS->>Cache: Отримати таблицю норм ВООЗ
    Cache-->>AS: Нормативні коефіцієнти
    AS->>AS: Розрахунок перцентилю та Z-score
    AS->>AS: Збереження оцінки у Analytics DB
    alt Виявлено відхилення росту
        AS->>MQ: Publish GrowthAnomalyDetected
        MQ-->>NS: Deliver GrowthAnomalyDetected
        NS->>NS: Перевірка дублікатів у черзі
        NS->>Ext: Відправка попередження батькам
        Ext-->>NS: Статус доставлено
    end
```