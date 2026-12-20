"""v1.0 login limiter. State is kept in APP MEMORY, so a server restart
removes the lock. This is the fault that SREE-12 later fixes."""
from datetime import datetime, timedelta

MAX_FAILS = 5
LOCK_MINUTES = 15

_fails = {}   # email -> count
_locked = {}  # email -> datetime when lock ends


def is_locked(email: str) -> bool:
    until = _locked.get(email)
    if until and until > datetime.utcnow():
        return True
    if until:
        _locked.pop(email, None)
        _fails.pop(email, None)
    return False


def record_failure(email: str):
    _fails[email] = _fails.get(email, 0) + 1
    if _fails[email] >= MAX_FAILS:
        _locked[email] = datetime.utcnow() + timedelta(minutes=LOCK_MINUTES)


def reset(email: str):
    _fails.pop(email, None)
    _locked.pop(email, None)
