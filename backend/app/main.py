from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import auth, users, tickets
from .database import Base, engine
from .config import settings

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Support Ticket API",
    version="1.0.0",
    description="Support Ticket Management System",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(tickets.router)

@app.get("/health")
def health():
    return {"status": "ok"}