from pydantic import BaseModel
from typing import Optional, List

class TaskRequest(BaseModel):
    task: str

class TaskResponse(BaseModel):
    task_id: str
    status: str

class TaskStatusResponse(BaseModel):
    task_id: str
    status: str
    logs: List[str]
    result: Optional[str]
    stuck_reason: Optional[str]

class HumanResponse(BaseModel):
    response: str