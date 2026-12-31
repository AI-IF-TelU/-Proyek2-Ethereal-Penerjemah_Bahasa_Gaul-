#!/usr/bin/env bash
set -euo pipefail

# Start FastAPI REST API on localhost:8000 in background
uvicorn src.api:app --host 0.0.0.0 --port 8000 &

# Start public Streamlit UI on port 7860 (required by Hugging Face Spaces Docker SDK)
exec streamlit run src/app.py \
  --server.port=7860 \
  --server.address=0.0.0.0 \
  --server.headless=true \
  --browser.gatherUsageStats=false
