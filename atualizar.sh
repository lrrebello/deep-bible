#!/usr/bin/env bash
# Atualizador único do projeto. Preserva .env, banco e imagens locais.
set -Eeuo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "ERRO: este diretório não é um repositório Git."
  exit 1
fi

# Imagens e o cache de geocodificação são dados locais: serão preservados durante o pull.
DIRTY="$(git status --porcelain --untracked-files=all | grep -v '^?? backend/storage/study-images/' | grep -v '^?? backend/storage/geography_geocode_cache.json
if [[ -n "$DIRTY" ]]; then
  echo "ERRO: existem alterações locais fora da pasta de imagens."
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
GEOCODE_CACHE="$ROOT_DIR/backend/storage/geography_geocode_cache.json"
RESTORED=0

restore_local_data() {
  if [[ -d "$BACKUP_DIR/study-images" ]]; then
    mkdir -p "$IMAGE_DIR"
    cp -a "$BACKUP_DIR/study-images/." "$IMAGE_DIR/"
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

# O cache é recriável, mas preservamos as consultas já feitas e o retiramos
# temporariamente do caminho para não bloquear o git pull.
if [[ -f "$GEOCODE_CACHE" ]]; then
  cp -a "$GEOCODE_CACHE" "$BACKUP_DIR/geography_geocode_cache.json"
  rm -f "$GEOCODE_CACHE"
fi

echo "Atualizando branch: $BRANCH"
git fetch origin
git pull --ff-only origin "$BRANCH"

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
 || true)"
if [[ -n "$DIRTY" ]]; then
  echo "ERRO: existem alterações locais fora da pasta de imagens."
  echo "Salve/commite suas alterações antes de atualizar. Nenhum arquivo foi alterado."
  printf '%s\n' "$DIRTY"
  exit 1
fi

BRANCH="$(git branch --show-current)"
if [[ -z "$BRANCH" ]]; then
  echo "ERRO: não foi possível identificar a branch atual."
  exit 1
fi

BACKUP_DIR="$(mktemp -d "${TMPDIR:-/tmp}/biblia-imagens.XXXXXX")"
IMAGE_DIR="$ROOT_DIR/backend/storage/study-images"
RESTORED=0

restore_local_data() {
  if [[ -d "$BACKUP_DIR/study-images" ]]; then
    mkdir -p "$IMAGE_DIR"
    cp -a "$BACKUP_DIR/study-images/." "$IMAGE_DIR/"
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

echo "Atualizando branch: $BRANCH"
git fetch origin
git pull --ff-only origin "$BRANCH"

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
echo "Atualização concluída. .env e imagens locais foram preservados."
echo "O atualizador não inicia nem reinicia o backend ou o frontend."
