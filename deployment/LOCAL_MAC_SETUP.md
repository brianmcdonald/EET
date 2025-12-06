# Local Development Setup (Mac)

This guide walks you through setting up the Emergency Event Tracking application for local development on macOS.

## Prerequisites

- macOS 12 (Monterey) or later
- Homebrew package manager
- Git

## Step 1: Install Required Tools

```bash
# Install Homebrew (if not already installed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Python 3.11+
brew install python@3.11

# Install Node.js 20.x
brew install node@20

# Verify installations
python3 --version  # Should be 3.11 or higher
node --version     # Should be v20.x
npm --version
```

## Step 2: Install UV (Python Package Manager)

```bash
# Install UV
curl -LsSf https://astral.sh/uv/install.sh | sh

# Add UV to PATH (if not already in PATH)
export PATH="$HOME/.local/bin:$PATH"

# Add to shell profile for persistence
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc

# Verify UV installation
uv --version
```

## Step 3: Clone Repository

```bash
# Clone the repository
git clone https://github.com/your-org/EET.git
cd EET
```

## Step 4: Setup Python Environment

### Option A: Using UV (Recommended)

```bash
# Install Python dependencies
uv pip install -e .

# Or install from pyproject.toml
uv sync
```

### Option B: Using Python venv

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -e .
```

## Step 5: Setup Frontend

```bash
# Navigate to frontend directory
cd frontend

# Install Node dependencies
npm install

# Create environment file
cp .env.local.example .env.local

# Edit .env.local and set API URL
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local

# Build frontend (creates static export in 'out' directory)
npm run build

# Return to project root
cd ..
```

## Step 6: Run the Application

You need to run both the backend (FastAPI) and frontend (Next.js) in development mode.

### Terminal 1: Run FastAPI Backend

```bash
cd EET

# If using UV
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# If using venv, activate it first
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The FastAPI server will start at: http://localhost:8000

### Terminal 2: Run Next.js Frontend (Development Mode)

```bash
cd EET/frontend

# Run Next.js dev server
npm run dev
```

The Next.js dev server will start at: http://localhost:3000

However, for testing the integrated setup (how it works in production), you should:

1. Build the frontend: `npm run build`
2. The FastAPI server will automatically serve the built static files at http://localhost:8000/add

## Step 7: Access the Application

### Integrated Mode (Production-like)

When running just the FastAPI server after building the frontend:

- **Landing Page:** http://localhost:8000/
- **Add Event Form:** http://localhost:8000/add
- **API Documentation:** http://localhost:8000/api/docs
- **Dashboard:** http://localhost:8000/dashboard

### Development Mode

When running both servers separately:

- **Frontend Dev Server:** http://localhost:3000/add
- **Backend API:** http://localhost:8000/api/docs
- **Landing Page:** http://localhost:8000/
- **Dashboard:** http://localhost:8000/dashboard

**Note:** In development mode, the Next.js dev server (port 3000) will proxy API requests to the FastAPI server (port 8000) automatically.

## Step 8: Verify Everything Works

### Test Backend API

```bash
# Health check
curl http://localhost:8000/api/health

# Should return: {"status":"healthy","events_count":0}
```

### Test Frontend

1. Visit http://localhost:8000/add (integrated) or http://localhost:3000/add (dev mode)
2. Fill out the form
3. Select locations on the map
4. Submit an event

### Test Dashboard

1. Visit http://localhost:8000/dashboard
2. Should see Marimo dashboard (might be empty if no events)

## Development Workflow

### Making Changes to Backend

1. Edit files in `app/` directory
2. FastAPI with `--reload` will automatically restart
3. Refresh browser to see changes

### Making Changes to Frontend

**Development Mode (Recommended):**

1. Run Next.js dev server: `cd frontend && npm run dev`
2. Edit files in `frontend/app/` or `frontend/lib/`
3. Next.js will hot-reload automatically
4. No need to rebuild

**Production Mode:**

1. Make changes to frontend code
2. Rebuild: `cd frontend && npm run build`
3. Restart FastAPI: Ctrl+C and restart `uvicorn app.main:app --reload`

### Making Changes to Dashboard

1. Edit `app/dashboard.py`
2. Marimo will hot-reload automatically
3. Refresh the dashboard page

## Common Development Tasks

### View Application Logs

FastAPI logs appear in the terminal where you ran uvicorn.

### Clear Data

The application uses in-memory storage, so data resets when you restart the FastAPI server.

### Rebuild Frontend

```bash
cd frontend
rm -rf .next out node_modules
npm install
npm run build
cd ..
```

### Run Tests (when implemented)

```bash
# Backend tests
pytest

# Frontend tests
cd frontend
npm test
```

## Troubleshooting

### Port Already in Use

```bash
# Find process using port 8000
lsof -i :8000

# Kill the process
kill -9 <PID>

# Or use a different port
uvicorn app.main:app --reload --port 8001
```

### Module Not Found Errors

```bash
# Reinstall Python dependencies
uv pip install -e .

# Or with venv
source venv/bin/activate
pip install -e .
```

### Frontend Build Errors

```bash
cd frontend

# Clear cache and rebuild
rm -rf .next out node_modules package-lock.json
npm install
npm run build
```

### Leaflet Map Not Loading

Make sure the Leaflet CSS is loaded in `frontend/app/layout.tsx`:

```tsx
<link
  rel="stylesheet"
  href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"
/>
```

### CORS Errors

The FastAPI backend is configured to allow requests from:
- `http://localhost:3000` (Next.js dev server)
- `http://localhost:8000` (FastAPI server)

If you're using different ports, update `app/main.py`:

```python
allow_origins=[
    "http://localhost:3000",
    "http://localhost:8000",
    "http://localhost:YOUR_PORT",
]
```

## IDE Setup

### VS Code (Recommended)

Install these extensions:
- Python
- Pylance
- ESLint
- Prettier

### PyCharm

1. Open project directory
2. Configure Python interpreter to use UV or venv
3. Enable FastAPI support

## Git Workflow

```bash
# Create feature branch
git checkout -b feature/your-feature-name

# Make changes and commit
git add .
git commit -m "Description of changes"

# Push to remote
git push origin feature/your-feature-name

# Create pull request on GitHub
```

## Environment Variables

### Backend (.env in project root - if needed)

Currently, the backend doesn't require environment variables, but you can create `.env` if needed:

```bash
# .env
DATABASE_URL=postgresql://user:pass@localhost/eet
SECRET_KEY=your-secret-key
```

### Frontend (.env.local)

```bash
# frontend/.env.local
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Performance Tips

1. **Use development mode for frontend** during active development (hot reload)
2. **Build frontend only when testing integration** with FastAPI
3. **Use `--reload` flag** for FastAPI during development
4. **Keep browser console open** to catch errors early

## Next Steps

- Read the main README.md for architecture overview
- Check `app/main.py` for API routes
- Review `frontend/app/page.tsx` for form logic
- Explore `app/dashboard.py` for Marimo dashboard

## Support

For issues or questions:
- Check terminal output for error messages
- Open browser console (F12) for frontend errors
- Review logs in terminal windows
- Open an issue on GitHub
