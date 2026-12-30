# ERD before and after Sprint 3 (SREE-20, SREE-21)

- Before: v1.0, recovered from `backend/app/models.py` at tag `v1.0`. Source `docs/diagrams/erd-v1.mmd`, image `docs/diagrams/erd-v1.png`.
- After: with SREE-12 and SREE-13. Source `docs/diagrams/erd-v2.mmd`, image `docs/diagrams/erd-v2.png`.

Three columns were added: `users.failed_login_count` and `users.locked_until` (migration `m001`, SREE-12), and `risk_scores.rule_trace` (migration `m002`, SREE-13).

## Tables and the code that uses them (v1.0)

| Table | Key | Written by | Read by |
|---|---|---|---|
| users | id; email unique | `main.py` (register) | `main.py` (login), `deps.py` |
| business_profiles | id; user_id unique | `deps.py` (creates the row), `sector`, `questionnaire`, `results` | `sector`, `questionnaire`, `review`, `results`, `events` |
| risk_config | key | `seed.py` (from `risk_library.py`) | `deps.py`, `dashboard`, `risk_detail`, `actions` |
| action_steps | id; risk_key FK | `seed.py` | `actions` |
| risk_scores | id; unique (user_id, risk_key) | `results`; `sector` deletes the scores when the sector changes | `dashboard`, `risk_detail`, `actions` |
| world_events | id; created_by FK | `events` (admin) | `events` |

## Corrections made to Claude's output

1. The first ERD of v1.0 already had the three columns that SREE-12 and SREE-13 added later. The before and after ERDs are now separate.
2. The table list missed two uses: `actions` reads `risk_config`, and `sector` deletes `risk_scores`.

## After Sprint 3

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

## Migration check

Run on 30 Dec 2026 on a copy of a v1.0 database with real rows: 3 users, 2 profiles, 14 scores, 26 risks, 78 action steps and 1 event. After `up`, every row and score was unchanged and an old account could sign in and open its risks. After two `down` steps the tables had the v1.0 columns again, with the same rows.
