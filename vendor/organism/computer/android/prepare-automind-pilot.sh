#!/usr/bin/env bash
set -euo pipefail
pilot_archive="${1:?Pass the verified AutoMind-r1.6-pilot-backend.zip}"
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
staging="$(mktemp -d)"
trap 'rm -rf -- "$staging"' EXIT
unzip -q "$pilot_archive" -d "$staging"
test -f "$staging/start-backend.sh"
test -f "$staging/app/Dockerfile"
test -f "$here/app/src/main/jniLibs/arm64-v8a/libproot.so"
sed 's/^FROM python:3.11-slim-bookworm$/FROM python:3.11-bookworm AS pilot-build/' \
    "$staging/app/Dockerfile" > "$staging/app/Dockerfile.pilot"
cp "$staging/start-backend.sh" "$staging/app/automind-pilot-launcher.sh"
cat >> "$staging/app/Dockerfile.pilot" <<'DOCKER'
USER root
RUN pip install --no-cache-dir jsonschema==4.19.2 requests "pandas>=2.2.2,<3"
RUN mkdir -p /opt/automind && cp -a /app /opt/automind/app \
    && rm /opt/automind/app/automind-pilot-launcher.sh \
    && chmod 755 /app/automind-pilot-launcher.sh \
    && mv /app/automind-pilot-launcher.sh /opt/automind/start-backend.sh \
    && rm -rf /app
FROM python:3.11-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 libstdc++6 libatomic1 libsqlite3-0 \
    && rm -rf /var/lib/apt/lists/* && mkdir -p /data
COPY --from=pilot-build /usr/local/ /usr/local/
COPY --from=pilot-build /opt/automind/ /opt/automind/
WORKDIR /opt/automind
DOCKER
image_id="$(docker buildx build --platform linux/arm64 --load --quiet \
    -f "$staging/app/Dockerfile.pilot" "$staging/app")"
docker run --rm --platform linux/arm64 --entrypoint /bin/bash "$image_id" -c '
    set -e
    cd /opt/automind/app
    python -c "import torch, transformers, swisseph; from automind.resonance.api import app; assert app.version == \"1.6\""
'
target="$here/app/src/main/assets/web/runtime"
mkdir -p "$target"
container="$(docker create --platform linux/arm64 "$image_id" /bin/true)"
trap 'docker rm "$container" >/dev/null; rm -rf -- "$staging"' EXIT
docker export "$container" --output "$staging/arm64.tar"
python "$here/normalize-pilot-rootfs.py" "$staging/arm64.tar" "$staging/automind-r16-arm64.tar.xz"
mkdir "$staging/parts"
split -b 32m -d -a 3 --additional-suffix=.runtimepart "$staging/automind-r16-arm64.tar.xz" "$staging/parts/part-"
mkdir -p "$target/automind-r16-arm64"
find "$target/automind-r16-arm64" -maxdepth 1 -type f -name 'part-*.runtimepart' -delete
mv "$staging/parts/"* "$target/automind-r16-arm64/"
