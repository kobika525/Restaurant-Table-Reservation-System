from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
from app.models import UserRole, TableStatus, ReservationStatus


# ─────────────────────────────────────────────
# TOKEN
# ─────────────────────────────────────────────

class Token(BaseModel):
    access_token: str
    token_type: str
    role: str


# ─────────────────────────────────────────────
# USER
# ─────────────────────────────────────────────

class UserRegister(BaseModel):
    full_name : str       = Field(..., min_length=2, max_length=100)
    email     : EmailStr
    password  : str       = Field(..., min_length=6)


class UserLogin(BaseModel):
    email    : EmailStr
    password : str


class UserOut(BaseModel):
    id         : int
    full_name  : str
    email      : EmailStr
    role       : UserRole
    created_at : datetime

    class Config:
        from_attributes = True


class UserUpdate(BaseModel):
    full_name : Optional[str] = None


# ─────────────────────────────────────────────
# TABLE
# ─────────────────────────────────────────────

class TableCreate(BaseModel):
    table_number : str
    capacity     : int         = Field(..., ge=1)
    location     : Optional[str] = None
    status       : TableStatus = TableStatus.available


class TableOut(BaseModel):
    id           : int
    table_number : str
    capacity     : int
    location     : Optional[str]
    status       : TableStatus

    class Config:
        from_attributes = True


class TableUpdate(BaseModel):
    table_number : Optional[str]         = None
    capacity     : Optional[int]         = None
    location     : Optional[str]         = None
    status       : Optional[TableStatus] = None


# ─────────────────────────────────────────────
# MENU
# ─────────────────────────────────────────────

class MenuCreate(BaseModel):
    name         : str
    description  : Optional[str] = None
    category     : str
    price        : float         = Field(..., gt=0)
    image        : Optional[str] = None
    is_available : bool          = True


class MenuOut(BaseModel):
    id           : int
    name         : str
    description  : Optional[str]
    category     : str
    price        : float
    image        : Optional[str]
    is_available : bool
    created_at   : datetime

    class Config:
        from_attributes = True


class MenuUpdate(BaseModel):
    name         : Optional[str]   = None
    description  : Optional[str]   = None
    category     : Optional[str]   = None
    price        : Optional[float] = None
    image        : Optional[str]   = None
    is_available : Optional[bool]  = None


# ─────────────────────────────────────────────
# RESERVATION
# ─────────────────────────────────────────────

class ReservationCreate(BaseModel):
    table_id         : int
    reservation_date : str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$")
    reservation_time : str = Field(..., pattern=r"^\d{2}:\d{2}$")
    guests           : int = Field(..., ge=1)


class ReservationOut(BaseModel):
    id               : int
    user_id          : int
    table_id         : int
    reservation_date : str
    reservation_time : str
    guests           : int
    status           : ReservationStatus
    admin_note       : Optional[str]
    created_at       : datetime
    user             : UserOut
    table            : TableOut

    class Config:
        from_attributes = True


class ReservationStatusUpdate(BaseModel):
    status     : ReservationStatus
    admin_note : Optional[str] = None


# ─────────────────────────────────────────────
# DASHBOARD
# ─────────────────────────────────────────────

class DashboardSummary(BaseModel):
    total_users             : int
    total_tables            : int
    total_reservations      : int
    pending_reservations    : int
    approved_reservations   : int
    rejected_reservations   : int
    cancelled_reservations  : int
    completed_reservations  : int
    total_menu_items        : int
