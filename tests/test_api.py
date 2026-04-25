from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock
from api.main import app
from api.state import tasks, create_task, update_task, get_task, append_log

client = TestClient(app)

def clear_tasks():
    tasks.clear()

MOCK_RUNNER = "fastapi.BackgroundTasks.add_task"

def test_start_task():
    clear_tasks()
    with patch(MOCK_RUNNER, new=AsyncMock()):
        response = client.post("/task", json={"task": "go to google.com"})
    assert response.status_code == 200
    data = response.json()
    assert "task_id" in data
    assert data["status"] == "pending"

def test_get_task_status():
    clear_tasks()
    with patch(MOCK_RUNNER, new=AsyncMock()):
        res = client.post("/task", json={"task": "go to google.com"})
    task_id = res.json()["task_id"]
    response = client.get(f"/task/{task_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["task_id"] == task_id
    assert data["status"] in ["pending", "running", "completed", "failed", "stuck"]
    assert isinstance(data["logs"], list)

def test_get_task_not_found():
    response = client.get("/task/nonexistent-id")
    assert response.status_code == 404

def test_respond_task_not_found():
    response = client.post("/task/nonexistent-id/respond", json={"response": "test"})
    assert response.status_code == 404

def test_respond_task_not_stuck():
    clear_tasks()
    with patch(MOCK_RUNNER, new=AsyncMock()):
        res = client.post("/task", json={"task": "go to google.com"})
    task_id = res.json()["task_id"]
    response = client.post(f"/task/{task_id}/respond", json={"response": "some response"})
    assert response.status_code == 400

def test_stuck_state_set_correctly():
    clear_tasks()
    task_id = create_task("test task")
    update_task(task_id, status="stuck", stuck_reason="captcha")
    response = client.get(f"/task/{task_id}")
    data = response.json()
    assert data["status"] == "stuck"
    assert data["stuck_reason"] == "captcha"

def test_respond_when_stuck_accepts():
    clear_tasks()
    task_id = create_task("test task")
    update_task(task_id, status="stuck", stuck_reason="captcha")
    response = client.post(f"/task/{task_id}/respond", json={"response": "my credentials"})
    assert response.status_code == 200
    assert response.json() == {"ok": True}

def test_respond_updates_human_response():
    clear_tasks()
    task_id = create_task("test task")
    update_task(task_id, status="stuck", stuck_reason="login required")
    client.post(f"/task/{task_id}/respond", json={"response": "user@example.com"})
    task = get_task(task_id)
    assert task["human_response"] == "user@example.com"

def test_respond_when_not_stuck_rejected():
    clear_tasks()
    task_id = create_task("test task")
    update_task(task_id, status="running")
    response = client.post(f"/task/{task_id}/respond", json={"response": "something"})
    assert response.status_code == 400

def test_multiple_stuck_reasons():
    clear_tasks()
    reasons = ["captcha", "login required", "two-factor", "access denied"]
    for reason in reasons:
        task_id = create_task("test task")
        update_task(task_id, status="stuck", stuck_reason=reason)
        response = client.get(f"/task/{task_id}")
        assert response.json()["stuck_reason"] == reason

def test_logs_append_correctly():
    clear_tasks()
    task_id = create_task("test task")
    append_log(task_id, "🚀 Starting task")
    append_log(task_id, "⚠️ Stuck: captcha")
    append_log(task_id, "💬 Human responded")
    response = client.get(f"/task/{task_id}")
    logs = response.json()["logs"]
    assert len(logs) == 3
    assert logs[0] == "🚀 Starting task"
    assert logs[2] == "💬 Human responded"
    

def test_task_result_stored_after_completion():
    clear_tasks()
    task_id = create_task("test task")
    update_task(task_id, status="completed", result="The agent did the thing successfully.")
    response = client.get(f"/task/{task_id}")
    data = response.json()
    assert data["status"] == "completed"
    assert data["result"] == "The agent did the thing successfully."

def test_task_result_null_when_running():
    clear_tasks()
    task_id = create_task("test task")
    update_task(task_id, status="running")
    response = client.get(f"/task/{task_id}")
    assert response.json()["result"] is None

def test_task_result_null_when_stuck():
    clear_tasks()
    task_id = create_task("test task")
    update_task(task_id, status="stuck", stuck_reason="captcha")
    response = client.get(f"/task/{task_id}")
    data = response.json()
    assert data["result"] is None
    assert data["stuck_reason"] == "captcha"

def test_respond_clears_after_accepted():
    """After responding, human_response should be stored in state."""
    clear_tasks()
    task_id = create_task("test task")
    update_task(task_id, status="stuck", stuck_reason="captcha")
    client.post(f"/task/{task_id}/respond", json={"response": "the answer"})
    task = get_task(task_id)
    assert task["human_response"] == "the answer"

def test_cannot_respond_to_completed_task():
    clear_tasks()
    task_id = create_task("test task")
    update_task(task_id, status="completed", result="done")
    response = client.post(f"/task/{task_id}/respond", json={"response": "too late"})
    assert response.status_code == 400

def test_cannot_respond_to_failed_task():
    clear_tasks()
    task_id = create_task("test task")
    update_task(task_id, status="failed")
    response = client.post(f"/task/{task_id}/respond", json={"response": "too late"})
    assert response.status_code == 400

def test_empty_logs_on_fresh_task():
    clear_tasks()
    task_id = create_task("test task")
    response = client.get(f"/task/{task_id}")
    assert response.json()["logs"] == []

def test_task_input_preserved_in_state():
    clear_tasks()
    task_id = create_task("my specific task input")
    task = get_task(task_id)
    assert task["input"] == "my specific task input"

def test_multiple_tasks_independent():
    clear_tasks()
    task_id_1 = create_task("task one")
    task_id_2 = create_task("task two")
    update_task(task_id_1, status="completed", result="done one")
    update_task(task_id_2, status="stuck", stuck_reason="captcha")

    res1 = client.get(f"/task/{task_id_1}").json()
    res2 = client.get(f"/task/{task_id_2}").json()

    assert res1["status"] == "completed"
    assert res2["status"] == "stuck"
    assert res1["result"] == "done one"
    assert res2["stuck_reason"] == "captcha"

def test_log_order_preserved():
    clear_tasks()
    task_id = create_task("test task")
    messages = [f"log message {i}" for i in range(10)]
    for msg in messages:
        append_log(task_id, msg)
    logs = client.get(f"/task/{task_id}").json()["logs"]
    assert logs == messages