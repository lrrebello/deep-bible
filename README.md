# Bíblia em Profundidade

Aplicação web de estudo bíblico aprofundado, com frontend Next.js/React e API FastAPI.

## Funcionalidades

- Seleção de livros, capítulos, versículos e passagens bíblicas.
- Geração de estudos com provedores de IA configuráveis.
- Biblioteca compartilhada, busca, filtros e área de estudos pessoais.
- Fluxo editorial com rascunhos, revisões, pareceres, aprovação e publicação.
- Controle de acesso por papéis e permissões.
- Central de imagens com Google Gemini e Cloudflare Workers AI.
- Imagens vinculadas às cenas; somente imagens aprovadas de estudos publicados são entregues publicamente.
- Mapa mental, infográfico-resumo responsivo, linha do tempo histórica global compartilhada e mapa geográfico com indicação de incertezas.
- Linha do tempo centralizada com história bíblica e história da Igreja; cada estudo destaca marcos relacionados por livro e capítulo, preservando datas aproximadas e controvérsias cronológicas.
- Histórico de versões, anotações pessoais e trilha de auditoria.

## Requisitos

- Python 3.12+
- Node.js 20.9+
- npm
- PostgreSQL 16+

## Configuração inicial

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Crie `backend/.env` usando `backend/.env.example` como referência. Configure ao menos uma URL válida do PostgreSQL e uma chave secreta forte.

```env
DATABASE_URL=postgresql+psycopg://USUARIO:SENHA@localhost:5432/biblia_em_profundidade
SECRET_KEY=gere-uma-chave-aleatoria-longa-e-exclusiva
ACCESS_TOKEN_MINUTES=720
```

Aplique as migrações e inicie a API:

