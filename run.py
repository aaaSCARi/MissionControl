import asyncio
import sys

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

import threading
import uvicorn
from api.main import app as fastapi_app
from voice.webhook import app as flask_app


def run_flask():
    flask_app.run(host="0.0.0.0", port=5050, debug=False, use_reloader=False)


if __name__ == "__main__":
    flask_thread = threading.Thread(target=run_flask, daemon=True, name="flask-voice-webhook")
    flask_thread.start()
    print("[Main] 🎙️  Flask voice webhook running on http://0.0.0.0:5050")
    print("[Main] 🚀 FastAPI agent API running on http://0.0.0.0:8000")
    uvicorn.run("api.main:app", host="127.0.0.1", port=8000, reload=False)