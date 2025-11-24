set shell := ["powershell", "-NoProfile", "-Command"]

# Default recipe - show available commands
default:
    @just --list

# Run the main Orion agent
run:
    uv run main.py

# Alias for run
start: run

# Database Management
# ==================

# Test database connection
test-db:
    uv run test_connection.py

# Connect to PostgreSQL database via psql
db-shell:
    docker exec -it orion_postgres psql -U postgres -d orion_db

# Show database tables
db-tables:
    docker exec orion_postgres psql -U postgres -d orion_db -c "\dt"

# Show database info
db-info:
    docker exec orion_postgres psql -U postgres -d orion_db -c "\d checkpoints"
    docker exec orion_postgres psql -U postgres -d orion_db -c "\d checkpoint_writes"

# Docker Management
# =================

# Start PostgreSQL database
db-up:
    docker-compose up -d

# Stop PostgreSQL database
db-down:
    docker-compose down

# Restart PostgreSQL database
db-restart:
    docker-compose restart

# View PostgreSQL logs
db-logs:
    docker logs -f orion_postgres

# View PostgreSQL status
db-status:
    docker ps --filter name=orion_postgres

# Remove database and volumes (WARNING: deletes all data)
db-clean:
    docker-compose down -v

# Development Utilities
# ===================

# Install/sync dependencies
install:
    uv sync

# Run src/main.py
src:
    uv run src/main.py

# Run src/search.py
search:
    uv run src/search.py

# Run src/weather.py
weather:
    uv run src/weather.py

# Testing & Validation
# ===================

# Run all setup steps (first time setup)
setup: db-up
    @echo "✅ Setup complete! Run 'just run' to start the agent"

# Health check - verify everything is working
health: db-status test-db
    @echo "✅ Health check complete"

# Clean and reset everything
reset: db-clean db-up
    @echo "✅ Database reset complete"

# Quick Commands
# =============

# Stop everything
stop: db-down

# View all logs
logs: db-logs