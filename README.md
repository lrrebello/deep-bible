# Bereia — Bíblia em Profundidade

Aplicação web de estudo bíblico aprofundado, no método dos bereanos de Atos 17,11: receber com prontidão e examinar as Escrituras para conferir se as coisas são mesmo assim., com frontend Next.js/React e API FastAPI.

## Funcionalidades

- Página inicial do Bereia, biblioteca pública, linha do tempo e atlas das épocas em página própria.
- Instalável como aplicativo (PWA): manifest, ícone próprio e tela cheia ao adicionar à tela inicial. Os PNGs do ícone são gerados no build por `frontend/scripts/gerar-icones.mjs` a partir de `frontend/public/icon.svg`.

- Seleção de livros, capítulos, versículos e passagens bíblicas.
- Geração de estudos com provedores de IA configuráveis.
- Biblioteca compartilhada, busca, filtros e área de estudos pessoais.
- Fluxo editorial com rascunhos, revisões, pareceres, aprovação e publicação.
- Controle de acesso por papéis e permissões.
- Central de imagens com Google Gemini e Cloudflare Workers AI.
- Imagens vinculadas às cenas; somente imagens aprovadas de estudos publicados são entregues publicamente.
- Infográfico ilustrado e infográfico-resumo responsivo, linha do tempo histórica global compartilhada e mapa geográfico com indicação de incertezas.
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

Crie `backend/.env` usando `backend/.env.example` como referência. Configure ao menos uma URL válida do PostgreSQL e uma chave secreta forte — sem `DATABASE_URL` e `SECRET_KEY` válidas (mínimo 32 caracteres, nunca o valor de exemplo), a API recusa subir com erro claro.

```env
DATABASE_URL=postgresql+psycopg://USUARIO:SENHA@localhost:5432/biblia_em_profundidade
# Gere com: python3 -c "import secrets; print(secrets.token_urlsafe(48))"
SECRET_KEY=
ACCESS_TOKEN_MINUTES=720
```

Segurança da configuração:

- **CORS fechado por padrão**: só `FRONTEND_ORIGIN` e localhost acessam a API. Domínio de produção entra em `CORS_ORIGINS` (origens separadas por vírgula). Acesso pelo IP da rede local (celular em casa) só com `CORS_ALLOW_LAN=true`.
- **Rate limit de autenticação**: login bloqueia temporariamente após 5 senhas erradas em 15 minutos (por IP+e-mail, resposta 429); cadastro tem limite por IP. Contador em memória, pensado para instância única.
- **Recuperação de senha**: link de uso único com validade, guardado só como hash; redefinir invalida as sessões antigas. Sem SMTP, o administrador gera o link em Administração e entrega à pessoa; com `SMTP_HOST`/`SMTP_FROM` (e demais `SMTP_*`) no `backend/.env`, “esqueci minha senha” envia por e-mail com resposta neutra. Ninguém precisa mexer no banco.
- **Data de nascimento opcional** no cadastro/perfil serve só para a biblioteca abrir filtrada na faixa da idade (infantil até 11 anos, jovem de 12 a 18, adulto a partir de 19), sem impedir ver as outras faixas; sem data, a biblioteca mostra tudo.
- **Trocar a `SECRET_KEY`** invalida os logins atuais e, se `AI_ENCRYPTION_KEY` estiver vazia, as chaves de IA cadastradas (criptografadas com ela) deixam de ser lidas: copie antes a chave antiga para `AI_ENCRYPTION_KEY` ou recadastre os provedores depois.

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
A geração principal roda como job em segundo plano no servidor (mesmo padrão
da Central Editorial): a requisição responde na hora, o estudo é salvo no
banco independente do cliente e sair da página não perde o estudo nem a cota;
ao voltar, a tela retoma o acompanhamento pelo token. Repetir o disparo com o
mesmo token não gera de novo. Só **uma geração pesada roda por vez** no
servidor (geração principal e Central Editorial disputam a mesma cota diária
do provedor): quem tenta gerar enquanto outra geração está em andamento
recebe mensagem clara com quem está gerando e não consome cota; se a geração
em andamento morrer sem sinal de vida, a trava libera sozinha.
 O provedor padrão recomendado é o Google Gemini (`gemini-3.5-flash`), escolhido após auditorias cegas de precisão; Groq e outros provedores compatíveis com OpenAI continuam configuráveis.
