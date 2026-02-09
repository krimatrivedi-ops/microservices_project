# user_service/schemas.py
from pydantic import BaseModel
from datetime import datetime

class UserProfileResponse(BaseModel):
    auth_user_id: int
    full_name: str
    created_at: datetime

    class Config:
        from_attributes = True
