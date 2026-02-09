from fastapi import APIRouter, Depends, Header, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from dependencies.db import get_db
from services.user import UserService
from schemas.user import UserProfileResponse

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/me", response_model=UserProfileResponse)
async def get_my_profile(
    user_id: int = Header(None, alias="X-User-ID"),
    db: AsyncSession = Depends(get_db)
):
    return await UserService.get_my_profile(db, user_id)

@router.post("/events", status_code=status.HTTP_204_NO_CONTENT)
async def receive_event(request: Request, db: AsyncSession = Depends(get_db)):
    event = await request.json()

    if event.get("event") == "UserCreated":
        auth_user_id = event["auth_user_id"]
        await UserService.create_user_profile(auth_user_id, db)

    return {}