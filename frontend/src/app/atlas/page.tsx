import { AppHeader } from "@/components/layout/app-header";
import { AtlasExplorer } from "@/components/maps/atlas-explorer";

export default function AtlasPage() {
  return (
    <main className="app-shell">
      <div className="ambient ambient-one" />
      <div className="ambient ambient-two" />
      <AppHeader />
      <AtlasExplorer />
      <footer>
        <span>✦ Bereia · Bíblia em Profundidade</span>
        <span>Dados de referência curados com fontes; reconstruções marcadas como aproximadas ou discutidas.</span>
      </footer>
    </main>
  );
}
