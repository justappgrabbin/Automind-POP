#!/usr/bin/env bash
set -euo pipefail
python - <<'PY'
from stellar_lab.site_builder import build_public_site
build_public_site()
PY
python -m http.server 8081 --directory published >/tmp/stellar-public.log 2>&1 &
exec streamlit run app.py --server.address=0.0.0.0 --server.port=8501 --browser.gatherUsageStats=false
