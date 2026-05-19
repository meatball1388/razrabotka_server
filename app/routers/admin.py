from fastapi import APIRouter, Depends, HTTPException, Response
from ..schemas import User, TaskStatus
from ..dependencies import require_admin
from ..storage import get_storage, Storage

router = APIRouter(prefix="/admin", tags=["admin"])

@router.get("/stats")
def get_stats(
    admin: User = Depends(require_admin),
    storage: Storage = Depends(get_storage)
):
    total = len(storage.tasks)
    by_status = {status.value: 0 for status in TaskStatus}
    for task in storage.tasks.values():
        by_status[task.status.value] += 1
    
    return {
        "total_tasks": total,
        "by_status": by_status
    }

@router.delete("/tasks/{task_id}", status_code=204)
def admin_delete_task(
    task_id: int,
    admin: User = Depends(require_admin),
    storage: Storage = Depends(get_storage)
):
    if task_id not in storage.tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    
    del storage.tasks[task_id]
    return Response(status_code=204)
