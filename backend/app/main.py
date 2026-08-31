from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.db.database import Base, engine
from app.models import user, sales  # noqa: F401 (ensures models are registered before create_all)
from app.api.routes import auth, upload, dashboard, admin

# Creates all tables if they don't exist yet. Fine for a learning project;
# a real production app would use Alembic migrations instead.
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Sales Analytics Platform API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.FRONTEND_ORIGIN.split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(upload.router)
app.include_router(dashboard.router)
app.include_router(admin.router)


@app.get("/")
def root():
    return {"status": "ok", "message": "Sales Analytics Platform API is running"}


@app.get("/health")
def health():
    return {"status": "healthy"}
