#!/bin/bash

set -e

echo "Waiting for PostGIS database to initialize..."
sleep 40

echo "Applying database migrations..."
python manage.py makemigrations route_planner
python manage.py migrate

echo "Seeding the database (if necessary)..."
python manage.py load_fuel_data

echo "Starting the Django server..."
exec "$@"