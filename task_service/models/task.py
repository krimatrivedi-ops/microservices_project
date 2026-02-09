from sqlalchemy import Column, Integer, String, ForeignKey, Boolean, DateTime
from sqlalchemy.sql import func
from core.database import Base
from utils.enum import TaskStatus

class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True, nullable=False)
    description = Column(String, nullable=True)
    status = Column(String, default=TaskStatus.pending.value)
    auth_user_id = Column(Integer, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
