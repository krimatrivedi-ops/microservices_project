from sqlalchemy.ext.asyncio import AsyncSession
from schemas.auth import UserCreate
from sqlalchemy.future import select
from models.auth import User
from fastapi import HTTPException, status, BackgroundTasks
from argon2 import PasswordHasher
from jose import jwt, JWTError
from core.config import settings
import httpx

ph = PasswordHasher()

class AuthService:
    @staticmethod
    def hash_password(password: str) -> str:
        """Hash the password using Argon2."""
        return ph.hash(password)

    @staticmethod
    def verify_password(password: str, hashed: str) -> bool:
        """Verify a password against its Argon2 hash."""
        try:
            ph.verify(hashed, password)
            return True
        except Exception:
            return False

    @staticmethod
    async def create_user(db: AsyncSession, data: UserCreate, background: BackgroundTasks):
        stmt = select(User).where(User.email == data.email)
        result = await db.execute(stmt)
        existing = result.scalars().first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User already exists"
            )
        user = User(
            email=data.email,
            password_hash=AuthService.hash_password(data.password) 
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
        background.add_task(AuthService.send_user_created_event, user.id)
        return user
    
    @staticmethod
    async def send_user_created_event(user_id: int):
        async with httpx.AsyncClient() as client:
            try:
                await client.post(
                    settings.USER_SERVICE_URL + "/users/events",
                    json={
                        "event": "UserCreated",
                        "auth_user_id": user_id
                    },
                    timeout=1.0
                )
            except Exception as e:
                pass
    
    @staticmethod
    async def authenticate_user(db: AsyncSession, email: str, password: str):
        stmt = select(User).where(User.email == email)
        result = await db.execute(stmt)
        user = result.scalars().first()
        if not user:
            return None
        
        if not AuthService.verify_password(password, user.password_hash):
            return None
        
        return user
    
    @staticmethod
    async def get_current_user(
        db: AsyncSession,
        token: str
    ):
        auth_error = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"}
        )

        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            user_id: str = payload.get("sub")

            if user_id is None:
                raise auth_error

        except JWTError as e:
            raise auth_error

        stmt = select(User).where(User.id == int(user_id))
        result = await db.execute(stmt)
        user = result.scalars().first()

        if not user:
            raise auth_error
        
        if not user.is_active:
            user_error = HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User is not active",
                headers={"WWW-Authenticate": "Bearer"}
            )
            raise user_error
        
        return user

    