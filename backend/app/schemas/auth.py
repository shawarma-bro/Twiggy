from typing import Literal

from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=100)
    city: str = Field(min_length=2, max_length=100)
    address: str | None = None

    diet: Literal["veg", "nonveg", "jain", "eggetarian"]

    allergens: list[str] = Field(default_factory=list)

    default_budget: float = Field(default=500, gt=0)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class AuthResponse(BaseModel):
    message: str
    access_token: str
    token_type: str = "bearer"
    user_id: int

class UserProfileResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    city: str
    address: str | None
    diet: str
    allergens: list[str]
    default_budget: float

class ProfileUpdateRequest(BaseModel):
    city: str | None = Field(default=None, min_length=2, max_length=100)
    address: str | None = None
    diet: Literal["veg", "nonveg", "jain", "eggetarian"] | None = None
    allergens: list[str] | None = None
    default_budget: float | None = Field(default=None, gt=0)

class EvalTokenRequest(BaseModel):
    diet: Literal["veg", "jain", "eggetarian", "nonveg"]
    allergens: list[str] = Field(default_factory=list)
    city: str = Field(min_length=2, max_length=100)
    budget: float = Field(gt=0)