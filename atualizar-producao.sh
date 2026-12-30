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

# Sem chmod nos atualizadores: +x em script versionado vira alteração
# local e trava o próximo pull que tocar nesses arquivos. O comando
# documentado é `bash atualizar-producao.sh`, que não precisa do bit.

# --- 2. Recompilar o frontend ----------------------------------------------
echo
echo "== Recompilando o frontend (NEXT_PUBLIC_API_URL=/api) =="
# Guardar os arquivos com hash do build anterior: aparelho com HTML velho
# em cache (iPad/iPhone) pede o CSS/JS antigo depois do update e, sem
# eles, fica sem estilo. Depois do build, os que faltarem voltam para
# .next/static (nome com hash, sem conflito) e são podados com o tempo.
STATIC_DIR="$ROOT_DIR/frontend/.next/static"
STATIC_STASH=""
if [[ -d "$STATIC_DIR" ]]; then
  STATIC_STASH="$(mktemp -d)"
  cp -a "$STATIC_DIR/." "$STATIC_STASH/" 2>/dev/null || STATIC_STASH=""
fi
if ! (cd "$ROOT_DIR/frontend" && NEXT_PUBLIC_API_URL=/api npm run build); then
  [[ -n "$STATIC_STASH" ]] && rm -rf "$STATIC_STASH"
  erro "o build do frontend falhou (veja a mensagem acima)."
fi
if [[ -n "$STATIC_STASH" && -d "$STATIC_STASH" ]]; then
  find "$STATIC_STASH" -type f -mtime +14 -delete 2>/dev/null || true
  mkdir -p "$STATIC_DIR"
  cp -a -n "$STATIC_STASH/." "$STATIC_DIR/" 2>/dev/null || true
  rm -rf "$STATIC_STASH"
  echo "Arquivos do build anterior preservados para aparelhos com cache velho."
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

# Saúde de verdade: o CSS que o HTML atual referencia precisa responder.
# HTML 200 com CSS 404 é a página sem estilo que o usuário vê no iPad.
if [[ "$FALHOU" -eq 0 ]]; then
  CSS_PATH="$(curl -s --max-time 10 "$FRONTEND_URL/" | grep -o '/_next/static/[^"]*\.css' | head -n 1 || true)"
  if [[ -n "$CSS_PATH" ]]; then
    CSS_CODIGO="$(curl -s -o /dev/null -w '%{http_code}' --max-time 10 "$FRONTEND_URL$CSS_PATH" || true)"
    if [[ "$CSS_CODIGO" == "200" ]]; then
      echo "OK: CSS do build atual respondendo ($CSS_PATH)."
    else
      echo "FALHOU: CSS referenciado pelo HTML retornou HTTP ${CSS_CODIGO:-sem resposta} ($CSS_PATH)."
      FALHOU=1
    fi
  else
    echo "AVISO: não achei CSS no HTML inicial para conferir."
  fi
fi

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
