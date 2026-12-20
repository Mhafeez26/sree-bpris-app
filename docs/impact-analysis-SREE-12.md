# Impact analysis: SREE-12 (failed-login count and lock time in the database)

> Prepared from reading the v1.0 code (tag `v1.0`). The team must ALSO run the Claude Code prompt from the
> course brief on the v1.0 repository and paste the real answer in the report's Claude Code log, with what was corrected.

**Change type:** corrective. **Priority:** urgent (Jira Highest), because a server restart removes the account lock.

## What must change

| Category | Affected items |
|---|---|
| Files | `backend/app/models.py` (User), `backend/app/main.py` (login), new `backend/app/lockout.py`, removed `backend/app/login_limiter.py`, new `backend/migrations/` |
| Classes / functions | `User`, `login()`; the old in-memory `is_locked`, `record_failure`, `reset` |
| Database tables | `users`: new columns `failed_login_count` (int, default 0) and `locked_until` (timestamp, null) |
| UI screens | Login screen: shows the server message "Account locked ... Try again in N minutes" (no code change needed, it already prints the server message) |
| External APIs | None |

## Risks and how they were handled

| Risk | Handling |
|---|---|
| Migration on a table that already has users | Columns are added with a default of 0 and NULL, so old rows keep working. Runner is safe to run twice. Rollback script included. |
| Register (SREE-1) uses the same `users` table | Register test and "same message for unknown email" test run after the change. |
| Lock rule must not change | Same rule as the Jira acceptance criteria: 5 wrong passwords, 15 minutes, reset after a good login. |
| Unknown emails could no longer be counted (they have no row) | They get the same 401 message as a wrong password, so nobody can tell which emails exist. They are not locked, because there is no account to protect. |
| SRS FR-03 says 5 minutes, Jira says 15 | Code follows Jira (15). SRS should be updated (see Assumptions in the report). |
