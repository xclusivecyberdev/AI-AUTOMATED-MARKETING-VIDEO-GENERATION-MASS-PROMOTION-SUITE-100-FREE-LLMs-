"""
Authentication API Routes
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr

router = APIRouter()


class UserRegister(BaseModel):
    email: EmailStr
    username: str
    password: str
    full_name: str


class UserLogin(BaseModel):
    username: str
    password: str


@router.post("/register")
async def register(user: UserRegister):
    """Register new user"""
    return {
        "user_id": 1,
        "email": user.email,
        "username": user.username,
        "message": "User registered successfully"
    }


@router.post("/login")
async def login(credentials: UserLogin):
    """User login"""
    return {
        "access_token": "mock_access_token",
        "token_type": "bearer",
        "user": {
            "username": credentials.username,
            "email": "user@example.com"
        }
    }


@router.post("/logout")
async def logout():
    """User logout"""
    return {"message": "Logged out successfully"}


@router.get("/me")
async def get_current_user():
    """Get current user"""
    return {
        "user_id": 1,
        "username": "demo_user",
        "email": "demo@example.com",
        "full_name": "Demo User"
    }
