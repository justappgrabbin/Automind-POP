FROM node:24-bookworm-slim AS node
FROM python:3.12-slim-bookworm

COPY --from=node /usr/local/bin/node /usr/local/bin/node
WORKDIR /app
COPY --chown=65532:65532 package.json ./
COPY --chown=65532:65532 src/ src/
COPY --chown=65532:65532 web/ web/
COPY --chown=65532:65532 vendor/ vendor/

RUN mkdir /data && chown 65532:65532 /data
ENV AUTOMIND_HOST=0.0.0.0 PORT=8787 AUTOMIND_STATE_PATH=/data/state.json PYTHONDONTWRITEBYTECODE=1
USER 65532:65532
VOLUME /data
EXPOSE 8787
CMD ["node", "src/workspace-server.mjs"]
