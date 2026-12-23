"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import { apiFetch } from "@/lib/api";
import { GenerationProgress, STUDY_GENERATION_PLAN, type GenerationStage } from "@/components/generation-progress";
import { ExternalJsonFlow } from "@/components/bible/external-json-flow";

type Book = { id: number; canonical_order: number; name: string; abbreviation: string; testament: "AT" | "NT"; chapter_count: number };
type Version = { code: string; name: string; language_code: string; can_display_full_text: boolean; license_name?: string; source_provider?: string; is_available?: boolean };
type Catalog = { books: Book[]; versions: Version[]; default_version_code?: string | null; text_available: boolean };
type Passage = { book: Book; chapterStart: number; verseStart: number | null; chapterEnd: number; verseEnd: number | null };
type BibleChapter = { book: string; abbreviation: string; chapter: number; version: string; version_name: string; verses: { number: number; text: string }[]; copyright?: string; source?: string };

function formatPassage(p: Passage) {
  const start = `${p.book.name} ${p.chapterStart}${p.verseStart ? `:${p.verseStart}` : ""}`;
  const end = `${p.chapterEnd}${p.verseEnd ? `:${p.verseEnd}` : ""}`;
  if (p.chapterStart === p.chapterEnd && p.verseStart === p.verseEnd) return start;
  if (p.chapterStart === p.chapterEnd && p.verseStart && p.verseEnd) return `${p.book.name} ${p.chapterStart}:${p.verseStart}–${p.verseEnd}`;
  return `${start}–${p.book.name} ${end}`;
}

