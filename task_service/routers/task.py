from fastapi import APIRouter, Depends, Header
from schemas.task import TaskResponse, TaskCreate, TaskUpdate
from sqlalchemy.ext.asyncio import AsyncSession
from dependencies.db import get_db
from services.task import TaskService

router = APIRouter(prefix="/tasks", tags=["Tasks"])

@router.post("/", response_model=TaskResponse)
async def create_task(
    data: TaskCreate,
    db: AsyncSession = Depends(get_db),
    user_id: int = Header(None, alias="X-User-ID")
):  
    return await TaskService.create_task(db, user_id, data)       

@router.get("/", response_model=list[TaskResponse])
async def list_tasks(
    db: AsyncSession = Depends(get_db),
    user_id: int = Header(None, alias="X-User-ID")
):
    return await TaskService.get_user_tasks(db, user_id)

@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: int,
    db: AsyncSession = Depends(get_db),
    user_id: int = Header(None, alias="X-User-ID")
):
    return await TaskService.get_task(db, task_id, user_id)

@router.put("/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: int,
    data: TaskUpdate,
    db: AsyncSession = Depends(get_db),
    user_id: int = Header(None, alias="X-User-ID")
):
    task = await TaskService.get_task(db, task_id, user_id)
    return await TaskService.update_task(db, task, data)

#ask if only specific user can delett his?
@router.delete("/{task_id}")    
async def delete_task(
    task_id: int,
    db: AsyncSession = Depends(get_db),
    user_id: int = Header(None, alias="X-User-ID")
):
    task = await TaskService.get_task(db, task_id, user_id)
    await TaskService.delete_task(db, task)
    return {"message": "Task deleted successfully"}