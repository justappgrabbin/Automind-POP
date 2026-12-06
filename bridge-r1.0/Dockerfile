FROM node:22-bookworm-slim AS dashboard
WORKDIR /build
COPY package.json package-lock.json ./
RUN npm ci
COPY index.html vite.config.ts tsconfig.json tsconfig.app.json tsconfig.node.json postcss.config.js tailwind.config.js ./
COPY src ./src
COPY public ./public
RUN npm run build

FROM python:3.12-bookworm
ENV PYTHONUNBUFFERED=1 \
    COMPUTER_DATA_DIR=/data \
    AUTOMIND_SOURCE_DIR=/app/computer/vendor/AutoMind \
    MCP_HOST=0.0.0.0 \
    MCP_PORT=8788
WORKDIR /app
COPY computer/requirements.txt /app/computer/requirements.txt
RUN pip install --no-cache-dir -r /app/computer/requirements.txt \
    && python -m playwright install --with-deps chromium
COPY computer /app/computer
COPY --from=dashboard /build/dist /app/dist
COPY docker-entrypoint.sh /app/docker-entrypoint.sh
VOLUME ["/data"]
EXPOSE 8787 8788
HEALTHCHECK --interval=30s --timeout=5s --start-period=60s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8787/api/v1/health', timeout=3)" || exit 1
CMD ["sh", "/app/docker-entrypoint.sh"]