```bash
python -m app.scripts.apply_migrations
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

API: http://localhost:8001 · Documentação: http://localhost:8001/docs · Health: http://localhost:8001/health

### Frontend

Em outro terminal:

```bash
cd frontend
npm ci
npm run dev
```

Aplicação: http://localhost:3000

## Primeiro administrador

Crie sua conta pela tela de login. Com o backend ativo e o ambiente virtual ativado:

```bash
cd backend
source .venv/bin/activate
python -m app.scripts.promote_admin SEU_EMAIL
```

Substitua `SEU_EMAIL` pelo endereço usado no cadastro. O cadastro público não concede privilégios administrativos.

## Provedores de IA

Configure os provedores pelos painéis administrativos. As credenciais são criptografadas no banco de dados. Nunca coloque tokens ou chaves no Git, no frontend ou em arquivos versionados.

- Geração de texto: `/admin/ia`.

### Arquitetura de geração de estudos (metodologia 3.0)

A geração segue o desenho "os blocos antes da casa": (1) âncoras lendo o texto
integral da passagem (pergunta central, tese argumentável, estrutura, entidades,
decisões interpretativas e pontos discutidos); (2) seis blocos temáticos em
chamadas separadas — contexto histórico, análise literária, teologia, línguas
originais, tradições e aplicação — cada um só na sua dimensão, com afirmações
ancoradas em versículo, campo de discordância das âncoras e limites declarados;
(3) verificação adversarial por bloco, com o texto da passagem tentando derrubar
cada afirmação (mantém/qualifica/remove, com motivo); (4) validadores em código
puro — referências bíblicas contra o catálogo de 66 livros com contagem de
versículos por capítulo e portão de completude (tese igual ao resumo, pergunta
genérica ou síntese vazia regeneram uma vez e depois falham de forma visível,
nunca com fallback silencioso); (5) síntese final proibida de introduzir
afirmações novas, só costurando âncoras e blocos verificados. A falha de um
bloco não derruba os demais: o estudo nasce como rascunho com o bloco marcado
como incompleto em `generation_metadata`, que também registra proveniência por
bloco (estado, itens removidos/qualificados na verificação, discordâncias e
durações por etapa). O progresso por etapa é consultável durante a geração em
`GET /api/v1/studies/generate/progress/{token}` e exibido na tela de seleção.
 O provedor padrão recomendado é o Google Gemini (`gemini-3.5-flash`), escolhido após auditorias cegas de precisão; Groq e outros provedores compatíveis com OpenAI continuam configuráveis.
- Geração de imagens: `/admin/imagens`.
- Cloudflare Workers AI: Account ID e token com permissão Workers AI.
- Google Gemini: chave da API e modelo habilitado na conta.

## Imagens geradas e armazenamento

Os arquivos ficam localmente em `backend/storage/study-images/`, pasta ignorada pelo Git. O diretório não é exposto como conteúdo estático: a rota pública verifica se a imagem foi aprovada e se o estudo está publicado e compartilhado. A prévia de imagens pendentes/rejeitadas exige autenticação e autorização do autor ou da equipe editorial. Quem gerou uma imagem não pode aprová-la.

**Produção:** disco local é adequado para desenvolvimento em uma máquina, mas não garante persistência em ambientes efêmeros nem compartilhamento entre instâncias. Antes de escalar o deploy, migre para armazenamento de objetos persistente (por exemplo, Cloudflare R2), mantendo a verificação editorial no acesso.

## Atualizar uma instalação existente

Na raiz do repositório:

```bash
./atualizar.sh
```

O atualizador exige uma árvore Git sem alterações locais, usa somente atualização fast-forward, preserva imagens locais, atualiza dependências quando encontra os ambientes instalados e aplica as migrações. Não sobrescreve arquivos `.env` nem apaga imagens geradas.

## Manutenção de estudos (Central Editorial)

A tela `/admin/editorial` abre na fila **"Esperando você"** (estudos em revisão, com correções ou partes desatualizadas/falhas), com busca, filtros e a barra de partes aprovadas de cada estudo. Ao abrir um estudo: o núcleo (pergunta central, tese e estrutura) fica no topo; os seis blocos do estudo e os complementos (imagens, mapa, cenas, infográficos, linha do tempo e mapa mental) aparecem como cartões com estado próprio, ação contextual e proveniência recolhida; a publicação é uma lista de verificação em linguagem humana, com o motivo de cada bloqueio visível; o histórico fica recolhido no fim. Edição de campos, prévia completa e JSON avançado continuam disponíveis recolhidos.

Regras principais:

- Cada bloco pode ser gerado/regenerado individualmente (`POST /api/v1/editorial/studies/{id}/blocks/{block}/generate`), com verificação e validadores, sem refazer o estudo inteiro. Falha de um bloco não derruba os demais.
- Bloco regenerado em estudo publicado **não vai ao ar sozinho**: nasce como revisão nova fora do ar, aguardando revisão e republicação. A revisão publicada fica fixada (`shared_studies.published_revision_id`, migração `009`) e é ela que a biblioteca serve.
- A política editorial é de rigor proporcional ao alcance (pessoal / biblioteca compartilhada / público), registrada por estudo e informativa: não trava o fluxo de quem trabalha sozinho.
- A migração `009_revisao_publicada.sql` deve ser aplicada junto com o backend novo (o atualizador já aplica as migrações).

## Testes

Os testes do backend ficam em `backend/tests`. Com o ambiente virtual e banco de testes configurados:

```bash
cd backend
pytest
```

## Estrutura

- `backend/`: API, serviços de IA, autenticação, biblioteca e fluxo editorial.
- `database/`: SQL inicial e migrações versionadas.
- `frontend/`: aplicação Next.js, componentes, mapas e telas.

## Diretrizes editoriais

O conteúdo gerado é material de apoio e deve passar pelo fluxo de revisão antes da publicação. Diferencie texto bíblico, contexto histórico, interpretação teológica e aplicação pastoral. Identifique divergências entre tradições cristãs sem apresentar uma posição denominacional como consenso. Ilustrações geradas por IA são representações artísticas, não evidência histórica ou arqueológica.
