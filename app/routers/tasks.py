from fastapi import APIRouter, Depends, HTTPException, Query, Response
from typing import List, Optional
from ..schemas import Task, TaskCreate, TaskUpdate, User, TaskStatus
from ..dependencies import get_current_user
from ..storage import get_storage, Storage

router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.post("/", response_model=Task, status_code=201)
def create_task(
    task_data: TaskCreate,
    user: User = Depends(get_current_user),
    storage: Storage = Depends(get_storage)
):
    task = Task(
        id=storage.task_id_counter,
        owner_id=user.id,
        **task_data.model_dump()
    )
    storage.tasks[storage.task_id_counter] = task
    storage.task_id_counter += 1
    return task

@router.get("/", response_model=List[Task])
def list_tasks(
    status: Optional[TaskStatus] = None,
    min_priority: Optional[int] = None,
    user: User = Depends(get_current_user),
    storage: Storage = Depends(get_storage)
):
    tasks = [t for t in storage.tasks.values() if t.owner_id == user.id]
    if status:
        tasks = [t for t in tasks if t.status == status]
    if min_priority is not None:
        tasks = [t for t in tasks if t.priority >= min_priority]
    return tasks

@router.get("/{task_id}", response_model=Task)
def get_task(
    task_id: int,
    user: User = Depends(get_current_user),
    storage: Storage = Depends(get_storage)
):
    task = storage.tasks.get(task_id)
    if not task or task.owner_id != user.id:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.patch("/{task_id}/status", response_model=Task)
def update_task_status(
    task_id: int,
    update_data: TaskUpdate,
    user: User = Depends(get_current_user),
    storage: Storage = Depends(get_storage)
):
    task = storage.tasks.get(task_id)
    if not task or task.owner_id != user.id:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task.status = update_data.status
    return task

@router.delete("/{task_id}", status_code=204)
def delete_task(
    task_id: int,
    user: User = Depends(get_current_user),
    storage: Storage = Depends(get_storage)
):
    task = storage.tasks.get(task_id)
    if not task or task.owner_id != user.id:
        raise HTTPException(status_code=404, detail="Task not found")
    
    del storage.tasks[task_id]
    return Response(status_code=204)
