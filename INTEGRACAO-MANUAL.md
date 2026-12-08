# Integração manual — Atualização 01

## A. Backend — incluir os novos endpoints

Abra `backend/app/main.py`. Preserve tudo o que já existe. Acrescente os imports:
```python
from app.api.v1.geography import router as geography_router
from app.api.v1.commentaries import router as commentaries_router
```

Depois da criação do objeto `app = FastAPI(...)`, acrescente:
```python
app.include_router(geography_router, prefix="/api/v1")
app.include_router(commentaries_router, prefix="/api/v1")
```

Se o seu projeto já usa um prefixo ou agregador de routers, adapte os dois `include_router` ao padrão que já está funcionando. Não duplique prefixos.

Endpoints novos:
- `GET http://localhost:8001/api/v1/geography/routes`
- `GET http://localhost:8001/api/v1/geography/routes/paul-first-journey`
- `GET http://localhost:8001/api/v1/commentaries?passage=Romanos%209`

## B. Frontend — instalar o Leaflet
Na pasta `frontend`:
```bash
npm install leaflet react-leaflet
npm install -D @types/leaflet
```

## C. Usar o mapa em uma página ou componente
Exemplo:
```tsx
import { BibleMap } from "@/components/maps/bible-map";

export default function Page() {
  return (
    <main className="p-6">
      <h1 className="mb-4 text-2xl font-semibold">Primeira viagem missionária de Paulo</h1>
      <BibleMap journeyId="paul-first-journey" />
    </main>
  );
}
```

O componente busca os dados no backend. Se a variável `NEXT_PUBLIC_API_URL` não estiver definida, usa `http://localhost:8001`.

## D. Usar os comentários teológicos
Exemplo:
```tsx
import { TheologianCommentaries } from "@/components/study/theologian-commentaries";

export default function Page() {
  return <TheologianCommentaries passage="Romanos 9" />;
}
```

O componente deixa explícito se o conteúdo é uma síntese editorial ou uma citação. Os registros atuais são exemplos didáticos, não comentários históricos verificados.

## E. Configuração opcional
Crie/edite `frontend/.env.local`:
```env
NEXT_PUBLIC_API_URL=http://localhost:8001
```

## F. Sobre precisão geográfica
- As coordenadas indicam a localização moderna aproximada de cidades antigas.
- A linha entre cidades é uma visualização esquemática, não uma reconstrução exata das estradas antigas.
- O mapa deve mostrar avisos de incerteza quando a localização ou o percurso forem debatidos.
- O mapa base usa OpenStreetMap e mantém a atribuição exigida pelo provedor.
