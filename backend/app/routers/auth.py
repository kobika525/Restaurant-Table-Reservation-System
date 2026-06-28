from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


# POST /auth/register
@router.post("/register", response_model=schemas.UserOut, status_code=201)
def register(payload: schemas.UserRegister, db: Session = Depends(get_db)):
    """Register a new customer account."""
    existing = db.query(models.User).filter(models.User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    user = models.User(
        full_name = payload.full_name,
        email     = payload.email,
        password  = hash_password(payload.password),
        role      = models.UserRole.customer,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


# POST /auth/login
@router.post("/login", response_model=schemas.Token)
def login(payload: schemas.UserLogin, db: Session = Depends(get_db)):
    """Login with email and password. Returns a JWT token."""
    user = db.query(models.User).filter(models.User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )

    token = create_access_token(data={"sub": user.email})
    return {"access_token": token, "token_type": "bearer", "role": user.role.value}


# GET /auth/profile
@router.get("/profile", response_model=schemas.UserOut)
def get_profile(current_user=Depends(get_current_user)):
    """Get the logged-in user's profile."""
    return current_user


# PUT /auth/profile
@router.put("/profile", response_model=schemas.UserOut)
def update_profile(
    payload: schemas.UserUpdate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update the logged-in user's profile."""
    if payload.full_name is not None:
        current_user.full_name = payload.full_name
    db.commit()
    db.refresh(current_user)
    return current_user


# POST /auth/logout  (stateless JWT — client just discards the token)
@router.post("/logout")
def logout():
    """Logout endpoint (stateless). Client must discard the JWT token."""
    return {"message": "Logged out successfully"}
