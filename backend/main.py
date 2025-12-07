from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Query, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional
from datetime import date
from uuid import uuid4
import aiosqlite
import json
import marimo

# ---- Database Configuration ----
DATABASE_PATH = Path(__file__).parent / "events.db"


async def get_db():
    """Dependency that provides a database connection."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        db.row_factory = aiosqlite.Row
        yield db


async def init_db():
    """Initialize the database schema."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id TEXT PRIMARY KEY,
                country TEXT NOT NULL,
                email TEXT NOT NULL,
                event_start DATE NOT NULL,
                event_end DATE NOT NULL,
                event_type TEXT NOT NULL,
                triggers TEXT,
                displacement_type TEXT,
                priority_need_1 TEXT,
                priority_need_2 TEXT,
                priority_need_3 TEXT,
                narrative_summary TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS movements (
                id TEXT PRIMARY KEY,
                event_id TEXT NOT NULL,
                from_lat REAL NOT NULL,
                from_lon REAL NOT NULL,
                to_lat REAL NOT NULL,
                to_lon REAL NOT NULL,
                individuals INTEGER NOT NULL,
                FOREIGN KEY (event_id) REFERENCES events (id) ON DELETE CASCADE
            )
        """)
        await db.execute("""
            CREATE INDEX IF NOT EXISTS idx_movements_event_id ON movements (event_id)
        """)
        await db.execute("""
            CREATE INDEX IF NOT EXISTS idx_events_country ON events (country)
        """)
        await db.execute("""
            CREATE INDEX IF NOT EXISTS idx_events_dates ON events (event_start, event_end)
        """)
        await db.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler for startup/shutdown."""
    await init_db()
    yield


app = FastAPI(title="Emergency Event Tracking API", lifespan=lifespan)

# Configure CORS (must be before mounting sub-applications)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://eet.dtm.report",        # Production frontend
        "https://eet-add.dtm.report",    # Legacy production frontend
        "http://localhost:5173",         # Vite local development
        "http://localhost:5174",         # Local development (alternate port)
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Marimo dashboard
dashboard_path = Path(__file__).parent / "dashboard.py"
dashboard_builder = marimo.create_asgi_app().with_app(path="/", root=str(dashboard_path))
dashboard_app = dashboard_builder.build()
app.mount("/dashboard", dashboard_app)

# ---- Models ----

class Location(BaseModel):
    lat: float
    lon: float

class Movement(BaseModel):
    id: str
    from_: Location = Field(..., alias="from")
    to: Location
    individuals: int

    class Config:
        populate_by_name = True
        extra = "forbid"

class EmergencyEvent(BaseModel):
    id: str
    country: str
    email: EmailStr
    eventStart: date
    eventEnd: date
    eventType: str
    triggers: List[str] = []
    displacementType: Optional[str] = None
    priorityNeed1: Optional[str]
    priorityNeed2: Optional[str]
    priorityNeed3: Optional[str]
    narrativeSummary: Optional[str]
    movements: List[Movement]

class EmergencyEventCreate(BaseModel):
    country: str
    email: EmailStr
    eventStart: date
    eventEnd: date
    eventType: str
    triggers: List[str] = []
    displacementType: Optional[str] = None
    priorityNeed1: Optional[str]
    priorityNeed2: Optional[str]
    priorityNeed3: Optional[str]
    narrativeSummary: Optional[str]
    movements: List[Movement]

    class Config:
        populate_by_name = True


# ---- Helper Functions ----

