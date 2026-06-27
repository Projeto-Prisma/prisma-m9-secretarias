import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.routers import secretarias

Base.metadata.create_all(bind=engine)

app = FastAPI(title="M9 - Secretarias")

origins = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(secretarias.router)


@app.get("/health")
def health():
    return {"status": "ok"}
