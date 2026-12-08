# Bíblia em Profundidade

Aplicação web de estudo bíblico visual, com backend FastAPI e frontend Next.js.

## O que já existe
- Interface responsiva com imagens e identidade visual editorial.
- Estudo demonstrativo de Gênesis 1–3.
- Mapa mental interativo (React Flow).
- Visão em infográfico e linha do tempo.
- Mapa geográfico interativo (Leaflet/OpenStreetMap) e rota demonstrativa da primeira viagem missionária de Paulo.
- Perspectivas teológicas demonstrativas, com política de procedência editorial.
- API FastAPI com documentação automática.

## Nova base de biblioteca, contas e revisão editorial
Esta atualização acrescenta a fundação do backend para:
- Cadastro e autenticação de usuários por token.
- Papéis: usuário, colaborador, revisor, administrador editorial e administrador geral.
- Permissões separadas dos papéis (controle RBAC).
- Especialidades de revisão: línguas bíblicas, contexto histórico, teologia sistemática, história da Igreja e estudos bíblicos.
- Biblioteca de estudos compartilhados, com chave de reutilização calculada no servidor.
- Versões imutáveis do conteúdo, pareceres de revisão, fila editorial e publicação controlada.
- Sugestões de correção, notas privadas por usuário e trilha de auditoria.
- Estrutura de catálogo para traduções, livros, capítulos e versículos.

**Regra editorial:** um estudo gerado ou criado começa como rascunho privado. Só pode ser publicado depois de parecer aprovado por revisor autorizado e ação de publicação por alguém com permissão editorial. O cadastro público recebe somente o papel básico. Papéis privilegiados são atribuídos por administrador.

## Telas de conta e administração (atualização)
- A tela `/login` permite entrar e criar uma conta.
- A tela `/admin` consulta usuários e permite atribuir ou retirar papéis, conforme as permissões da conta conectada.
- A API continua validando cada ação no backend; esconder ou abrir a tela no navegador não concede privilégios.
- O painel de administração de usuários exige o papel/permissão administrativa. Para criar o primeiro administrador geral, siga o procedimento local abaixo.

## Limites desta etapa
- A geração por IA ainda não está conectada.
- A administração nesta etapa cobre consulta de contas e atribuição/remoção de papéis. Não inclui ainda bloqueio de contas, recuperação de senha, verificação de e-mail ou gestão completa de especialidades.
- O catálogo de livros, traduções e versículos está preparado no banco, mas ainda não foi preenchido com o texto bíblico. A inclusão dependerá de fonte e licença adequadas.
- A autenticação é uma primeira versão para desenvolvimento. Antes de disponibilizar o serviço publicamente, será necessário configurar uma chave secreta forte, HTTPS, verificação de e-mail, recuperação de senha, limitação de tentativas e política de privacidade.
- O estudo de Gênesis, a cronologia, as coordenadas e os comentários exibidos na interface continuam sendo dados demonstrativos, não uma conclusão exegética definitiva nem citações históricas verificadas.

## Requisitos
- Python 3.12+
- Node.js 20.9+
- npm
- PostgreSQL 16+

## Backend
```bash
cd ~/Projetos/biblia-em-profundidade/backend
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

API: http://localhost:8001  
Documentação: http://localhost:8001/docs  
Verificação: http://localhost:8001/health

## Banco de dados
Configure `backend/.env` com a conexão PostgreSQL. Exemplo:

```env
DATABASE_URL=postgresql+psycopg://USUARIO:SENHA@localhost:5432/biblia_em_profundidade
SECRET_KEY=coloque-uma-chave-aleatoria-longa-aqui
ACCESS_TOKEN_MINUTES=720
```

A atualização instala a migração `database/migrations/001_biblioteca_e_permissoes.sql`. Para executá-la manualmente:

```bash
cd ~/Projetos/biblia-em-profundidade/backend
source .venv/bin/activate
python -m app.scripts.apply_migrations
```

O instalador tenta criar o banco `biblia_em_profundidade` automaticamente caso ele ainda não exista, desde que o usuário PostgreSQL configurado tenha permissão para criar bancos. Se não tiver, crie o banco com uma conta administradora e execute novamente a migração. Não execute o antigo `database/init.sql` como substituto desta migração.

### Criar o primeiro administrador geral
1. Inicie o backend e abra `http://localhost:8001/docs`.
2. Cadastre sua conta em `POST /api/v1/auth/register`.
3. No terminal, execute:

```bash
cd ~/Projetos/biblia-em-profundidade/backend
source .venv/bin/activate
python -m app.scripts.promote_admin SEU_EMAIL
```

Substitua `SEU_EMAIL` pelo endereço usado no cadastro. Esse comando local atribui o papel `superadmin`; o cadastro público nunca concede esse papel.

## Frontend
Em outro terminal:

```bash
cd ~/Projetos/biblia-em-profundidade/frontend
npm run dev
```

Aplicação: http://localhost:3000  
Login/cadastro: http://localhost:3000/login  
Painel administrativo: http://localhost:3000/admin

## Endpoints novos (prefixo `/api/v1`)
- `POST /auth/register`, `POST /auth/login`, `GET /auth/me`
- `GET /library/studies`, `GET /library/studies/{id}`, `POST /library/studies/lookup`
- `POST /library/studies` (rascunho; exige permissão)
- `POST /library/studies/{id}/submit`, `/review`, `/publish`
- `POST /library/studies/{id}/suggestions`, `GET /library/my-notes`, `POST /library/studies/{id}/notes`
- `GET /admin/users`, `/roles`, `/specialties`, `/review-queue`, `/suggestions`
- `POST /admin/users/{id}/roles`, `POST /admin/users/{id}/specialties`
- `DELETE /admin/users/{id}/roles/{role}`, `DELETE /admin/users/{id}/specialties/{specialty}`

As rotas protegidas exigem `Authorization: Bearer <token>`. Consulte `/docs` para os formatos de entrada e saída.

## Estrutura principal
```text
biblia-em-profundidade/
├── backend/
│   └── app/
│       ├── api/v1/
│       ├── core/
│       ├── db/
│       ├── schemas/
│       └── scripts/
├── frontend/
└── database/
    └── migrations/
```

## Próximas etapas
1. Completar a gestão de contas (ativação/desativação, especialidades e recuperação de acesso).
2. Implementar a seleção de traduções e passagens bíblicas.
3. Popular o catálogo bíblico com uma fonte licenciada.
4. Integrar a geração por IA, reutilização de estudos e fila de geração para evitar chamadas duplicadas.
5. Evoluir os mapas e os recursos de estudo.
