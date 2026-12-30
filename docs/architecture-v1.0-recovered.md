# Recovered architecture of v1.0 (SREE-22)

Recovered from the code at tag `v1.0`. Mermaid source: `docs/diagrams/arch-v1-recovered.mmd`. The picture `docs/diagrams/arch-v1-recovered.png` shows the same boxes and arrows, drawn in draw.io (`docs/diagrams/architecture.drawio`). Every arrow between two Python files is an import in the code.

Prompt: "Analyse this codebase and draw a Mermaid diagram of its architecture: layers, main modules and their dependencies. Only include what exists in the code."

| Layer | Files | Job |
|---|---|---|
| Browser | `static/app.js`, 9 files in `static/screens/` | Plain JavaScript screens, served by FastAPI. They call the API with JSON. |
| API | `main.py`, 8 files in `routers/` | `main.py` holds register, login and logout. Each router serves one feature. |
| Shared modules | `deps.py`, `security.py`, `login_limiter.py` | Current user and profile, passwords and tokens, login lock in memory. |
| Risk rules | `scoring.py`, `risk_library.py`, `seed.py` | Rule score, the list of risks, and loading that list into the database at start-up. |
| Data | `models.py`, `database.py` | 6 tables. SQLite by default, PostgreSQL through `DATABASE_URL`. |

## Corrections made to Claude's output

The first version (20 Dec 2026) was checked again on 30 Dec 2026 against the imports, routes and tables of tag `v1.0`.

1. It showed `lockout.py`. That file came later, with SREE-12. In v1.0 the lock is in `login_limiter.py` and is kept in memory.
2. It drew `risk_library.py` and `seed.py` as one box. They are separate: only `main.py` uses `seed.py`, at start-up, and that link was missing.
3. It missed the link from `deps.py` to `models.py` and `database.py`.
4. Its ERD of v1.0 had the columns `failed_login_count`, `locked_until` and `rule_trace`. SREE-12 and SREE-13 added them later (see `docs/erd.md`).

```mermaid
flowchart TB
    subgraph UI["Browser"]
        direction LR
        APP["static/app.js"] --> SCR["9 screen files"]
    end
    MAIN["main.py (FastAPI app)<br/>register, login, logout"]
    subgraph RT["routers/"]
        QN[questionnaire] ~~~ ACT[actions] ~~~ RES[results]
        REV[review] ~~~ DET[risk_detail] ~~~ SEC[sector]
        DASH[dashboard] ~~~~ EV[events]
    end
    LIM["login_limiter.py<br/>lock kept in memory"]
    SECU["security.py"]
    DEPS["deps.py"]
    SEED["seed.py"]
    SCORE["scoring.py"]
    LIB["risk_library.py"]
    MOD["models.py, database.py"]
    DB[("SQLite, 6 tables")]
    UI -- "HTTP, JSON" --> MAIN
    UI -- "HTTP, JSON" --> RT
    MAIN --> LIM
    MAIN --> SECU
    MAIN --> SEED
    MAIN --> MOD
    RT --> DEPS
    RT --> MOD
    RES --> SCORE
    SEC --> LIB
    EV --> LIB
    DEPS --> SECU
    DEPS --> LIB
    DEPS --> MOD
    SCORE --> LIB
    SEED --> LIB
    SEED --> MOD
    MOD --> DB
```
