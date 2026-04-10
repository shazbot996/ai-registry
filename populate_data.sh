#!/bin/bash
# This script clears the database, seeds it with initial data,
# and then enriches the data with best-guess values.

# Activate the virtual environment
source .venv/bin/activate

echo "--- Running seed_data command ---"
python manage.py seed_data --clear

echo ""
echo "--- Running enrich_data command ---"
python manage.py enrich_data

echo ""
echo "--- Data population complete ---"
