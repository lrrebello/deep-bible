import { AppHeader } from "@/components/layout/app-header";
import { JewishCalendarExplorer } from "@/components/calendar/jewish-calendar-explorer";
export default function JewishCalendarPage(){
  return <main className="app-shell"><div className="ambient ambient-one"/><div className="ambient ambient-two"/><AppHeader/><JewishCalendarExplorer/><footer><span>✦ Bereia · Bíblia em Profundidade</span><span>Dados de referência curados com fontes; festa posterior à Torá vem marcada como posterior.</span></footer></main>;
}
