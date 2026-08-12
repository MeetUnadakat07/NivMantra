"""
Authentication REST Endpoints & Dependencies for NivMantra.
"""
import uuid
import logging
from typing import Optional
from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session

from backend.app.core.security import hash_password, verify_password, create_access_token, decode_access_token
from ml_engine.src.portfolio.db import SessionLocal, init_db
from ml_engine.src.portfolio.models import User, Portfolio

logger = logging.getLogger(__name__)
router = APIRouter()
security_scheme = HTTPBearer(auto_error=False)


# Pydantic Schemas
class SignUpRequest(BaseModel):
    email: EmailStr = Field(..., example="trader@nivmantra.ai")
    password: str = Field(..., min_length=6, example="password123")
    full_name: str = Field(..., example="Rohan Mehta")


class LoginRequest(BaseModel):
    email: EmailStr = Field(..., example="trader@nivmantra.ai")
    password: str = Field(..., example="password123")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_user(
    auth: Optional[HTTPAuthorizationCredentials] = Depends(security_scheme),
    db: Session = Depends(get_db)
) -> User:
    """FastAPI Dependency for resolving current authenticated user from JWT Bearer token."""
    # Allow fallback for demo account if token is missing
    if not auth or not auth.credentials:
        # Fallback for unauthenticated endpoints accessing demo mode
        user = db.query(User).filter(User.id == "demo_user_101").first()
        if user:
            return user
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Please log in.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = auth.credentials
    payload = decode_access_token(token)
    if not payload or "sub" not in payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id = payload["sub"]
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User account not found.",
        )

    return user


@router.post("/signup", summary="User Registration")
def signup(payload: SignUpRequest, db: Session = Depends(get_db)):
    """Registers a new NivMantra trader and initializes default portfolio."""
    init_db()

    existing_user = db.query(User).filter(User.email == payload.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email address already exists."
        )

    user_id = f"user_{uuid.uuid4().hex[:10]}"
    hashed_pwd = hash_password(payload.password)

    new_user = User(
        id=user_id,
        email=payload.email,
        hashed_password=hashed_pwd,
        name=payload.full_name,
        is_active=True
    )
    db.add(new_user)

    # Initialize Portfolio
    portfolio = Portfolio(
        id=f"port_{user_id}",
        user_id=user_id,
        name="Main Growth Portfolio",
        cash_balance=25000.0
    )
    db.add(portfolio)
    db.commit()

    # Generate JWT Token
    access_token = create_access_token(data={"sub": user_id, "email": payload.email})

    return {
        "success": True,
        "message": "User registered successfully.",
        "user": {
            "id": user_id,
            "email": payload.email,
            "name": payload.full_name
        },
        "access_token": access_token,
        "token_type": "bearer"
    }


@router.post("/login", summary="User Login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    """Authenticates trader credentials and returns JWT Access Token."""
    init_db()

    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password."
        )

    access_token = create_access_token(data={"sub": user.id, "email": user.email})

    return {
        "success": True,
        "user": {
            "id": user.id,
            "email": user.email,
            "name": user.name
        },
        "access_token": access_token,
        "token_type": "bearer"
    }


@router.get("/me", summary="Get Current Profile")
def get_me(current_user: User = Depends(get_current_user)):
    """Returns profile info for currently logged-in user."""
    return {
        "success": True,
        "user": {
            "id": current_user.id,
            "email": current_user.email,
            "name": current_user.name,
            "created_at": str(current_user.created_at)
        }
    }
