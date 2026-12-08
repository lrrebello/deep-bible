# Módulo inicial de mapas bíblicos

Este pacote adiciona um primeiro componente geográfico ao projeto existente, sem substituir os arquivos que já estão funcionando.

## 1. Copiar os arquivos

Na raiz do projeto `~/Projetos/biblia-em-profundidade`, copie a pasta `frontend/src/components/maps` deste pacote para:

`~/Projetos/biblia-em-profundidade/frontend/src/components/maps/`

## 2. Instalar as dependências

No terminal:

```bash
cd ~/Projetos/biblia-em-profundidade/frontend
npm install leaflet react-leaflet
npm install -D @types/leaflet
```

## 3. Importar o CSS do Leaflet

Abra:

`frontend/src/app/globals.css`

Adicione no início do arquivo:

```css
@import "leaflet/dist/leaflet.css";
```

Se o arquivo já tiver uma ordem específica de imports do Tailwind, mantenha os imports existentes e coloque o import do Leaflet junto dos demais imports, antes das regras CSS.

## 4. Criar uma página de teste

Crie:

`frontend/src/app/mapa-teste/page.tsx`

Com este conteúdo:

```tsx
import dynamic from "next/dynamic";
import { paulFirstJourney } from "@/components/maps/paul-first-journey";

const BiblicalMap = dynamic(
  () => import("@/components/maps/BiblicalMap"),
  { ssr: false, loading: () => <p>Carregando mapa...</p> },
);

export default function MapaTestePage() {
  return (
    <main className="mx-auto max-w-6xl space-y-6 p-6">
      <BiblicalMap route={paulFirstJourney} />
    </main>
  );
}
```

## 5. Executar

Em um terminal:

```bash
cd ~/Projetos/biblia-em-profundidade/frontend
npm run dev
```

Abra `http://localhost:3000/mapa-teste`.

## Observações importantes

- O conjunto de dados é uma demonstração inicial da primeira viagem missionária (Atos 13–14), não uma reconstrução acadêmica definitiva.
- Algumas localizações antigas são aproximadas ou discutidas. O tipo `certainty` permite indicar isso na interface.
- O mapa usa os tiles públicos do OpenStreetMap para desenvolvimento e testes. Antes de publicar a aplicação, escolha um provedor de mapas adequado ao volume de acessos e cumpra os termos de uso e atribuição desse provedor. Não use o servidor público padrão do OpenStreetMap como infraestrutura ilimitada de produção.
- O próximo passo natural é alimentar os mapas com dados estruturados por passagem, período histórico, evento, local e fonte bibliográfica, em vez de deixar as rotas fixas no código.
