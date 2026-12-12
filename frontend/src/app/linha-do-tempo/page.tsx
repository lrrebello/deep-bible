import { AppHeader } from "@/components/layout/app-header";
import { TimelineExplorer } from "@/components/timeline/timeline-explorer";

export default function TimelinePage() {
  return (
    <main className="app-shell">
      <div className="ambient ambient-one" />
      <div className="ambient ambient-two" />
      <AppHeader />
      <TimelineExplorer />
    </main>
  );
}
