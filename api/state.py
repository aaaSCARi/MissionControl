import uuid
from typing import Optional

tasks = {}

def create_task(task_input: str) -> str:
    task_id = str(uuid.uuid4())
    tasks[task_id] = {
        "id": task_id,
        "input": task_input,
        "status": "pending",
        "logs": [],
        "result": None,
        "stuck_reason": None,
        "human_response": None,
    }
    return task_id

def get_task(task_id: str) -> Optional[dict]:
    return tasks.get(task_id)

def update_task(task_id: str, **kwargs):
    if task_id in tasks:
        tasks[task_id].update(kwargs)

def append_log(task_id: str, message: str):
    if task_id in tasks:
        tasks[task_id]["logs"].append(message)