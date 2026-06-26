from fastapi import FastAPI

from app.database import Base, engine
from app.routers import secretarias

Base.metadata.create_all(bind=engine)

app = FastAPI(title="M9 — CRUD de Secretarias")

app.include_router(secretarias.router)


@app.get("/health")
def health():
    return {"status": "ok"}
