# Emergency Event Tracking (EET)

A web application for tracking and reporting emergency displacement events, built with React (Vite) and FastAPI.

## Architecture Overview

EET consists of two separate applications:

- **Frontend** - React/Vite SPA for submitting emergency event reports
- **Backend** - FastAPI REST API for event management

```
┌─────────────────────────────────────────┐
│     Frontend (Vite Dev: Port 5173)      │
│                                         │
│  ┌─────────────────────────────────┐   │
│  │  Event Form                      │   │
│  │  - Interactive Map               │   │
│  │  - CSV/JSON Export               │   │
│  └─────────────────────────────────┘   │
└─────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────┐
│       Backend (FastAPI: Port 8000)      │
│                                         │
│  ┌─────────────────────────────────┐   │
│  │  REST API                        │   │
│  │  - POST /submit-event            │   │
│  │  - GET /events                   │   │
│  │  - GET /events/{id}              │   │
│  └─────────────────────────────────┘   │
└─────────────────────────────────────────┘
```

## Project Structure

```
EET/
├── frontend/                # React + Vite application
│   ├── components/         # React components
│   ├── App.tsx             # Main application component
│   ├── types.ts            # TypeScript type definitions
│   ├── constants.ts        # Application constants
│   ├── index.tsx           # Application entry point
│   ├── index.html          # HTML template
│   ├── package.json        # Node dependencies
│   ├── vite.config.ts      # Vite configuration
│   └── tsconfig.json       # TypeScript configuration
├── backend/                 # FastAPI application
│   ├── main.py             # FastAPI app with all routes
│   ├── pyproject.toml      # Python dependencies (UV)
│   └── uv.lock             # UV lock file
├── CLAUDE.md               # AI assistant instructions
└── README.md               # This file
```

## Quick Start

### Prerequisites

- **Python 3.12+**
- **Node.js 20+**
- **UV** (Python package manager) - [Install UV](https://docs.astral.sh/uv/)

### Local Development

**1. Backend Setup:**

```bash
cd backend

# Install dependencies (creates .venv automatically)
uv sync

# Start the server
uv run uvicorn main:app --reload
# Server runs on http://localhost:8000
```

**2. Frontend Setup (separate terminal):**

```bash
cd frontend

# Copy environment template
cp .env.local.example .env.local

# Install dependencies
npm install

# Start development server
npm run dev
# App runs on http://localhost:5173
```

Then visit:
- **Frontend:** http://localhost:5173
- **API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs
- **Dashboard:** http://localhost:8000/dashboard

## Features

### Event Submission Form

- **Event Details:** Country, dates, event type, trigger
- **Movement Tracking:** Origin/destination coordinates via interactive map
- **Priority Needs:** Track top 3 humanitarian needs
- **Narrative Summary:** Detailed event description
- **Export Options:** Download data as JSON or CSV
- **Validation:** Client-side validation with helpful error messages

### REST API

- **Submit Event:** `POST /submit-event`
- **List Events:** `GET /events` (with filters: country, start_date, end_date)
- **Get Event:** `GET /events/{id}`
- **API Documentation:** `/docs` (Swagger UI)
- **Dashboard:** `/dashboard` (Marimo analytics dashboard)

## Technology Stack

### Backend
- **FastAPI** - Modern Python web framework
- **Pydantic** - Data validation using Python type annotations
- **Marimo** - Interactive analytics dashboard
- **Uvicorn** - ASGI server
- **UV** - Fast Python package manager

### Frontend
- **React 18** - UI library
- **Vite** - Build tool and dev server
- **Material-UI** - React component library
- **Leaflet** - Interactive maps
- **TypeScript** - Type-safe JavaScript

## Data Model

### Emergency Event

```typescript
{
  id: string              // Unique event ID
  country: string         // ISO country code
  email: string           // Reporter email
  eventStart: date        // Event start date
  eventEnd: date          // Event end date
  eventType: string       // displacement | return | relocation/resettle
  trigger: string         // insecurity | conflict | natural_disaster | other
  priorityNeed1: string   // First priority need
  priorityNeed2: string   // Second priority need
  priorityNeed3: string   // Third priority need
  narrativeSummary: string // Event description
  movements: Movement[]   // Array of population movements
}
```

### Movement

```typescript
{
  id: string              // Unique movement ID
  from: {                 // Origin coordinates
    lat: number
    lon: number
  }
  to: {                   // Destination coordinates
    lat: number
    lon: number
  }
  individuals: number     // Number of people displaced
}
```

## Development

### Backend Development

```bash
cd backend

# Run with auto-reload
uv run uvicorn main:app --reload

# Run on different port
uv run uvicorn main:app --port 8001

# Run tests
uv run pytest

# Add a dependency
uv add <package-name>

# Add a dev dependency
uv add --group dev <package-name>
```

### Frontend Development

```bash
cd frontend

# Development mode (hot reload)
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

## Configuration

### Backend Environment

The backend currently uses in-memory storage. No configuration required.

CORS is configured in `backend/main.py` to allow:
- `https://eet-add.dtm.report` (production)
- `http://localhost:5173` (development)

### Frontend Environment

Create `frontend/.env.local`:

```bash
# API URL (defaults to http://localhost:8000)
API_URL=http://localhost:8000
```

## API Examples

### Submit an Event

```bash
curl -X POST http://localhost:8000/submit-event \
  -H "Content-Type: application/json" \
  -d '{
    "country": "SYR",
    "email": "reporter@example.org",
    "eventStart": "2025-01-01",
    "eventEnd": "2025-01-15",
    "eventType": "displacement",
    "trigger": "conflict",
    "priorityNeed1": "Shelter",
    "priorityNeed2": "Food",
    "priorityNeed3": "Water",
    "narrativeSummary": "Armed conflict in northern region...",
    "movements": [{
      "id": "mov-1",
      "from": {"lat": 36.2021, "lon": 37.1343},
      "to": {"lat": 36.5021, "lon": 37.4343},
      "individuals": 1500
    }]
  }'
```

### List Events

```bash
# All events
curl http://localhost:8000/events

# Filter by country
curl "http://localhost:8000/events?country=SYR"

# Filter by date range
curl "http://localhost:8000/events?eventStart=2025-01-01&eventEnd=2025-12-31"
```

### Get Single Event

```bash
curl http://localhost:8000/events/{event_id}
```

## Troubleshooting

### Backend Won't Start

```bash
cd backend

# Check if port 8000 is in use
lsof -i :8000

# Reinstall dependencies
rm -rf .venv
uv sync
```

### Frontend Not Loading

```bash
cd frontend

# Reinstall dependencies
rm -rf node_modules
npm install
```

### Map Not Working

Leaflet CSS should be loaded via CDN in `frontend/index.html`.

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Make your changes
4. Commit: `git commit -m "Add your feature"`
5. Push: `git push origin feature/your-feature`
6. Open a Pull Request

## Documentation

- [Development Guide](CLAUDE.md)
- [API Documentation](http://localhost:8000/docs) (when running)

## Acknowledgments

- **DTM (Displacement Tracking Matrix)** - IOM's global system
- **OpenStreetMap** - Map tiles and geocoding
- **Leaflet** - Interactive mapping library
- **FastAPI** - Modern Python web framework
- **Vite** - Frontend build tool
