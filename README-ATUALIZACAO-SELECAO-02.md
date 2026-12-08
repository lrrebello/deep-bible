# Atualização 02 — seleção de passagens bíblicas

Esta atualização acrescenta a primeira etapa de seleção de passagens ao projeto existente.

## O que foi incluído
- Catálogo dos 66 livros do cânon protestante, com ordem, testamento e quantidade de capítulos.
- API pública `GET /api/v1/bible/catalog`.
- Seleção de Antigo ou Novo Testamento, busca por livro, capítulo inicial/final e versículos inicial/final.
- Possibilidade de adicionar várias passagens, inclusive de livros diferentes.
- Salvamento local da seleção atual no navegador para integração com o fluxo de estudos na próxima etapa.
- Opção de catálogo "Somente referência": o sistema ainda não distribui o texto integral de uma tradução.

## Aplicação

1. Faça backup da pasta atual:
   ```bash
   cd ~/Projetos
   cp -a biblia-em-profundidade biblia-em-profundidade-backup-selecao-02
   ```
2. Extraia o ZIP baixado. Ele contém a pasta `biblia-em-profundidade`.
3. Copie/extraia o conteúdo por cima da pasta atual, mantendo seu `backend/.env` e `frontend/.env.local`.
4. No terminal do backend:
   ```bash
   cd ~/Projetos/biblia-em-profundidade/backend
   source .venv/bin/activate
   python -m app.scripts.apply_migrations
   ```
   A migração `002_catalogo_biblico.sql` é idempotente e não apaga os dados existentes.
5. Reinicie o backend:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
   ```
6. Em outro terminal, inicie/reinicie o frontend:
   ```bash
   cd ~/Projetos/biblia-em-profundidade/frontend
   npm run dev
   ```

Abra `http://localhost:3000` e procure a seção **Selecione sua passagem bíblica**.

## Limites desta etapa
- A seleção de referências já funciona, mas ainda não busca nem exibe o texto dos versículos.
- Os números de versículos são aceitos como referência, mas a validação exata depende da integração de uma fonte textual.
- A tradução permanece como "Somente referência" até integrarmos uma edição cujo uso e exibição estejam licenciados. Nenhum texto protegido foi incluído.
- A seleção é guardada no navegador atual (`localStorage`) e ainda não é vinculada à conta do usuário nem sincronizada entre dispositivos.

## Observação de validação
O backend foi verificado quanto à sintaxe Python e o catálogo contém os 66 livros. A instalação de dependências do frontend excedeu o tempo disponível neste ambiente; por isso, o build do Next.js não pôde ser concluído aqui. O `npm install`/`npm ci` não está incluído no ZIP.
