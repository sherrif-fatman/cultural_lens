#!/bin/sh

# Exit immediately if a command exits with a non-zero status
set -e

# Run database migrations
python manage.py migrate

# Collect static files (if using Whitenoise or serving static files with Django)
python manage.py collectstatic --noinput

# Then execute the command provided in CMD
exec "$@"