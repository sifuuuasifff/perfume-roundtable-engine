# Multi-stage build: Node for frontend, Python for backend
FROM node:20 AS frontend-builder
WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm install
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim
WORKDIR /app

# Install backend dependencies
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend code
COPY backend/ ./backend/

# Copy built frontend from builder stage
COPY --from=frontend-builder /app/frontend/dist ./backend/static/

# Set working directory to backend
WORKDIR /app/backend

# Expose port (Render overrides this)
EXPOSE 8000

# Run the app - Render sets $PORT
CMD uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}
