# ---------- Stage 1: Build React ----------
FROM node:20-alpine AS fe-build
WORKDIR /frontend

# Install deps
COPY frontend-react/package*.json ./
RUN npm install

# Copy sources and build
COPY frontend-react/ .
RUN npm run build
# outDir is ../app/static/react (relative to /frontend)

# ---------- Stage 2: FastAPI ----------
FROM python:3.11-slim AS api
WORKDIR /app

# System deps
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential libpq-dev curl \
 && rm -rf /var/lib/apt/lists/*

# Python deps
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
 && python - <<'PY'
import importlib, sys
need = ["fastapi", "pydantic_settings", "email_validator"]
miss = [m for m in need if importlib.util.find_spec(m) is None]
if miss:
    print("FATAL missing:", miss); sys.exit(1)
print("Python deps OK")
PY

# App code & model
COPY app ./app
COPY model ./model
COPY create_admin.py ./create_admin.py

# Copy built SPA into FastAPI static folder
COPY --from=fe-build /app/app/static/react/ ./app/static/react/

# Non-root
RUN useradd -m appuser
USER appuser

ENV PYTHONUNBUFFERED=1
ENV PORT=8000
EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
