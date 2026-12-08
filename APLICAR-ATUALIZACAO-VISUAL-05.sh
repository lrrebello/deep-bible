#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(pwd)"
if [[ ! -d "$PROJECT_ROOT/backend/app" || ! -d "$PROJECT_ROOT/frontend/src" ]]; then
  if [[ -d "$SCRIPT_DIR/backend/app" && -d "$SCRIPT_DIR/frontend/src" ]]; then
    PROJECT_ROOT="$SCRIPT_DIR"
  else
    echo "ERRO: execute este instalador na pasta principal do projeto, onde existem backend/ e frontend/."
    exit 1
  fi
fi
PATCH_DIR="$SCRIPT_DIR/patch"
if [[ ! -d "$PATCH_DIR/backend" || ! -d "$PATCH_DIR/frontend" ]]; then
  echo "ERRO: pasta patch não encontrada. Extraia o ZIP completo antes de executar."
  exit 1
fi
STAMP="$(date +%Y%m%d-%H%M%S)"
BACKUP_DIR="$PROJECT_ROOT/backups/atualizacao-visual-05-$STAMP"
mkdir -p "$BACKUP_DIR"

while IFS= read -r -d '' source_file; do
  relative="${source_file#"$PATCH_DIR/"}"
  target="$PROJECT_ROOT/$relative"
  mkdir -p "$(dirname "$target")"
  if [[ -f "$target" ]]; then
    mkdir -p "$BACKUP_DIR/$(dirname "$relative")"
    cp -a "$target" "$BACKUP_DIR/$relative"
  fi
  cp -a "$source_file" "$target"
  echo "Atualizado: $relative"
done < <(find "$PATCH_DIR" -type f -print0)

cat <<EOF

Atualização 05 aplicada com sucesso.
Backup dos arquivos anteriores: $BACKUP_DIR
Nenhuma migração foi executada. O banco de dados e os arquivos .env não foram alterados.

Reinicie o backend e o frontend para carregar os arquivos atualizados.
EOF
