# sree-bpris-app
BPRIS (Business Process Risk Intelligence System for SMEs). Group 8 (F26SE008), Jira key SREE.

Version 1.0 is the simple build: register, login, sector choice, questionnaire (7 categories),
review, rule-based scoring of 14 risks, dashboard, risk detail, fixed action steps and admin world events.

## Run
    cd backend
    python -m venv .venv
    .venv\Scripts\activate          # Linux/Mac: source .venv/bin/activate
    pip install -r requirements.txt
    copy ..\.env.example ..\.env    # Linux/Mac: cp ../.env.example ../.env
    uvicorn app.main:app --reload
Open http://127.0.0.1:8000 for the app and http://127.0.0.1:8000/docs for the API.
Set `ADMIN_EMAILS` in `.env` to the email that may add world events.

## Database migrations (v2.0)
An existing v1.0 database needs the new columns before the app starts:

    cd backend
    python -m migrations.runner up       # apply
    python -m migrations.runner down     # roll back the last migration
    python -m migrations.runner status

## Test
    cd backend
    pytest -q

## Rules
Every commit message starts with its Jira key, for example `SREE-3: add sector choice`.
Secrets (API keys) live in `.env`, never in code.
