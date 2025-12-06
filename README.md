# Emergency Event Tracking (EET)

A unified web application for tracking and reporting emergency displacement events, built with FastAPI, Next.js, and Marimo.

## Architecture Overview

EET is a single FastAPI application that serves:

- **Landing Page** (`/`) - Simple interface with navigation to all features
- **Event Form** (`/add`) - Next.js-based form for reporting emergency events
- **REST API** (`/api/*`) - FastAPI endpoints for event management
- **Dashboard** (`/dashboard`) - Interactive Marimo dashboard for data visualization

```
┌─────────────────────────────────────────┐
│         FastAPI Server (Port 8000)      │
│                                         │
│  ┌─────────────────────────────────┐  │
│  │  Static Landing Page (/)         │  │
│  └─────────────────────────────────┘  │
│                                         │
│  ┌─────────────────────────────────┐  │
│  │  Next.js Static Export (/add)   │  │
│  │  - Form Interface                 │  │
│  │  - Interactive Map                │  │
│  │  - CSV/JSON Export                │  │
│  └─────────────────────────────────┘  │
│                                         │
│  ┌─────────────────────────────────┐  │
│  │  REST API (/api/*)               │  │
│  │  - POST /api/submit-event        │  │
│  │  - GET /api/events               │  │
│  │  - GET /api/events/{id}          │  │
│  │  - GET /api/health               │  │
│  └─────────────────────────────────┘  │
│                                         │
│  ┌─────────────────────────────────┐  │
│  │  Marimo Dashboard (/dashboard)   │  │
│  │  - Event Analytics                │  │
│  │  - Interactive Charts             │  │
│  │  - Data Tables                    │  │
│  └─────────────────────────────────┘  │
└─────────────────────────────────────────┘
```

## Project Structure

```
EET/
├── app/                      # FastAPI application
│   ├── main.py              # Main FastAPI app with all routes
│   ├── models.py            # Pydantic models
│   ├── dashboard.py         # Marimo dashboard app
│   └── static/
│       └── landing/         # Landing page HTML
├── frontend/                # Next.js application
│   ├── app/                 # Next.js app directory
│   │   ├── page.tsx        # Main form page
│   │   ├── layout.tsx      # Root layout
│   │   ├── globals.css     # Global styles
│   │   └── components/     # React components
│   ├── lib/                 # Types and constants
│   ├── package.json        # Node dependencies
│   └── next.config.js      # Next.js configuration
├── deployment/              # Deployment configurations
│   ├── nginx.conf          # Nginx configuration
│   ├── eet.service         # Systemd service file
│   ├── AWS_EC2_SETUP.md    # EC2 deployment guide
│   └── LOCAL_MAC_SETUP.md  # Local development guide
├── pyproject.toml           # Python dependencies (UV)
├── CLAUDE.md                # AI assistant instructions
└── README.md                # This file
```

## Quick Start

### Prerequisites

