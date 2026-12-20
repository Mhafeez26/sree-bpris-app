# ERD of the current schema (SREE-20)

Recovered from `backend/app/models.py` (v1.0 plus the two v2.0 changes SREE-12 and SREE-13). Source: `docs/diagrams/erd-v1.mmd`, image: `docs/diagrams/erd-v1.png`.

```mermaid
erDiagram
    users ||--o| business_profiles : "has one"
    users ||--o{ risk_scores : "owns"
    users ||--o{ world_events : "admin creates"
    risk_config ||--o{ risk_scores : "scored as"
    risk_config ||--o{ action_steps : "has 3 steps"
    users {
        int id PK
        string email UK
        string password_hash
        datetime created_at
        int failed_login_count "SREE-12"
        datetime locked_until "SREE-12"
    }
    business_profiles {
        int id PK
        int user_id FK,UK
        string sector
        json answers
        bool submitted
        datetime updated_at
    }
    risk_config {
        string key PK
        string name
        string scope
        string category
        text question
        text help_text
        json options
        int severity
        int sort
    }
    action_steps {
        int id PK
        string risk_key FK
        int step_no
        text text
    }
    risk_scores {
        int id PK
        int user_id FK
        string risk_key FK
        int rule_score
        string level
        int severity
        int likelihood
        int hiddenness
        json reasons
        json rule_trace "SREE-13"
        datetime created_at
    }
    world_events {
        int id PK
        string title
        text description
        string sector
        int created_by FK
        datetime created_at
    }
```

| Table | Key | Written by | Read by |
|---|---|---|---|
| users | id; email unique | `main.register`, `lockout` (login lock) | `deps.current_user`, `main.login` |
| business_profiles | id; user_id unique | `sector`, `questionnaire`, `results.submit` | `review`, `results`, `events` |
| risk_config | key | `seed.seed_library` (from `risk_library.RISKS`) | `deps.sector_questions`, `risk_detail`, `dashboard` |
| action_steps | id; risk_key FK | `seed.seed_library` | `actions` |
| risk_scores | id; unique (user_id, risk_key) | `results.submit` | `dashboard`, `risk_detail`, `actions` |
| world_events | id; created_by FK | `events` (admin) | `events`, `dashboard` |

Columns added for v2.0: `users.failed_login_count`, `users.locked_until` (migration `m001`, SREE-12) and `risk_scores.rule_trace` (migration `m002`, SREE-13).
