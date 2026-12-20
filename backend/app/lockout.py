"""SREE-12: the sign-in lock lives in the users table, so a server restart cannot remove it.
Rule (Jira acceptance criteria): 5 wrong passwords in a row lock the account for 15 minutes;
a successful login resets the count."""
from datetime import datetime, timedelta, timezone

MAX_FAILS = 5
LOCK_MINUTES = 15


def _now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def is_locked(user, db) -> bool:
    if user.locked_until and user.locked_until > _now():
        return True
    if user.locked_until:  # the pause is over: start again from zero
        user.locked_until = None
        user.failed_login_count = 0
        db.commit()
    return False


def minutes_left(user) -> int:
    secs = (user.locked_until - _now()).total_seconds()
    return max(1, int(-(-secs // 60)))


def record_failure(user, db):
    user.failed_login_count = (user.failed_login_count or 0) + 1
    if user.failed_login_count >= MAX_FAILS:
        user.locked_until = _now() + timedelta(minutes=LOCK_MINUTES)
    db.commit()


def reset(user, db):
    if user.failed_login_count or user.locked_until:
        user.failed_login_count = 0
        user.locked_until = None
        db.commit()
