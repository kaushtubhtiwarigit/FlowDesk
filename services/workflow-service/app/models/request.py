"""FlowDesk Workflow Service - Request Models"""
from typing import Optional, List
from uuid import uuid4
from datetime import date, datetime
from sqlalchemy import String, ForeignKey, Numeric, Date, Text, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from app.db.base import Base, TimestampMixin


class Request(Base, TimestampMixin):
    """Core request model for all request types"""
    __tablename__ = "requests"
    
    id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    request_number: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    request_type: Mapped[str] = mapped_column(String(50), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    requester_id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), index=True)
    department_id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("departments.id"), index=True)
    state: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    priority: Mapped[str] = mapped_column(String(20), default="NORMAL")
    submitted_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    version: Mapped[int] = mapped_column(Integer, default=1)
    
    # Relationships
    requester: Mapped["User"] = relationship("User", foreign_keys=[requester_id], back_populates="requests")
    department: Mapped["Department"] = relationship("Department", back_populates="requests")
    purchase_detail: Mapped[Optional["PurchaseRequestDetail"]] = relationship("PurchaseRequestDetail", back_populates="request", uselist=False)
    reimbursement_detail: Mapped[Optional["ReimbursementDetail"]] = relationship("ReimbursementDetail", back_populates="request", uselist=False)
    access_detail: Mapped[Optional["AccessRequestDetail"]] = relationship("AccessRequestDetail", back_populates="request", uselist=False)
    approval_steps: Mapped[List["ApprovalStep"]] = relationship("ApprovalStep", back_populates="request", cascade="all, delete-orphan")


class PurchaseRequestDetail(Base, TimestampMixin):
    """Purchase request specific details"""
    __tablename__ = "purchase_request_details"
    
    id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    request_id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("requests.id", ondelete="CASCADE"), index=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    amount: Mapped[float] = mapped_column(Numeric(15, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="USD")
    justification: Mapped[str] = mapped_column(Text, nullable=False)
    required_date: Mapped[date] = mapped_column(Date, nullable=False)
    document_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    
    request: Mapped["Request"] = relationship("Request", back_populates="purchase_detail")


class ReimbursementDetail(Base, TimestampMixin):
    """Reimbursement request specific details"""
    __tablename__ = "reimbursement_details"
    
    id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    request_id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("requests.id", ondelete="CASCADE"), index=True)
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    amount: Mapped[float] = mapped_column(Numeric(15, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="USD")
    expense_date: Mapped[date] = mapped_column(Date, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    justification: Mapped[str] = mapped_column(Text, nullable=False)
    receipt_url: Mapped[str] = mapped_column(String(500), nullable=False)
    
    request: Mapped["Request"] = relationship("Request", back_populates="reimbursement_detail")


class AccessRequestDetail(Base, TimestampMixin):
    """Access request specific details"""
    __tablename__ = "access_request_details"
    
    id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    request_id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("requests.id", ondelete="CASCADE"), index=True)
    resource_type: Mapped[str] = mapped_column(String(50), nullable=False)
    resource_name: Mapped[str] = mapped_column(String(200), nullable=False)
    access_level: Mapped[str] = mapped_column(String(50), nullable=False)
    justification: Mapped[str] = mapped_column(Text, nullable=False)
    required_date: Mapped[date] = mapped_column(Date, nullable=False)
    duration: Mapped[str] = mapped_column(String(50), nullable=False)
    
    request: Mapped["Request"] = relationship("Request", back_populates="access_detail")
