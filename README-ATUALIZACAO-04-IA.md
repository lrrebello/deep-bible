# Atualização 04 — IA e geração inicial de estudos

## O que inclui
- Administração de provedores em `/admin/ia` (somente administrador geral).
- Chaves de API criptografadas no PostgreSQL; nunca são devolvidas ao frontend.
- Provedores OpenAI, Gemini via endpoint compatível com OpenAI e serviços compatíveis.
- Teste de conexão e seleção do provedor principal.
- Provedores ativos secundários podem atuar como fallback automático se o principal falhar.
- Endpoint de geração de estudos a partir dos textos bíblicos selecionados.
- Cache por passagem, tradução, escopo teológico e versão de prompt/metodologia.
- Bloqueio transacional por chave para evitar chamadas simultâneas duplicadas.
- Estudos novos ficam como rascunhos privados; não são publicados automaticamente.

## Instalação
1. Faça backup da pasta do projeto.
2. Extraia o ZIP sobre a pasta atual, sem substituir seus arquivos `.env`.
3. Execute `./APLICAR-ATUALIZACAO-04.sh` na raiz do projeto.
4. Reinicie o backend e o frontend.

A chave de criptografia dedicada `AI_ENCRYPTION_KEY` é opcional. Se não for definida, o backend deriva a chave de criptografia de `SECRET_KEY`. **Não altere `SECRET_KEY` depois de cadastrar chaves de provedores**, a menos que planeje migrar/recriptografar os segredos. Para produção, prefira definir uma `AI_ENCRYPTION_KEY` própria, longa e exclusiva, antes de cadastrar os provedores.

## Configurar IA
1. Entre com uma conta Administrador geral.
2. Acesse `/admin/ia`.
3. Escolha o provedor, informe URL base (HTTPS), modelo e chave de API.
4. Marque ativo e principal, salve e teste a conexão.
5. Volte à seleção bíblica, carregue o texto e clique em **Gerar estudo aprofundado**.

A geração exige login. Os usuários comuns podem solicitar estudos, mas apenas o administrador geral configura provedores. O primeiro estudo é guardado como rascunho privado e aguarda revisão editorial.

## Limitações desta primeira versão
- O adaptador usa a API de chat compatível com OpenAI. Para Gemini, use a URL de compatibilidade oficial do Google. Para modelos Meta Llama, use um provedor de hospedagem que ofereça endpoint compatível. A Meta AI do WhatsApp não é uma API diretamente conectável.
- O estudo gerado é estruturado e salvo, mas a integração com mapas mentais, linha do tempo, mapas geográficos e fila editorial será feita em etapas posteriores.
- Não envie conteúdo bíblico cuja licença não permita esse uso.
