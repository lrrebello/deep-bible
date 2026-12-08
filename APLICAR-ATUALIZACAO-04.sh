#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT/backend"
if [[ ! -d .venv ]]; then echo "Ambiente backend/.venv não encontrado."; exit 1; fi
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m app.scripts.apply_migrations
echo
echo "Atualização 04 aplicada. Reinicie o backend e o frontend."
