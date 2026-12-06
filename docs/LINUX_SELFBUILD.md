# Linux bootstrap for the existing AutoMind application
Base: one-app assembly 024a012c836d639a25666b692551ebf4705604b1.
The legacy workspace Dockerfile is preserved. The separate unified container invokes the original setup and npm start, with CPU libraries and no automatic model download. Sources, legacy branches and donor archives are retained in Git/Drive; root research ZIPs are not copied into the runtime image.

On a trusted Linux host with Docker Compose:
```sh
git submodule update --init --recursive
docker compose -f compose.unified.yaml build
docker compose -f compose.unified.yaml up -d
node scripts/smoke-unified-linux.mjs
docker compose -f compose.unified.yaml exec -T automind npm test
docker compose -f compose.unified.yaml restart
node scripts/smoke-unified-linux.mjs
```
The endpoint is loopback only; do not expose it directly to the public internet. State lives in the named /data volume. Inspect image size after build. No fixed 8 GB target.

Self-build work order: use the preserved AutoMind source and the Computer Bridge's source vault and separate working project; first run the native build/test and dependency inventory, compare missing functionality with the original Drive archive and pinned Git donors; repair only the candidate; run all regression and browser tests, verify persistence, and keep the current working installation until the candidate is verified and approved for live promotion. Qwen can be configured as an optional aid; the existing ImplementationManager currently requires a model, so model-free autonomous repair is still a separate open acceptance item. Native build/test commands do not require it.

The Synthia construction worker currently requires a Docker daemon at /var/run/docker.sock and an existing pinned worker image. This container intentionally does not mount a host Docker socket (host-root-equivalent access). Full isolated construction requires a dedicated isolated worker host or a separately reviewed daemon configuration. A passing web smoke is not proof of self-building, model-free autonomous repair, or worker execution. Do not report any of those as verified without real receipts.
