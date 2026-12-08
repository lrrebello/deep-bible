# Atualização 01 — mapas geográficos e comentários teológicos

Este pacote acrescenta uma primeira base funcional para:
- mapas bíblicos interativos (Leaflet + OpenStreetMap);
- catálogo demonstrativo das viagens missionárias de Paulo;
- comentários teológicos com identificação de fonte e distinção entre síntese e citação.

## Importante
Esta atualização é um módulo inicial e demonstrativo. Os dados das rotas são aproximados e não representam um traçado arqueológico comprovado. As sínteses teológicas de demonstração não são citações literais de autores históricos. O módulo ainda não grava comentários no PostgreSQL; isso será feito na etapa de persistência.

## 1. Faça uma cópia de segurança
No terminal:
```bash
cd ~/Projetos
cp -a biblia-em-profundidade biblia-em-profundidade-backup-antes-atualizacao-01
```

## 2. Extraia o ZIP
Extraia o conteúdo do ZIP. Ele cria a pasta `biblia-em-profundidade-atualizacao-01`.

## 3. Copie os arquivos
A partir da pasta onde o ZIP foi extraído:
```bash
cp -a biblia-em-profundidade-atualizacao-01/backend/. ~/Projetos/biblia-em-profundidade/backend/
cp -a biblia-em-profundidade-atualizacao-01/frontend/. ~/Projetos/biblia-em-profundidade/frontend/
```

Os arquivos `INTEGRACAO-MANUAL.md` e este README ficam na raiz da pasta extraída; consulte as instruções antes de executar.

## 4. Instale as dependências do mapa
```bash
cd ~/Projetos/biblia-em-profundidade/frontend
npm install leaflet react-leaflet
npm install -D @types/leaflet
```

## 5. Integração do backend
Abra `backend/app/main.py` e siga o trecho descrito em `INTEGRACAO-MANUAL.md`. Não substitua seu `main.py` inteiro: preserve a configuração que já está funcionando.

## 6. Integração do frontend
O componente do mapa e o componente de comentários ficam disponíveis em:
- `frontend/src/components/maps/bible-map.tsx`
- `frontend/src/components/study/theologian-commentaries.tsx`

Veja exemplos de uso em `INTEGRACAO-MANUAL.md`.

## 7. Execute
Terminal 1:
```bash
cd ~/Projetos/biblia-em-profundidade/backend
source .venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

Terminal 2:
```bash
cd ~/Projetos/biblia-em-profundidade/frontend
npm run dev
```

Abra `http://localhost:3000`. A documentação da API fica em `http://localhost:8001/docs`.
