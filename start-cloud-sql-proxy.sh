#!/bin/bash

# Exit immediately if a command exits with a non-zero status.
set -e

# --- Load Environment Variables ---
# Shell scripts don't automatically load .env files. We need to source it.
# This block checks for the .env file, filters out comments and empty lines,
# and exports the variables so they are available to the script.
if [ -f .env ]; then
  set -a # Automatically export all variables
  source <(grep -v '^[[:space:]]*#' .env | grep -v '^$' | sed 's/[[:space:]]*=[[:space:]]*/=/g')
  set +a
else
  echo "Error: .env file not found."
  exit 1
fi

# --- Validate Configuration ---
if [ -z "${INSTANCE_CONNECTION_NAME:-}" ]; then
  echo "Error: INSTANCE_CONNECTION_NAME is not set in your .env file."
  exit 1
fi

# 5432 is the default for PostgreSQL.
LOCAL_PORT=5432

echo "🚀 Starting Cloud SQL Auth Proxy..."
echo "Instance: $INSTANCE_CONNECTION_NAME"
echo "Local Port: $LOCAL_PORT"
echo "-------------------------------------------------------------"

cloud-sql-proxy --structured-logs --port=$LOCAL_PORT "$INSTANCE_CONNECTION_NAME" &

# Give it a second to initialize.
sleep 2

echo "✅ Proxy started successfully."
echo "You can now connect your application to 127.0.0.1 on port $LOCAL_PORT."
echo "To stop the proxy, run: pkill -f cloud-sql-proxy"