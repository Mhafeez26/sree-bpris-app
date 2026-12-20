# sree-bpris-app
BPRIS (Business Process Risk Intelligence System for SMEs), Group 8, Jira key SREE.

## Run backend
    cd backend
    python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp ../.env.example ../.env
    uvicorn app.main:app --reload
Open http://127.0.0.1:8000/docs

## Test
    cd backend && pytest -q

Every commit message starts with its Jira key, e.g. `SREE-1: add register endpoint`.
