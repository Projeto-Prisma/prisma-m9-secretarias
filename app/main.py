from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.routers import secretarias

Base.metadata.create_all(bind=engine)

app = FastAPI(title="M9 - Secretarias")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(secretarias.router)


@app.get("/health")
def health():
    return {"status": "ok"}
