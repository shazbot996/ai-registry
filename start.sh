#!/bin/bash

# This script starts the complete development environment:
# 1. Cloud SQL Proxy (in the background).
# 2. Django Development Server (in the foreground).

# --- Cleanup function to be called on script exit ---
# This ensures that when you stop the script (e.g., with Ctrl+C),
# the background processes are also terminated.
cleanup() {
    echo ""
    echo "--- Shutting down services ---"
    # The proxy has its own stop script, or we can kill it directly.
    pkill -f cloud-sql-proxy || true
    echo "All services stopped."
    exit 0
}

# Trap the INT signal (Ctrl+C) and EXIT to run the cleanup function.
trap cleanup INT EXIT

echo "--- Starting Cloud SQL Proxy in the background ---"
./start-cloud-sql-proxy.sh &

sleep 2 # Give backend services a moment to initialize

echo ""
echo "--- Starting Django Development Server in the foreground (http://localhost:8000) ---"
source .venv/bin/activate
python manage.py runserver 0.0.0.0:8000

# The script will hang here on `runserver`. When you press Ctrl+C, the trap will execute cleanup.