# Impact analysis: SREE-14 (AI auto-fill)

**Change type:** perfective (new feature). **Priority:** major (Jira Medium).

Prompt: "I want to add AI auto-fill (a free-text box that fills the questionnaire). Do an impact analysis on this codebase: list the files, classes, database tables and screens that must change, and the risks."

| Category | Affected items |
|---|---|
| Files | new `backend/app/ai_service.py` (the only LLM caller), `backend/app/routers/questionnaire.py` (new `POST /profile/ai-fill`), `backend/static/screens/questionnaire.js` (free-text box), `backend/static/screens/review.js` (see corrections), `.env.example`, new `backend/tests/test_ai_fill.py` |
| Classes / functions | `ai_service.suggest_answers`, `parse_and_validate`, `call_llm`; `questionnaire.ai_fill` |
| Database tables | None changed. Confirmed answers are saved by the existing `PUT /profile/answers` into `business_profiles.answers` |
| UI screens | Questionnaire (new "Describe your business" box) and Review (shows the confirmed answers) |
| External APIs | LLM API: Claude, with Gemini as backup |
| Ripple effect | Scoring reads `business_profiles.answers`; wrong AI answers would give wrong scores, so the AI never saves: the owner must confirm and save |

## Risks and how they were handled

| Risk | Handling |
|---|---|
| Provider changes model, price or rate limit; outage | All calls are in `ai_service.py`. `AI_PROVIDER` switches between Claude and Gemini, `AI_MODEL` changes the model. 3 tries on rate limits, server errors and timeouts; errors are logged; the manual form still works. |
| AI returns bad JSON or invalid options | `parse_and_validate` keeps only known questions with a valid option. If nothing is left, the owner is told to fill the form by hand. |
| Private data leaves the system (NFR-16) | The prompt holds only the owner's text and the question list: no email, name or account data (tested). The Gemini free tier is used only with sample data. |
| Leaked key (NFR-14) | Keys are read from server settings only; `.env` is ignored by git. |
| AI writes wrong answers into the profile | The endpoint saves nothing; answers are only selected in the form (tested). |

## Corrections made to Claude's output

1. It said that the review screen needs no change. In the running app that screen printed "[object HTMLDivElement]" instead of the answers, so `review.js` was fixed.
2. It listed `requirements.txt`. The AI call needs no new package: `httpx` was already there.
3. The first `ai_service.py` could call only Claude, and its answer limit of 1,000 tokens also had to cover the model's thinking. The limit was raised and Gemini was added as the backup.
4. The first prompt asked the AI for the number of an option. In trials with the real service it sometimes gave a wrong number, for example "20% to 50%" for a text that says 60 percent. The AI now copies the option text. In 28 runs of the final code on two sample texts, all 168 expected answers were correct.
5. A call to the service sometimes hangs. The wait for each try was cut from 20 to 10 seconds, so the next try starts sooner.

## Check in the running app (30 Dec 2026)

Service: Gemini API, model `gemini-3.1-flash-lite`, with a sample business that is not real.

| Check | Result |
|---|---|
| Text with six facts, "Fill with AI" | 6 answers after 1.4 seconds, all correct |
| Database before the owner presses "Save and review" | Empty |
| Wrong API key | "The AI service is not available right now. You can still answer the questions by hand." The form was then saved by hand |

## Acceptance criteria (Jira) and tests
1. Free-text box returns suggested answers: `test_ai_returns_suggestions_and_saves_nothing`, `test_answer_is_read_from_each_provider`
2. Nothing saved until the owner confirms: `test_ai_returns_suggestions_and_saves_nothing`, `test_owner_confirms_then_saves`
3. If the AI service fails, the normal form still works: `test_api_failure_falls_back_to_manual_form`, `test_no_key_gives_503_not_a_crash`
