"use client";

import Link from "next/link";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { apiFetch, getAccessToken } from "@/lib/api";
import { readLastStudy, type LastStudy } from "@/lib/last-study";
import { statusInfo } from "@/lib/study-status";
import { AppHeader } from "@/components/layout/app-header";
import { ShareStudy } from "@/components/study/share-study";

type Audience = "adult" | "youth" | "child";
type Sort = "bible" | "recent" | "oldest" | "title";
type StudyCard = {
  id: number; title: string; passage_label: string; subtitle?: string | null; summary?: string | null;
  translation?: string | null; published_at?: string | null; updated_at?: string; status?: string; books?: string[];
  book_name?: string | null;
  audience_age_group?: Audience | null;
};
type Book = { id: number; name: string; testament: "AT" | "NT" };
type Mode = "published" | "mine";
const AUDIENCE_LABELS: Record<Audience, string> = { adult: "Adultos", youth: "Jovens", child: "Crianças" };
const SORT_LABELS: Record<Sort, string> = {
  bible: "Ordem bíblica",
  recent: "Mais recentes",
  oldest: "Mais antigos",
  title: "Título (A–Z)",
};
const PAGE_SIZE = 24;

function formatDate(value?: string | null) {
  if (!value) return "";
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? "" : date.toLocaleDateString("pt-BR", { day: "2-digit", month: "short", year: "numeric" });
}

