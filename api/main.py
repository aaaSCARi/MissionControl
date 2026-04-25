from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes.tasks import router as tasks_router

app = FastAPI(title="Voice-Interactive Browser Agent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(tasks_router)