async def fetch_event_with_movements(db: aiosqlite.Connection, event_id: str) -> Optional[dict]:
    """Fetch a single event with its movements."""
    cursor = await db.execute(
        "SELECT * FROM events WHERE id = ?", (event_id,)
    )
    row = await cursor.fetchone()
    if not row:
        return None

    event = dict(row)

    cursor = await db.execute(
        "SELECT * FROM movements WHERE event_id = ?", (event_id,)
    )
    movement_rows = await cursor.fetchall()

    movements = []
    for m in movement_rows:
        movements.append({
            "id": m["id"],
            "from": {"lat": m["from_lat"], "lon": m["from_lon"]},
            "to": {"lat": m["to_lat"], "lon": m["to_lon"]},
            "individuals": m["individuals"],
        })

    # Parse triggers from JSON string
    triggers_str = event["triggers"]
    triggers = json.loads(triggers_str) if triggers_str else []

    return {
        "id": event["id"],
        "country": event["country"],
        "email": event["email"],
        "eventStart": event["event_start"],
        "eventEnd": event["event_end"],
        "eventType": event["event_type"],
        "triggers": triggers,
        "displacementType": event["displacement_type"],
        "priorityNeed1": event["priority_need_1"],
        "priorityNeed2": event["priority_need_2"],
        "priorityNeed3": event["priority_need_3"],
        "narrativeSummary": event["narrative_summary"],
        "movements": movements,
    }


# ---- Root endpoint ----
@app.get("/")
def root():
    return {
        "name": "Emergency Event Tracking API",
        "version": "1.0.0",
        "endpoints": {
            "docs": "/docs",
            "events": "/events",
            "submit": "/submit-event",
            "dashboard": "/dashboard",
        },
    }


# ---- POST: Submit new event ----
@app.post("/submit-event", response_model=EmergencyEvent)
async def submit_event(event_data: EmergencyEventCreate, db: aiosqlite.Connection = Depends(get_db)):
    event_id = str(uuid4())

    # Insert event (serialize triggers as JSON)
    await db.execute(
        """
        INSERT INTO events (
            id, country, email, event_start, event_end, event_type, triggers,
            displacement_type, priority_need_1, priority_need_2, priority_need_3, narrative_summary
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            event_id,
            event_data.country,
            event_data.email,
            event_data.eventStart.isoformat(),
            event_data.eventEnd.isoformat(),
            event_data.eventType,
            json.dumps(event_data.triggers),
            event_data.displacementType,
            event_data.priorityNeed1,
            event_data.priorityNeed2,
            event_data.priorityNeed3,
            event_data.narrativeSummary,
        ),
    )

    # Insert movements (generate new IDs to avoid collisions)
    for movement in event_data.movements:
        movement_id = str(uuid4())
        await db.execute(
            """
            INSERT INTO movements (id, event_id, from_lat, from_lon, to_lat, to_lon, individuals)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                movement_id,
                event_id,
                movement.from_.lat,
                movement.from_.lon,
                movement.to.lat,
                movement.to.lon,
                movement.individuals,
            ),
        )

    await db.commit()

    # Return the created event
    event = await fetch_event_with_movements(db, event_id)
    return event


# ---- GET: List all events ----
@app.get("/events", response_model=List[EmergencyEvent])
async def list_events(
    country: Optional[str] = Query(None, description="Filter events by country"),
    start_date: Optional[date] = Query(None, alias="eventStart", description="Filter events starting from this date"),
    end_date: Optional[date] = Query(None, alias="eventEnd", description="Filter events ending before this date"),
    db: aiosqlite.Connection = Depends(get_db),
):
    # Build query with filters
    query = "SELECT id FROM events WHERE 1=1"
    params = []

    if country:
        query += " AND LOWER(country) = LOWER(?)"
        params.append(country)
    if start_date:
        query += " AND event_start >= ?"
        params.append(start_date.isoformat())
    if end_date:
        query += " AND event_end <= ?"
        params.append(end_date.isoformat())

    query += " ORDER BY event_start DESC"

    cursor = await db.execute(query, params)
    rows = await cursor.fetchall()

    events = []
    for row in rows:
        event = await fetch_event_with_movements(db, row["id"])
        if event:
            events.append(event)

    return events


# ---- GET: Retrieve specific event by ID ----
@app.get("/events/{event_id}", response_model=EmergencyEvent)
async def get_event(event_id: str, db: aiosqlite.Connection = Depends(get_db)):
    event = await fetch_event_with_movements(db, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    return event
