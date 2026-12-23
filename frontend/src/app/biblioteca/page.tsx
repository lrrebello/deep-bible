"use client";

import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useCallback, useEffect, useMemo, useRef, useState } from "react";
import { apiFetch, getAccessToken } from "@/lib/api";
import { AUDIENCE_AGE_LABELS, audienceFromUser, normalizeAudienceAgeGroup } from "@/lib/audience-age";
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

// Estado da estante na URL (voltar do estudo preserva busca, filtros,
// ordenação e modo): ?q=&faixa=&testamento=&livro=&ordem=&modo=meus.
// "faixa=todas" é escolha explícita de ver tudo — sem o parâmetro, quem
// está logado e tem data de nascimento abre na própria faixa (infantil
// até 11, jovem 12–18, adulto 19+; ver lib/audience-age.ts). Visitante
// e quem não tem data abrem vendo tudo. Nada aqui esconde estudo
// publicado: é só o filtro inicial, visível e fácil de limpar/trocar.
type LibraryUrlState = {
  mode: Mode; query: string; audience: "" | Audience; audienceChosen: boolean;
  testament: "" | "AT" | "NT"; bookId: string; sort: Sort;
};
function parseLibraryParams(params: URLSearchParams): LibraryUrlState {
  const faixa = params.get("faixa");
  const ordem = params.get("ordem");
  const testamento = params.get("testamento");
  const livro = params.get("livro") ?? "";
  return {
    mode: params.get("modo") === "meus" ? "mine" : "published",
    query: params.get("q") ?? "",
    audience: faixa === "todas" ? "" : (normalizeAudienceAgeGroup(faixa) ?? ""),
    audienceChosen: faixa !== null,
    testament: testamento === "AT" || testamento === "NT" ? testamento : "",
    bookId: /^\d+$/.test(livro) ? livro : "",
    sort: ordem === "recent" || ordem === "oldest" || ordem === "title" ? ordem : "bible",
  };
}

/**
 * Subtítulo sem repetir a passagem: o cartão já mostra passage_label no
 * topo, então "Gênesis 4 — Caim e Abel" vira só "Caim e Abel". Se o
 * subtítulo for só a passagem repetida, some.
 */
function subtitleWithoutPassage(study: StudyCard): string | null {
  const subtitle = (study.subtitle ?? "").trim();
  if (!subtitle) return null;
  const passage = (study.passage_label ?? "").trim();
  if (!passage) return subtitle;
  // Candidatos do mais específico ao mais curto: "1 Coríntios 11,17-34",
  // depois "1 Coríntios 11" (sem os versículos).
  const candidates = [...new Set([passage, passage.split(",")[0].trim()])]
    .filter(Boolean)
    .sort((a, b) => b.length - a.length);
  for (const candidate of candidates) {
    if (subtitle.toLocaleLowerCase("pt-BR").startsWith(candidate.toLocaleLowerCase("pt-BR"))) {
      const rest = subtitle.slice(candidate.length).replace(/^[\s—–\-:·|]+/, "").trim();
      if (!rest) return null;
      return rest.charAt(0).toLocaleUpperCase("pt-BR") + rest.slice(1);
    }
  }
  return subtitle;
}

function formatDate(value?: string | null) {
  if (!value) return "";
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? "" : date.toLocaleDateString("pt-BR", { day: "2-digit", month: "short", year: "numeric" });
}

export default function LibraryPage() {
  return (
    <Suspense fallback={<main className="app-shell"><p className="loading">Carregando estudos…</p></main>}>
      <LibraryPageInner />
    </Suspense>
  );
}

