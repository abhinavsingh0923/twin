# Orion Agent - Quick Start Guide

## Prerequisites
- Docker Desktop running
- Python virtual environment (`.venv`) activated
- Just command runner installed (optional but recommended)

## Setup (First Time)

### Option 1: Using Just (Recommended)
```powershell
just setup
```

### Option 2: Manual Setup

### 1. Start PostgreSQL Database
```powershell
docker-compose up -d
```

### 2. Initialize Database Tables
```powershell
.venv\Scripts\python.exe setup_db.py
```

Expected output:
```
🚀 ORION DATABASE SETUP
🔧 Setting up database tables...
   ✓ Connection created (autocommit=True)
   ✓ PostgresSaver initialized
   ✓ Tables and indexes created

✅ Database setup complete!
```

## Running the Application

### Using Just (Easy)
```powershell
just run
# or
just start
```

### Manual
```powershell
.venv\Scripts\python.exe main.py
```

## Useful Just Commands

| Command | Description |
|---------|-------------|
| `just run` | Start the Orion agent |
| `just setup` | First-time setup |
| `just db-up` | Start database |
| `just db-down` | Stop database |
| `just db-status` | Check database status |
| `just db-tables` | View tables |
| `just db-shell` | Open PostgreSQL shell |
| `just health` | Run health checks |
| `just --list` | Show all commands |

See [JUSTFILE_COMMANDS.md](./JUSTFILE_COMMANDS.md) for complete reference.

## Example Commands

Try these once the agent starts:
- `"Add buy groceries to my todo list"`
- `"What's the weather in New York?"`
- `"Search for Python best practices"`  
- `"Show my todo list"`
- `"Remove buy groceries from my list"`

Type `q` or `quit` to exit.

## Stopping the Database

```powershell
docker-compose down
```

## Configuration

All settings are in `.env`:
- `GOOGLE_API_KEY` - For Gemini AI models
- `TAVILY_API_KEY` - For web search
- `OPENWEATHER_API_KEY` - For weather data
- `DB_URI` - PostgreSQL connection string

## Troubleshooting

**PostgreSQL not running?**
```powershell
docker ps  # Check if orion_postgres is running
docker-compose up -d  # Start if not running
```

**Database tables missing?**
```powershell
.venv\Scripts\python.exe setup_db.py  # Re-run setup
```

**Import errors?**
```powershell
uv sync  # Reinstall dependencies
```

## Features

✅ **Persistent Memory** - All conversations saved to PostgreSQL  
✅ **Web Search** - Real-time information via Tavily  
✅ **Weather Data** - Live weather updates  
✅ **Todo Management** - Track your tasks  

---

Need help? Check [walkthrough.md](file:///c:/Users/singh/.gemini/antigravity/brain/da1ccb20-92dd-4fd3-b2fe-565b3d2261c2/walkthrough.md) for detailed documentation.
