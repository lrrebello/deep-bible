import { AppHeader } from "@/components/layout/app-header";
import { GenealogyExplorer } from "@/components/genealogy/genealogy-explorer";
export default function GenealogyPage(){
  return <main className="app-shell"><div className="ambient ambient-one"/><div className="ambient ambient-two"/><AppHeader/><GenealogyExplorer/><footer><span>✦ Bereia · Bíblia em Profundidade</span><span>Dados de referência curados com fontes; a árvore cresce por época, junto com a história.</span></footer></main>;
}
