"""SREE-13 / SREE-21: store the rule trace as one standard JSON document per risk score."""
from sqlalchemy import inspect, text

NAME = "m002_rule_trace"


def _cols(conn):
    return {c["name"] for c in inspect(conn).get_columns("risk_scores")}


def up(conn):
    if "rule_trace" not in _cols(conn):
        conn.execute(text("ALTER TABLE risk_scores ADD COLUMN rule_trace JSON NULL"))


def down(conn):
    if "rule_trace" in _cols(conn):
        conn.execute(text("ALTER TABLE risk_scores DROP COLUMN rule_trace"))
