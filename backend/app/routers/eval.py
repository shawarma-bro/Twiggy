import os
import secrets
import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.schemas.auth import EvalTokenRequest
from app.services.security import hash_password, create_access_token


router = APIRouter(
    prefix="/api/eval",
    tags=["Evaluation"]
)


@router.post("/token")
def create_eval_token(
    profile: EvalTokenRequest,
    db: Session = Depends(get_db)
):
    # Issues tokens without a password, so it is off unless enabled.
    if os.getenv("ENABLE_EVAL_API") != "true":
        raise HTTPException(404, "Not found")

    unique_id = uuid.uuid4().hex

    new_user = User(
        name="Evaluation User",
        email=f"eval_{unique_id}@twiggy.local",
        password_hash=hash_password(secrets.token_urlsafe(32)),
        city=profile.city,
        address=None,
        diet=profile.diet,
        allergens=profile.allergens,
        default_budget=profile.budget
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    token = create_access_token(new_user.id)

    return {"token": token}