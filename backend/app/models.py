from sqlalchemy import (
    Column, Integer, String, Boolean, DateTime,
    ForeignKey, Text, Numeric, Enum as SAEnum
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum


# ─────────────────────────────────────────────
# ENUMS
# ─────────────────────────────────────────────

class UserRole(str, enum.Enum):
    customer = "customer"
    admin    = "admin"


class TableStatus(str, enum.Enum):
    available   = "available"
    unavailable = "unavailable"


class ReservationStatus(str, enum.Enum):
    pending   = "pending"
    approved  = "approved"
    rejected  = "rejected"
    cancelled = "cancelled"
    completed = "completed"


# ─────────────────────────────────────────────
# USER
# ─────────────────────────────────────────────

class User(Base):
    __tablename__ = "users"

    id              = Column(Integer, primary_key=True, index=True)
    full_name       = Column(String(100), nullable=False)
    email           = Column(String(100), unique=True, index=True, nullable=False)
    password        = Column(String(255), nullable=False)          # hashed
    role            = Column(SAEnum(UserRole), default=UserRole.customer, nullable=False)
    created_at      = Column(DateTime(timezone=True), server_default=func.now())

    reservations    = relationship("Reservation", back_populates="user")


# ─────────────────────────────────────────────
# TABLE
# ─────────────────────────────────────────────

class Table(Base):
    __tablename__ = "tables"

    id              = Column(Integer, primary_key=True, index=True)
    table_number    = Column(String(10), unique=True, nullable=False)
    capacity        = Column(Integer, nullable=False)
    location        = Column(String(100), nullable=True)    # e.g. Indoor / Outdoor / Rooftop
    status          = Column(SAEnum(TableStatus), default=TableStatus.available, nullable=False)

    reservations    = relationship("Reservation", back_populates="table")


# ─────────────────────────────────────────────
# MENU
# ─────────────────────────────────────────────

class Menu(Base):
    __tablename__ = "menu"

    id              = Column(Integer, primary_key=True, index=True)
    name            = Column(String(150), nullable=False)
    description     = Column(Text, nullable=True)
    category        = Column(String(80), nullable=False)    # e.g. Starter / Main / Dessert / Drink
    price           = Column(Numeric(10, 2), nullable=False)
    image           = Column(String(500), nullable=True)    # URL or file path
    is_available    = Column(Boolean, default=True)
    created_at      = Column(DateTime(timezone=True), server_default=func.now())
    updated_at      = Column(DateTime(timezone=True), onupdate=func.now())


# ─────────────────────────────────────────────
# RESERVATION
# ─────────────────────────────────────────────

class Reservation(Base):
    __tablename__ = "reservations"

    id                  = Column(Integer, primary_key=True, index=True)
    user_id             = Column(Integer, ForeignKey("users.id"), nullable=False)
    table_id            = Column(Integer, ForeignKey("tables.id"), nullable=False)
    reservation_date    = Column(String(20), nullable=False)   # YYYY-MM-DD
    reservation_time    = Column(String(10), nullable=False)   # HH:MM
    guests              = Column(Integer, nullable=False)
    status              = Column(
                            SAEnum(ReservationStatus),
                            default=ReservationStatus.pending,
                            nullable=False
                          )
    admin_note          = Column(Text, nullable=True)
    created_at          = Column(DateTime(timezone=True), server_default=func.now())
    updated_at          = Column(DateTime(timezone=True), onupdate=func.now())

    user                = relationship("User",  back_populates="reservations")
    table               = relationship("Table", back_populates="reservations")
