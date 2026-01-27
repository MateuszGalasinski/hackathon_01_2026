from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi.routing import APIRoute
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from starlette.status import HTTP_404_NOT_FOUND
import os

from app.api.endpoints import health, bingo, activities, profile, clues, summary, auth, shared
from app.core.config import get_settings
from app.core.database import connect_to_mongo, close_mongo_connection
from app.services.activity_history import ActivityHistoryService

app = FastAPI()

# Determine the absolute path to the project root
# In Docker, FRONTEND_DIR is set via environment variable
# Otherwise, calculate it relative to the project structure
FRONTEND_DIR = os.getenv("FRONTEND_DIR")
if not FRONTEND_DIR:
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")

# Add a middleware to ensure that all non-API routes redirect to appropriate HTML files
@app.middleware("http")
async def redirect_to_index(request: Request, call_next):
    # Check if the path is not an API endpoint or a static file
    if not request.url.path.startswith("/api") and not request.url.path.startswith("/static"):
        # Handle specific routes
        if request.url.path == "/submit" or request.url.path == "/submit/":
            # Serve submit.html for /submit route
            with open(os.path.join(FRONTEND_DIR, "submit.html"), "r") as f:
                return HTMLResponse(content=f.read())
        elif request.url.path == "/profile" or request.url.path == "/profile/":
            # Serve profile.html for /profile route
            with open(os.path.join(FRONTEND_DIR, "profile.html"), "r") as f:
                return HTMLResponse(content=f.read())
        elif request.url.path == "/summary" or request.url.path == "/summary/":
            # Serve summary.html for /summary route
            with open(os.path.join(FRONTEND_DIR, "summary.html"), "r") as f:
                return HTMLResponse(content=f.read())
        elif request.url.path == "/create-challenge" or request.url.path == "/create-challenge/":
            # Serve create-challenge.html for /create-challenge route
            with open(os.path.join(FRONTEND_DIR, "create-challenge.html"), "r") as f:
                return HTMLResponse(content=f.read())
        else:
            # For all other non-API and non-static paths, serve index.html
            with open(os.path.join(FRONTEND_DIR, "index.html"), "r") as f:
                return HTMLResponse(content=f.read())
    response = await call_next(request)
    return response

# Include API routers
app.include_router(health.router, prefix="/api", tags=["health"])
app.include_router(auth.router, prefix="/api", tags=["auth"])
app.include_router(bingo.router, prefix="/api", tags=["bingo"])
app.include_router(shared.router, prefix="/api", tags=["shared"])
app.include_router(activities.router, prefix="/api", tags=["activities"])
app.include_router(profile.router, prefix="/api", tags=["profile"])
app.include_router(clues.router, prefix="/api", tags=["clues"])
app.include_router(summary.router, prefix="/api", tags=["summary"])

app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static") # Mount static files

@app.on_event("startup")
async def startup_event():
    settings = get_settings()
    print(f"Loaded GOOGLE_API_KEY: {settings.GOOGLE_API_KEY}")
    await connect_to_mongo()
    
    # Create database indexes for activities
    activity_history_service = ActivityHistoryService()
    await activity_history_service.ensure_indexes()
    print("Created database indexes for activities collection")
    
    # Create database indexes for shared_bingos
    from app.core.database import get_database
    db = get_database()
    await db.shared_bingos.create_index("share_id", unique=True)
    await db.shared_bingos.create_index("user_id", unique=True)
    print("Created database indexes for shared_bingos collection")

@app.on_event("shutdown")
async def shutdown_event():
    await close_mongo_connection()

@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def read_root():
    with open(os.path.join(FRONTEND_DIR, "index.html"), "r") as f: # Example of serving the index.html directly for the root path
        return HTMLResponse(content=f.read())

@app.get("/submit", response_class=HTMLResponse, include_in_schema=False)
async def read_submit():
    with open(os.path.join(FRONTEND_DIR, "submit.html"), "r") as f:
        return HTMLResponse(content=f.read())

@app.get("/profile", response_class=HTMLResponse, include_in_schema=False)
async def read_profile():
    with open(os.path.join(FRONTEND_DIR, "profile.html"), "r") as f:
        return HTMLResponse(content=f.read())

@app.get("/summary", response_class=HTMLResponse, include_in_schema=False)
async def read_summary():
    with open(os.path.join(FRONTEND_DIR, "summary.html"), "r") as f:
        return HTMLResponse(content=f.read())

@app.get("/create-challenge", response_class=HTMLResponse, include_in_schema=False)
async def read_create_challenge():
    with open(os.path.join(FRONTEND_DIR, "create-challenge.html"), "r") as f:
        return HTMLResponse(content=f.read())
