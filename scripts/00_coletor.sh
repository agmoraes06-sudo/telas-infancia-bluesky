#!/bin/bash
# Roda o coletor do Bluesky (Python). Para parar: Ctrl+C uma vez e espere "Encerrado".
# Na primeira vez crie ingestion/src/.env a partir de ingestion/src/.env.example (e troque o AUTHOR_SALT).
cd "$(dirname "$0")/../ingestion"
[ -f src/.env ] || { echo "Falta ingestion/src/.env (copie de .env.example)"; exit 1; }
if [ ! -d .venv ]; then
  python3 -m venv .venv && .venv/bin/pip install -q -r requirements.txt || exit 1
fi
cd src
if command -v caffeinate >/dev/null 2>&1; then
  caffeinate -dims ../.venv/bin/python collector.py     # macOS: impede o computador de dormir
else
  ../.venv/bin/python collector.py
fi
