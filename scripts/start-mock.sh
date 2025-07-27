#!/bin/bash
# Start script for Mock mode

echo "Starting E-commerce API in Mock Mode..."

# Check if running in container
if [ -f /.dockerenv ]; then
    echo "Running in Docker container"
else
    echo "Running locally"
fi

# Start the application
exec uvicorn app.main:app --host 0.0.0.0 --port 9099 --reload