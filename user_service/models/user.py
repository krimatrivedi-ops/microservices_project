from core.database import Base
from sqlalchemy import Column, Integer, String, DateTime, func

class UserProfile(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True)
    auth_user_id = Column(Integer, unique=True, index=True)
    full_name = Column(String, nullable=False, default="")
    created_at = Column(DateTime(timezone=True), server_default=func.now())