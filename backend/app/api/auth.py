from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models import User
from app.schemas.commerce import SignupIn, LoginIn, EvalTokenIn, ProfileUpdate, UserOut, AuthOut
from app.security.auth import hash_password, verify_password, create_access_token, get_current_user

router = APIRouter(prefix="/api", tags=["authentication and profile"])

@router.post("/auth/signup", response_model=AuthOut, status_code=201)
def signup(payload: SignupIn, db: Session = Depends(get_db)):
    email = payload.email.lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(409, "An account with this email already exists")
    user = User(email=email, password_hash=hash_password(payload.password), full_name=payload.full_name,
                address=payload.address, city=payload.city, diet=payload.diet,
                allergens=payload.allergens, default_budget=payload.default_budget)
    db.add(user); db.commit(); db.refresh(user)
    return {"access_token": create_access_token(user.id), "user": user}

@router.post("/auth/login", response_model=AuthOut)
def login(payload: LoginIn, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == payload.email.lower()))
    if user is None or not user.password_hash or not verify_password(payload.password, user.password_hash):
        raise HTTPException(401, "Incorrect email or password")
    if not user.is_active:
        raise HTTPException(403, "Account is disabled")
    return {"access_token": create_access_token(user.id), "user": user}

@router.post("/eval/token")
def create_eval_token(payload: EvalTokenIn, db: Session = Depends(get_db)):
    # The challenge contract requires a fresh user and exactly {"token": "..."}.
    user = User(city=payload.city, diet=payload.diet, allergens=payload.allergens,
                default_budget=payload.budget, address="Evaluation delivery address")
    db.add(user); db.commit(); db.refresh(user)
    return {"token": create_access_token(user.id)}

@router.get("/me", response_model=UserOut)
def get_profile(user: User = Depends(get_current_user)):
    return user

@router.patch("/me", response_model=UserOut)
def update_profile(payload: ProfileUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    changes = payload.model_dump(exclude_unset=True)
    for key, value in changes.items():
        setattr(user, key, value)
    db.commit(); db.refresh(user)
    return user
