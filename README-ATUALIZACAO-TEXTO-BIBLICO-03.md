# Atualização 03 — texto bíblico

Esta atualização conecta a seleção de referências a uma fonte externa de traduções abertas.

## Traduções iniciais
- Bíblia Portuguesa Mundial (BPM): português brasileiro, declarada em domínio público pelo eBible.org; a própria fonte informa que a tradução está em revisão.
- Almeida 1911 (ALM1911): domínio público.
- Nova Versão de Acesso Livre (NVA): Creative Commons BY-SA 4.0; a atribuição da licença é exibida.

A ACF não foi incluída porque a Sociedade Bíblica Trinitariana permite, sem autorização específica, citações de até 1.100 versículos, desde que não formem um livro completo nem excedam metade da obra citada. O leitor do aplicativo precisa suportar capítulos completos e intervalos variados; por isso, será necessário pedir autorização antes de disponibilizar a ACF integralmente.

## Aplicação

1. Faça backup:
   ```bash
   cd ~/Projetos
   cp -a biblia-em-profundidade biblia-em-profundidade-backup-texto-03
   ```
2. Extraia o ZIP sobre a pasta atual. Não substitua `backend/.env` nem `frontend/.env.local`.
3. Rode a migração:
   ```bash
   cd ~/Projetos/biblia-em-profundidade/backend
   source .venv/bin/activate
   python -m app.scripts.apply_migrations
   ```
4. Reinicie o backend:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
   ```
5. Reinicie o frontend:
   ```bash
   cd ~/Projetos/biblia-em-profundidade/frontend
   npm run dev
   ```

## Teste
Na página inicial, adicione uma passagem e clique em **Carregar texto bíblico**. Teste Gênesis 1 e João 3:16–18. A API de texto requer conexão com a internet no computador que executa o backend.

## Fonte e atribuições
- API Midvash: https://api.midvash.com/pt-br — fornece os capítulos e os metadados de crédito/licença. A resposta `meta.copyright` é exibida junto ao texto.
- BPM/eBible.org: https://ebible.org/Scriptures/details.php?id=porbrbsl
- NVA: https://www.biblianva.com.br/
- ACF — termos de citação: https://biblias.com.br/direitos-autorais

## Limitações desta etapa
- O texto é buscado pela internet; ainda não há modo offline nem cópia integral local.
- A seleção é salva no navegador e ainda não é sincronizada com a conta.
- A integração exibe o texto, mas ainda não envia automaticamente a passagem para gerar um estudo com IA.
- A BPM é identificada pela fonte como rascunho em revisão; isso é indicado no catálogo.
