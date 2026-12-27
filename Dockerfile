# Multi-stage Dockerfile for Google Cloud Run (single deployable container)
# Stage 1: Build React + TypeScript + Tailwind frontend into /app/backend/static
FROM node:22-alpine AS frontend-builder
WORKDIR /frontend
COPY frontend/package*.json ./
RUN npm ci || npm install
COPY frontend/ ./
RUN npm run build

# Stage 2: Python FastAPI backend serving API + compiled SPA
FROM python:3.12-slim AS runtime
WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8080 \
    DATA_DIR=/tmp/trustbridge_data \
    UPLOAD_DIR=/tmp/trustbridge_uploads \
    ENVIRONMENT=production \
    GOOGLE_GENAI_USE_ENTERPRISE=1

COPY backend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ ./backend/
COPY --from=frontend-builder /backend/static ./backend/static

WORKDIR /app/backend
EXPOSE 8080

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8080}"]
