#!/usr/bin/env bash
# Atualizador único do projeto. Preserva .env, banco e imagens locais.
set -Eeuo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "ERRO: este diretório não é um repositório Git."
  exit 1
fi

# Arquivos novos de imagens são dados locais e podem permanecer sem commit.
DIRTY="$(git status --porcelain --untracked-files=all | grep -v '^?? backend/storage/study-images/' || true)"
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

restore_images() {
  if [[ -d "$BACKUP_DIR/study-images" ]]; then
    mkdir -p "$IMAGE_DIR"
    cp -a "$BACKUP_DIR/study-images/." "$IMAGE_DIR/"
  fi
  rm -rf "$BACKUP_DIR"
  RESTORED=1
}

cleanup() {
  if [[ "$RESTORED" -eq 0 ]]; then
    restore_images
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

restore_images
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
echo
echo "IMPORTANTE: o backend e o frontend são executados manualmente em dois terminais SSH."
echo "Em cada terminal, pressione Ctrl+C para encerrar a versão antiga e execute o comando correspondente."
echo
echo "============================================================"
echo "TERMINAL 1 - BACKEND (com ambiente virtual .venv)"
echo "============================================================"
cat <<'BACKEND_COMMAND'
cd "$ROOT_DIR/backend"
source .venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
BACKEND_COMMAND
echo
echo "============================================================"
echo "TERMINAL 2 - FRONTEND (acessível pelo host/rede configurados)"
echo "============================================================"
cat <<'FRONTEND_COMMAND'
cd "$ROOT_DIR/frontend"
npm run dev -- --hostname 0.0.0.0
FRONTEND_COMMAND
echo
echo "Os dois processos permanecem vinculados aos seus terminais SSH."
echo "Mantenha as sessões abertas para acompanhar os logs e interromper com Ctrl+C."
