# AutoMind r1.6 backend

The original app is included in `app/`. The launcher runs its existing FastAPI backend, which serves the existing interface and APIs from the same loopback origin.

## Linux runtime setup

Use Python 3.11+ and Node.js 20+. The original Dockerfile uses Python 3.11 and Node.js 20. From this directory, in the Linux runtime:

```sh
python3 -m venv --system-site-packages .venv
.venv/bin/python -m pip install 'torch>=2.2' --index-url https://download.pytorch.org/whl/cpu
.venv/bin/python -m pip install -r app/resonance-requirements.txt
(cd app/sources/here-evidence-memory && npm ci && npm run build)
(cd app/sources/bazi-profile/engine/bazi-engineering && npm ci --omit=dev)
AUTOMIND_PYTHON="$PWD/.venv/bin/python" ./start-backend.sh
```

If pip builds Swiss Ephemeris from source, a C compiler and Python development headers are required. This launcher assumes the Linux runtime has the dependencies for its CPU architecture.

The host starts the launcher, checks `GET http://127.0.0.1:8000/api/status` for HTTP 200 and version `r1.6`, and opens `http://127.0.0.1:8000/` once ready. Use `PORT` if the port is occupied. Loopback must be reachable from the host interface's network namespace.

Set `RESONANCE_DATA_ROOT` to the host's persistent private writable data directory. The default is `data/` beside the launcher. Keep this directory across process restarts and app updates. The launcher runs in the foreground and passes signals to Uvicorn through `exec`.

Automatic model downloads default to off. The opening screen offers a button to download the optional Qwen 0.5B Instruct model. **Ideas → Local models → Install now** still offers the existing optional Qwen models and stores downloaded weights on the backend host.

The bundle supplies the Linux backend and the existing interface. The host must supply the Linux runtime and its service lifecycle. Android and Apple installation and on-device execution require separate verification.
