
import uuid
from datetime import datetime

from sqlalchemy import (
    String,
    Boolean,
    DateTime,
    Uuid,
    func,
    text,
    CheckConstraint,
)

from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


class User(Base):

    __tablename__ = "users"

    # Allowed account roles
    __table_args__ = (
        CheckConstraint(
            "role IN ('patient', 'doctor', 'admin')",
            name="check_user_role"
        ),
    )

    # --------------------------------
    # 1. PRIMARY KEY
    # --------------------------------

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    # --------------------------------
    # 2. FULL NAME
    # --------------------------------

    full_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    # --------------------------------
    # 3. EMAIL ADDRESS
    # --------------------------------

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False
    )

    # --------------------------------
    # 4. HASHED PASSWORD
    # --------------------------------

    hashed_password: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    # --------------------------------
    # 5. USER ROLE
    # --------------------------------

    role: Mapped[str] = mapped_column(
        String(20),
        default="patient",
        server_default="patient",
        nullable=False
    )

    # --------------------------------
    # 6. ACCOUNT STATUS
    # --------------------------------

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default=text("true"),
        nullable=False
    )

    # --------------------------------
    # 7. EMAIL VERIFICATION STATUS
    # --------------------------------

    is_verified: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default=text("false"),
        nullable=False
    )

    # --------------------------------
    # 8. ACCOUNT CREATED AT
    # --------------------------------

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # --------------------------------
    # 9. ACCOUNT UPDATED AT
    # --------------------------------

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
