```mermaid
flowchart LR
    Profiles["Контекст профілів\nUpstream"]
    Measurements["Контекст реєстрації вимірювань\nUpstream / Downstream"]
    Analytics["Контекст аналізу динаміки\nDownstream / Upstream"]
    Notifications["Контекст сповіщень\nDownstream"]
    Reporting["Контекст медичної звітності\nDownstream"]
    WHO["Зовнішній довідник ВООЗ"]
    PushService["Зовнішній Push / Email сервіс"]

    Profiles -->|"OHS / PL"| Measurements
    Measurements -->|"Customer-Supplier\nДоменні події"| Analytics
    Analytics -->|"ACL перекладач"| WHO
    Analytics -->|"Conformist\nПодії відхилень"| Notifications
    Profiles -->|"Conformist"| Notifications
    Measurements -->|"OHS"| Reporting
    Analytics -->|"OHS"| Reporting
    Notifications -->|"ACL"| PushService
```