from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app import models, schemas
from app.core.security import get_current_admin

router = APIRouter(prefix="/menu", tags=["Menu"])


# GET /menu  — public, with optional search & category filter
@router.get("/", response_model=List[schemas.MenuOut])
def get_menu(
    search   : Optional[str] = Query(None, description="Search by name"),
    category : Optional[str] = Query(None, description="Filter by category"),
    db       : Session = Depends(get_db),
):
    """Browse all menu items. Supports search by name and filter by category."""
    query = db.query(models.Menu).filter(models.Menu.is_available == True)

    if search:
        query = query.filter(models.Menu.name.ilike(f"%{search}%"))
    if category:
        query = query.filter(models.Menu.category.ilike(f"%{category}%"))

    return query.order_by(models.Menu.category, models.Menu.name).all()


# GET /menu/all  — admin: see all including unavailable
@router.get("/all", response_model=List[schemas.MenuOut])
def get_all_menu_admin(
    db           : Session = Depends(get_db),
    current_admin = Depends(get_current_admin),
):
    """Admin: get all menu items including unavailable ones."""
    return db.query(models.Menu).order_by(models.Menu.category).all()


# GET /menu/{id}
@router.get("/{menu_id}", response_model=schemas.MenuOut)
def get_menu_item(menu_id: int, db: Session = Depends(get_db)):
    """Get a single menu item by ID."""
    item = db.query(models.Menu).filter(models.Menu.id == menu_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Menu item not found")
    return item


# POST /menu  — admin only
@router.post("/", response_model=schemas.MenuOut, status_code=201)
def create_menu_item(
    payload      : schemas.MenuCreate,
    db           : Session = Depends(get_db),
    current_admin = Depends(get_current_admin),
):
    """Admin: add a new menu item."""
    item = models.Menu(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


# PUT /menu/{id}  — admin only
@router.put("/{menu_id}", response_model=schemas.MenuOut)
def update_menu_item(
    menu_id      : int,
    payload      : schemas.MenuUpdate,
    db           : Session = Depends(get_db),
    current_admin = Depends(get_current_admin),
):
    """Admin: update a menu item."""
    item = db.query(models.Menu).filter(models.Menu.id == menu_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Menu item not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(item, field, value)

    db.commit()
    db.refresh(item)
    return item


# DELETE /menu/{id}  — admin only
@router.delete("/{menu_id}")
def delete_menu_item(
    menu_id      : int,
    db           : Session = Depends(get_db),
    current_admin = Depends(get_current_admin),
):
    """Admin: delete a menu item."""
    item = db.query(models.Menu).filter(models.Menu.id == menu_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Menu item not found")

    db.delete(item)
    db.commit()
    return {"message": f"Menu item {menu_id} deleted successfully"}


# GET /menu/categories/list  — get distinct categories
@router.get("/categories/list", response_model=List[str])
def get_categories(db: Session = Depends(get_db)):
    """Get all unique menu categories."""
    results = db.query(models.Menu.category).distinct().all()
    return [r[0] for r in results]