- **Python 3.11+**
- **Node.js 20+**
- **UV** (Python package manager) - [Install UV](https://astral.sh/uv)

### Local Development (Mac)

See detailed instructions in [deployment/LOCAL_MAC_SETUP.md](deployment/LOCAL_MAC_SETUP.md)

**Quick Start:**

```bash
# 1. Install dependencies (creates .venv automatically)
cd EET
uv sync

# 2. Build frontend
cd frontend
npm install
npm run build
cd ..

# 3. Run the application
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Then visit:
- **Landing:** http://localhost:8000/
- **Add Event:** http://localhost:8000/add
- **API Docs:** http://localhost:8000/api/docs
- **Dashboard:** http://localhost:8000/dashboard

### AWS EC2 Deployment

See detailed instructions in [deployment/AWS_EC2_SETUP.md](deployment/AWS_EC2_SETUP.md)

**Quick Summary:**

1. Launch Ubuntu 22.04/24.04 EC2 instance
2. Install Python, Node.js, Nginx, and UV
3. Clone repository and build frontend
4. Configure Nginx and systemd
5. Set up SSL with Let's Encrypt
6. Point DNS to EC2 instance

## Features

### Event Submission Form (`/add`)

- **Event Details:** Country, dates, event type, trigger
- **Movement Tracking:** Origin/destination coordinates via interactive map
- **Priority Needs:** Track top 3 humanitarian needs
- **Narrative Summary:** Detailed event description
- **Export Options:** Download data as JSON or CSV
- **Validation:** Client-side validation with helpful error messages

### REST API (`/api/`)

- **Submit Event:** `POST /api/submit-event`
- **List Events:** `GET /api/events` (with filters)
- **Get Event:** `GET /api/events/{id}`
- **Health Check:** `GET /api/health`
- **API Documentation:** `/api/docs` (Swagger UI)

### Analytics Dashboard (`/dashboard`)

- **Event Overview:** Total events, individuals affected, countries
- **Charts:**
  - Displacement by country
  - Event type distribution
  - Timeline analysis
  - Trigger analysis
- **Data Table:** Detailed event listing
- **Real-time Updates:** Fetches live data from API

## Technology Stack

### Backend
- **FastAPI** - Modern Python web framework
- **Pydantic** - Data validation using Python type annotations
- **Uvicorn** - ASGI server
- **Marimo** - Interactive data app framework
- **UV** - Fast Python package installer

### Frontend
- **Next.js 15** - React framework with static export
- **React 19** - UI library
- **Material-UI** - React component library
- **Leaflet** - Interactive maps
- **TypeScript** - Type-safe JavaScript

### Infrastructure
- **Nginx** - Reverse proxy and static file server
- **Systemd** - Service management
- **Let's Encrypt** - SSL/TLS certificates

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
# Run with auto-reload
uvicorn app.main:app --reload

# Run on different port
uvicorn app.main:app --port 8001

# View logs
# Logs appear in terminal
```

### Frontend Development

```bash
cd frontend

# Development mode (hot reload)
npm run dev
# Then visit http://localhost:3000/add

# Build for production
npm run build
# Output: frontend/out/ directory

# Preview build
npm run preview
```

### Dashboard Development

Edit `app/dashboard.py` and refresh the dashboard page. Marimo supports hot reloading.

## Configuration

### Backend Environment

The backend currently uses in-memory storage. No configuration required.

For production database integration, create `.env`:

```bash
DATABASE_URL=postgresql://user:pass@localhost/eet
```

### Frontend Environment

Create `frontend/.env.local`:

```bash
# For local development
NEXT_PUBLIC_API_URL=http://localhost:8000

# For production
NEXT_PUBLIC_API_URL=https://eet.dtm.report
```

### Nginx Configuration

Production nginx config is in `deployment/nginx.conf`. Key settings:

- Proxies all requests to FastAPI (port 8000)
- WebSocket support for Marimo dashboard
- SSL/TLS configuration for HTTPS

## API Examples

### Submit an Event

```bash
curl -X POST http://localhost:8000/api/submit-event \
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
curl http://localhost:8000/api/events

# Filter by country
curl "http://localhost:8000/api/events?country=SYR"

# Filter by date range
curl "http://localhost:8000/api/events?start_date=2025-01-01&end_date=2025-12-31"
```

### Get Single Event

```bash
curl http://localhost:8000/api/events/{event_id}
```

## Troubleshooting

### Application Won't Start

```bash
# Check if port 8000 is in use
lsof -i :8000

# Check Python dependencies
uv run pip list

# Reinstall dependencies
uv sync
```

### Frontend Not Loading

```bash
cd frontend

# Rebuild frontend
rm -rf .next out node_modules
npm install
npm run build

# Check if build succeeded
ls -la out/
```

### Map Not Working

Ensure Leaflet CSS is loaded in `frontend/app/layout.tsx`:

```tsx
<link
  rel="stylesheet"
  href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"
/>
```

### Dashboard Not Loading

```bash
# Check if Marimo is installed
uv run pip show marimo

# Reinstall if needed
uv sync
```

## Production Checklist

- [ ] SSL certificate configured (Let's Encrypt)
- [ ] Nginx properly configured and running
- [ ] Systemd service enabled and running
- [ ] DNS pointing to server
- [ ] Firewall rules configured (80, 443)
- [ ] Frontend built and deployed
- [ ] Environment variables set
- [ ] Logs being monitored
- [ ] Backups configured
- [ ] CloudWatch/monitoring set up

## Performance

- **Static Export:** Next.js builds to static files for fast loading
- **FastAPI:** Async Python framework for high performance
- **In-memory Storage:** Fast but non-persistent (replace with database for production)
- **Nginx:** Efficient static file serving and request proxying

## Security

- HTTPS/SSL enforced in production
- CORS configured for specific origins
- Input validation via Pydantic
- Rate limiting (recommended for production)
- No sensitive data logging

## Roadmap

- [ ] Database integration (PostgreSQL)
- [ ] User authentication
- [ ] Advanced filtering and search
- [ ] Export to additional formats (Excel, GeoJSON)
- [ ] Email notifications
- [ ] API rate limiting
- [ ] Automated testing
- [ ] Docker containerization
- [ ] Multi-language support

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Make your changes
4. Run tests (when available)
5. Commit: `git commit -m "Add your feature"`
6. Push: `git push origin feature/your-feature`
7. Open a Pull Request

## Documentation

- [Local Mac Setup Guide](deployment/LOCAL_MAC_SETUP.md)
- [AWS EC2 Deployment Guide](deployment/AWS_EC2_SETUP.md)
- [AI Assistant Instructions](CLAUDE.md)
- [API Documentation](http://localhost:8000/api/docs) (when running)

## Support

- **Issues:** Open an issue on GitHub
- **Questions:** Check existing issues or documentation
- **Contributions:** PRs welcome!

## License

[Add your license here]

## Acknowledgments

- **DTM (Displacement Tracking Matrix)** - IOM's global system
- **OpenStreetMap** - Map tiles and geocoding
- **Leaflet** - Interactive mapping library
- **FastAPI** - Modern Python web framework
- **Next.js** - React framework
- **Marimo** - Interactive data apps

---

**Emergency Event Tracking** - Powered by FastAPI, Next.js, and Marimo
