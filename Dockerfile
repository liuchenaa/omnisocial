FROM python:3.11-slim

# Install Node.js (for frontend build)
RUN apt-get update && apt-get install -y curl && \
    curl -fsSL https://deb.nodesource.com/setup_20.x | bash - && \
    apt-get install -y nodejs && \
    apt-get clean

WORKDIR /app

# Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Frontend dependencies
COPY frontend-src/package.json frontend-src/package-lock.json* frontend-src/
RUN cd frontend-src && npm install

# Source code
COPY . .

# Build frontend
RUN cd frontend-src && npm run build

EXPOSE 8000

CMD uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}
