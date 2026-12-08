#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
SOURCE="$ROOT/patch/backend/app/services/ai/client.py"
TARGET="$ROOT/backend/app/services/ai/client.py"

if [[ ! -f "$SOURCE" ]]; then
  echo "Arquivo da atualização não encontrado: $SOURCE" >&2
  echo "Extraia o ZIP diretamente na raiz do projeto." >&2
  exit 1
fi
if [[ ! -f "$TARGET" ]]; then
  echo "Não encontrei o backend do projeto em: $ROOT/backend" >&2
  echo "Extraia o ZIP diretamente na raiz do projeto." >&2
  exit 1
fi

STAMP="$(date +%Y%m%d-%H%M%S)"
BACKUP="$ROOT/backups/correcao-groq-$STAMP"
mkdir -p "$BACKUP/backend/app/services/ai"
cp -a "$TARGET" "$BACKUP/backend/app/services/ai/client.py"
cp -a "$SOURCE" "$TARGET"

if [[ -d "$ROOT/backend/.venv" ]]; then
  "$ROOT/backend/.venv/bin/python" -m py_compile "$TARGET"
else
  python3 -m py_compile "$TARGET"
fi

echo
echo "Correção aplicada e sintaxe Python validada."
echo "Backup anterior: $BACKUP/backend/app/services/ai/client.py"
echo "Nenhum arquivo .env foi alterado. Nenhuma migração de banco é necessária."
echo "Agora reinicie o backend para carregar a correção."
