#!/usr/bin/env bash
# Atualização 08 — Repaginação etapa 2: cabeçalho compacto e seletor de passagem recolhível.
# Só altera o frontend. Não mexe no banco de dados, no backend nem nos arquivos .env.
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(pwd)"
if [[ ! -d "$PROJECT_ROOT/backend/app" || ! -d "$PROJECT_ROOT/frontend/src" ]]; then
  echo "ERRO: execute na pasta principal do projeto, onde existem backend/ e frontend/."
  echo "Exemplo: cd ~/Projetos/biblia-em-profundidade && bash /caminho/ATUALIZACAO-REPAGINACAO-08/APLICAR-ATUALIZACAO-REPAGINACAO-08.sh"
  exit 1
fi
PATCH_DIR="$SCRIPT_DIR/patch"
[[ -d "$PATCH_DIR/frontend" ]] || { echo "ERRO: pasta patch não encontrada. Extraia o ZIP completo."; exit 1; }
STAMP="$(date +%Y%m%d-%H%M%S)"
BACKUP_DIR="$PROJECT_ROOT/backups/repaginacao-08-$STAMP"
mkdir -p "$BACKUP_DIR"
: > "$BACKUP_DIR/NOVOS-ARQUIVOS.txt"
while IFS= read -r -d '' source_file; do
  relative="${source_file#"$PATCH_DIR/"}"
  target="$PROJECT_ROOT/$relative"
  mkdir -p "$(dirname "$target")"
  if [[ -f "$target" ]]; then
    mkdir -p "$BACKUP_DIR/$(dirname "$relative")"
    cp -a "$target" "$BACKUP_DIR/$relative"
  else
    echo "$relative" >> "$BACKUP_DIR/NOVOS-ARQUIVOS.txt"
  fi
  install -m 0644 "$source_file" "$target"
  echo "Atualizado: $relative"
done < <(find "$PATCH_DIR" -type f -print0)
# Script de reversão gerado junto ao backup.
cat > "$BACKUP_DIR/REVERTER.sh" <<REV
#!/usr/bin/env bash
set -euo pipefail
cd "$PROJECT_ROOT"
(cd "$BACKUP_DIR" && find . -type f ! -name REVERTER.sh ! -name NOVOS-ARQUIVOS.txt -print0) | while IFS= read -r -d '' f; do
  cp -a "$BACKUP_DIR/\$f" "$PROJECT_ROOT/\$f"; echo "Restaurado: \$f"
done
while IFS= read -r novo; do [[ -n "\$novo" ]] && rm -f "$PROJECT_ROOT/\$novo" && echo "Removido: \$novo"; done < "$BACKUP_DIR/NOVOS-ARQUIVOS.txt"
echo "Reversão concluída. Reinicie o frontend."
REV
chmod +x "$BACKUP_DIR/REVERTER.sh"
echo
echo "Atualização 08 aplicada (somente frontend)."
echo "Backup: $BACKUP_DIR"
echo "Para desfazer: bash \"$BACKUP_DIR/REVERTER.sh\""
echo "Seu .env e o banco de dados não foram tocados."
echo "Reinicie o frontend:  cd frontend && npm run dev"
