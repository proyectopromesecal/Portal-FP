"""
FastAPI main application for Pharmacy Map
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

from routes import router
from email_routes import router as email_router
from database import engine, Base

from fastapi import Request

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="Pharmacy Map API",
    description="REST API for managing pharmacy locations",
    version="1.0.0",
)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    print(f"Incoming request: {request.method} {request.url}")
    response = await call_next(request)
    print(f"Response status: {response.status_code}")
    return response

@app.on_event("startup")
async def startup_event():
    print("\n" + "="*50)
    print("REGISTERED ROUTES:")
    print("="*50)
    for route in app.routes:
        if hasattr(route, "methods"):
            print(f"   {route.methods} {route.path}")
        else:
            print(f"   {route.path}")
    print("="*50 + "\n")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router, prefix="/api")
app.include_router(email_router, prefix="/api/email")

# Serve static files (frontend)
frontend_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
if os.path.exists(frontend_path):
    app.mount("/static", StaticFiles(directory=frontend_path), name="static")


@app.get("/")
async def root():
    """
    Serve the frontend HTML file
    """
    frontend_file = os.path.join(frontend_path, "index.html")
    if os.path.exists(frontend_file):
        return FileResponse(frontend_file)
    return {"message": "Pharmacy Map API", "docs": "/docs"}


@app.get("/health")
async def health_check():
    """
    Health check endpoint
    """
    return {"status": "healthy", "service": "Pharmacy Map API"}
