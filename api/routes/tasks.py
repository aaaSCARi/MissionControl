from fastapi import APIRouter, HTTPException, BackgroundTasks
from api.models import TaskRequest, TaskResponse, TaskStatusResponse, HumanResponse
from api.state import create_task, get_task, update_task
from api.services.runner import run_task_background

router = APIRouter(prefix="/task", tags=["tasks"])

@router.post("", response_model=TaskResponse)
async def start_task(request: TaskRequest, background_tasks: BackgroundTasks):
    task_id = create_task(request.task)
    background_tasks.add_task(run_task_background, task_id, request.task)
    return TaskResponse(task_id=task_id, status="pending")

@router.get("/{task_id}", response_model=TaskStatusResponse)
async def get_task_status(task_id: str):
    task = get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return TaskStatusResponse(
        task_id=task_id,
        status=task["status"],
        logs=task["logs"],
        result=task["result"],
        stuck_reason=task["stuck_reason"],
    )

@router.post("/{task_id}/respond")
async def submit_human_response(task_id: str, body: HumanResponse):
    task = get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if task["status"] != "stuck":
        raise HTTPException(status_code=400, detail="Task is not waiting for a response")
    update_task(task_id, human_response=body.response)
    return {"ok": True}