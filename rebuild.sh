#!/bin/bash
# Another set of repeated commands I always forget... @schiele

# Exit immediately if a command exits with a non-zero status.
set -e

echo "--- Checking for and Making Migrations (if any) ---"
python manage.py makemigrations

echo "--- Running Django Migrations ---"
python manage.py migrate

echo "" # Add a blank line for readability
echo "--- Collecting Static Files ---"
# Use --noinput to automatically answer 'yes' to the prompt
python manage.py collectstatic --noinput

# TODO: Re-enable GCS sync when deploying to cloud
# echo ""
# echo "--- Syncing collected static files to GCS ---"
# (GCS sync code commented out for local development)

echo ""
echo "--- Seeding Database with Initial Data ---"
# disabling once I built the in-ui version
# python manage.py seed_data

echo ""
echo "--- Script finished successfully! ---"

exit 0