"use client";

import { useEffect, useRef, useState } from "react";
import { apiFetch } from "@/lib/api";

// Texto base do estudo ("Ler a passagem"): barrinha recolhível entre o
// título e o infográfico. O texto NÃO fica gravado no estudo — ao abrir,
// o sistema busca na hora pela integração existente (API.Bible com cache
// e atribuição, ou base local de domínio público). Passagem curta nasce
// aberta; capítulo longo nasce fechado e só busca quando abre. Intervalo
// muito longo (livro inteiro) mostra chips de capítulo, um por vez, para
// não virar parede de texto. Se a fonte falhar, aviso humano curto e o
// estudo continua normal.

type Verse = { number: number; text: string };
type ChapterText = { book: string; chapter: number; verses: Verse[] };
type PassageTextData = {
  available: boolean;
  reason?: string;
  message?: string;
  mode?: "full" | "long" | "single";
  passage_label?: string;
  version?: string | null;
  version_name?: string | null;
  short?: boolean;
  chapters?: ChapterText[];
  available_chapters?: number[];
  book_name?: string;
  verse_count?: number | null;
  copyright?: string | null;
  source?: string | null;
};

type Props = {
  studyId: string | number;
  status?: string;
  editorialPreview?: boolean;
  passageLabel?: string;
  translationLabel?: string;
};

/** Poucos versículos no mesmo capítulo: nasce aberto (ex.: João 21,15-17). */
function looksShort(passageLabel?: string): boolean {
  const match = String(passageLabel ?? "").match(/(\d+)\s*[,:]\s*(\d+)\s*[-–—]\s*(\d+)\s*$/);
  if (match) return Number(match[3]) - Number(match[2]) + 1 <= 10;
  return /\d+\s*[,:]\s*\d+\s*$/.test(String(passageLabel ?? ""));
}

/** Sem capítulo no rótulo (estudo temático), o bloco nem aparece. */
function looksLikePassage(passageLabel?: string): boolean {
  return /\d/.test(String(passageLabel ?? ""));
}

export function PassageText({ studyId, status, editorialPreview, passageLabel, translationLabel }: Props) {
  const [open, setOpen] = useState(() => looksShort(passageLabel));
  const [data, setData] = useState<PassageTextData | null>(null);
  const [chapterData, setChapterData] = useState<ChapterText | null>(null);
  const [selectedChapter, setSelectedChapter] = useState<number | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const fetchedRef = useRef(false);

  async function load(chapter?: number) {
    setLoading(true);
    setError("");
    try {
      const query = chapter ? `?chapter=${chapter}` : "";
      const path = status === "published" && !editorialPreview
        ? `/api/v1/library/studies/${studyId}/passage-text${query}`
        : `/api/v1/library/my-studies/${studyId}/passage-text${query}`;
      // Ler a passagem é aprofundamento só para logado, inclusive no
      // estudo publicado: apiFetch leva o token da sessão. Fetch cru
      // aqui recebia 401 mesmo com o Lucas logado (Gênesis 14).
      const response = await apiFetch(path);
      const payload = (await response.json().catch(() => ({}))) as PassageTextData & { detail?: string };
      if (!response.ok) {
        throw new Error(payload.detail || payload.message
          || "Não foi possível carregar o texto da passagem agora.");
      }
      if (chapter) {
        setChapterData(payload.chapters?.[0] ?? null);
        if (!payload.available) setError(payload.message || "Texto indisponível agora.");
      } else {
        setData(payload);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message
        : "Não foi possível carregar o texto da passagem agora.");
      if (!chapter) setData({ available: false, reason: "source_unavailable" });
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    // Passagem curta nasce aberta e já busca; longa só busca ao abrir.
    if (open && !fetchedRef.current) {
      fetchedRef.current = true;
      void load();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [open, studyId]);

  if (!studyId || !looksLikePassage(passageLabel)) return null;
  // Sem passagem única identificável: sem bloco, sem erro na tela.
  if (data && !data.available && data.reason === "no_passage") return null;

  const versionLabel = data?.version || translationLabel;
  const chapters = data?.chapters ?? [];
  const showChapterHeadings = chapters.length > 1;

  function toggle() {
    if (!open && !fetchedRef.current) {
      fetchedRef.current = true;
      void load();
    }
    setOpen((current) => !current);
  }

  function pickChapter(chapter: number) {
    setSelectedChapter(chapter);
    setChapterData(null);
    void load(chapter);
  }

  return (
    <section className="passage-text" aria-label="Texto da passagem">
      <button type="button" className="passage-text-bar" aria-expanded={open} onClick={toggle}>
        <svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true"><path d="M12 6c-2-1.6-4.6-2.2-7.5-1.8v13.6c2.9-.4 5.5.2 7.5 1.8 2-1.6 4.6-2.2 7.5-1.8V4.2C16.6 3.8 14 4.4 12 6z" /><path d="M12 6v13.6" /></svg>
        <span className="passage-text-bar-label">Ler a passagem</span>
        {passageLabel && <span className="passage-text-bar-ref">{passageLabel}{versionLabel ? ` · ${versionLabel}` : ""}</span>}
        <span className={`passage-text-chevron${open ? " is-open" : ""}`} aria-hidden="true">⌄</span>
      </button>
      {open && (
        <div className="passage-text-body">
          {loading && !data && <p className="passage-text-notice" role="status">Buscando o texto…</p>}
          {!loading && (error || (data && !data.available && data.reason !== "no_passage")) && !chapterData && (
            <p className="passage-text-notice" role="status">
              {error || data?.message || "O texto da passagem não está disponível agora. Você pode ler na sua Bíblia enquanto isso."}{" "}
              <button type="button" className="passage-text-retry" onClick={() => { setData(null); void load(); }}>
                Tentar de novo
              </button>
            </p>
          )}
          {data?.available && data.mode === "long" && (
            <>
              <p className="passage-text-notice">
                Passagem longa: escolha um capítulo para ler, um por vez.
              </p>
              <div className="passage-text-chips" role="group" aria-label="Capítulos da passagem">
                {(data.available_chapters ?? []).map((chapter) => (
                  <button key={chapter} type="button"
                    className={selectedChapter === chapter ? "is-active" : ""}
                    aria-pressed={selectedChapter === chapter}
                    onClick={() => pickChapter(chapter)}>
                    {chapter}
                  </button>
                ))}
              </div>
              {loading && <p className="passage-text-notice" role="status">Buscando o texto…</p>}
              {chapterData && (
                <div className="passage-text-chapter">
                  <h4>{chapterData.book} {chapterData.chapter}</h4>
                  {chapterData.verses.map((verse) => (
                    <p key={verse.number}><sup>{verse.number}</sup> {verse.text}</p>
                  ))}
                </div>
              )}
            </>
          )}
          {data?.available && data.mode !== "long" && chapters.map((chapter) => (
            <div className="passage-text-chapter" key={chapter.chapter}>
              {showChapterHeadings && <h4>{chapter.book} {chapter.chapter}</h4>}
              {chapter.verses.map((verse) => (
                <p key={verse.number}><sup>{verse.number}</sup> {verse.text}</p>
              ))}
            </div>
          ))}
          {data?.available && (data.copyright || data.version_name) && (
            <footer className="passage-text-attribution">
              {data.version_name ? `${data.version_name}. ` : ""}
              {data.copyright ?? ""}
              {data.source ? ` Fonte: ${data.source}.` : ""}
            </footer>
          )}
        </div>
      )}
    </section>
  );
}
