"use client";

import Link from "next/link";
import { useCallback, useEffect, useRef, useState } from "react";
import { apiFetch, getAccessToken } from "@/lib/api";
import { statusInfo } from "@/lib/study-status";
import { AppHeader } from "@/components/layout/app-header";
import { LastStudyCard } from "@/components/library/last-study-card";
import { ShareStudy } from "@/components/study/share-study";

type Audience = "adult" | "youth" | "child";
type StudyCard = {
  id: number; title: string; passage_label: string; subtitle?: string | null; summary?: string | null;
  translation?: string | null; published_at?: string | null; updated_at?: string; status?: string; books?: string[];
  audience_age_group?: Audience | null;
};
type Book = { id: number; name: string; testament: "AT" | "NT" };
type Mode = "published" | "mine";
const AUDIENCE_LABELS: Record<Audience, string> = { adult: "Adultos", youth: "Jovens", child: "Crianças" };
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
  const [books, setBooks] = useState<Book[]>([]);
  const [items, setItems] = useState<StudyCard[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [hasMore, setHasMore] = useState(false);
  const requestId = useRef(0);

  useEffect(() => { setLoggedIn(Boolean(getAccessToken())); }, []);
  useEffect(() => {
    apiFetch("/api/v1/bible/catalog").then((r) => r.ok ? r.json() : null).then((d) => d && setBooks(d.books ?? [])).catch(() => undefined);
  }, []);
  useEffect(() => { const t = window.setTimeout(() => setDebounced(query.trim()), 300); return () => window.clearTimeout(t); }, [query]);

  const load = useCallback(async (offset: number) => {
    const current = ++requestId.current;
    setLoading(true); setError("");
    try {
      const params = new URLSearchParams({ limit: String(PAGE_SIZE), offset: String(offset) });
      let path = "/api/v1/library/my-studies";
      if (mode === "published") {
        path = "/api/v1/library/studies";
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
  }, [mode, debounced, audience, testament, bookId]);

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
  const filtersActive = Boolean(debounced || audience || testament || bookId);
  const searching = mode === "published" && (query.trim() !== debounced || (loading && Boolean(debounced)));

  return (
    <main className="app-shell">
      <AppHeader />
      <section className="library-hero">
        <div>
          <div className="eyebrow">BIBLIOTECA</div>
          <h1>Estudos publicados</h1>
          <p>Estudos já revisados pela equipe editorial. Abra qualquer um sem precisar escolher o texto. A aprovação editorial indica qualidade e cuidado, não que uma interpretação seja verdade absoluta.</p>
        </div>
        {loggedIn ? <Link className="primary-action library-new" href="/novo-estudo">+ Criar novo estudo</Link> : <Link className="primary-action library-new" href="/login">Entrar para gerar estudos</Link>}
      </section>

      <div className="library-public-shortcuts">{loggedIn && <LastStudyCard />}<Link href="/linha-do-tempo">Explorar a linha do tempo completa →</Link></div>

      {loggedIn && (
        <div className="library-modes" role="tablist" aria-label="Tipo de lista">
          <button type="button" role="tab" aria-selected={mode === "published"} className={mode === "published" ? "selected" : ""} onClick={() => setMode("published")}>Publicados</button>
          <button type="button" role="tab" aria-selected={mode === "mine"} className={mode === "mine" ? "selected" : ""} onClick={() => setMode("mine")}>Meus estudos</button>
        </div>
      )}

      {mode === "published" && (
        <div className="library-filters">
          <div className="bible-field library-search"><label htmlFor="lib-q">Buscar por título ou passagem</label><input id="lib-q" type="search" value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Ex.: Gênesis, Romanos 8, criação…" aria-describedby="lib-q-hint" /><small id="lib-q-hint" className="library-search-hint" aria-live="polite">{searching ? "Buscando…" : "A lista filtra enquanto você digita, sem precisar de Enter."}</small></div>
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
          {filtersActive && <button type="button" className="secondary-action library-clear" onClick={() => { setQuery(""); setAudience(""); setTestament(""); setBookId(""); }}>Limpar filtros</button>}
        </div>
      )}

      {error && <div className="error-banner">{error}</div>}
      {!loading && !error && items.length > 0 && <p className="library-results-status" aria-live="polite">Mostrando {items.length} {items.length === 1 ? "estudo" : "estudos"}{hasMore ? " (há mais abaixo)" : ""}{mode === "published" && debounced ? <> para “{debounced}”</> : null}.</p>}
      <section className="library-grid" aria-live="polite" aria-busy={loading}>
        {items.map((study) => {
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
              <h2>{study.title}</h2>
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
      </section>
      {loading && <p className="loading">Carregando estudos…</p>}
      {!loading && !error && items.length === 0 && (
        <section className="panel library-empty">
          <h3>{mode === "mine" ? "Você ainda não criou estudos" : filtersActive ? "Nenhum estudo encontrado" : "Ainda não há estudos publicados"}</h3>
          <p>{mode === "mine" ? "Acesse “Novo estudo” para escolher uma passagem e criar seu primeiro estudo." : filtersActive ? "Tente outro termo ou limpe os filtros." : "Os estudos aparecem aqui depois de passarem pela revisão editorial."}</p>
        </section>
      )}
      {!loading && hasMore && <div className="library-more"><button type="button" className="secondary-action" onClick={() => void load(items.length)}>Carregar mais</button></div>}
      <footer><span>✦ Bereia · Bíblia em Profundidade</span><span>Uma ferramenta de estudo — não substitui a leitura do texto bíblico.</span></footer>
    </main>
  );
}
