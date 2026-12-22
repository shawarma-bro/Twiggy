from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.schemas.auth import RegisterRequest, LoginRequest, AuthResponse
from app.database import get_db
from app.models import User
from app.schemas.auth import RegisterRequest, AuthResponse
from app.services.security import (
    hash_password,
    verify_password,
    create_access_token
)
from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    AuthResponse,
    UserProfileResponse,
    ProfileUpdateRequest
)
from app.services.auth_dependencies import get_current_user
from app.schemas.auth import UserProfileResponse

router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)


@router.post("/register", response_model=AuthResponse)
def register_user(
    user_data: RegisterRequest,
    db: Session = Depends(get_db)
):
    existing_user = db.query(User).filter(
        User.email == user_data.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

    new_user = User(
        name=user_data.name,
        email=user_data.email,
        password_hash=hash_password(user_data.password),
        city=user_data.city,
        address=user_data.address,
        diet=user_data.diet,
        allergens=user_data.allergens,
        default_budget=user_data.default_budget
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

    token = create_access_token(new_user.id)

    return AuthResponse(
        message="Registration successful",
        access_token=token,
        user_id=new_user.id
    )

@router.post("/login", response_model=AuthResponse)
def login_user(
    user_data: LoginRequest,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.email == user_data.email
    ).first()

    if not user or not verify_password(
        user_data.password,
        user.password_hash
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    token = create_access_token(user.id)

    return AuthResponse(
        message="Login successful",
        access_token=token,
        user_id=user.id
    )

@router.get("/me", response_model=UserProfileResponse)
def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    return {
        "id": current_user.id,
        "name": current_user.name,
        "email": current_user.email,
        "city": current_user.city,
        "address": current_user.address,
        "diet": current_user.diet,
        "allergens": current_user.allergens or [],
        "default_budget": current_user.default_budget
    }

@router.put("/me", response_model=UserProfileResponse)
def update_my_profile(
    profile_data: ProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    updates = profile_data.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=400,
            detail="No profile fields provided"
        )

    for field, value in updates.items():
        if field != "address" and value is None:
            raise HTTPException(
                status_code=400,
                detail=f"{field} cannot be null"
            )

        setattr(current_user, field, value)

    db.commit()
    db.refresh(current_user)

    return {
        "id": current_user.id,
        "name": current_user.name,
        "email": current_user.email,
        "city": current_user.city,
        "address": current_user.address,
        "diet": current_user.diet,
        "allergens": current_user.allergens or [],
        "default_budget": current_user.default_budget
    }