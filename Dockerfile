# Lightweight E-commerce API Dockerfile
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies including curl for healthcheck
RUN apt-get update && apt-get install -y \
    gcc \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app/ app/
COPY .env.example .env
COPY scripts/start-mock.sh scripts/

# Make scripts executable
RUN chmod +x scripts/start-mock.sh

# Expose port
EXPOSE 9099

# Run the application
CMD ["scripts/start-mock.sh"]