export default function LibraryPage() {
  const [mode, setMode] = useState<Mode>("published");
  const [loggedIn, setLoggedIn] = useState(false);
  const [query, setQuery] = useState("");
  const [debounced, setDebounced] = useState("");
  const [audience, setAudience] = useState<"" | Audience>("");
  const [testament, setTestament] = useState<"" | "AT" | "NT">("");
  const [bookId, setBookId] = useState("");
  const [sort, setSort] = useState<Sort>("bible");
  const [filtersOpen, setFiltersOpen] = useState(false);
  const [books, setBooks] = useState<Book[]>([]);
  const [items, setItems] = useState<StudyCard[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [hasMore, setHasMore] = useState(false);
  const [last, setLast] = useState<LastStudy | null>(null);
  const [nextStudy, setNextStudy] = useState<StudyCard | null>(null);
  const requestId = useRef(0);

  useEffect(() => { setLoggedIn(Boolean(getAccessToken())); }, []);
  useEffect(() => {
    apiFetch("/api/v1/bible/catalog").then((r) => r.ok ? r.json() : null).then((d) => d && setBooks(d.books ?? [])).catch(() => undefined);
  }, []);
  useEffect(() => { const t = window.setTimeout(() => setDebounced(query.trim()), 300); return () => window.clearTimeout(t); }, [query]);

  // "Continue lendo": último estudo aberto (guardado só no navegador) e o
  // próximo da sequência bíblica na mesma faixa, quando houver. Sem conta
  // ou sem estudo anterior, o bloco simplesmente não aparece.
  useEffect(() => {
    if (!loggedIn) return;
    const saved = readLastStudy();
    setLast(saved);
    if (!saved) return;
    let cancelled = false;
    apiFetch("/api/v1/library/studies?sort=bible&limit=100&offset=0")
      .then((r) => r.ok ? r.json() : null)
      .then((rows: StudyCard[] | null) => {
        if (cancelled || !rows) return;
        const index = rows.findIndex((row) => row.id === saved.id);
        if (index < 0) return;
        const current = rows[index];
        const rest = rows.slice(index + 1).filter((row) => row.passage_label !== current.passage_label);
        const sameAudience = rest.find(
          (row) => (row.audience_age_group ?? "adult") === (current.audience_age_group ?? "adult"));
        setNextStudy(sameAudience ?? rest[0] ?? null);
      })
      .catch(() => undefined);
    return () => { cancelled = true; };
  }, [loggedIn]);

  const load = useCallback(async (offset: number) => {
    const current = ++requestId.current;
    setLoading(true); setError("");
    try {
      const params = new URLSearchParams({ limit: String(PAGE_SIZE), offset: String(offset) });
      let path = "/api/v1/library/my-studies";
      if (mode === "published") {
        path = "/api/v1/library/studies";
        params.set("sort", sort);
        if (debounced) params.set("q", debounced);
        if (audience) params.set("audience", audience);
        if (testament) params.set("testament", testament);
        if (bookId) params.set("book_id", bookId);
      }
      const response = await apiFetch(`${path}?${params.toString()}`);
      if (response.status === 401) throw new Error("Entre na sua conta para ver os seus estudos.");
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Não foi possível carregar os estudos.");
      if (current !== requestId.current) return;
      setItems((previous) => offset === 0 ? data : [...previous, ...data]);
      setHasMore(data.length === PAGE_SIZE);
    } catch (e) {
      if (current !== requestId.current) return;
      setError(e instanceof Error ? e.message : "Erro ao carregar a biblioteca.");
      if (offset === 0) setItems([]);
      setHasMore(false);
    } finally { if (current === requestId.current) setLoading(false); }
  }, [mode, debounced, audience, testament, bookId, sort]);

  useEffect(() => { void load(0); }, [load]);

  async function deleteMyStudy(id:number,title:string){
    if(!window.confirm(`Excluir o estudo "${title}"? Ele sairá da sua lista, mas poderá ser restaurado pela equipe editorial.`))return;
    try{
      const response=await apiFetch(`/api/v1/library/my-studies/${id}`,{method:"DELETE"});
      const data=await response.json();
      if(!response.ok)throw new Error(data.detail||"Não foi possível excluir o estudo.");
      await load(0);
    }catch(e){setError(e instanceof Error?e.message:"Erro ao excluir o estudo.");}
  }

  const visibleBooks = books.filter((b) => !testament || b.testament === testament);
  const activeFilterCount = [audience, testament, bookId].filter(Boolean).length;
  const filtersActive = Boolean(debounced || activeFilterCount);
  const searching = mode === "published" && (query.trim() !== debounced || (loading && Boolean(debounced)));

  function clearFilters() {
    setQuery(""); setAudience(""); setTestament(""); setBookId("");
  }

  // Na ordem bíblica, a estante ganha divisórias por livro; nas outras
  // ordenações e em "Meus estudos" a grade fica corrida.
  const sections = useMemo(() => {
    if (mode !== "published" || sort !== "bible") return [{ book: null as string | null, studies: items }];
    const grouped: { book: string | null; studies: StudyCard[] }[] = [];
    for (const study of items) {
      const book = study.book_name ?? study.books?.[0] ?? null;
      const lastSection = grouped[grouped.length - 1];
      if (lastSection && lastSection.book === book) lastSection.studies.push(study);
      else grouped.push({ book, studies: [study] });
    }
    return grouped;
  }, [items, mode, sort]);

  return (
    <main className="app-shell">
      <AppHeader />
      <section className="library-hero">
        <div>
          <div className="eyebrow">BIBLIOTECA</div>
          <h1>Estudos publicados</h1>
          <p>Estudos já revisados pela equipe editorial, na ordem da Bíblia. A aprovação editorial indica qualidade e cuidado, não que uma interpretação seja verdade absoluta.</p>
        </div>
        {loggedIn ? <Link className="primary-action library-new" href="/novo-estudo">+ Criar novo estudo</Link> : <Link className="primary-action library-new" href="/login">Entrar para gerar estudos</Link>}
      </section>

      {loggedIn && last && (
        <section className="library-continue" aria-label="Continue lendo">
          <Link className="library-continue-main" href={`/estudo/${last.id}`}>
            <span className="last-study-kicker">CONTINUE LENDO</span>
            <strong>{last.title}</strong>
            {last.passage && <span className="last-study-passage">{last.passage}</span>}
            <span className="last-study-go">Abrir estudo →</span>
          </Link>
          {nextStudy && (
            <Link className="library-continue-next" href={`/estudo/${nextStudy.id}`}>
              <span className="last-study-kicker">PRÓXIMO NA SEQUÊNCIA</span>
              <strong>{nextStudy.passage_label}</strong>
              <span className="last-study-passage">{nextStudy.title} · {AUDIENCE_LABELS[nextStudy.audience_age_group ?? "adult"]}</span>
              <span className="last-study-go">Continuar →</span>
            </Link>
          )}
        </section>
      )}

      <div className="library-public-shortcuts"><Link href="/linha-do-tempo">Explorar a linha do tempo completa →</Link></div>

      {loggedIn && (
        <div className="library-modes" role="tablist" aria-label="Tipo de lista">
          <button type="button" role="tab" aria-selected={mode === "published"} className={mode === "published" ? "selected" : ""} onClick={() => setMode("published")}>Publicados</button>
          <button type="button" role="tab" aria-selected={mode === "mine"} className={mode === "mine" ? "selected" : ""} onClick={() => setMode("mine")}>Meus estudos</button>
        </div>
      )}

      {mode === "published" && (
        <>
          <div className="library-toolbar">
            <div className="bible-field library-search">
              <label htmlFor="lib-q">Buscar estudo</label>
              <input id="lib-q" type="search" value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Livro, capítulo, título ou tema — ex.: Gênesis 4, ira…" aria-describedby="lib-q-hint" />
              <small id="lib-q-hint" className="library-search-hint" aria-live="polite">{searching ? "Buscando…" : "A lista filtra enquanto você digita, sem precisar de Enter."}</small>
            </div>
            <div className="library-toolbar-actions">
              <button type="button" className="secondary-action library-filter-toggle" aria-expanded={filtersOpen} aria-controls="lib-filters" onClick={() => setFiltersOpen((open) => !open)}>
                Filtrar{activeFilterCount > 0 && <span className="library-filter-badge" aria-label={`${activeFilterCount} filtros ativos`}>{activeFilterCount}</span>}
                <span aria-hidden="true">{filtersOpen ? "▴" : "▾"}</span>
              </button>
              <div className="bible-field library-sort">
                <label htmlFor="lib-sort">Ordenar</label>
                <select id="lib-sort" value={sort} onChange={(e) => setSort(e.target.value as Sort)}>
                  {(Object.keys(SORT_LABELS) as Sort[]).map((value) => (
                    <option key={value} value={value}>{SORT_LABELS[value]}</option>
                  ))}
                </select>
              </div>
            </div>
          </div>

          {filtersOpen && (
            <div className="library-filters" id="lib-filters">
              <div className="bible-field"><label>Faixa etária</label>
                <div className="bible-toggle" role="group" aria-label="Filtrar por faixa etária">
                  {([["", "Todos"], ["adult", "Adultos"], ["youth", "Jovens"], ["child", "Crianças"]] as const).map(([value, label]) => (
                    <button key={value || "all"} type="button" aria-pressed={audience === value} className={audience === value ? "selected" : ""} onClick={() => setAudience(value)}>{label}</button>
                  ))}
                </div>
              </div>
              <div className="bible-field"><label>Testamento</label>
                <div className="bible-toggle">
                  {([["", "Todos"], ["AT", "Antigo"], ["NT", "Novo"]] as const).map(([value, label]) => (
                    <button key={value || "all"} type="button" className={testament === value ? "selected" : ""} onClick={() => { setTestament(value); setBookId(""); }}>{label}</button>
                  ))}
                </div>
              </div>
              <div className="bible-field"><label htmlFor="lib-book">Livro</label>
                <select id="lib-book" value={bookId} onChange={(e) => setBookId(e.target.value)}><option value="">Todos os livros</option>{visibleBooks.map((b) => <option key={b.id} value={b.id}>{b.name}</option>)}</select>
              </div>
              {filtersActive && <button type="button" className="secondary-action library-clear" onClick={clearFilters}>Limpar filtros</button>}
            </div>
          )}
        </>
      )}

      {error && <div className="error-banner">{error}</div>}
      {!loading && !error && items.length > 0 && <p className="library-results-status" aria-live="polite">Mostrando {items.length} {items.length === 1 ? "estudo" : "estudos"}{hasMore ? " (há mais abaixo)" : ""}{mode === "published" && debounced ? <> para “{debounced}”</> : null}{mode === "published" ? <> · {SORT_LABELS[sort].toLowerCase()}</> : null}.</p>}
      <div aria-live="polite" aria-busy={loading}>
        {sections.map((section, sectionIndex) => (
          <section key={`${section.book ?? "todos"}-${sectionIndex}`} className="library-section">
            {section.book && <h2 className="library-section-title">{section.book}</h2>}
            <div className="library-grid">
              {section.studies.map((study) => {
                const info = statusInfo(study.status ?? "published");
                return (
                  <article key={study.id} className="library-card"><Link href={`/estudo/${study.id}`} className="library-card-link" aria-label={`Abrir estudo: ${study.title}`}>
                    <div className="library-card-top">
                      <span className="library-card-passage">{study.passage_label}</span>
                      <span className="library-card-badges">
                        <span className="audience-badge">{AUDIENCE_LABELS[study.audience_age_group ?? "adult"]}</span>
                        {mode === "mine" && <span className={`status-badge tone-${info.tone}`}>{info.label}</span>}
                      </span>
                    </div>
                    <h3>{study.title}</h3>
                    {study.subtitle && <p className="library-card-sub">{study.subtitle}</p>}
                    {study.summary && <p className="library-card-summary">{study.summary}</p>}
                    <div className="library-card-meta">
                      {study.translation && <span>{study.translation}</span>}
                      {(study.published_at || study.updated_at) && <span>{mode === "published" ? "Publicado em " : "Atualizado em "}{formatDate(mode === "published" ? study.published_at : study.updated_at)}</span>}
                    </div>
                    <span className="library-card-open">Abrir estudo →</span>
                  </Link>{(mode === "published" || study.status === "published") && <ShareStudy compact studyId={study.id} title={study.title} passageLabel={study.passage_label} summary={study.summary ?? undefined} />}{mode === "mine" && ["draft","changes_requested"].includes(study.status||"") && <button type="button" className="secondary-action" onClick={()=>deleteMyStudy(study.id,study.title)}>Excluir rascunho</button>}</article>
                );
              })}
            </div>
          </section>
        ))}
      </div>
      {loading && <p className="loading">Carregando estudos…</p>}
      {!loading && !error && items.length === 0 && (
        <section className="panel library-empty">
          <h3>{mode === "mine" ? "Você ainda não criou estudos" : filtersActive ? "Nenhum estudo encontrado" : "Ainda não há estudos publicados"}</h3>
          <p>{mode === "mine" ? "Acesse “Novo estudo” para escolher uma passagem e criar seu primeiro estudo." : filtersActive ? "Tente outro termo — livro, capítulo ou tema — ou limpe os filtros para ver a estante inteira." : "Os estudos aparecem aqui depois de passarem pela revisão editorial."}</p>
          {mode === "published" && filtersActive && <button type="button" className="secondary-action library-clear" onClick={clearFilters}>Limpar busca e filtros</button>}
        </section>
      )}
      {!loading && hasMore && <div className="library-more"><button type="button" className="secondary-action" onClick={() => void load(items.length)}>Carregar mais</button></div>}
      <footer><span>✦ Bereia · Bíblia em Profundidade</span><span>Uma ferramenta de estudo — não substitui a leitura do texto bíblico.</span></footer>
    </main>
  );
}
