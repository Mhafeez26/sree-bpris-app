# Impact analysis: SREE-14 (AI auto-fill)

**Change type:** perfective (new feature). **Priority:** major (Jira Medium). Prepared from the v1.0 code (tag `v1.0`).

| Category | Affected items |
|---|---|
| Files | new `backend/app/ai_service.py` (the only LLM caller), `backend/app/routers/questionnaire.py` (new `POST /profile/ai-fill`), `backend/static/screens/questionnaire.js` (free-text box), `.env.example`, `backend/requirements.txt` |
| Classes / functions | `ai_service.suggest_answers`, `parse_and_validate`, `call_llm`; `questionnaire.ai_fill` |
| Database tables | none changed. Confirmed answers are saved by the existing `PUT /profile/answers` into `business_profiles.answers` |
| UI screens | Questionnaire (new "Describe your business" box). The review screen is unchanged and shows the confirmed answers |
| External APIs | LLM API (Claude Messages API) |
| Ripple effect | Scoring reads `business_profiles.answers`; wrong AI answers would give wrong scores, so the AI never saves: the owner must confirm and save |

## Risks and how they were handled

| Risk | Handling |
|---|---|
| Provider changes model, price or rate limit; outage | All calls in `ai_service.py`; model name from `AI_MODEL`; 3 retries on 429/5xx/timeouts; errors logged; the manual form still works (HTTP 503 with a plain message) |
| AI returns bad JSON or invalid options | `parse_and_validate` keeps only known question keys with a valid option number; if nothing is left the owner is told to fill by hand |
| Private data leaves the system (NFR-16) | Prompt holds only the owner's text and the question list: no email, name or account data (tested) |
| Leaked key (NFR-14) | `ANTHROPIC_API_KEY` is read from server settings only; `.env` is git-ignored |
| AI writes wrong answers into the profile | Endpoint saves nothing; answers are only pre-selected in the form (tested) |

## Acceptance criteria (Jira) and tests
1. Free-text box returns suggested answers: `test_ai_returns_suggestions_and_saves_nothing`
2. Nothing saved until the owner confirms: `test_ai_returns_suggestions_and_saves_nothing`, `test_owner_confirms_then_saves`
3. If the AI service fails, the normal form still works: `test_api_failure_falls_back_to_manual_form`, `test_no_key_gives_503_not_a_crash`
