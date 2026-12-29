```mermaid
flowchart TB
    subgraph Legend["Легенда кольорів стікерів Event Storming"]
        direction LR
        L1["Доменна подія\nминулий час"]:::evt
        L2["Команда"]:::cmd
        L3["Актор"]:::act
        L4["Агрегат"]:::agg
        L5["Модель читання"]:::read
        L6["Політика"]:::pol
        L7["Зовнішня система"]:::ext
        L8["Проблемна точка"]:::hot
    end

    subgraph S1["Етап 1. Реєстрація сім'ї та профілю дитини"]
        direction LR
        R1["Екран\nреєстрації"]:::read --> A1["Батьки"]:::act
        A1 --> C1["Зареєструвати\nакаунт"]:::cmd
        C1 --> E1["Акаунт\nзареєстровано"]:::evt
        E1 --> C2["Додати профіль\nдитини"]:::cmd
        C2 --> E2["Профіль дитини\nстворено"]:::evt
        E2 --> P1["Політика:\nзапланувати\nнагадування"]:::pol
    end

    subgraph S2["Етап 2. Внесення та валідація вимірювання зросту"]
        direction LR
        R2["Форма вводу\nзросту"]:::read --> A2["Батьки або\nпедіатр"]:::act
        A2 --> C3["Зареєструвати\nзріст"]:::cmd
        C3 --> AG1["Агрегат:\nЖурнал\nвимірювань"]:::agg
        AG1 --> E3["Вимірювання\nотримано"]:::evt
        E3 --> H1["Проблема:\nновий зріст менший\nза попередній?"]:::hot
        E3 --> P2["Політика: завжди\nперевіряти\nдіапазон"]:::pol
        P2 --> E4["Вимірювання\nвалідовано"]:::evt
        P2 --> E5["Вимірювання\nвідхилено"]:::evt
        E5 --> E6["Вимірювання\nскориговано"]:::evt
    end

    subgraph S3["Етап 3. Аналіз динаміки росту за нормами ВООЗ"]
        direction LR
        P3["Політика:\nзапустити оцінку\nпісля валідації"]:::pol --> C4["Розрахувати\nперцентиль"]:::cmd
        EXT1["Зовнішня система:\nДовідник ВООЗ"]:::ext --> C4
        C4 --> AG2["Агрегат:\nКартка динаміки\nросту"]:::agg
        AG2 --> E7["Перцентиль\nрозраховано"]:::evt
        E7 --> E8["Криву росту\nоновлено"]:::evt
        E7 --> E9["Відхилення росту\nвиявлено"]:::evt
        E9 --> H2["Проблема: тривога\nодразу чи після\nперевірки?"]:::hot
    end

    subgraph S4["Етап 4. Сповіщення та медична звітність"]
        direction LR
        P4["Політика: негайно\nсформувати\nпопередження"]:::pol --> C5["Надіслати\nсповіщення"]:::cmd
        C5 --> EXT2["Зовнішня система:\nPush / Email"]:::ext
        EXT2 --> E10["Сповіщення\nнадіслано"]:::evt
        R3["Графік росту\nта історія"]:::read --> A3["Педіатр"]:::act
        A3 --> C6["Сформувати\nзвіт"]:::cmd
        C6 --> E11["Звіт\nзгенеровано"]:::evt
        E11 --> E12["Експорт\nу PDF"]:::evt
    end

    Legend ~~~ S1
    S1 ~~~ S2
    S2 ~~~ S3
    S3 ~~~ S4

    style Legend fill:#f5f5f5,stroke:#666666,color:#000000
    style S1 fill:#fafafa,stroke:#888888,stroke-dasharray: 5 5,color:#000000
    style S2 fill:#fafafa,stroke:#888888,stroke-dasharray: 5 5,color:#000000
    style S3 fill:#fafafa,stroke:#888888,stroke-dasharray: 5 5,color:#000000
    style S4 fill:#fafafa,stroke:#888888,stroke-dasharray: 5 5,color:#000000

    classDef evt fill:#ffb74d,stroke:#e65100,color:#000000,stroke-width:1.5px;
    classDef cmd fill:#64b5f6,stroke:#0d47a1,color:#000000,stroke-width:1.5px;
    classDef act fill:#fff59d,stroke:#f9a825,color:#000000,stroke-width:1.5px;
    classDef agg fill:#ffd54f,stroke:#ff6f00,color:#000000,stroke-width:2px;
    classDef read fill:#81c784,stroke:#1b5e20,color:#000000,stroke-width:1.5px;
    classDef pol fill:#ce93d8,stroke:#4a148c,color:#000000,stroke-width:1.5px;
    classDef ext fill:#f48fb1,stroke:#880e4f,color:#000000,stroke-width:1.5px;
    classDef hot fill:#e57373,stroke:#b71c1c,color:#000000,stroke-width:1.5px;
```