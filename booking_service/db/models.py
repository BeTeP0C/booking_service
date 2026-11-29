from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from booking_service.db.base import Base

VIEWING_STATUSES = ("created", "confirmed", "cancelled", "completed")


class Role(Base):
    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True)

    users: Mapped[list["User"]] = relationship(back_populates="role", lazy="raise")


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role_id: Mapped[int] = mapped_column(ForeignKey("roles.id"), index=True)

    role: Mapped[Role] = relationship(back_populates="users", lazy="raise")
    properties: Mapped[list["Property"]] = relationship(back_populates="owner", lazy="raise")
    viewings: Mapped[list["Viewing"]] = relationship(back_populates="client", lazy="raise")


class Property(Base):
    __tablename__ = "properties"
    __table_args__ = (
        CheckConstraint("price > 0", name="price_positive"),
        CheckConstraint("rooms > 0", name="rooms_positive"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    city: Mapped[str] = mapped_column(String(100))
    price: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    rooms: Mapped[int]
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    owner: Mapped[User] = relationship(back_populates="properties", lazy="raise")
    viewings: Mapped[list["Viewing"]] = relationship(
        back_populates="property", lazy="raise", passive_deletes=True
    )


class Viewing(Base):
    __tablename__ = "viewings"
    __table_args__ = (
        UniqueConstraint("property_id", "slot"),
        CheckConstraint(
            "status IN (" + ", ".join(f"'{s}'" for s in VIEWING_STATUSES) + ")",
            name="status_allowed",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    property_id: Mapped[int] = mapped_column(ForeignKey("properties.id"))
    client_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    slot: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(String(20), server_default="created")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    property: Mapped[Property] = relationship(back_populates="viewings", lazy="raise")
    client: Mapped[User] = relationship(back_populates="viewings", lazy="raise")
