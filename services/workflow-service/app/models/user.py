"""
FlowDesk Workflow Service - User Models
"""
from typing import Optional, List
from uuid import uuid4
from sqlalchemy import String, Boolean, ForeignKey, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID

from app.db.base import Base, TimestampMixin


class Department(Base, TimestampMixin):
    """Department model"""
    
    __tablename__ = "departments"
    
    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid4
    )
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    manager_id: Mapped[Optional[UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True
    )
    budget_limit: Mapped[Optional[float]] = mapped_column(
        Numeric(15, 2),
        nullable=True
    )
    
    # Relationships
    manager: Mapped[Optional["User"]] = relationship(
        "User",
        foreign_keys=[manager_id],
        back_populates="managed_departments"
    )
    users: Mapped[List["User"]] = relationship(
        "User",
        foreign_keys="User.department_id",
        back_populates="department"
    )
    requests: Mapped[List["Request"]] = relationship(
        "Request",
        back_populates="department"
    )
    
    def __repr__(self) -> str:
        return f"<Department(id={self.id}, name={self.name}, code={self.code})>"


class User(Base, TimestampMixin):
    """User model"""
    
    __tablename__ = "users"
    
    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid4
    )
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    username: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    password_hash: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    department_id: Mapped[Optional[UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("departments.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    
    # Relationships
    department: Mapped[Optional["Department"]] = relationship(
        "Department",
        foreign_keys=[department_id],
        back_populates="users"
    )
    managed_departments: Mapped[List["Department"]] = relationship(
        "Department",
        foreign_keys="Department.manager_id",
        back_populates="manager"
    )
    role_assignments: Mapped[List["RoleAssignment"]] = relationship(
        "RoleAssignment",
        back_populates="user",
        cascade="all, delete-orphan"
    )
    requests: Mapped[List["Request"]] = relationship(
        "Request",
        foreign_keys="Request.requester_id",
        back_populates="requester"
    )
    approval_steps: Mapped[List["ApprovalStep"]] = relationship(
        "ApprovalStep",
        back_populates="approver"
    )
    audit_logs: Mapped[List["AuditLog"]] = relationship(
        "AuditLog",
        back_populates="user"
    )
    
    def __repr__(self) -> str:
        return f"<User(id={self.id}, email={self.email}, username={self.username})>"


class RoleAssignment(Base, TimestampMixin):
    """Role assignment model - many-to-many user-role relationship"""
    
    __tablename__ = "role_assignments"
    
    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid4
    )
    user_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    role: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )  # EMPLOYEE, MANAGER, FINANCE, ADMIN
    department_id: Mapped[Optional[UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("departments.id", ondelete="CASCADE"),
        nullable=True
    )  # NULL for global roles
    
    # Relationships
    user: Mapped["User"] = relationship(
        "User",
        back_populates="role_assignments"
    )
    department: Mapped[Optional["Department"]] = relationship("Department")
    
    def __repr__(self) -> str:
        return f"<RoleAssignment(user_id={self.user_id}, role={self.role})>"
