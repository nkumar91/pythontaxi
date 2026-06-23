from datetime import datetime
from enum import Enum
import uuid 
from sqlalchemy import (
    String,
    Integer,
    DateTime,
    Enum as SqlEnum,
    Text,
    func
)
from sqlalchemy.orm import Mapped, mapped_column
from app.config.db import Base
class UserStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    BLOCKED = "blocked"

class KYCStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer,primary_key=True,autoincrement=True)
    uuid: Mapped[str] = mapped_column(
        String(36),
        unique=True,
        nullable=False,
        default=lambda: str(uuid.uuid4()),
        index=True
    )
    name: Mapped[str] = mapped_column(String(100),nullable=False)
    email: Mapped[str] = mapped_column(
        String(150),
        unique=True,
        nullable=False,
        index=True
    )
    mobile: Mapped[str] = mapped_column(
        String(15),
        unique=True,
        nullable=False,
        index=True
    )
    password: Mapped[str] = mapped_column(String(255),nullable=False)
    mobile_verified_at: Mapped[datetime | None] = mapped_column(DateTime,nullable=True)
    email_verified_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True
    )

    status: Mapped[UserStatus] = mapped_column(
        SqlEnum(UserStatus),
        default=UserStatus.ACTIVE,
        nullable=False
    )
    kyc_status: Mapped[KYCStatus] = mapped_column(
        SqlEnum(KYCStatus),
        default=KYCStatus.PENDING,
        nullable=False
    )
    avatar: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )
    remember_token: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=func.now(),
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True
    )

    def __repr__(self):
        return (
            f"<User(id={self.id}, "
            f"uuid='{self.uuid}', "
            f"name='{self.name}', "
            f"email='{self.email}', "
            f"mobile='{self.mobile}')>"
        )