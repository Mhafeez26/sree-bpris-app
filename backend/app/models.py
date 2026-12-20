from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey, Text, JSON, UniqueConstraint
from .database import Base


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    failed_login_count = Column(Integer, nullable=False, default=0, server_default="0")  # SREE-12
    locked_until = Column(DateTime, nullable=True)  # SREE-12


class BusinessProfile(Base):
    __tablename__ = "business_profiles"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    sector = Column(String(30), nullable=True)
    answers = Column(JSON, nullable=False, default=dict)
    submitted = Column(Boolean, nullable=False, default=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class RiskConfig(Base):
    __tablename__ = "risk_config"
    key = Column(String(60), primary_key=True)
    name = Column(String(120), nullable=False)
    scope = Column(String(30), nullable=False)  # "universal" or a sector key
    category = Column(String(60), nullable=False)
    question = Column(Text, nullable=False)
    help_text = Column(Text, nullable=False)
    options = Column(JSON, nullable=False)
    severity = Column(Integer, nullable=False)
    sort = Column(Integer, nullable=False, default=0)


class ActionStep(Base):
    __tablename__ = "action_steps"
    id = Column(Integer, primary_key=True)
    risk_key = Column(String(60), ForeignKey("risk_config.key"), nullable=False)
    step_no = Column(Integer, nullable=False)
    text = Column(Text, nullable=False)


class RiskScore(Base):
    __tablename__ = "risk_scores"
    __table_args__ = (UniqueConstraint("user_id", "risk_key"),)
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    risk_key = Column(String(60), ForeignKey("risk_config.key"), nullable=False)
    rule_score = Column(Integer, nullable=False)
    level = Column(String(10), nullable=False)
    severity = Column(Integer, nullable=False)
    likelihood = Column(Integer, nullable=False)
    hiddenness = Column(Integer, nullable=False)
    reasons = Column(JSON, nullable=False, default=list)
    rule_trace = Column(JSON, nullable=True)  # SREE-13: standard rule trace (docs/rule_trace_schema.json)
    created_at = Column(DateTime, default=datetime.utcnow)


class WorldEvent(Base):
    __tablename__ = "world_events"
    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    sector = Column(String(30), nullable=True)  # null = all sectors
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