- Geração de imagens: `/admin/imagens`.
- Cloudflare Workers AI: Account ID e token com permissão Workers AI.
- Google Gemini: chave da API e modelo habilitado na conta.

## Traduções modernas (API.Bible)

Além das traduções de domínio público locais (BPM, Almeida 1911, NVA), o sistema
busca traduções modernas licenciadas na [API.Bible](https://api.bible):
**NVT, ARA e NAA** (licença padrão) e **BLT e ONBV** (acesso aberto). A **NVI**
está cadastrada como aguardando licença especial da Biblica e fica inativa até
a licença sair. O plano gratuito é para uso **não comercial**, com 5.000
chamadas/mês e até 3 traduções licenciadas escolhidas na conta; o texto fica em
cache local renovado a cada 14 dias (os termos exigem renovação em no máximo
30 dias), sempre com a atribuição da editora exibida junto ao texto, e nunca é
usado para treinar IA.

Passo a passo para o administrador:

1. Crie a conta gratuita em <https://api.bible> e declare o uso não comercial
   (e o uso de IA para gerar estudos sobre o trecho, sem treinar modelo com ele).
2. No painel da API.Bible, escolha as 3 traduções licenciadas (recomendado:
   **NVT, ARA e NAA**). BLT e ONBV são abertas e não consomem a escolha.
3. Copie a chave de API do painel.
4. No Bereia, abra **Admin → Inteligência artificial**, seção
   "Traduções modernas (API.Bible)", cole a chave, marque ativo, salve e
   clique em "Testar conexão". A chave fica cifrada no banco, como as dos
   provedores de IA, e nunca volta ao navegador.
5. As traduções passam a aparecer no seletor de passagem. A **ARA é a tradução
   principal/padrão** na criação de estudo e na leitura; sem chave cadastrada
   ou ativa, o padrão cai automaticamente para a BPM local, sem esconder as
   demais opções. Escolher manualmente uma tradução da API.Bible sem chave
   mostra um aviso claro, e as de domínio público continuam normais.

No estudo, o bloco recolhível **“Ler a passagem”**, entre o título e o
infográfico, mostra o texto base na tradução do estudo: passagem curta
nasce aberta, capítulo longo nasce fechado e só busca o texto ao abrir.
O texto **não fica gravado no estudo** — só a referência estruturada
(livro, capítulo, versículos, tradução); ao abrir, o sistema busca na
hora pela API.Bible (cache e atribuição) ou na base local de domínio
público. Intervalo muito longo, como um livro inteiro, mostra capítulos
para ler um por vez, sem virar parede de texto. Estudo importado por JSON
grava a passagem estruturada na importação (campos do prompt padrão ou
parser do rótulo, ex.: “João 18–21”).

## Imagens geradas e armazenamento

Os arquivos ficam localmente em `backend/storage/study-images/`, pasta ignorada pelo Git. O diretório não é exposto como conteúdo estático: a rota pública verifica se a imagem foi aprovada e se o estudo está publicado e compartilhado. A prévia de imagens pendentes/rejeitadas exige autenticação e autorização do autor ou da equipe editorial. Quem gerou uma imagem não pode aprová-la.

**Produção:** disco local é adequado para desenvolvimento em uma máquina, mas não garante persistência em ambientes efêmeros nem compartilhamento entre instâncias. Antes de escalar o deploy, migre para armazenamento de objetos persistente (por exemplo, Cloudflare R2), mantendo a verificação editorial no acesso.

## Atualizar uma instalação existente

Na raiz do repositório:

```bash
bash atualizar.sh
```

Esse é o caminho garantido: funciona mesmo se o arquivo tiver perdido a permissão de execução ("Permissão negada" ao rodar `./atualizar.sh`), e o próprio script devolve o `+x` a si mesmo, então da próxima vez `./atualizar.sh` também funciona. Mudança só de permissão do atualizador não bloqueia a atualização.

O atualizador exige uma árvore Git sem alterações locais de conteúdo, usa somente atualização fast-forward, preserva imagens locais, atualiza dependências quando encontra os ambientes instalados e aplica as migrações. Não sobrescreve arquivos `.env` nem apaga imagens geradas. Ele **não** recompila o frontend nem reinicia serviços — numa base de teste isso é de propósito.

### Produção (Bereia): um comando só

No servidor de produção (`/opt/bereia`, branch `main`, serviços systemd `bereia-backend` e `bereia-frontend` atrás do Caddy):

```bash
cd /opt/bereia
bash atualizar-producao.sh
```

Ele faz tudo de uma vez, nesta ordem: puxa a `main` reaproveitando as proteções do `atualizar.sh` (alterações locais bloqueiam, dados preservados, dependências do backend, migrações, dependências do frontend), recompila o frontend com `NEXT_PUBLIC_API_URL=/api`, reinicia os dois serviços e testa a saúde local (backend em `127.0.0.1:8001/health` e frontend em `127.0.0.1:3000`). Parada segura: se o pull, as migrações ou o build falharem, ele para **antes** de reiniciar e os serviços seguem na versão anterior; se algo não responder depois do restart, ele aponta os comandos de diagnóstico (`systemctl status`, `journalctl`).

## Manutenção de estudos (Central Editorial)

A tela `/admin/editorial` abre na fila **"Esperando você"** (estudos em revisão, com correções ou partes desatualizadas/falhas), com busca, filtros e a barra de partes aprovadas de cada estudo. Ao abrir um estudo: o núcleo (pergunta central, tese e estrutura) fica no topo; os seis blocos do estudo e os complementos (imagens, mapa, cenas, infográficos e linha do tempo) aparecem como cartões com estado próprio, ação contextual e proveniência recolhida; a publicação é uma lista de verificação em linguagem humana, com o motivo de cada bloqueio visível; o histórico fica recolhido no fim. Edição de campos, prévia completa e JSON avançado continuam disponíveis recolhidos.

Regras principais:

- Cada bloco pode ser gerado/regenerado individualmente (`POST /api/v1/editorial/studies/{id}/blocks/{block}/generate`), com verificação e validadores, sem refazer o estudo inteiro. Falha de um bloco não derruba os demais.
- Bloco regenerado em estudo publicado **não vai ao ar sozinho**: nasce como revisão nova fora do ar, aguardando revisão e republicação. A revisão publicada fica fixada (`shared_studies.published_revision_id`, migração `009`) e é ela que a biblioteca serve.
- A política editorial é de rigor proporcional ao alcance (pessoal / biblioteca compartilhada / público), registrada por estudo e informativa: não trava o fluxo de quem trabalha sozinho.
- A migração `009_revisao_publicada.sql` deve ser aplicada junto com o backend novo (o atualizador já aplica as migrações).
- **Gerações em segundo plano com progresso**: completar campos ausentes e gerar/regenerar parte rodam como job no backend (`progress_token`); a tela só dispara e acompanha por etapas em texto humano, com tempo decorrido. Fechar ou recarregar a tela não mata a geração — ao voltar, o acompanhamento é retomado. Isso evita o erro de conexão ("Load failed") de requisição longa aberta, comum no celular.

- **Importar estudo por JSON**: na fila da Central Editorial, o botão **"Importar estudo (JSON)"** aceita arquivo `.json` ou conteúdo colado, no mesmo esquema do conteúdo de um estudo gerado. O sistema valida o esquema e, se faltar campo ou houver tipo errado, explica em linguagem humana sem criar nada. Estudo importado nasce sempre como **rascunho privado aguardando revisão editorial** (nunca publica direto), com a proveniência registrada como importado (`POST /api/v1/editorial/studies/import-json`, permissão `studies.manage`). O JSON pode trazer um pacote opcional: `map_proposal` (lugares com referência e confiança; coordenada só com identificação consensual declarada, nunca inventada) e `image_proposals` (imagens PNG/JPEG/WebP embutidas em base64 em quantidade proporcional à passagem, sem número fixo por estudo; o teto técnico do pacote é de 6 imagens embutidas, até 1,5 MB cada e 6 MB no total, ligadas às cenas por `scene_index`, com `-1` para a cena central do infográfico quando ela fizer sentido; imagem por URL é recusada, e cenas além do teto sobem pelo upload manual). Mapa e imagens entram como **propostas pendentes** em `study_maps`/`study_images`, para aprovação separada na Central Editorial — o base64 não fica salvo no conteúdo da revisão. JSON sem esses campos importa como antes.

## Mapas (atlas desenhado, estudo e épocas)

No atlas por épocas, o botão "Planta de Jerusalém nesta época" desenha a
cidade como nos mapas das Bíblias de estudo: muralhas e bairros esquemáticos
sobre as coordenadas reais, marcos com selo de confiança e áreas discutidas
como área provável, em quatro épocas (Davi/Salomão, reis de Judá/Ezequias,
Segundo Templo antes de Herodes e Herodes/século I). Reconstrução aproximada
baseada em arqueologia publicada e em Josefo, com fontes na legenda; dados em
`frontend/src/components/maps/city-plans.ts`, extensível a outras cidades.

Os mapas novos têm visual de atlas e rigor de estudo: o lugar antigo **não** é marcado sobre o mapa moderno de ruas.

- **Base de atlas desenhada e única** (`frontend/src/components/maps/atlas-base.tsx`): terra/mar em tons de pergaminho, costa simplificada do Mediterrâneo oriental ao golfo Pérsico, rios (Nilo, Jordão, Orontes, Eufrates, Tigre), mar da Galileia, mar Morto, relevo/desertos/planícies como manchas translúcidas e nomes antigos. É a mesma base no mapa do estudo, no atlas por épocas e no modo edição — não há uma segunda base para manter. No mapa do estudo ela entra em modo narrativo (nomes de região/rio por faixa de zoom e relevo ligável); no atlas por épocas, só nomes físicos perenes, porque nome político na base seria anacronismo e quem nomeia territórios é a camada da época. Costa e relevo são esquemáticos: situam a narrativa, não afirmam fronteira nem costa exata.
- **Mapa narrativo do estudo**: etapas numeradas na ordem do texto (`visit_order`), lista clicável, anterior/seguinte, painel do lugar (versículo/referência, nota, confiança, base da identificação e fontes) e distância/tempo a pé entre etapas (estimativa em linha reta quando o dado não traz o valor; deslocamento grande é nomeado como salto de região). A linha tracejada liga as etapas na ordem dos acontecimentos — não é estrada.
- **Atlas por épocas na linha do tempo** (`backend/app/services/geography/eras.py`, `GET /api/v1/geography/atlas/eras` e `/{id}`): cada época da linha do tempo pode ter mapa próprio com territórios, cidades e rotas, sincronizado com a linha do tempo (clicar no mapa foca a época e vice-versa). Cidades e coordenadas vêm somente do catálogo geográfico editorial; lugar sem identificação resolvida aparece sem coordenada inventada.
- **Incerteza honesta**: só localização bem estabelecida (`high`) ganha pino firme. Aproximada (`approximate`) ou debatida (`disputed`) é **área provável** sombreada e tracejada, nunca ponto exato; simbólica (`symbolic`) é marcador de região. Fronteira de território é reconstrução aproximada (polígono translúcido, borda tracejada, rótulo "aproximado"), rota antiga é esquemática e nota de incerteza/fontes ficam visíveis.
- **Fundo contínuo de relevo (tiles)**: um único mapa que aproxima do regional até a cidade sem borrar — camada de tiles do **Esri World Shaded Relief** (`server.arcgisonline.com`, serviço público sem chave) por baixo de tudo, com véu sépia/pergaminho via CSS para ler como atlas — o véu afrouxa e o contraste sobe conforme o zoom aproxima, e uma camada **Esri World Hillshade** multiplicada (opacidade 0,15 no regional → 0,45 na cidade) desenha a sombra das colinas e vales sob a planta esquemática, para o terreno não lavar no zoom fechado. A base vetorial desenhada fica por cima no zoom regional (translúcida, costa/rios/nomes antigos) e some no zoom de cidade (≥ 11), onde a planta esquemática da época desenha sobre o relevo. O serviço tem zoom nativo até 13 (relevo SRTM de ~90 m fora dos EUA; está em suporte maduro, sem atualização) — além disso o tile é ampliado, o que em relevo sombreado não vira borrão de texto/rua. **Termos/atribuição**: o uso exige atribuição visível e ela não pode ser removida — o mapa mostra "Relevo: Esri World Shaded Relief · Esri World Hillshade · Powered by Esri · dados USGS (GTOPO30, SRTM, NED) e demais fontes do hillshade" no controle de atribuição. **Fallback sem internet**: se nenhum tile carregar, o mapa cai para as imagens locais recortadas de antes sobre a base vetorial opaca; `python3 scripts/fetch_atlas_base.py` gera esses recortes em `frontend/public/maps/` — visão larga Natural Earth II (domínio público) e relevo detalhado do Levante e de Jerusalém/Judeia. Sem tiles e sem os arquivos, a base desenhada cobre sozinha.
- **Camada "hoje" opcional**: tiles modernos do OpenStreetMap, **desligados por padrão**, só para comparação então/hoje sobre a base antiga.
- **Edição e aprovação**: na Central Editorial, o painel de edição arrasta o pino/área e ajusta nome e confiança. Salvar chama `PATCH /api/v1/admin/images/maps/{map_id}/locations/{location_id}` (permissão `studies.review`, confiança no vocabulário acima e coordenadas dentro da área plausível do mundo bíblico) e cria uma **nova proposta de mapa pendente**, com a correção registrada na proveniência (`manual_corrections`) e na auditoria. O mapa aprovado/publicado não é tocado: em estudo publicado a proposta nasce numa revisão de trabalho fora do ar, a revisão publicada continua fixada e, mesmo depois da aprovação separada (outra pessoa; quem corrigiu não aprova a própria proposta), ela só entra no ar na republicação.

## Infográfico do estudo (texto sobreposto, nunca na imagem)

Na aba **Infográfico** do estudo há o modelo ilustrado em prancha única, no espírito do infográfico de capítulo que originou o projeto: Onde estamos, Dados importantes, Propósito, Personagens, Resumo, etapas numeradas, Temas, Lições, Versículos-chave e Para refletir.

- **A IA não escreve na imagem**: ilustrações e fundos são sem texto (o briefing das cenas e a direção de arte proíbem texto, letras e marcas d'água); todo o texto é texto de verdade sobreposto pelo sistema nos quadros — selecionável, legível e com referências exatas.
- **Layout pôster**: cena central em aquarela com título enorme sobreposto e faixa dourada, quadros laterais com bordas coloridas, faixa de até 9 etapas com vinheta ilustrada por etapa, rodapé com temas (ícone por tema), lições, versículos-chave e Para refletir, e faixa final com versículo.
- **Cena própria do infográfico**: a cena central é gerável e aprovável separadamente no centro de imagens (Central Editorial → Imagens → "Gerar cena do infográfico"), com composição panorâmica pensada para a prancha (céu amplo na metade superior para o título sobreposto); a imagem principal do estudo entra só como reserva, e sem imagem aprovada o fundo é decorativo em SVG — nunca quadro quebrado. Aprovação separada do gerador e só imagem aprovada de estudo publicado aparece publicamente, como nas demais imagens.
- **Direção de arte das imagens**: por público — adulto em aquarela rica e detalhada, cena bíblica reverente e proporções naturais; jovem em anime japonês shounen épico contemporâneo, composição cinematográfica panorâmica, iluminação dramática e emoção no rosto, sem violência gráfica nem sexualização; criança em ilustração contemporânea de livro infantil, sem visual retrô anos 1970/80. Em todos, nenhum texto, letra ou número na imagem.
- **Fonte do texto**: conteúdo já verificado do estudo (resumo, estrutura, personagens, temas, reflexões, referências). Se o estudo não tiver um campo, o quadro declara isso ("Não informado neste estudo") em vez de inventar; gerar o infográfico na Central Editorial é opcional e só reorganiza o conteúdo existente.
- **Cabe nos quadros**: textos longos são cortados com elegância e ganham "ver mais/ver menos" na tela; no celular os quadros empilham.
- **Exportação**: botão "Exportar / salvar em PDF" imprime a prancha em paisagem (A3) com as cores.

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
