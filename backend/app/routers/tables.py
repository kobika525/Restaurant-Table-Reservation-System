from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app import models, schemas
from app.core.security import get_current_admin, get_current_user

router = APIRouter(prefix="/tables", tags=["Tables"])


# GET /tables  — public: only available tables, with optional filters
@router.get("/", response_model=List[schemas.TableOut])
def get_available_tables(
    capacity : Optional[int] = Query(None, description="Minimum seating capacity"),
    location : Optional[str] = Query(None, description="Filter by location"),
    db       : Session = Depends(get_db),
):
    """Browse available tables. Filter by capacity and/or location."""
    query = db.query(models.Table).filter(
        models.Table.status == models.TableStatus.available
    )

    if capacity:
        query = query.filter(models.Table.capacity >= capacity)
    if location:
        query = query.filter(models.Table.location.ilike(f"%{location}%"))

    return query.order_by(models.Table.table_number).all()


# GET /tables/all  — admin: all tables regardless of status
@router.get("/all", response_model=List[schemas.TableOut])
def get_all_tables(
    db           : Session = Depends(get_db),
    current_admin = Depends(get_current_admin),
):
    """Admin: get all tables including unavailable ones."""
    return db.query(models.Table).order_by(models.Table.table_number).all()


# GET /tables/{id}
@router.get("/{table_id}", response_model=schemas.TableOut)
def get_table(table_id: int, db: Session = Depends(get_db)):
    """Get a single table by ID."""
    table = db.query(models.Table).filter(models.Table.id == table_id).first()
    if not table:
        raise HTTPException(status_code=404, detail="Table not found")
    return table


# POST /tables  — admin only
@router.post("/", response_model=schemas.TableOut, status_code=201)
def create_table(
    payload      : schemas.TableCreate,
    db           : Session = Depends(get_db),
    current_admin = Depends(get_current_admin),
):
    """Admin: add a new table."""
    existing = db.query(models.Table).filter(
        models.Table.table_number == payload.table_number
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Table number already exists")

    table = models.Table(**payload.model_dump())
    db.add(table)
    db.commit()
    db.refresh(table)
    return table


# PUT /tables/{id}  — admin only
@router.put("/{table_id}", response_model=schemas.TableOut)
def update_table(
    table_id     : int,
    payload      : schemas.TableUpdate,
    db           : Session = Depends(get_db),
    current_admin = Depends(get_current_admin),
):
    """Admin: update a table's details or availability status."""
    table = db.query(models.Table).filter(models.Table.id == table_id).first()
    if not table:
        raise HTTPException(status_code=404, detail="Table not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(table, field, value)

    db.commit()
    db.refresh(table)
    return table


# DELETE /tables/{id}  — admin only
@router.delete("/{table_id}")
def delete_table(
    table_id     : int,
    db           : Session = Depends(get_db),
    current_admin = Depends(get_current_admin),
):
    """Admin: delete a table."""
    table = db.query(models.Table).filter(models.Table.id == table_id).first()
    if not table:
        raise HTTPException(status_code=404, detail="Table not found")

    # Check for active reservations
    active = db.query(models.Reservation).filter(
        models.Reservation.table_id == table_id,
        models.Reservation.status.in_([
            models.ReservationStatus.pending,
            models.ReservationStatus.approved
        ])
    ).first()

    if active:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete table with active reservations"
        )

    db.delete(table)
    db.commit()
    return {"message": f"Table {table_id} deleted successfully"}
