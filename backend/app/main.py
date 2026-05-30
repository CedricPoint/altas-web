from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.lookup import router as lookup_router
from app.routes.nodes import router as nodes_router
from app.services.security import RateLimitMiddleware

app = FastAPI(
    title="Internet Atlas API",
    version="0.1.0",
    description="API for internet infrastructure visualization and lookups",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(RateLimitMiddleware, max_requests=45, window_seconds=60)

app.include_router(nodes_router, prefix="/api")
app.include_router(lookup_router, prefix="/api")


@app.get("/")
def root():
    return {
        "message": "Internet Atlas API",
        "health": "/api/health",
        "docs": "/docs",
    }


@app.get("/api/health")
def health_check():
    return {"status": "ok", "service": "internet-atlas-api"}
