#!/bin/bash
# Abre o dashboard no navegador (http://localhost:8501).
cd "$(dirname "$0")/.."
[ -d .venv ] || { python3 -m venv .venv && .venv/bin/pip install -q -r dashboard/requirements.txt; }
.venv/bin/streamlit run dashboard/app.py
