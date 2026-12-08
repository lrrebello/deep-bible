#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(pwd)"
if [[ ! -d "$PROJECT_ROOT/backend/app" || ! -d "$PROJECT_ROOT/frontend/src" ]]; then
  if [[ -d "$SCRIPT_DIR/backend/app" && -d "$SCRIPT_DIR/frontend/src" ]]; then PROJECT_ROOT="$SCRIPT_DIR"; else
    echo "ERRO: execute na pasta principal do projeto, onde existem backend/ e frontend/."
    exit 1
  fi
fi
PATCH_DIR="$SCRIPT_DIR/patch"
[[ -d "$PATCH_DIR/backend" && -d "$PATCH_DIR/frontend" ]] || { echo "ERRO: pasta patch não encontrada. Extraia o ZIP completo."; exit 1; }
STAMP="$(date +%Y%m%d-%H%M%S)"
BACKUP_DIR="$PROJECT_ROOT/backups/atualizacao-visual-06-$STAMP"
mkdir -p "$BACKUP_DIR"
while IFS= read -r -d '' source_file; do
  relative="${source_file#"$PATCH_DIR/"}"
  target="$PROJECT_ROOT/$relative"
  mkdir -p "$(dirname "$target")"
  if [[ -f "$target" ]]; then
    mkdir -p "$BACKUP_DIR/$(dirname "$relative")"
    cp -a "$target" "$BACKUP_DIR/$relative"
  fi
  install -m 0644 "$source_file" "$target"
  echo "Atualizado: $relative"
done < <(find "$PATCH_DIR" -type f -print0)
echo
echo "Atualização visual 06 aplicada."
echo "Backup: $BACKUP_DIR"
echo "Nenhuma migração foi executada. Banco de dados e arquivos .env preservados."
echo "Reinicie backend e frontend. Gere um novo estudo para receber o novo formato de briefings visuais."
