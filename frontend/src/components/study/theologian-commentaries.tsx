"use client";

import { useEffect, useState } from "react";
import type { CommentaryEntry } from "@/types/commentary";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8001";

export function TheologianCommentaries({ passage }: { passage: string }) {
  const [entries, setEntries] = useState<CommentaryEntry[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    async function load() {
      try {
        const response = await fetch(
          `${API_URL}/api/v1/commentaries?passage=${encodeURIComponent(passage)}`
        );
        if (!response.ok) throw new Error("Não foi possível carregar os comentários.");
        const data = (await response.json()) as CommentaryEntry[];
        if (!cancelled) setEntries(data);
      } catch (err) {
        if (!cancelled) setError(err instanceof Error ? err.message : "Erro inesperado.");
      }
    }
    load();
    return () => { cancelled = true; };
  }, [passage]);

  if (error) return <p className="rounded-lg border p-4 text-sm">{error}</p>;

  return (
    <section className="space-y-4">
      <div>
        <h2 className="text-xl font-semibold">Perspectivas teológicas</h2>
        <p className="text-sm text-muted-foreground">
          Comentários relacionados a {passage}. As tradições são identificadas para
          que diferenças de interpretação fiquem transparentes.
        </p>
      </div>

      {entries.length === 0 ? (
        <p className="rounded-lg border p-4 text-sm">
          Ainda não há comentários cadastrados para esta passagem.
        </p>
      ) : entries.map((entry) => (
        <article key={entry.id} className="rounded-xl border p-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h3 className="font-semibold">{entry.author}</h3>
            <span className="rounded-full bg-muted px-2 py-1 text-xs">
              {entry.tradition}
            </span>
          </div>
          <p className="mt-2 text-sm">{entry.content}</p>
          <dl className="mt-3 space-y-1 text-xs text-muted-foreground">
            <div><dt className="inline font-semibold">Tipo: </dt><dd className="inline">{entry.content_type}</dd></div>
            <div><dt className="inline font-semibold">Posição: </dt><dd className="inline">{entry.interpretive_position}</dd></div>
            <div><dt className="inline font-semibold">Fonte: </dt><dd className="inline">{entry.source_reference}</dd></div>
          </dl>
          {entry.source_status === "illustrative" && (
            <p className="mt-3 rounded-md bg-amber-50 p-2 text-xs text-amber-900">
              Conteúdo demonstrativo: não é citação nem atribuição textual a um teólogo.
            </p>
          )}
          {entry.editorial_note && (
            <p className="mt-2 text-xs text-muted-foreground">{entry.editorial_note}</p>
          )}
        </article>
      ))}
    </section>
  );
}
