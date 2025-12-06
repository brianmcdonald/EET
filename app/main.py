"""
Emergency Event Tracking - Unified FastAPI Application

This application serves:
- Landing page at /
- Next.js frontend at /add
- REST API at /api/*
- Marimo dashboard at /dashboard
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse
from typing import List, Optional
from datetime import date
from uuid import uuid4
import os
from pathlib import Path

from models import EmergencyEvent, EmergencyEventCreate

# Initialize FastAPI app
app = FastAPI(
    title="Emergency Event Tracking API",
    description="API for tracking and reporting emergency displacement events",
    version="2.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://eet.dtm.report",
        "http://localhost:3000",  # Next.js dev server
        "http://localhost:8000",  # FastAPI dev server
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage
events_db: dict[str, EmergencyEvent] = {}

# ===== API ROUTES =====

@app.post("/api/submit-event", response_model=EmergencyEvent, tags=["Events"])
def submit_event(event_data: EmergencyEventCreate):
    """Submit a new emergency event"""
    event_id = str(uuid4())
    event = EmergencyEvent(id=event_id, **event_data.dict())
    events_db[event_id] = event
    return event


@app.get("/api/events", response_model=List[EmergencyEvent], tags=["Events"])
def list_events(
    country: Optional[str] = Query(None, description="Filter events by country"),
    start_date: Optional[date] = Query(None, alias="eventStart", description="Filter events starting from this date"),
    end_date: Optional[date] = Query(None, alias="eventEnd", description="Filter events ending before this date")
):
    """List all events with optional filters"""
    results = list(events_db.values())
    if country:
        results = [e for e in results if e.country.lower() == country.lower()]
    if start_date:
        results = [e for e in results if e.eventStart >= start_date]
    if end_date:
        results = [e for e in results if e.eventEnd <= end_date]
    return results


@app.get("/api/events/{event_id}", response_model=EmergencyEvent, tags=["Events"])
def get_event(event_id: str):
    """Retrieve a specific event by ID"""
    event = events_db.get(event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    return event


@app.get("/api/health", tags=["System"])
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "events_count": len(events_db)
    }


# ===== STATIC FILE SERVING =====

# Serve landing page
@app.get("/", response_class=HTMLResponse)
async def landing_page():
    """Serve the landing page"""
    landing_file = Path(__file__).parent / "static" / "landing" / "index.html"
    if landing_file.exists():
        return FileResponse(landing_file)
    return HTMLResponse("<h1>Emergency Event Tracking</h1><p>Landing page not found</p>", status_code=404)


# Mount Next.js static build (if it exists)
nextjs_build_path = Path(__file__).parent.parent / "frontend" / "out"
if nextjs_build_path.exists():
    # Mount the Next.js static build
    app.mount("/add", StaticFiles(directory=str(nextjs_build_path), html=True), name="frontend")
else:
    @app.get("/add")
    async def add_placeholder():
        """Placeholder for /add route"""
        return HTMLResponse("""
            <html>
                <head><title>Add Event</title></head>
                <body>
                    <h1>Add Event Form</h1>
                    <p>Next.js frontend not built yet. Run: <code>cd frontend && npm run build</code></p>
                </body>
            </html>
        """)


# Mount Marimo dashboard (if marimo is available)
try:
    import marimo
    from pathlib import Path

    dashboard_path = Path(__file__).parent / "dashboard.py"
    if dashboard_path.exists():
        # Create a Marimo server instance
        marimo_asgi = marimo.create_asgi_app()
        marimo_asgi = marimo_asgi.with_app(path="/dashboard", root=str(dashboard_path))

        # Mount the Marimo app
        app.mount("/dashboard", marimo_asgi)
    else:
        @app.get("/dashboard")
        async def dashboard_placeholder():
            """Placeholder for dashboard"""
            return HTMLResponse("""
                <html>
                    <head><title>Dashboard</title></head>
                    <body>
                        <h1>Dashboard</h1>
                        <p>Dashboard not available. Create app/dashboard.py</p>
                    </body>
                </html>
            """)
except ImportError:
    @app.get("/dashboard")
    async def dashboard_not_available():
        """Marimo not installed"""
        return HTMLResponse("""
            <html>
                <head><title>Dashboard</title></head>
                <body>
                    <h1>Dashboard</h1>
                    <p>Marimo not installed. Run: <code>uv pip install marimo</code></p>
                </body>
            </html>
        """)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
