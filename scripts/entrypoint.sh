#!/bin/bash
set -e

echo "Starting application initialization..."

# Wait for database to be ready
echo "Waiting for database to be ready..."
python3 - <<EOF
import asyncio
import time
from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError
import os

DATABASE_URL = os.getenv("DATABASE_URL", "").replace("mysql+aiomysql://", "mysql+pymysql://")

if DATABASE_URL:
    for i in range(30):
        try:
            engine = create_engine(DATABASE_URL)
            connection = engine.connect()
            connection.close()
            print("Database is ready!")
            break
        except OperationalError:
            print(f"Database not ready, waiting... ({i+1}/30)")
            time.sleep(2)
    else:
        print("Database connection timeout!")
        exit(1)
EOF

# Run database migrations
echo "Running database migrations..."
alembic upgrade head

# Initialize demo data if enabled
if [ "$INIT_DEMO_DATA" = "true" ]; then
    echo "Initializing demo data..."
    python3 scripts/init_products.py
    echo "Demo data initialization completed."
fi

# Start the application
echo "Starting the application..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000