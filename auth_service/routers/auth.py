from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from schemas.auth import UserResponse, UserCreate, UserLogin
from sqlalchemy.ext.asyncio import AsyncSession
from dependencies.db import get_db
from services.auth import AuthService
from datetime import datetime, timedelta
from core.config import settings
from jose import jwt
from schemas.token import Token, TokenValidationResponse, TokenValidationRequest

router = APIRouter(prefix="/auth", tags=["Auth"])

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})

    return jwt.encode(to_encode, settings.SECRET_KEY, settings.ALGORITHM)

@router.post("/register", response_model=UserResponse)
async def register_user(
    data: UserCreate,
    background: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    return await AuthService.create_user(db, data, background)

@router.post("/login", response_model=Token)
async def login(data: UserLogin, db: AsyncSession = Depends(get_db)):
    user = await AuthService.authenticate_user(db, data.email, data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    access_token = create_access_token({
        "sub": str(user.id)
    })

    return Token(access_token=access_token)

@router.post("/validate-token", response_model=TokenValidationResponse)
async def validate_token(data: TokenValidationRequest, db: AsyncSession = Depends(get_db)):
    try:
        user = await AuthService.get_current_user(db, data.token)
        return user
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    