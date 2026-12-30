from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from routes.dubbing_routes import router


# Locate the backend directory
BASE_DIR = Path(__file__).resolve().parent

DOWNLOADS_DIR = BASE_DIR / "downloads"
OUTPUTS_DIR = BASE_DIR / "outputs"


# Create video directories if they don't exist
DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)
OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)


# Create the FastAPI application
app = FastAPI(
    title="Voxlingo API",
    description="AI-powered video dubbing application",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        "http://127.0.0.1:5501",
        "http://localhost:5501"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Connect the dubbing API routes
app.include_router(router)


# Make original videos accessible
app.mount(
    "/videos/original",
    StaticFiles(directory=str(DOWNLOADS_DIR)),
    name="original-videos"
)


# Make dubbed videos accessible
app.mount(
    "/videos/dubbed",
    StaticFiles(directory=str(OUTPUTS_DIR)),
    name="dubbed-videos"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to Voxlingo!",
        "status": "Backend is running"
    }
