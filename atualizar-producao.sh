#!/usr/bin/env bash
# Atualizador de PRODUÇÃO do Bereia (/opt/bereia): um comando só.
#
#   cd /opt/bereia && bash atualizar-producao.sh
#
# Faz, nesta ordem:
#   1. puxa a main reaproveitando o atualizar.sh (proteções de alterações
#      locais, dados preservados, dependências do backend, migrações e
#      dependências do frontend);
#   2. recompila o frontend com NEXT_PUBLIC_API_URL=/api (mesma origem,
#      atrás do Caddy);
#   3. reinicia os serviços bereia-backend e bereia-frontend;
#   4. testa a saúde local (backend /health e frontend respondendo).
#
# Parada segura: se o pull, as migrações ou o build falharem, o script para
# ANTES de reiniciar — os serviços continuam rodando a versão anterior.
set -Eeuo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

BACKEND_URL="${BEREIA_BACKEND_URL:-http://127.0.0.1:8001}"
FRONTEND_URL="${BEREIA_FRONTEND_URL:-http://127.0.0.1:3000}"
SERVICES=(bereia-backend bereia-frontend)

erro() {
  echo
  echo "ERRO: $1"
  echo "Nada foi reiniciado; os serviços seguem na versão anterior."
  exit 1
}

# --- Pré-checagens (antes de mexer em qualquer coisa) -----------------------
if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  erro "este diretório não é um repositório Git. Rode de dentro de /opt/bereia."
fi

BRANCH="$(git branch --show-current)"
if [[ "$BRANCH" != "main" ]]; then
  erro "a produção deve estar na branch main (atual: ${BRANCH:-desconhecida}). Rode: git checkout main"
fi

command -v systemctl >/dev/null 2>&1 || erro "systemctl não encontrado; este script é para o servidor de produção."
command -v curl >/dev/null 2>&1 || erro "curl não encontrado; ele é usado no teste de saúde final."
command -v npm >/dev/null 2>&1 || erro "npm não encontrado no PATH; sem ele não dá para recompilar o frontend."
[[ -x "$ROOT_DIR/backend/.venv/bin/python" ]] || erro "backend/.venv não encontrado; a instalação de produção está incompleta."
[[ -f "$ROOT_DIR/atualizar.sh" ]] || erro "atualizar.sh não encontrado ao lado deste script."

for service in "${SERVICES[@]}"; do
  if ! systemctl cat "$service" >/dev/null 2>&1; then
    erro "serviço $service não existe neste servidor; rode o instalador de produção primeiro."
  fi
done

SUDO=""
if [[ "$(id -u)" -ne 0 ]]; then
  command -v sudo >/dev/null 2>&1 || erro "sudo não encontrado e o usuário atual não é root; não consigo reiniciar os serviços."
  SUDO="sudo"
fi

# --- 1. Código, dependências e migrações (proteções do atualizar.sh) -------
echo "== Atualizando código, dependências e banco (main) =="
if ! bash "$ROOT_DIR/atualizar.sh"; then
  erro "a atualização de código/dependências/migrações falhou (veja a mensagem acima)."
fi

# A versão vinda do pull pode não trazer o bit executável dos atualizadores.
chmod +x "$ROOT_DIR/atualizar.sh" "$ROOT_DIR/atualizar-producao.sh" 2>/dev/null || true

# --- 2. Recompilar o frontend ----------------------------------------------
echo
echo "== Recompilando o frontend (NEXT_PUBLIC_API_URL=/api) =="
if ! (cd "$ROOT_DIR/frontend" && NEXT_PUBLIC_API_URL=/api npm run build); then
  erro "o build do frontend falhou (veja a mensagem acima)."
fi

# --- 3. Reiniciar os serviços ------------------------------------------------
echo
echo "== Reiniciando ${SERVICES[*]} =="
if ! $SUDO systemctl restart "${SERVICES[@]}"; then
  echo
  echo "ERRO: o restart dos serviços falhou. Veja o motivo com:"
  echo "  systemctl status ${SERVICES[*]}"
  echo "  journalctl -u bereia-backend -u bereia-frontend -n 50"
  exit 1
fi

# --- 4. Teste de saúde local --------------------------------------------------
echo
echo "== Testando a saúde local =="

aguardar() {
  # $1 = nome, $2 = URL; sucesso se responder (backend: 2xx; frontend: 2xx/3xx).
  local nome="$1" url="$2" tentativa codigo
  for tentativa in $(seq 1 30); do
    codigo="$(curl -s -o /dev/null -w '%{http_code}' --max-time 5 "$url" || true)"
    if [[ "$codigo" =~ ^[23] ]]; then
      echo "OK: $nome respondendo em $url (HTTP $codigo)."
      return 0
    fi
    sleep 2
  done
  echo "FALHOU: $nome não respondeu em $url depois de ~60s (último HTTP: ${codigo:-sem resposta})."
  return 1
}

FALHOU=0
aguardar "backend" "$BACKEND_URL/health" || FALHOU=1
aguardar "frontend" "$FRONTEND_URL/" || FALHOU=1

if [[ "$FALHOU" -ne 0 ]]; then
  echo
  echo "Os serviços foram reiniciados, mas algo não respondeu. Diagnóstico:"
  echo "  systemctl status ${SERVICES[*]}"
  echo "  journalctl -u bereia-backend -u bereia-frontend -n 50"
  exit 1
fi

echo
echo "Produção atualizada e no ar: código novo, banco migrado, frontend"
echo "recompilado, serviços reiniciados e saúde local confirmada."
