#!/usr/bin/env bash
# Atualizador único do projeto. Preserva .env, banco, imagens e cache local de mapas.
set -Eeuo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

# Auto-correção: se o script perdeu a permissão de execução (ex.: veio de um
# push sem o bit executável), devolve o +x a si mesmo. Rodar com
# `bash atualizar.sh` funciona mesmo sem permissão e já deixa o arquivo pronto
# para a próxima vez com `./atualizar.sh`.
chmod +x "$ROOT_DIR/atualizar.sh" 2>/dev/null || true

if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "ERRO: este diretório não é um repositório Git."
  exit 1
fi

# Imagens, miniaturas (cache regenerável) e cache de geocodificação são
# dados locais; não exigem commit nem bloqueiam a atualização.
DIRTY="$(git status --porcelain --untracked-files=all | grep -v -e '^?? backend/storage/study-images/' -e '^?? backend/storage/thumbs/' -e '^?? backend/storage/word-images/' -e '^?? frontend/public/maps/' -e '^?? backend/storage/geography_geocode_cache.json$' || true)"
# Mudança só de permissão (bit executável) dos próprios atualizadores não é
# alteração de conteúdo e não deve bloquear a atualização: o `chmod +x`
# acima (ou um checkout que perdeu o bit) aparece como ` M atualizar.sh`
# mesmo com o texto idêntico. Se o diff de conteúdo estiver vazio, ignora.
# Vale também para o atualizar-producao.sh, que devolve o +x a si mesmo.
for script in atualizar.sh atualizar-producao.sh; do
  if [[ -n "$DIRTY" ]] && ! git diff -- "$script" 2>/dev/null | grep -E '^[+-]' | grep -qvE '^(\+\+\+|---) '; then
    DIRTY="$(printf '%s\n' "$DIRTY" | grep -v -e "^ M ${script//./\\.}$" -e "^M  ${script//./\\.}$" || true)"
  fi
done
if [[ -n "$DIRTY" ]]; then
  echo "ERRO: existem alterações locais fora das pastas de dados preservadas."
  echo "Salve/commite suas alterações antes de atualizar. Nenhum arquivo foi alterado."
  printf '%s\n' "$DIRTY"
  exit 1
fi

BRANCH="$(git branch --show-current)"
if [[ -z "$BRANCH" ]]; then
  echo "ERRO: não foi possível identificar a branch atual."
  exit 1
fi

BACKUP_DIR="$(mktemp -d "${TMPDIR:-/tmp}/biblia-dados-locais.XXXXXX")"
IMAGE_DIR="$ROOT_DIR/backend/storage/study-images"
WORD_IMAGE_DIR="$ROOT_DIR/backend/storage/word-images"
ATLAS_MAPS_DIR="$ROOT_DIR/frontend/public/maps"
GEOCODE_CACHE="$ROOT_DIR/backend/storage/geography_geocode_cache.json"
RESTORED=0

restore_local_data() {
  if [[ -d "$BACKUP_DIR/study-images" ]]; then
    mkdir -p "$IMAGE_DIR"
    cp -a "$BACKUP_DIR/study-images/." "$IMAGE_DIR/"
  fi
  if [[ -d "$BACKUP_DIR/word-images" ]]; then
    mkdir -p "$WORD_IMAGE_DIR"
    cp -a "$BACKUP_DIR/word-images/." "$WORD_IMAGE_DIR/"
  fi
  if [[ -d "$BACKUP_DIR/atlas-maps" ]]; then
    mkdir -p "$ATLAS_MAPS_DIR"
    cp -a "$BACKUP_DIR/atlas-maps/." "$ATLAS_MAPS_DIR/"
  fi
  if [[ -f "$BACKUP_DIR/geography_geocode_cache.json" ]]; then
    mkdir -p "$(dirname "$GEOCODE_CACHE")"
    cp -a "$BACKUP_DIR/geography_geocode_cache.json" "$GEOCODE_CACHE"
  fi
  rm -rf "$BACKUP_DIR"
  RESTORED=1
}

cleanup() {
  if [[ "$RESTORED" -eq 0 ]]; then
    restore_local_data
  fi
}
trap cleanup EXIT

if [[ -d "$IMAGE_DIR" ]]; then
  mkdir -p "$BACKUP_DIR/study-images"
  cp -a "$IMAGE_DIR/." "$BACKUP_DIR/study-images/"
fi

if [[ -d "$WORD_IMAGE_DIR" ]]; then
  mkdir -p "$BACKUP_DIR/word-images"
  cp -a "$WORD_IMAGE_DIR/." "$BACKUP_DIR/word-images/"
fi

# As imagens da base do atlas são geradas localmente (scripts/fetch_atlas_base.py);
# saem temporariamente do caminho e são restauradas mesmo se o pull falhar.
if [[ -d "$ATLAS_MAPS_DIR" ]]; then
  mkdir -p "$BACKUP_DIR/atlas-maps"
  cp -a "$ATLAS_MAPS_DIR/." "$BACKUP_DIR/atlas-maps/"
  rm -rf "$ATLAS_MAPS_DIR"
fi

# O cache sai temporariamente do caminho para não bloquear o git pull.
# Ele é restaurado mesmo se o pull falhar.
if [[ -f "$GEOCODE_CACHE" ]]; then
  cp -a "$GEOCODE_CACHE" "$BACKUP_DIR/geography_geocode_cache.json"
  rm -f "$GEOCODE_CACHE"
fi

echo "Atualizando branch: $BRANCH"
git fetch origin
git pull --ff-only origin "$BRANCH"

# A versão que veio do pull pode não trazer o bit executável; garante o +x
# para a próxima atualização poder ser `./atualizar.sh` direto.
chmod +x "$ROOT_DIR/atualizar.sh" 2>/dev/null || true

restore_local_data
trap - EXIT

if [[ -x "$ROOT_DIR/backend/.venv/bin/python" ]]; then
  echo "Atualizando dependências do backend..."
  "$ROOT_DIR/backend/.venv/bin/python" -m pip install -r "$ROOT_DIR/backend/requirements.txt"
  echo "Aplicando migrações do banco..."
  (cd "$ROOT_DIR/backend" && .venv/bin/python -m app.scripts.apply_migrations)
else
  echo "AVISO: backend/.venv não encontrado; pulei dependências e migrações do backend."
fi

if command -v npm >/dev/null 2>&1 && [[ -f "$ROOT_DIR/frontend/package-lock.json" ]]; then
  echo "Instalando dependências do frontend..."
  (cd "$ROOT_DIR/frontend" && npm ci)
else
  echo "AVISO: npm ou package-lock.json não encontrado; pulei dependências do frontend."
fi

echo
echo "Atualização concluída. .env, imagens locais e cache de geocodificação foram preservados."
echo "O atualizador não inicia nem reinicia o backend ou o frontend."
