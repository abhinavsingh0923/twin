set shell := ["powershell", "-NoProfile", "-Command"]

# Default recipe - show available commands
default:
    @just --list

# Run the Boa Hancock chatbot
run:
    uv run -m app.main

# Alias for run
start: run

# Testing & Validation
# ===================

# Verify RAG and Code Interpreter features
verify:
    uv run scripts/verify.py

# Run comprehensive feature tests
test:
    uv run scripts/test_all_features.py

# Database Management
# ==================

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
    docker logs -f twin_postgres

# View PostgreSQL status
db-status:
    docker ps --filter name=twin_postgres

# Connect to PostgreSQL database via psql
db-shell:
    docker exec -it twin_postgres psql -U postgres -d postgres

# Show database tables
db-tables:
    docker exec twin_postgres psql -U postgres -d postgres -c "\dt"

# Remove database and volumes (WARNING: deletes all data)
db-clean:
    docker-compose down -v

# Docker Sandbox Management
# ========================

# Build the code interpreter sandbox image
sandbox-build:
    docker build -t twin-sandbox ./sandbox

# Remove the sandbox container
sandbox-clean:
    docker rm -f twin-sandbox-runner

# Remove sandbox image
sandbox-remove:
    docker rmi twin-sandbox

# Development Utilities
# ===================

# Install/sync dependencies
install:
    uv sync

# Knowledge Base Management
# ========================

# Show files in knowledge directory
kb-list:
    Get-ChildItem -Path data/knowledge -Recurse

# Health check - verify everything is working
health: db-status
    @echo "✅ Health check complete"

# Quick Commands
# =============

# First time setup
setup: db-up install
    @echo "✅ Setup complete! Run 'just run' to start the chatbot"

# Clean and reset everything
reset: db-clean sandbox-clean db-up
    @echo "✅ Reset complete"

# Stop everything
stop: db-down
    @echo "✅ Stopped all services"

# View all logs
logs: db-logs