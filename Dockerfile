# ---- build stage ----
FROM python:3.12-slim AS builder

WORKDIR /app

# Install build deps (kept minimal)
RUN pip install --upgrade pip

# Copy only requirements via inline install to keep image small
COPY app /app/app

# Install runtime deps
RUN pip install --no-cache-dir fastapi uvicorn

# ---- runtime stage ----
FROM python:3.12-slim

WORKDIR /app

# Create non-root user (good practice)
RUN useradd -m appuser

# Copy app from builder
COPY --from=builder /app /app

# Expose port
EXPOSE 8000

# Switch user
USER appuser

# Run app
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
