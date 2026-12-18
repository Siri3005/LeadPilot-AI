FROM node:24-bookworm-slim AS ui
WORKDIR /ui
COPY frontend/package*.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
RUN VITE_RENDER_DEMO=true npm run build

FROM python:3.13-slim-bookworm
WORKDIR /srv/leadpilot
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY backend/requirements.txt backend/
RUN pip install --no-cache-dir -r backend/requirements.txt
COPY backend/ backend/
COPY prompts/ prompts/
COPY evaluation/ evaluation/
COPY --from=ui /ui/dist frontend/dist
USER 10001:10001
CMD ["python", "backend/render_demo.py"]