function LibraryPageInner() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const [initial] = useState(() => parseLibraryParams(new URLSearchParams(searchParams.toString())));
  const [mode, setMode] = useState<Mode>(initial.mode);
  const [loggedIn, setLoggedIn] = useState(false);
  const [query, setQuery] = useState(initial.query);
  const [debounced, setDebounced] = useState(initial.query.trim());
  const [audience, setAudience] = useState<"" | Audience>(initial.audience);
  // Faixa vinda da data de nascimento (só o ponto de partida) e se a
  // pessoa já escolheu faixa nesta visita/URL — escolha dela sempre vence.
  const [ageAudience, setAgeAudience] = useState<Audience | null>(null);
  const [audienceFromAge, setAudienceFromAge] = useState(false);
  const audienceChosenRef = useRef(initial.audienceChosen);
  const audienceTouchedRef = useRef(false);
  // Sem faixa na URL e com sessão, espera o /me antes da primeira carga
  // para a estante já abrir filtrada, sem piscar "tudo" antes.
  const [audienceReady, setAudienceReady] = useState(initial.audienceChosen);
  const [testament, setTestament] = useState<"" | "AT" | "NT">(initial.testament);
  const [bookId, setBookId] = useState(initial.bookId);
  const [sort, setSort] = useState<Sort>(initial.sort);
  const [filtersOpen, setFiltersOpen] = useState(
    Boolean(initial.testament || initial.bookId || initial.audience));
  const [books, setBooks] = useState<Book[]>([]);
  const [items, setItems] = useState<StudyCard[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [hasMore, setHasMore] = useState(false);
  const [last, setLast] = useState<LastStudy | null>(null);
  const [nextStudy, setNextStudy] = useState<StudyCard | null>(null);
  const requestId = useRef(0);
  const lastWrittenUrlRef = useRef(searchParams.toString());

  function chooseAudience(value: "" | Audience) {
    audienceChosenRef.current = true;
    audienceTouchedRef.current = true;
    setAudienceFromAge(false);
    setAudience(value);
  }

  useEffect(() => {
    const hasToken = Boolean(getAccessToken());
    setLoggedIn(hasToken);
    if (!hasToken) {
      if (initial.mode === "mine") setMode("published");
      setAudienceReady(true);
      return;
    }
    let cancelled = false;
    apiFetch("/api/v1/auth/me")
      .then((r) => (r.ok ? r.json() : null))
      .then((user) => {
        if (cancelled) return;
        // /me pode expor birth_date e/ou audience_age_group; sem nenhum
        // dos dois, audienceFromUser devolve null e a estante mostra tudo.
        const fromAge = audienceFromUser(user);
        setAgeAudience(fromAge);
        if (fromAge && !audienceChosenRef.current) {
          setAudience(fromAge);
          setAudienceFromAge(true);
        } else if (fromAge && initial.audience === fromAge && !audienceTouchedRef.current) {
          // Voltou de um estudo com a faixa da idade já na URL: o aviso
          // continua visível, com o caminho para ver todas.
          setAudienceFromAge(true);
        }
      })
      .catch(() => undefined)
      .finally(() => { if (!cancelled) setAudienceReady(true); });
    return () => { cancelled = true; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Estado -> URL com replace (não push): cada tecla/filtro não vira um
  // passo do botão voltar, mas a URL da estante sempre carrega o estado,
  // então voltar de um estudo restaura busca/filtros/ordenação/modo.
  useEffect(() => {
    if (!audienceReady) return;
    const params = new URLSearchParams(window.location.search);
    const setOrDelete = (key: string, value: string) => {
      if (value) params.set(key, value); else params.delete(key);
    };
    setOrDelete("q", debounced);
    if (audience) params.set("faixa", audience);
    else if (audienceChosenRef.current) params.set("faixa", "todas");
    else params.delete("faixa");
    setOrDelete("testamento", testament);
    setOrDelete("livro", bookId);
    setOrDelete("ordem", sort === "bible" ? "" : sort);
    setOrDelete("modo", mode === "mine" ? "meus" : "");
    const next = params.toString();
    // O "← Biblioteca" do estudo volta para esta URL exata (mesmo estado).
    try { window.sessionStorage.setItem("bep_library_url", next ? `/biblioteca?${next}` : "/biblioteca"); } catch { /* sem armazenamento */ }
    if (next === window.location.search.replace(/^\?/, "")) return;
    lastWrittenUrlRef.current = next;
    router.replace(next ? `/biblioteca?${next}` : "/biblioteca", { scroll: false });
  }, [audienceReady, debounced, audience, testament, bookId, sort, mode, router]);

  // Voltar/avançar do navegador dentro da biblioteca: a URL manda.
  useEffect(() => {
    const current = searchParams.toString();
    if (current === lastWrittenUrlRef.current) return;
    lastWrittenUrlRef.current = current;
    const parsed = parseLibraryParams(new URLSearchParams(current));
    audienceChosenRef.current = parsed.audienceChosen;
    setAudienceFromAge(false);
    setMode(parsed.mode);
    setQuery(parsed.query);
    setDebounced(parsed.query.trim());
    setAudience(parsed.audience);
    setTestament(parsed.testament);
    setBookId(parsed.bookId);
    setSort(parsed.sort);
  }, [searchParams]);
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

  useEffect(() => { if (audienceReady) void load(0); }, [load, audienceReady]);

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
    // Limpar é escolha explícita de ver tudo (faixa=todas na URL): o
    // filtro da idade não volta sozinho ao recarregar/voltar.
    setQuery(""); chooseAudience(""); setTestament(""); setBookId("");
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
          {mode === "mine" ? (
            <>
              <h1>Meus estudos</h1>
              <p>Seus estudos e rascunhos, com o estado de cada um na revisão editorial.</p>
            </>
          ) : (
            <>
              <h1>Estudos publicados</h1>
              <p>Estudos já revisados pela equipe editorial, na ordem da Bíblia. A aprovação editorial indica qualidade e cuidado, não que uma interpretação seja verdade absoluta.</p>
            </>
          )}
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

      {mode === "published" && audienceFromAge && ageAudience && audience === ageAudience && (
        <div className="library-age-filter" role="status">
          <span>
            Mostrando estudos para <strong>{AUDIENCE_AGE_LABELS[ageAudience].toLowerCase()}</strong> (sua idade).
          </span>
          <span className="library-age-filter-actions">
            <button type="button" className="secondary-action" onClick={() => chooseAudience("")}>Ver todas</button>
            <button type="button" className="secondary-action" onClick={() => setFiltersOpen(true)}>Trocar faixa</button>
          </span>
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
                  {([["", "Todas"], ["child", "Crianças · até 11"], ["youth", "Jovens · 12–18"], ["adult", "Adultos · 19+"]] as const).map(([value, label]) => (
                    <button key={value || "all"} type="button" aria-pressed={audience === value} className={audience === value ? "selected" : ""} onClick={() => chooseAudience(value)}>{label}</button>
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
                    {subtitleWithoutPassage(study) && <p className="library-card-sub">{subtitleWithoutPassage(study)}</p>}
                    {study.summary && <p className="library-card-summary">{study.summary}</p>}
                    <div className="library-card-meta">
                      {study.translation && <span>{study.translation}</span>}
                      {(study.published_at || study.updated_at) && <span>{mode === "published" ? "Publicado em " : "Atualizado em "}{formatDate(mode === "published" ? study.published_at : study.updated_at)}</span>}
                    </div>
                  </Link>
                    {/* Abrir e Compartilhar na mesma linha de ações do cartão. */}
                    <div className="library-card-actions" style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 8, flexWrap: "wrap", marginTop: "auto" }}>
                      <Link href={`/estudo/${study.id}`} className="library-card-open" style={{ textDecoration: "none" }} aria-label={`Abrir estudo: ${study.title}`}>Abrir estudo →</Link>
                      {(mode === "published" || study.status === "published") && <ShareStudy compact studyId={study.id} title={study.title} passageLabel={study.passage_label} summary={study.summary ?? undefined} />}
                      {mode === "mine" && ["draft","changes_requested"].includes(study.status||"") && <button type="button" className="secondary-action" onClick={()=>deleteMyStudy(study.id,study.title)}>Excluir rascunho</button>}
                    </div>
                  </article>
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
