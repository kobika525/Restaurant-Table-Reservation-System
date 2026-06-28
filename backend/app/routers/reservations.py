from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app import models, schemas
from app.core.security import get_current_user, get_current_admin

router = APIRouter(prefix="/reservations", tags=["Reservations"])


def _check_double_booking(db: Session, table_id: int, date: str, time: str, exclude_id: int = None):
    """Raise 400 if a conflicting approved/pending reservation exists for the same table/date/time."""
    query = db.query(models.Reservation).filter(
        models.Reservation.table_id         == table_id,
        models.Reservation.reservation_date == date,
        models.Reservation.reservation_time == time,
        models.Reservation.status.in_([
            models.ReservationStatus.pending,
            models.ReservationStatus.approved,
        ])
    )
    if exclude_id:
        query = query.filter(models.Reservation.id != exclude_id)

    if query.first():
        raise HTTPException(
            status_code=400,
            detail="This table is already reserved for the selected date and time"
        )


# ──────────────────────────────────────────────────────────────
# CUSTOMER ROUTES
# ──────────────────────────────────────────────────────────────

# POST /reservations  — create a reservation
@router.post("/", response_model=schemas.ReservationOut, status_code=201)
def create_reservation(
    payload      : schemas.ReservationCreate,
    db           : Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    """Customer: reserve a table for a specific date, time, and guest count."""
    # Check table exists and is available
    table = db.query(models.Table).filter(models.Table.id == payload.table_id).first()
    if not table:
        raise HTTPException(status_code=404, detail="Table not found")
    if table.status == models.TableStatus.unavailable:
        raise HTTPException(status_code=400, detail="Table is currently unavailable")

    # Check guest count doesn't exceed capacity
    if payload.guests > table.capacity:
        raise HTTPException(
            status_code=400,
            detail=f"Guest count ({payload.guests}) exceeds table capacity ({table.capacity})"
        )

    # Prevent double booking
    _check_double_booking(db, payload.table_id, payload.reservation_date, payload.reservation_time)

    reservation = models.Reservation(
        user_id          = current_user.id,
        table_id         = payload.table_id,
        reservation_date = payload.reservation_date,
        reservation_time = payload.reservation_time,
        guests           = payload.guests,
        status           = models.ReservationStatus.pending,
    )
    db.add(reservation)
    db.commit()
    db.refresh(reservation)
    return reservation


# GET /reservations/my  — current user's reservations
@router.get("/my", response_model=List[schemas.ReservationOut])
def get_my_reservations(
    status       : Optional[str] = Query(None, description="Filter by status"),
    db           : Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    """Customer: view own reservation history."""
    query = db.query(models.Reservation).filter(
        models.Reservation.user_id == current_user.id
    )
    if status:
        query = query.filter(models.Reservation.status == status)

    return query.order_by(models.Reservation.created_at.desc()).all()


# GET /reservations/{id}
@router.get("/{reservation_id}", response_model=schemas.ReservationOut)
def get_reservation(
    reservation_id : int,
    db             : Session = Depends(get_db),
    current_user   = Depends(get_current_user),
):
    """Get a single reservation. Customers can only view their own."""
    reservation = db.query(models.Reservation).filter(
        models.Reservation.id == reservation_id
    ).first()

    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found")

    # Customers can only see their own reservations
    if current_user.role != models.UserRole.admin and reservation.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    return reservation


# DELETE /reservations/{id}  — customer cancels their own PENDING reservation
@router.delete("/{reservation_id}")
def cancel_reservation(
    reservation_id : int,
    db             : Session = Depends(get_db),
    current_user   = Depends(get_current_user),
):
    """Customer: cancel a pending reservation."""
    reservation = db.query(models.Reservation).filter(
        models.Reservation.id == reservation_id
    ).first()

    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found")
    if reservation.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    if reservation.status != models.ReservationStatus.pending:
        raise HTTPException(
            status_code=400,
            detail="Only pending reservations can be cancelled"
        )

    reservation.status = models.ReservationStatus.cancelled
    db.commit()
    return {"message": "Reservation cancelled successfully"}


# ──────────────────────────────────────────────────────────────
# ADMIN ROUTES
# ──────────────────────────────────────────────────────────────

# GET /reservations  — admin: all reservations with optional filters
@router.get("/", response_model=List[schemas.ReservationOut])
def get_all_reservations(
    status        : Optional[str] = Query(None, description="Filter by status"),
    date          : Optional[str] = Query(None, description="Filter by date YYYY-MM-DD"),
    db            : Session = Depends(get_db),
    current_admin = Depends(get_current_admin),
):
    """Admin: view all reservations with optional status and date filters."""
    query = db.query(models.Reservation)

    if status:
        query = query.filter(models.Reservation.status == status)
    if date:
        query = query.filter(models.Reservation.reservation_date == date)

    return query.order_by(models.Reservation.created_at.desc()).all()


# PUT /reservations/{id}/status  — admin approves / rejects / updates
@router.put("/{reservation_id}/status", response_model=schemas.ReservationOut)
def update_reservation_status(
    reservation_id : int,
    payload        : schemas.ReservationStatusUpdate,
    db             : Session = Depends(get_db),
    current_admin  = Depends(get_current_admin),
):
    """Admin: approve, reject, or update reservation status."""
    reservation = db.query(models.Reservation).filter(
        models.Reservation.id == reservation_id
    ).first()

    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found")

    # If approving, double-check for conflicts
    if payload.status == models.ReservationStatus.approved:
        _check_double_booking(
            db,
            reservation.table_id,
            reservation.reservation_date,
            reservation.reservation_time,
            exclude_id=reservation.id,
        )

    reservation.status     = payload.status
    reservation.admin_note = payload.admin_note
    db.commit()
    db.refresh(reservation)
    return reservation


# PUT /reservations/{id}  — admin: general update
@router.put("/{reservation_id}", response_model=schemas.ReservationOut)
def update_reservation(
    reservation_id : int,
    payload        : schemas.ReservationCreate,
    db             : Session = Depends(get_db),
    current_admin  = Depends(get_current_admin),
):
    """Admin: update reservation details."""
    reservation = db.query(models.Reservation).filter(
        models.Reservation.id == reservation_id
    ).first()

    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found")

    _check_double_booking(
        db, payload.table_id, payload.reservation_date,
        payload.reservation_time, exclude_id=reservation_id
    )

    reservation.table_id         = payload.table_id
    reservation.reservation_date = payload.reservation_date
    reservation.reservation_time = payload.reservation_time
    reservation.guests           = payload.guests
    db.commit()
    db.refresh(reservation)
    return reservation
