"""
VibeVerse AI — Main Application Entry Point
Futuristic, Bilingual, Adaptive Music & Entertainment Intelligence Platform.
"""

import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from backend.database import engine, Base, SessionLocal
from backend.services.data_service import seed_database_if_needed

from backend.routes.preferences import router as preferences_router
from backend.routes.profile import router as profile_router
from backend.routes.recommendations import router as recommendations_router
from backend.routes.analytics import (
    analytics_router,
    search_router,
    collections_router,
    catalog_router
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 1. Create database schema
    Base.metadata.create_all(bind=engine)
    # 2. Seed catalog data if needed
    db = SessionLocal()
    try:
        seed_database_if_needed(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="VibeVerse AI",
    description="Cross-Domain Music & Entertainment Intelligence Platform with Bilingual Support",
    version="2.0.0",
    lifespan=lifespan
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routers
app.include_router(preferences_router)
app.include_router(profile_router)
app.include_router(recommendations_router)
app.include_router(analytics_router)
app.include_router(search_router)
app.include_router(collections_router)
app.include_router(catalog_router)


@app.get("/api/health")
def healthcheck():
    return {
        "status": "healthy",
        "platform": "VibeVerse AI",
        "version": "2.0.0",
        "bilingual_support": ["English", "Hindi"],
        "architectural_sync": "Monotonic preference versioning active"
    }


# Mount frontend static directory if exists
frontend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))
if os.path.exists(frontend_dir):
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")

    @app.get("/")
    async def serve_index():
        index_file = os.path.join(frontend_dir, "index.html")
        if os.path.exists(index_file):
            return FileResponse(index_file)
        return {"message": "VibeVerse AI API Online. Frontend index.html not yet built."}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=True)
