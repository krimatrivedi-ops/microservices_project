from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException
from models.user import UserProfile
from sqlalchemy.future import select
from dependencies.db import get_db

class UserService:

    @staticmethod
    async def get_my_profile(db: AsyncSession, user_id: int):
        if not user_id:
            raise HTTPException(401, "Missing user context from gateway")
        
        stmt = select(UserProfile).where(UserProfile.auth_user_id == user_id)
        result = await db.execute(stmt)
        profile = result.scalars().first()

        return profile
 
    @staticmethod
    async def create_user_profile(auth_user_id: int, db: AsyncSession):
        profile = UserProfile(auth_user_id=auth_user_id)
        db.add(profile)
        await db.commit()
        await db.refresh(profile)