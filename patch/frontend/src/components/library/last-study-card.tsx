"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { readLastStudy, type LastStudy } from "@/lib/last-study";

/** Cartão "Continuar de onde parei". Some quando não há estudo aberto anteriormente. */
export function LastStudyCard() {
  const [last, setLast] = useState<LastStudy | null>(null);
  useEffect(() => { setLast(readLastStudy()); }, []);
  if (!last) return null;
  return (
    <Link className="last-study-card" href={`/estudo/${last.id}`}>
      <span className="last-study-kicker">CONTINUAR DE ONDE PAROU</span>
      <strong>{last.title}</strong>
      {last.passage && <span className="last-study-passage">{last.passage}</span>}
      <span className="last-study-go">Abrir estudo →</span>
    </Link>
  );
}
