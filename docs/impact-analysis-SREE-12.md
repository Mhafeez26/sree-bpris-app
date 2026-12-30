# Impact analysis: SREE-12 (failed-login count and lock time in the database)

**Change type:** corrective. **Priority:** urgent (Jira Highest), because a server restart removes the account lock.

Prompt: "I want the failed-login count and lock time saved in the database. Do an impact analysis on this codebase: list the files, classes, database tables and screens that must change, and the risks."

| Category | Affected items |
|---|---|
| Files | `backend/app/models.py`, `backend/app/main.py`, `backend/app/login_limiter.py` (removed), new `backend/app/lockout.py`, new `backend/migrations/`, `backend/tests/test_auth.py`, new `backend/tests/test_lockout.py`, `README.md` |
| Classes / functions | `User`, `login()`; the in-memory `is_locked`, `record_failure`, `reset` |
| Database tables | `users`: new columns `failed_login_count` (int, default 0) and `locked_until` (timestamp, null) |
| UI screens | Login: no code change, it already shows the message from the server |
| External APIs | None |

## Risks and how they were handled

| Risk | Handling |
|---|---|
| Migration on a table that already has users | Columns are added with a default of 0 and NULL, so old rows keep working. The runner is safe to run twice. A rollback is included. |
| Register (SREE-1) uses the same `users` table | The register test and the "same message for an unknown email" test run after the change. |
| Lock rule must not change | Same rule as v1.0 and the Jira criteria: 5 wrong passwords, 15 minutes, reset after a good login. |
| Unknown emails have no row, so they cannot be counted | They get the same message as a wrong password. They are not locked, because there is no account to protect. |

## Corrections made to Claude's output

The first file list missed the two test files and `README.md` (migration steps). They were found by comparing the list with the files changed in pull request #1.

## Check in the running app (30 Dec 2026)

5 wrong passwords, server stopped and started again, then the right password:

| Version | Result |
|---|---|
| Tag `v1.0` | Signed in: the lock was lost |
| `main` | "Account locked after too many wrong passwords. Try again in 15 minutes." |
