from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app import models, schemas
from app.core.security import get_current_admin

router = APIRouter(prefix="/admin", tags=["Admin"])


# GET /admin/dashboard
@router.get("/dashboard", response_model=schemas.DashboardSummary)
def get_dashboard(
    db            : Session = Depends(get_db),
    current_admin = Depends(get_current_admin),
):
    """Admin: get key statistics summary for the dashboard."""
    total_users    = db.query(models.User).count()
    total_tables   = db.query(models.Table).count()
    total_menu     = db.query(models.Menu).count()
    total_res      = db.query(models.Reservation).count()

    def count_status(s):
        return db.query(models.Reservation).filter(
            models.Reservation.status == s
        ).count()

    return schemas.DashboardSummary(
        total_users            = total_users,
        total_tables           = total_tables,
        total_reservations     = total_res,
        pending_reservations   = count_status(models.ReservationStatus.pending),
        approved_reservations  = count_status(models.ReservationStatus.approved),
        rejected_reservations  = count_status(models.ReservationStatus.rejected),
        cancelled_reservations = count_status(models.ReservationStatus.cancelled),
        completed_reservations = count_status(models.ReservationStatus.completed),
        total_menu_items       = total_menu,
    )


# GET /admin/users
@router.get("/users", response_model=List[schemas.UserOut])
def get_all_users(
    db            : Session = Depends(get_db),
    current_admin = Depends(get_current_admin),
):
    """Admin: view all registered users."""
    return db.query(models.User).order_by(models.User.created_at.desc()).all()


# GET /admin/users/{id}
@router.get("/users/{user_id}", response_model=schemas.UserOut)
def get_user(
    user_id       : int,
    db            : Session = Depends(get_db),
    current_admin = Depends(get_current_admin),
):
    """Admin: get a single user by ID."""
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


# DELETE /admin/users/{id}
@router.delete("/users/{user_id}")
def delete_user(
    user_id       : int,
    db            : Session = Depends(get_db),
    current_admin = Depends(get_current_admin),
):
    """Admin: deactivate or delete a user account."""
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.role == models.UserRole.admin:
        raise HTTPException(status_code=400, detail="Cannot delete an admin account")

    db.delete(user)
    db.commit()
    return {"message": f"User {user_id} deleted successfully"}
