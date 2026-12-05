FROM node:20-bookworm-slim AS evidence-build
WORKDIR /build/evidence
COPY sources/here-evidence-memory/package.json sources/here-evidence-memory/package-lock.json ./
RUN npm ci
COPY sources/here-evidence-memory/ ./
RUN npm run build

FROM node:20-bookworm-slim AS bazi-dependencies
WORKDIR /build/bazi
COPY sources/bazi-profile/engine/bazi-engineering/package.json sources/bazi-profile/engine/bazi-engineering/package-lock.json ./
RUN npm ci --omit=dev

FROM python:3.11-slim-bookworm
COPY --from=node:20-bookworm-slim /usr/local/ /usr/local/

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    RESONANCE_DB=/data/resonance.db \
    RESONANCE_DATA_ROOT=/data \
    RESONANCE_MODEL_ROOT=/data/models \
    RESONANCE_SEARCH_ROOT=/data/searches \
    HF_HOME=/data/huggingface \
    PORT=8000

WORKDIR /app
COPY resonance-requirements.txt ./
RUN apt-get update \
    && apt-get install -y --no-install-recommends git ca-certificates build-essential \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir "torch>=2.2" --index-url https://download.pytorch.org/whl/cpu \
    && pip install --no-cache-dir -r resonance-requirements.txt

COPY . .
COPY --from=evidence-build /build/evidence/dist/ /app/sources/here-evidence-memory/dist/
COPY --from=bazi-dependencies /build/bazi/node_modules/ /app/sources/bazi-profile/engine/bazi-engineering/node_modules/

RUN groupadd --system resonance \
    && useradd --system --gid resonance --home-dir /data resonance \
    && mkdir -p /data/models /data/searches /data/source-refreshes /data/huggingface \
    && chown -R resonance:resonance /data \
    && chmod -R a-w /app/sources /app/automind

USER resonance
VOLUME ["/data"]
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
  CMD python -c "import os,urllib.request; urllib.request.urlopen('http://127.0.0.1:'+os.environ.get('PORT','8000')+'/api/status',timeout=3)" || exit 1
CMD ["sh", "-c", "exec uvicorn automind.resonance.api:app --host 0.0.0.0 --port ${PORT:-8000}"]
