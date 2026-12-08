#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(pwd)"
if [[ ! -d "$PROJECT_ROOT/backend/app" ]]; then
  if [[ -d "$SCRIPT_DIR/backend/app" ]]; then PROJECT_ROOT="$SCRIPT_DIR"; else
    echo "ERRO: execute na pasta principal do projeto, onde existe backend/." >&2
    exit 1
  fi
fi
SOURCE="$SCRIPT_DIR/patch/backend/app/services/ai/client.py"
TARGET="$PROJECT_ROOT/backend/app/services/ai/client.py"
[[ -f "$SOURCE" && -f "$TARGET" ]] || { echo "ERRO: arquivo de origem ou destino não encontrado." >&2; exit 1; }
STAMP="$(date +%Y%m%d-%H%M%S)"
BACKUP="$PROJECT_ROOT/backups/correcao-json-groq-$STAMP/backend/app/services/ai"
mkdir -p "$BACKUP"
cp -a "$TARGET" "$BACKUP/client.py"
install -m 0644 "$SOURCE" "$TARGET"
if [[ -x "$PROJECT_ROOT/backend/.venv/bin/python" ]]; then
  "$PROJECT_ROOT/backend/.venv/bin/python" -m py_compile "$TARGET"
else
  python3 -m py_compile "$TARGET"
fi
echo
echo "Correção de saída JSON aplicada."
echo "Backup: $BACKUP/client.py"
echo "Nenhuma chave, configuração .env ou tabela do banco foi alterada."
echo "Reinicie o backend e gere novamente o estudo que falhou."
