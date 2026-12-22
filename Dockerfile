# 1. Start from an official, lightweight Python base image
FROM python:3.14-slim

# 2. Prevent Python from writing .pyc files and force logs to print immediately
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src

# 3. Set the working directory inside the container
WORKDIR /app

# 4. Copy and install dependencies first (caches this layer for faster rebuilds)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy your application code into the container
COPY src/ ./src/
COPY migrations/ ./migrations/
COPY alembic.ini .
COPY tests/ ./tests/

# 6. Expose port 8000 and start the FastAPI server
EXPOSE 8000
CMD ["fastapi", "run", "src/stock_pot/main.py", "--host", "0.0.0.0", "--port", "8000"]
