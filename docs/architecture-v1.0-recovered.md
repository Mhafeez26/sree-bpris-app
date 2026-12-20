# Recovered architecture of v1.0 (SREE-22)

Built by reading the import graph and routes of the code at tag `v1.0`. Source: `docs/diagrams/arch-v1-recovered.mmd`.

## Differences from the Phase 1 draft diagram
1. Auth is not a router: register, login and logout are in `main.py`, with `security.py` (Argon2id, JWT) and `lockout.py` (added by SREE-12).
2. The draft showed six modules. The code has eight routers (`sector`, `questionnaire`, `review`, `results`, `dashboard`, `risk_detail`, `actions`, `events`) plus shared `deps.py`.
3. The draft hid `risk_library.py` and `seed.py`. They are central: `risk_config` and `action_steps` are filled from the library at start-up, and `scoring`, `sector`, `events` and `deps` import it.
4. There is no separate frontend project: plain JavaScript screens are served by FastAPI itself (`/static`), not Next.js/React.
5. The default database is SQLite (`DATABASE_URL`); PostgreSQL is only used through `docker-compose.yml`. No Redis exists in v1.0, the login limiter lived in memory and now lives in `users`.
6. The draft showed a 5-table database. The code has 6 tables (`world_events` was missing from the draft's list).

```mermaid
flowchart TB
    subgraph Browser["Browser: plain JavaScript screens (served by FastAPI, no framework)"]
        UI["app.js + 9 screens"]
    end
    subgraph Backend["FastAPI backend (app/)"]
        MAIN["main.py: register, login, logout, static files"]
        subgraph Routers["routers/"]
            SEC[sector]
            QN[questionnaire]
            REV[review]
            RES["results: submit + score"]
            DASH[dashboard]
            RD[risk_detail]
            ACT[actions]
            EV[events]
        end
        DEPS["deps.py: current_user, admin_user, get_profile"]
        SECU["security.py: Argon2id, JWT"]
        LOCK["lockout.py: 5 tries / 15 min (SREE-12)"]
        SCORE["scoring.py: rule score"]
        LIB["risk_library.py + seed.py: 14 risks per business"]
        MODELS["models.py + database.py"]
    end
    DB[("SQLite by default, PostgreSQL by DATABASE_URL: 6 tables")]
    UI -->|HTTP JSON| MAIN
    UI -->|HTTP JSON| Routers
    MAIN --> SECU
    MAIN --> LOCK
    Routers --> DEPS
    DEPS --> SECU
    DEPS --> LIB
    RES --> SCORE
    SCORE --> LIB
    SEC --> LIB
    EV --> LIB
    MAIN --> MODELS
    Routers --> MODELS
    LIB -.seeds.-> MODELS
    MODELS --> DB
```
