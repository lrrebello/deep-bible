#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(pwd)"
if [[ ! -d "$PROJECT_ROOT/backend/app" || ! -d "$PROJECT_ROOT/frontend/src" ]]; then
  echo "ERRO: execute na pasta principal do projeto, onde existem backend/ e frontend/."
  exit 1
fi
PATCH_DIR="$SCRIPT_DIR/patch"
[[ -d "$PATCH_DIR/backend" && -d "$PATCH_DIR/frontend" ]] || { echo "ERRO: pasta patch não encontrada. Extraia o ZIP completo."; exit 1; }
STAMP="$(date +%Y%m%d-%H%M%S)"
BACKUP_DIR="$PROJECT_ROOT/backups/atualizacao-editorial-imagens-07-$STAMP"
mkdir -p "$BACKUP_DIR"
while IFS= read -r -d '' source_file; do
  relative="${source_file#"$PATCH_DIR/"}"
  target="$PROJECT_ROOT/$relative"
  mkdir -p "$(dirname "$target")"
  if [[ -f "$target" ]]; then mkdir -p "$BACKUP_DIR/$(dirname "$relative")"; cp -a "$target" "$BACKUP_DIR/$relative"; fi
  install -m 0644 "$source_file" "$target"
  echo "Atualizado: $relative"
done < <(find "$PATCH_DIR" -type f -print0)
echo "Migração do banco..."
cd "$PROJECT_ROOT/backend"
if [[ ! -d .venv ]]; then echo "ERRO: backend/.venv não encontrado."; exit 1; fi
source .venv/bin/activate
python -m app.scripts.apply_migrations
echo
echo "Atualização editorial e imagens 07 aplicada."
echo "Backup: $BACKUP_DIR"
echo "As chaves .env e os dados existentes foram preservados."
echo "Reinicie o backend e o frontend."
