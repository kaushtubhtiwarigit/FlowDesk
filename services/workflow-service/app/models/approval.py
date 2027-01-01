"""FlowDesk Workflow Service - Approval Models"""
from typing import Optional
from uuid import uuid4
from datetime import datetime
from sqlalchemy import String, ForeignKey, Text, Integer, Boolean, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.db.base import Base, TimestampMixin


class ApprovalPolicy(Base, TimestampMixin):
    """Approval policy configuration"""
    __tablename__ = "approval_policies"
    
    id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    policy_name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    request_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    conditions: Mapped[dict] = mapped_column(JSONB, nullable=False)
    required_approvers: Mapped[list] = mapped_column(JSONB, nullable=False)
    escalation_hours: Mapped[int] = mapped_column(Integer, default=48)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class ApprovalStep(Base, TimestampMixin):
    """Individual approval step for a request"""
    __tablename__ = "approval_steps"
    
    id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    request_id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("requests.id", ondelete="CASCADE"), index=True)
    step_number: Mapped[int] = mapped_column(Integer, nullable=False)
    approver_role: Mapped[str] = mapped_column(String(50), nullable=False)
    approver_id: Mapped[Optional[UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True, index=True)
    state: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    decision_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    decision_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    request: Mapped["Request"] = relationship("Request", back_populates="approval_steps")
    approver: Mapped[Optional["User"]] = relationship("User", back_populates="approval_steps")