export function PassageSelector({ onStudyGenerated }: { onStudyGenerated?: (result: any | null) => void }) {
  const [catalog, setCatalog] = useState<Catalog | null>(null);
  const [loadError, setLoadError] = useState("");
  const [testament, setTestament] = useState<"AT" | "NT">("AT");
  const [bookId, setBookId] = useState("");
  const [chapterStart, setChapterStart] = useState(1);
  const [verseStart, setVerseStart] = useState("");
  const [chapterEnd, setChapterEnd] = useState(1);
  const [verseEnd, setVerseEnd] = useState("");
  const [passages, setPassages] = useState<Passage[]>([]);
  // ARA é a tradução principal; o catálogo confirma a disponibilidade
  // (sem chave da API.Bible, o padrão cai para a BPM local).
  const [versionCode, setVersionCode] = useState("ARA");
  const [notice, setNotice] = useState("");
  const [search, setSearch] = useState("");
  const [chaptersText, setChaptersText] = useState<BibleChapter[]>([]);
  const [loadingText, setLoadingText] = useState(false);
  const [textError, setTextError] = useState("");
  const [showText, setShowText] = useState(false);
  const [generatingStudy, setGeneratingStudy] = useState(false);
  const [selectedAudiences, setSelectedAudiences] = useState<string[]>(["adult"]);
  const [generatedStudy, setGeneratedStudy] = useState<any>(null);
  const [generationError, setGenerationError] = useState("");
  const [generationStages, setGenerationStages] = useState<GenerationStage[]>([]);
  // Quantas modalidades o pedido enviado tem (fotografia do clique): a
  // barra de progresso estima sobre esse total, mesmo se a tela mudar.
  const [generatingAudiences, setGeneratingAudiences] = useState(1);
  const [generationStartedAt, setGenerationStartedAt] = useState<number | null>(null);
  const [generationElapsed, setGenerationElapsed] = useState(0);
  const selectionRestoredRef = useRef(false);

  // Guarda a seleção na aba a cada mudança (depois da restauração, para
  // não sobrescrever o guardado com o estado inicial vazio).
  useEffect(() => {
    if (!selectionRestoredRef.current) return;
    try {
      window.sessionStorage.setItem("bep_passage_selection", JSON.stringify({
        passages: passages.map((item) => ({
          bookId: item.book.id, chapterStart: item.chapterStart, verseStart: item.verseStart,
          chapterEnd: item.chapterEnd, verseEnd: item.verseEnd,
        })),
        testament, bookId, chapterStart, chapterEnd, verseStart, verseEnd,
        versionCode, audiences: selectedAudiences,
      }));
    } catch { /* sem armazenamento: seleção vale só nesta montagem */ }
  }, [passages, testament, bookId, chapterStart, chapterEnd, verseStart, verseEnd, versionCode, selectedAudiences]);

  useEffect(() => {
    if (!generatingStudy || generationStartedAt === null) return;
    const t = window.setInterval(
      () => setGenerationElapsed(Math.floor((Date.now() - generationStartedAt) / 1000)), 1000);
    return () => window.clearInterval(t);
  }, [generatingStudy, generationStartedAt]);

  useEffect(() => {
    apiFetch("/api/v1/bible/catalog")
      .then(async (response) => {
        if (!response.ok) throw new Error("Não foi possível carregar o catálogo bíblico.");
        return response.json() as Promise<Catalog>;
      })
      .then((data) => {
        setCatalog(data);
        // Reabrir o seletor não apaga a seleção: ela fica guardada na aba
        // (sessionStorage) e é restaurada aqui, com os livros do catálogo.
        let restored = false;
        try {
          const saved = JSON.parse(window.sessionStorage.getItem("bep_passage_selection") || "null");
          if (saved && Array.isArray(saved.passages)) {
            const restoredPassages = saved.passages
              .map((item: any) => {
                const book = data.books.find((candidate) => candidate.id === item.bookId);
                return book ? { book, chapterStart: item.chapterStart, verseStart: item.verseStart ?? null, chapterEnd: item.chapterEnd, verseEnd: item.verseEnd ?? null } : null;
              })
              .filter(Boolean) as Passage[];
            if (restoredPassages.length) { setPassages(restoredPassages); restored = true; }
            if (saved.testament === "AT" || saved.testament === "NT") setTestament(saved.testament);
            if (saved.bookId && data.books.some((book) => String(book.id) === String(saved.bookId))) setBookId(String(saved.bookId));
            if (Number.isInteger(saved.chapterStart)) setChapterStart(saved.chapterStart);
            if (Number.isInteger(saved.chapterEnd)) setChapterEnd(saved.chapterEnd);
            if (typeof saved.verseStart === "string") setVerseStart(saved.verseStart);
            if (typeof saved.verseEnd === "string") setVerseEnd(saved.verseEnd);
            if (Array.isArray(saved.audiences) && saved.audiences.length) setSelectedAudiences(saved.audiences);
            if (saved.versionCode) setVersionCode(saved.versionCode);
          }
        } catch { /* seleção guardada ilegível: começa limpo */ }
        selectionRestoredRef.current = true;
        if (!restored) setBookId((current) => current || String(data.books.find((book) => book.testament === "AT")?.id ?? ""));
        const available = (version: Version) => version.can_display_full_text && version.is_available !== false;
        const preferred = data.versions.find((version) => version.code === data.default_version_code && available(version))
          ?? data.versions.find((version) => version.code === "ARA" && available(version))
          ?? data.versions.find((version) => version.code === "BPM" && available(version))
          ?? data.versions.find(available);
        if (preferred) setVersionCode((current) => {
          const savedVersion = (() => {
            try { return JSON.parse(window.sessionStorage.getItem("bep_passage_selection") || "null")?.versionCode; }
            catch { return null; }
          })();
          return savedVersion && data.versions.some((version) => version.code === savedVersion && available(version))
            ? savedVersion : preferred.code;
        });
      })
      .catch((error: unknown) => setLoadError(error instanceof Error ? error.message : "Erro ao carregar o catálogo."));
  }, []);

  const books = useMemo(() => (catalog?.books ?? []).filter((book) => book.testament === testament && book.name.toLocaleLowerCase("pt-BR").includes(search.toLocaleLowerCase("pt-BR"))), [catalog, testament, search]);
  const selectedBook = catalog?.books.find((book) => String(book.id) === bookId) ?? null;
  const selectedVersion = catalog?.versions.find((version) => version.code === versionCode) ?? null;

  function changeBook(value: string) {
    setBookId(value); setChapterStart(1); setChapterEnd(1); setVerseStart(""); setVerseEnd("");
  }
  function addPassage() {
    if (!selectedBook) return;
    if (chapterStart < 1 || chapterEnd < chapterStart || chapterEnd > selectedBook.chapter_count) {
      setNotice(`Confira os capítulos. ${selectedBook.name} tem ${selectedBook.chapter_count} capítulos.`); return;
    }
    const startVerse = verseStart.trim() ? Number(verseStart) : null;
    const endVerse = verseEnd.trim() ? Number(verseEnd) : null;
    if ((startVerse !== null && (!Number.isInteger(startVerse) || startVerse < 1)) || (endVerse !== null && (!Number.isInteger(endVerse) || endVerse < 1))) {
      setNotice("Informe números de versículos válidos ou deixe os campos vazios para selecionar capítulos inteiros."); return;
    }
    if (startVerse !== null && endVerse !== null && chapterStart === chapterEnd && endVerse < startVerse) {
      setNotice("O versículo final não pode ser anterior ao versículo inicial."); return;
    }
    if ((startVerse === null) !== (endVerse === null)) {
      setNotice("Para selecionar um intervalo de versículos, informe o versículo inicial e o final. Para capítulos inteiros, deixe os dois vazios."); return;
    }
    const candidate = { book: selectedBook, chapterStart, verseStart: startVerse, chapterEnd, verseEnd: endVerse };
    const keyOf = (item: Passage) => [item.book.id, item.chapterStart, item.verseStart ?? "", item.chapterEnd, item.verseEnd ?? ""].join(":");
    if (passages.some((item) => keyOf(item) === keyOf(candidate))) {
      setNotice(`${formatPassage(candidate)} já está na seleção — o mesmo trecho não entra duas vezes.`);
      return;
    }
    const contained = passages.some((item) => item.book.id === candidate.book.id
      && (item.chapterStart < candidate.chapterStart
        || (item.chapterStart === candidate.chapterStart
          && (item.verseStart === null || (candidate.verseStart !== null && item.verseStart <= candidate.verseStart))))
      && (item.chapterEnd > candidate.chapterEnd
        || (item.chapterEnd === candidate.chapterEnd
          && (item.verseEnd === null || (candidate.verseEnd !== null && item.verseEnd >= candidate.verseEnd)))));
    if (contained) {
      setNotice(`${formatPassage(candidate)} já está dentro de um trecho selecionado. Remova o trecho maior se quiser selecionar só esta parte.`);
      return;
    }
    setPassages((current) => [...current, candidate]);
    setChaptersText([]); setShowText(false); setNotice("Trecho adicionado à seleção.");
  }

  async function loadSelectedText() {
    if (!passages.length) { setNotice("Adicione pelo menos um trecho antes de carregar o texto."); return; }
    if (!selectedVersion?.can_display_full_text) { setNotice("Escolha uma tradução com texto disponível."); return; }
    setLoadingText(true); setTextError(""); setChaptersText([]); setShowText(true);
    try {
      const loaded: BibleChapter[] = [];
      for (const passage of passages) {
        for (let chapter = passage.chapterStart; chapter <= passage.chapterEnd; chapter += 1) {
          const params = new URLSearchParams({ version: versionCode });
          if (chapter === passage.chapterStart && passage.verseStart !== null) params.set("verse_start", String(passage.verseStart));
          if (chapter === passage.chapterEnd && passage.verseEnd !== null) params.set("verse_end", String(passage.verseEnd));
          const response = await apiFetch(`/api/v1/bible/chapter/${passage.book.id}/${chapter}?${params.toString()}`);
          const body = await response.json();
          if (!response.ok) throw new Error(body.detail || `Não foi possível carregar ${passage.book.name} ${chapter}.`);
          loaded.push(body as BibleChapter);
        }
      }
      setChaptersText(loaded);
      setGeneratedStudy(null); setGenerationError("");
      onStudyGenerated?.(null);
      const label = passages.map(formatPassage).join("; ");
      window.localStorage.setItem("bep_selected_passage", JSON.stringify({
        label,
        passages: passages.map((p) => ({ bookId: p.book.id, book: p.book.name, abbreviation: p.book.abbreviation, chapterStart: p.chapterStart, verseStart: p.verseStart, chapterEnd: p.chapterEnd, verseEnd: p.verseEnd })),
        versionCode,
      }));
      setNotice(`Texto carregado: ${label}.`);
    } catch (error) {
      setTextError(error instanceof Error ? error.message : "Não foi possível carregar o texto.");
    } finally { setLoadingText(false); }
  }

  function copyLoadedText() {
    const content = chaptersText.map((chapter) => `${chapter.book} ${chapter.chapter}\n${chapter.verses.map((verse) => `${verse.number}. ${verse.text}`).join("\n")}`).join("\n\n");
    if (navigator.clipboard?.writeText) navigator.clipboard.writeText(content).then(() => setNotice("Texto copiado para a área de transferência.")).catch(() => setNotice("Não foi possível copiar o texto neste navegador."));
  }

  function generationErrorMessage(data: any): string {
    const detail = data?.detail;
    if (detail && typeof detail === "object") {
      const message = typeof detail.message === "string" ? detail.message : "Não foi possível gerar o estudo.";
      const reasons = Array.isArray(detail.errors)
        ? detail.errors.map((item: any) => typeof item?.detail === "string" ? item.detail : item?.detail?.message).filter(Boolean)
        : [];
      return [message, ...reasons].join("\n");
    }
    return typeof detail === "string" ? detail : "Não foi possível gerar o estudo.";
  }

  /**
   * Acompanha o job de geração no backend pelo token. A geração roda em
   * segundo plano no servidor e o estudo é salvo no banco independente
   * desta tela: sair da página não perde o estudo nem a cota. Falha de
   * rede no polling não é erro da geração — tenta de novo.
   */
  async function pollGeneration(token: string, unknownLimit = 0): Promise<any> {
    let unknown = 0;
    for (;;) {
      let data: any = null;
      try {
        const response = await apiFetch(`/api/v1/studies/generate/progress/${token}`);
        if (response.ok) data = await response.json();
      } catch { /* rede oscilou; o job segue no servidor */ }
      if (data) {
        if (Array.isArray(data.stages) && data.stages.length) {
          setGenerationStages(data.stages.map((item: any) => ({ stage: String(item.stage || ""), label: String(item.label || item.stage || "Gerando…") })));
        }
        if (data.status === "done") return data.result;
        if (data.status === "error") throw new Error(data.error || "A geração não pôde ser concluída. Nenhum estudo foi salvo; confira antes de tentar de novo, porque cada tentativa consome cota.");
        if (data.status === "unknown") {
          unknown += 1;
          if (unknownLimit && unknown >= unknownLimit) {
            throw new Error("Não encontrei essa geração no servidor (ele pode ter reiniciado). Confira a biblioteca e os seus estudos antes de gerar de novo, para não gastar cota duas vezes.");
          }
        } else unknown = 0;
      }
      await new Promise((resolve) => window.setTimeout(resolve, 2000));
    }
  }

  function finishGeneration(data: any) {
    if (!data?.studies?.length) throw new Error("Nenhuma modalidade foi gerada.");
    setGeneratedStudy(data);
    onStudyGenerated?.(data);
    setNotice("Estudo gerado e salvo como rascunho privado. Ele já está na sua biblioteca, mesmo que você feche esta página.");
  }

  // Ao voltar à página, retoma o acompanhamento da geração em andamento.
  useEffect(() => {
    let saved: { token: string; audiences?: number } | null = null;
    try { saved = JSON.parse(window.sessionStorage.getItem("study-generation-job") || "null"); } catch { saved = null; }
    if (!saved?.token) return;
    let alive = true;
    setGeneratingStudy(true); setGenerationError(""); setGenerationStages([]);
    setGeneratingAudiences(Math.max(1, saved.audiences ?? 1));
    setGenerationStartedAt(Date.now()); setGenerationElapsed(0);
    (async () => {
      try {
        const result = await pollGeneration(saved!.token, 3);
        if (alive) finishGeneration(result);
      } catch (error) {
        if (alive) setGenerationError(error instanceof Error ? error.message : "A geração em andamento não pôde ser concluída.");
      } finally {
        try { window.sessionStorage.removeItem("study-generation-job"); } catch { /* ok */ }
        if (alive) setGeneratingStudy(false);
      }
    })();
    return () => { alive = false; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function requestStudy() {
    if (!chaptersText.length) return;
    if (!window.confirm(
      `Gerar aqui dentro consome a cota de IA do sistema (${selectedAudiences.length} faixa(s) marcada(s); um estudo longo pode gastar boa parte da cota gratuita do dia). ` +
      "Para não gastar cota, use o caminho por JSON acima. Gerar mesmo assim?")) return;
    // Toda tentativa, inclusive retry após falha, começa do zero: token
    // novo, etapas limpas e painel visível desde o "Preparando".
    setGeneratingStudy(true); setGenerationError(""); setGeneratedStudy(null); setGenerationStages([]);
    setGeneratingAudiences(Math.max(1, selectedAudiences.length));
    setGenerationStartedAt(Date.now()); setGenerationElapsed(0);
    const progressToken = `gen-${Date.now()}-${Math.random().toString(36).slice(2, 10)}`;
    try { window.sessionStorage.setItem("study-generation-job", JSON.stringify({ token: progressToken, audiences: selectedAudiences.length })); } catch { /* ok */ }
    try {
      const label = passages.map(formatPassage).join("; ");
      const body = { passage_label: label, version_code: versionCode, version_name: selectedVersion?.name || versionCode, audience_age_group: "adult", audiences: selectedAudiences, progress_token: progressToken, passages: passages.map((passage) => ({ reference: formatPassage(passage), book_id: passage.book.id, chapter_start: passage.chapterStart, verse_start: passage.verseStart, chapter_end: passage.chapterEnd, verse_end: passage.verseEnd, text: chaptersText.filter((chapter) => chapter.book === passage.book.name && chapter.chapter >= passage.chapterStart && chapter.chapter <= passage.chapterEnd).map((chapter) => `${chapter.book} ${chapter.chapter}\n${chapter.verses.map((verse) => `${verse.number}. ${verse.text}`).join("\n")}`).join("\n\n") })).filter((passage) => passage.text.trim().length > 0) };
      let data: any = null;
      try {
        const response = await apiFetch("/api/v1/studies/generate-set", { method: "POST", body: JSON.stringify(body) });
        data = await response.json().catch(() => ({}));
        if (!response.ok) throw new Error(generationErrorMessage(data));
      } catch (error) {
        // "Load failed" no disparo não prova que o servidor não recebeu:
        // acompanha pelo token antes de declarar falha ou gastar cota de novo.
        if (error instanceof Error && error.message && !/load failed|failed to fetch|network/i.test(error.message)) throw error;
        data = { status: "running" };
      }
      const result = data?.status === "running" || data?.status === "done"
        ? await pollGeneration(progressToken, 5)
        : data;
      finishGeneration(result);
    } catch (error) { setGenerationError(error instanceof Error ? error.message : "Erro ao solicitar o estudo."); }
    finally {
      try { window.sessionStorage.removeItem("study-generation-job"); } catch { /* ok */ }
      setGeneratingStudy(false);
    }
  }

  return (
    <section className="passage-selector panel" id="selecao-biblica">
      <div className="panel-heading"><div><div className="eyebrow">1 · COMECE POR AQUI</div><h3>Escolha passagem, tradução e faixa</h3><p>Escolha um livro, capítulo e, se desejar, um intervalo de versículos. Depois siga em cascata nesta mesma página: exporte o prompt, gere na IA externa e importe o JSON — ou carregue o texto e gere aqui dentro.</p></div><span className="panel-hint">66 LIVROS</span></div>
      {loadError && <div className="error-banner">{loadError} Confira se a migração do catálogo foi aplicada.</div>}
      {!catalog && !loadError && <p className="loading">Carregando os livros da Bíblia…</p>}
      {catalog && <>
        {/* Durante a geração o formulário inteiro trava: o pedido já foi
            enviado e mexer nos controles não muda nada no servidor —
            a tela não pode sugerir o contrário. Reabilita ao terminar
            ou falhar (generatingStudy volta a false nos dois casos). */}
        <fieldset className="generation-form-lock" disabled={generatingStudy} aria-label="Seleção da passagem e das modalidades">
        <div className="bible-form-grid">
          <div className="bible-field"><label>Testamento</label><div className="bible-toggle"><button type="button" className={testament === "AT" ? "selected" : ""} onClick={() => { setTestament("AT"); setSearch(""); const first = catalog.books.find((b) => b.testament === "AT"); if (first) changeBook(String(first.id)); }}>Antigo Testamento</button><button type="button" className={testament === "NT" ? "selected" : ""} onClick={() => { setTestament("NT"); setSearch(""); const first = catalog.books.find((b) => b.testament === "NT"); if (first) changeBook(String(first.id)); }}>Novo Testamento</button></div></div>
          <div className="bible-field"><label htmlFor="bible-search">Buscar livro</label><input id="bible-search" value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Digite o nome do livro…" /></div>
          <div className="bible-field"><label htmlFor="bible-book">Livro bíblico</label><select id="bible-book" value={bookId} onChange={(e) => changeBook(e.target.value)}>{books.map((book) => <option key={book.id} value={book.id}>{book.name} ({book.abbreviation})</option>)}</select></div>
          <div className="bible-field"><label htmlFor="bible-version">Tradução / texto</label><select id="bible-version" value={versionCode} onChange={(e) => { setVersionCode(e.target.value); setChaptersText([]); setShowText(false); }}>{catalog.versions.filter((version) => version.can_display_full_text).map((version) => <option key={version.code} value={version.code}>{version.name}</option>)}</select></div>
        </div>
        {selectedVersion?.license_name && <p className="bible-license">Licença da tradução: {selectedVersion.license_name}. O crédito da fonte será exibido junto ao texto.</p>}
        {selectedBook && <>
          <div className="chapter-range-heading"><strong>{selectedBook.name}</strong><span>{selectedBook.chapter_count} capítulos</span></div>
          <div className="bible-form-grid range-grid">
            <div className="bible-field"><label htmlFor="chapter-start">Capítulo inicial</label><select id="chapter-start" value={chapterStart} onChange={(e) => { const n = Number(e.target.value); setChapterStart(n); if (chapterEnd < n) setChapterEnd(n); }}>{Array.from({ length: selectedBook.chapter_count }, (_, i) => i + 1).map((n) => <option key={n} value={n}>{n}</option>)}</select></div>
            <div className="bible-field"><label htmlFor="verse-start">Versículo inicial (opcional)</label><input id="verse-start" type="number" min="1" value={verseStart} onChange={(e) => setVerseStart(e.target.value)} placeholder="Capítulo inteiro" /></div>
            <div className="bible-field"><label htmlFor="chapter-end">Capítulo final</label><select id="chapter-end" value={chapterEnd} onChange={(e) => setChapterEnd(Number(e.target.value))}>{Array.from({ length: selectedBook.chapter_count }, (_, i) => i + 1).filter((n) => n >= chapterStart).map((n) => <option key={n} value={n}>{n}</option>)}</select></div>
            <div className="bible-field"><label htmlFor="verse-end">Versículo final (opcional)</label><input id="verse-end" type="number" min="1" value={verseEnd} onChange={(e) => setVerseEnd(e.target.value)} placeholder="Capítulo inteiro" /></div>
          </div>
          <div className="bible-actions"><button type="button" className="secondary-action" onClick={addPassage}>+ Adicionar trecho</button><span>Deixe os versículos vazios para selecionar capítulo(s) inteiro(s).</span></div>
        </>}
        <div className="selected-passages"><div className="selected-title"><strong>Passagens selecionadas</strong><span>{passages.length} {passages.length === 1 ? "trecho" : "trechos"}</span></div>
          {passages.length === 0 ? <p className="empty-selection">Nenhum trecho adicionado ainda.</p> : <ul>{passages.map((passage, index) => <li key={`${passage.book.id}-${passage.chapterStart}-${passage.chapterEnd}-${index}`}><span>{formatPassage(passage)}</span><button type="button" aria-label={`Remover ${formatPassage(passage)}`} onClick={() => { setPassages((current) => current.filter((_, i) => i !== index)); setChaptersText([]); setShowText(false); }}>Remover</button></li>)}</ul>}
        </div>
            <div className="audience-selector" >
              <strong>Quais faixas etárias?</strong>
              <small>Marque uma, duas ou as três. Na geração aqui dentro, só as marcadas consomem cota; no caminho por JSON, cada faixa ganha um prompt separado.</small>
              <div style={{display:"grid",gap:10,marginTop:12}}>
                {[
                  {id:"child",title:"Infantil · Crianças",detail:"Linguagem simples e ilustrações lúdicas."},
                  {id:"youth",title:"Jovem · Adolescentes e jovens",detail:"Linguagem contemporânea e reflexão."},
                  {id:"adult",title:"Adulto · Estudo completo",detail:"Exegese, contexto histórico e teológico."}
                ].map((item) => <label key={item.id} style={{display:"flex",alignItems:"center",gap:12,cursor:"pointer"}}>
                  <input type="checkbox" checked={selectedAudiences.includes(item.id)} onChange={(event) => setSelectedAudiences((current) => event.target.checked ? [...current,item.id] : current.filter((value) => value !== item.id))}/>
                  <span><strong>{item.title}</strong><br/><small>{item.detail}</small></span>
                </label>)}
              </div>
            </div>
        <ExternalJsonFlow
          passageLabel={passages.map(formatPassage).join("; ")}
          versionCode={versionCode}
          versionName={selectedVersion?.name || versionCode}
          audiences={selectedAudiences}
        />
        <div className="selection-footer"><button type="button" className="primary-action" onClick={loadSelectedText} disabled={loadingText || passages.length === 0}>{loadingText ? "Carregando texto…" : "Carregar texto para ler e gerar aqui dentro"}</button>{notice && <p role="status">{notice}</p>}</div>
        {textError && <div className="error-banner">{textError}</div>}
        {showText && <section className="bible-reading" aria-live="polite">
          <div className="bible-reading-heading"><div><span className="eyebrow">TEXTO BÍBLICO</span><h4>{passages.map(formatPassage).join("; ")}</h4><p>{selectedVersion?.name}</p></div>{chaptersText.length > 0 && <button type="button" className="secondary-action" onClick={copyLoadedText}>Copiar texto</button>}</div>
          {loadingText ? <p className="loading">Buscando os capítulos selecionados…</p> : chaptersText.map((chapter, index) => <article className="bible-chapter" key={`${chapter.abbreviation}-${chapter.chapter}-${index}`}><h5>{chapter.book} {chapter.chapter}</h5><div className="bible-verses">{chapter.verses.map((verse) => <p key={verse.number}><sup>{verse.number}</sup> {verse.text}</p>)}</div>{chapter.copyright && <p className="bible-copyright">{chapter.copyright}</p>}</article>)}
          {!loadingText && chaptersText.length > 0 && <>
            <div className="bible-actions"><button type="button" className="primary-action" onClick={requestStudy} disabled={generatingStudy || selectedAudiences.length === 0}>{generatingStudy ? "Gerando estudos selecionados…" : "Gerar aqui dentro, com a IA do sistema"}</button><span>{selectedAudiences.length} modalidade(s) selecionada(s). A geração depende da configuração do administrador.</span></div>
          </>} 

        </section>}
        </fieldset>
        {generatingStudy && (
          <GenerationProgress
            stages={generationStages}
            plan={Array.from({ length: generatingAudiences }, () => STUDY_GENERATION_PLAN).flat()}
            elapsedSeconds={generationElapsed}
            note="Os controles acima ficam travados enquanto gera — o pedido já foi enviado. Pode sair desta página: a geração continua no servidor e o estudo é salvo como rascunho. Ao voltar, retomamos o acompanhamento daqui."
          />
        )}
        {generationError && <div className="error-banner">{generationError}</div>}
        <div className="notice">A ACF não foi incluída nesta primeira integração porque a Sociedade Bíblica Trinitariana limita a reprodução sem autorização a 1.100 versículos, sem formar um livro completo ou exceder metade da obra citada. Podemos solicitar autorização específica futuramente.</div>
      </>}
    </section>
  );
}
