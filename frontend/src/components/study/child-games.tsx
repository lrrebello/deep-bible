"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import { downloadApiFile, resolveApiUrl } from "@/lib/api";
import {
  BEREIA_SIGNATURE, CHILD_DEFAULT_LEVEL, CHILD_GAME_LABELS, CHILD_LEVELS,
  CHILD_LEVEL_LABELS, CHILD_LEVELED_GAMES, CHILD_MEMORY_MODE_LABELS,
  CROSSWORD_LEVELS, HANGMAN_LEVELS,
  MEMORY_LEVELS, PUZZLE_EDGE_CROP, PUZZLE_LEVELS, WORD_SEARCH_LEVELS,
  buildChildGameShareText,
  buildChildGameUrl, buildChildQuiz, buildCrossword, buildHangmanPool,
  buildWhoAmI, buildWordSearch, childStages, childWords, childWordLetters,
  childImageThumb, createChildGameCard, isChildGameKey, letterWords, memoryPairs,
  puzzleGridDimensions, sanitizeChildResult, shuffled, wordSearchLayout,
  type ChildGameKey, type ChildLevel, type ChildMemoryMode, type ChildWord,
  type ChildWordLibraryItem, type MemoryPair,
} from "@/lib/child-games";

// Jogos da faixa infantil dentro do estudo publicado do Bereia, em
// paridade com o Ecclesia Kids: memória (com biblioteca de emojis),
// quebra-cabeça arrastável, caça-palavras, cruzadas, forca, quiz, quem
// sou eu e ordenar, todos com níveis. Jogar é público, sem login: só
// usa etapas, personagens, lugares e imagens aprovadas que a vitrine
// já mostra, mais a biblioteca pública de palavras. Nada é guardado no
// servidor — sem nome da criança, sem nota, sem ranking. Emoji/imagem
// nunca aparece onde a criança precisa descobrir a palavra (entrega).
// Compartilhar aparece no fim do jogo, com cartão assinado (com a cena
// da história) e link para este estudo já no jogo certo, com o
// resultado. O PDF da história é download: com conta (vitrine).

type Props = {
  studyId: string;
  study: any;
  sceneImages: Record<number, { url: string; title: string }>;
  canDownloadPdf: boolean;
  registerHref: string;
  loginHref: string;
};

/** Pré-carrega e decodifica as imagens do jogo antes do primeiro toque:
 * a carta só monta o <img> ao abrir, então sem isto o toque pagava o
 * download + decode da cena inteira. */
function usePreloadImages(urls: (string | undefined)[]) {
  const key = urls.filter(Boolean).join("|");
  useEffect(() => {
    if (!key) return;
    for (const url of key.split("|")) {
      const image = new Image();
      image.decoding = "async";
      image.src = url;
      image.decode?.().catch(() => undefined);
    }
  }, [key]);
}

function ShareResult({ studyId, title, passageLabel, game, result, imageUrl }: {
  studyId: string; title: string; passageLabel?: string;
  game: ChildGameKey; result: string; imageUrl?: string;
}) {
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const url = buildChildGameUrl(
    typeof window === "undefined" ? "" : window.location.origin, studyId, game, result);
  const shareText = buildChildGameShareText(title, game, result);

  async function share() {
    setBusy(true);
    setMessage("");
    try {
      const card = await createChildGameCard({ title, passageLabel, game, result, imageUrl });
      const nav = navigator as Navigator & { canShare?: (data: ShareData) => boolean };
      // Com arquivo, SEM campo title e com o link dentro do texto: o
      // Facebook descarta o compartilhamento com title+arquivo e, sem
      // o link no texto, a postagem ficava só com a imagem (reclamação
      // do Lucas, 2026-12-30). O cartão já traz a cena da história.
      if (card && nav.share && nav.canShare?.({ files: [card] })) {
        await nav.share({ text: `${shareText}\n${url}`, files: [card] });
        return;
      }
      if (nav.share) {
        await nav.share({ text: shareText, url });
        return;
      }
      await navigator.clipboard.writeText(`${shareText}\n${url}`);
      setMessage("Texto e link copiados — cole onde for compartilhar.");
    } catch (error) {
      if ((error as Error)?.name !== "AbortError") {
        setMessage("Não deu para compartilhar agora. Copie o endereço da página.");
      }
    } finally {
      setBusy(false);
    }
  }

  async function downloadCard() {
    setBusy(true);
    try {
      const card = await createChildGameCard({ title, passageLabel, game, result, imageUrl });
      if (!card) throw new Error("cartão indisponível");
      const objectUrl = URL.createObjectURL(card);
      const link = document.createElement("a");
      link.href = objectUrl;
      link.download = card.name;
      link.click();
      window.setTimeout(() => URL.revokeObjectURL(objectUrl), 4000);
      setMessage("Cartão baixado — poste a imagem com o link do estudo.");
    } catch {
      setMessage("Não foi possível gerar o cartão agora.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="child-game-share">
      <p role="status">🎉 {result}</p>
      <div className="child-game-share-actions">
        <button type="button" className="primary-action" disabled={busy} onClick={share}>
          📤 Compartilhar resultado
        </button>
        <button type="button" className="secondary-action" disabled={busy} onClick={downloadCard}>
          🖼️ Baixar cartão
        </button>
      </div>
      {message && <p role="status" className="notice">{message}</p>}
    </div>
  );
}

function LevelSelector({ level, onChange }: {
  level: ChildLevel; onChange: (level: ChildLevel) => void;
}) {
  return (
    <div className="child-level-selector" role="group" aria-label="Nível do jogo">
      <span className="child-level-label">Nível:</span>
      {CHILD_LEVELS.map((item) => (
        <button key={item} type="button" aria-pressed={level === item}
          className={level === item ? "child-level-button active" : "child-level-button"}
          onClick={() => onChange(item)}>
          {CHILD_LEVEL_LABELS[item]}
        </button>
      ))}
    </div>
  );
}

type MemoryCard = MemoryPair & { id: number };

function MemoryGame({ pairs, level, mode, onFinish }: {
  pairs: MemoryPair[]; level: ChildLevel; mode: ChildMemoryMode;
  onFinish: (result: string) => void;
}) {
  const config = MEMORY_LEVELS[level];
  const [round, setRound] = useState(0);
  const cards = useMemo<MemoryCard[]>(() => shuffled(
    pairs.flatMap((item) => [item, item]).map((item, index) => ({ ...item, id: index })),
  ), [pairs, round]);
  const [open, setOpen] = useState<number[]>([]);
  const [matched, setMatched] = useState<Set<string>>(new Set());
  const [attempts, setAttempts] = useState(0);
  const [peeking, setPeeking] = useState(false);
  const [peeksLeft, setPeeksLeft] = useState<number | null>(config.peeks);
  const finished = matched.size === pairs.length && pairs.length > 0;
  usePreloadImages(pairs.map((pair) => childImageThumb(pair.imageUrl, 480)));
  useEffect(() => {
    if (finished) onFinish(`Achou ${pairs.length} pares em ${attempts} tentativas.`);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [finished]);

  function flip(card: MemoryCard) {
    if (peeking || open.includes(card.id) || matched.has(card.pair) || open.length >= 2) return;
    const next = [...open, card.id];
    setOpen(next);
    if (next.length === 2) {
      setAttempts((value) => value + 1);
      const [first, second] = next.map((id) => cards.find((item) => item.id === id)!);
      if (first.pair === second.pair) {
        setMatched((value) => new Set(value).add(first.pair));
        setOpen([]);
      } else {
        window.setTimeout(() => setOpen([]), 900);
      }
    }
  }

  function peek() {
    if (peeking || finished || (peeksLeft !== null && peeksLeft <= 0)) return;
    if (peeksLeft !== null) setPeeksLeft(peeksLeft - 1);
    setPeeking(true);
    window.setTimeout(() => setPeeking(false), config.peekMs);
  }

  const peekLabel = peeksLeft === null
    ? `👀 Espiar (${(config.peekMs / 1000).toLocaleString("pt-BR")}s)`
    : `👀 Espiar (${(config.peekMs / 1000).toLocaleString("pt-BR")}s · restam ${peeksLeft})`;

  return (
    <div>
      <p className="child-game-hint">
        Toque em duas cartas e ache os {pairs.length} pares
        {mode === "emojis" ? " — emoji grande e palavra embaixo" : " das cenas da história"}.
        Tentativas: {attempts}
      </p>
      <div className="child-memory-grid">
        {cards.map((card) => {
          const visible = peeking || open.includes(card.id) || matched.has(card.pair);
          return (
            <button key={card.id} type="button"
              className={`child-memory-card${visible ? " is-open" : ""}${matched.has(card.pair) ? " is-matched" : ""}`}
              aria-label={visible ? card.label : "Carta virada"} onClick={() => flip(card)}>
              {!visible && <span aria-hidden="true">✦</span>}
              {visible && card.emoji && (
                <span className="child-memory-emoji">
                  <span aria-hidden="true">{card.emoji}</span>
                  <small>{card.label}</small>
                </span>
              )}
              {visible && !card.emoji && card.imageUrl && card.kind === "cena" && (
                <span className="child-memory-scene">
                  <img src={childImageThumb(card.imageUrl, 480)} alt="" decoding="async" />
                  <small className="child-memory-scene-label">{card.label}</small>
                </span>
              )}
              {visible && !card.emoji && card.imageUrl && card.kind !== "cena" && (
                <img src={childImageThumb(card.imageUrl, 480)} alt={card.label} decoding="async" />
              )}
              {visible && !card.imageUrl && !card.emoji && card.initial && (
                <span className="child-memory-initial">
                  <strong aria-hidden="true">{card.initial}</strong>
                  <small>{card.label}</small>
                </span>
              )}
              {visible && !card.imageUrl && !card.emoji && !card.initial && (
                <span>{card.label}</span>
              )}
            </button>
          );
        })}
      </div>
      <div className="child-game-actions">
        <button type="button" className="secondary-action" onClick={peek}
          disabled={peeking || finished || (peeksLeft !== null && peeksLeft <= 0)}>
          {peekLabel}
        </button>
        <button type="button" className="secondary-action" onClick={() => {
          setRound((value) => value + 1); setOpen([]); setMatched(new Set());
          setAttempts(0); setPeeking(false); setPeeksLeft(config.peeks);
        }}>Jogar de novo</button>
      </div>
    </div>
  );
}

// Quebra-cabeça: arrastar com o dedo/mouse (Pointer Events, fantasma
// seguindo o dedo e casa alvo destacada) e toque curto tocar-trocar.
// Igual ao Ecclesia, o tabuleiro nasce na proporção natural da imagem
// escolhida: forçar quadrado deformava retrato/paisagem ao trocar de
// imagem, inclusive a peça fantasma durante o arrasto. A grade também
// acompanha a proporção (puzzleGridDimensions): 5×5 numa panorâmica
// virava tiras achatadas e o beta leu "imagem achatada, cortando os
// cantos" no iPad. A peça usa só a parte interna da imagem (margem
// de 7% de cada lado): a moldura da ilustração não entrega as peças
// de borda/canto — e a prévia mostra esse mesmo enquadramento, para
// comparar sem o canto sumir entre tabuleiro e imagem. Miniatura do
// seletor nasce na proporção natural, sem faixa preta achatando a
// panorâmica num quadrado. Borda verde na peça certa só no fácil, e
// peça certa nunca fica bloqueada.
function PuzzleGame({ images, level, title, onFinish, onReset }: {
  images: { url: string; title: string }[];
  level: ChildLevel; title: string; onFinish: (result: string) => void;
  onReset: () => void;
}) {
  const size = PUZZLE_LEVELS[level].size;
  const [imageIndex, setImageIndex] = useState(0);
  const [showPreview, setShowPreview] = useState(false);
  const [tiles, setTiles] = useState<number[]>(
    () => shuffled(Array.from({ length: size * size }, (_, index) => index)));
  const [selected, setSelected] = useState<number | null>(null);
  const [moves, setMoves] = useState(0);
  const [drag, setDrag] = useState<{
    from: number; x: number; y: number; over: number | null;
    tileWidth: number; tileHeight: number;
  } | null>(null);
  const [naturalRatios, setNaturalRatios] = useState<Record<string, number>>({});
  const pressRef = useRef<{
    pointerId: number; position: number; x: number; y: number;
    dragging: boolean; tileWidth: number; tileHeight: number;
  } | null>(null);
  const suppressClickRef = useRef(false);
  const image = images[Math.min(imageIndex, images.length - 1)];
  const imageUrl = childImageThumb(image.url, 768) ?? image.url;
  const imageRatio = Math.min(10, Math.max(0.1, naturalRatios[imageUrl] || 1));
  const { cols, rows } = puzzleGridDimensions(size, imageRatio);
  const solved = useMemo(
    () => Array.from({ length: cols * rows }, (_, index) => index), [cols, rows]);
  const imageUrlsKey = images.map((item) => childImageThumb(item.url, 768)).join("|");
  usePreloadImages(images.map((item) => childImageThumb(item.url, 768)));
  // Mede todas as imagens do seletor antes da troca: ao escolher outra
  // proporção, tabuleiro/peças/fantasma já nascem certos, sem pulo nem
  // deformação no meio do arrasto.
  useEffect(() => {
    let alive = true;
    for (const url of imageUrlsKey.split("|").filter(Boolean)) {
      const probe = new Image();
      probe.onload = () => {
        if (!alive || probe.naturalWidth <= 0 || probe.naturalHeight <= 0) return;
        const ratio = probe.naturalWidth / probe.naturalHeight;
        setNaturalRatios((old) => old[url] === ratio ? old : { ...old, [url]: ratio });
      };
      probe.onerror = () => {
        if (!alive) return;
        setNaturalRatios((old) => old[url] ? old : { ...old, [url]: 1 });
      };
      probe.src = url;
    }
    return () => { alive = false; };
  }, [imageUrlsKey]);
  // A proporção medida pode mudar a grade (ex.: 5×5 provisório vira
  // 7×3 na panorâmica): reembaralha no total certo, sem peça faltando
  // nem sobrando, e zera seleção/arrasto da grade anterior.
  useEffect(() => {
    setTiles((old) => old.length === solved.length ? old : shuffled(solved));
    setSelected(null);
    setDrag(null);
    pressRef.current = null;
  }, [solved]);
  const finished = tiles.length === solved.length
    && tiles.every((tile, index) => tile === index) && moves > 0;
  useEffect(() => {
    if (finished) onFinish(`Montou o quebra-cabeça em ${moves} movimentos.`);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [finished]);

  function reset(nextImageIndex = imageIndex) {
    // Trocar de imagem (ou embaralhar) recomeça a partida inteira:
    // sem seleção/arrasto/prévia da imagem anterior e sem o cartão de
    // resultado da partida já concluída vazando para a nova.
    setImageIndex(nextImageIndex);
    setTiles(shuffled(solved));
    setSelected(null);
    setMoves(0);
    setShowPreview(false);
    setDrag(null);
    pressRef.current = null;
    suppressClickRef.current = false;
    onReset();
  }

  function swap(a: number, b: number) {
    if (a === b || finished) return;
    const next = [...tiles];
    [next[a], next[b]] = [next[b], next[a]];
    setTiles(next);
    setSelected(null);
    setMoves((value) => value + 1);
  }

  function tap(position: number) {
    if (finished) return;
    if (selected === null) { setSelected(position); return; }
    if (selected === position) { setSelected(null); return; }
    swap(selected, position);
  }

  function tileStyle(tile: number): React.CSSProperties {
    // Margem interna de 7% de cada lado: a grade recorta os 86% do
    // meio, igual nos dois eixos — ampliação uniforme, sem deformar.
    // Cada eixo tem sua escala (colunas ≠ linhas na panorâmica).
    const inner = 1 - 2 * PUZZLE_EDGE_CROP;
    const scaleX = cols / inner;
    const scaleY = rows / inner;
    const position = (index: number, count: number, scale: number) => {
      const fraction = PUZZLE_EDGE_CROP + index * (inner / count);
      return `${(fraction * scale / (scale - 1)) * 100}%`;
    };
    return {
      backgroundImage: `url("${imageUrl}")`,
      // Largura em % e altura automática: o recorte mantém a proporção
      // natural; largura+altura em % esticava retrato/paisagem.
      backgroundSize: `${scaleX * 100}% auto`,
      backgroundPosition:
        `${position(tile % cols, cols, scaleX)} ${position(Math.floor(tile / cols), rows, scaleY)}`,
    };
  }

  function onPointerDown(event: React.PointerEvent<HTMLButtonElement>, position: number) {
    if (finished || pressRef.current) return;
    const rect = event.currentTarget.getBoundingClientRect();
    pressRef.current = {
      pointerId: event.pointerId, position,
      x: event.clientX, y: event.clientY, dragging: false,
      tileWidth: rect.width, tileHeight: rect.height,
    };
    try { event.currentTarget.setPointerCapture(event.pointerId); } catch { /* sem captura, toque continua */ }
  }

  function onPointerMove(event: React.PointerEvent<HTMLButtonElement>) {
    const press = pressRef.current;
    if (!press || press.pointerId !== event.pointerId || finished) return;
    const distance = Math.hypot(event.clientX - press.x, event.clientY - press.y);
    if (!press.dragging && distance < 10) return;
    press.dragging = true;
    const target = document.elementFromPoint(event.clientX, event.clientY)
      ?.closest("[data-puzzle-position]") as HTMLElement | null;
    const over = target ? Number(target.dataset.puzzlePosition) : null;
    setDrag({
      from: press.position, x: event.clientX, y: event.clientY,
      over: Number.isFinite(over) ? over : null,
      tileWidth: press.tileWidth, tileHeight: press.tileHeight,
    });
  }

  function onPointerUp(event: React.PointerEvent<HTMLButtonElement>, position: number) {
    const press = pressRef.current;
    if (press && press.pointerId !== event.pointerId) return;
    pressRef.current = null;
    suppressClickRef.current = true;
    window.setTimeout(() => { suppressClickRef.current = false; }, 0);
    if (!press || finished) { setDrag(null); return; }
    if (press.dragging) {
      const target = document.elementFromPoint(event.clientX, event.clientY)
        ?.closest("[data-puzzle-position]") as HTMLElement | null;
      const over = target ? Number(target.dataset.puzzlePosition) : null;
      setDrag(null);
      if (over !== null && Number.isFinite(over) && over !== press.position) {
        swap(press.position, over);
      }
      return;
    }
    tap(position);
  }

  return (
    <div>
      <p className="child-game-hint">
        Arraste uma peça para trocar de lugar, ou toque em duas peças. Movimentos: {moves}
      </p>
      {images.length > 1 && (
        <div className="child-puzzle-picker" role="group" aria-label="Escolher imagem do quebra-cabeça">
          {images.map((item, index) => {
            // Miniatura na proporção natural da imagem: quadrado fixo
            // com faixa preta achatava a panorâmica no seletor.
            const thumbRatio = Math.min(3, Math.max(0.4,
              naturalRatios[childImageThumb(item.url, 768) ?? item.url] || 1.5));
            return (
            <button key={item.url} type="button" aria-pressed={index === imageIndex}
              className={index === imageIndex ? "child-puzzle-thumb active" : "child-puzzle-thumb"}
              style={{ aspectRatio: `${thumbRatio} / 1` }}
              aria-label={`Imagem ${index + 1}${item.title ? `: ${item.title}` : ""}`}
              onClick={() => reset(index)}>
              <img src={childImageThumb(item.url, 320)} alt="" decoding="async" />
            </button>
            );
          })}
        </div>
      )}
      <div key={image.url} className="child-puzzle-grid" role="group"
        aria-label={`Quebra-cabeça: ${title}`}
        style={{
          "--child-puzzle-ratio": imageRatio,
          aspectRatio: `${imageRatio} / 1`,
          gridTemplateColumns: `repeat(${cols}, minmax(0, 1fr))`,
          gridTemplateRows: `repeat(${rows}, minmax(0, 1fr))`,
        } as React.CSSProperties}>
        {tiles.map((tile, position) => (
          <button key={position} type="button" data-puzzle-position={position}
            className={[
              "child-puzzle-tile",
              selected === position ? "is-selected" : "",
              // Borda verde só no fácil: nos outros níveis entrega demais.
              level === "facil" && tile === position ? "is-right" : "",
              drag?.from === position ? "is-drag-source" : "",
              drag && drag.over === position && drag.from !== position ? "is-drop-target" : "",
            ].filter(Boolean).join(" ")}
            aria-label={`Peça na posição ${position + 1}${selected === position ? ", selecionada" : ""}`}
            style={tileStyle(tile)}
            onPointerDown={(event) => onPointerDown(event, position)}
            onPointerMove={onPointerMove}
            onPointerUp={(event) => onPointerUp(event, position)}
            onPointerCancel={(event) => {
              if (pressRef.current?.pointerId === event.pointerId) {
                pressRef.current = null; setDrag(null);
              }
            }}
            onClick={(event) => {
              // Teclado (Enter/Espaço) chega sem pointer: tocar-trocar.
              if (event.detail === 0 && !suppressClickRef.current) tap(position);
            }} />
        ))}
      </div>
      {drag && (
        <div className="child-puzzle-ghost" aria-hidden="true"
          style={{
            ...tileStyle(tiles[drag.from]),
            width: drag.tileWidth, height: drag.tileHeight,
            left: drag.x, top: drag.y,
          }} />
      )}
      {showPreview && (
        // Mesmo enquadramento do tabuleiro (recorte interno de 7%):
        // comparar peça com a imagem inteira fazia o canto parecer
        // cortado e a imagem, achatada. Aqui é a imagem como ela
        // está no quebra-cabeça, na mesma largura e proporção.
        <div className="child-puzzle-preview"
          style={{
            "--child-puzzle-ratio": imageRatio,
            aspectRatio: `${imageRatio} / 1`,
          } as React.CSSProperties}>
          <img src={childImageThumb(image.url, 768)}
            alt={image.title || `Imagem do quebra-cabeça: ${title}`} />
        </div>
      )}
      <div className="child-game-actions">
        <button type="button" className="secondary-action"
          onClick={() => setShowPreview((value) => !value)}>
          {showPreview ? "Esconder a imagem" : "👁️ Ver a imagem"}
        </button>
        <button type="button" className="secondary-action" onClick={() => reset()}>
          Embaralhar de novo
        </button>
      </div>
    </div>
  );
}

// Caça-palavras: tocar na primeira e na última letra, ou arrastar a
// seleção. A lista mostra só a palavra escrita — sem emoji, que
// entregaria o que procurar. No celular (mesma correção do Ecclesia):
// fácil/médio em grade de 8 colunas cabendo inteira na tela, letras
// grandes; difícil com zoom e mover dentro do próprio quadro (pinça,
// botões e modo mover), sem rolar nem ampliar a página.
function WordSearchGame({ words, level, onFinish }: {
  words: ChildWord[]; level: ChildLevel; onFinish: (result: string) => void;
}) {
  const config = WORD_SEARCH_LEVELS[level];
  const [round, setRound] = useState(0);
  const [compact, setCompact] = useState(false);
  useEffect(() => {
    const mq = window.matchMedia("(max-width: 640px)");
    const apply = () => setCompact(mq.matches);
    apply();
    mq.addEventListener("change", apply);
    return () => mq.removeEventListener("change", apply);
  }, []);
  const layout = wordSearchLayout(level, compact);
  const zoomMode = compact && layout.zoom;
  const puzzle = useMemo(
    () => buildWordSearch(words, level, Math.random, compact),
    [words, level, round, compact]);
  const [found, setFound] = useState<Set<string>>(new Set());
  const [start, setStart] = useState<{ row: number; col: number } | null>(null);
  const [current, setCurrent] = useState<{ row: number; col: number } | null>(null);
  const [hintsLeft, setHintsLeft] = useState<number | null>(config.hints);
  const [hintLetters, setHintLetters] = useState<string | null>(null);
  const [message, setMessage] = useState("");
  const [moveMode, setMoveMode] = useState(false);
  const [view, setView] = useState({ scale: 0.85, x: 0, y: 0 });
  const viewportRef = useRef<HTMLDivElement | null>(null);
  const pointersRef = useRef(new Map<number, { x: number; y: number }>());
  const gestureRef = useRef<any>(null);
  const suppressClickRef = useRef(false);
  const finished = puzzle.placements.length > 0 && found.size === puzzle.placements.length;
  useEffect(() => {
    if (finished) onFinish(`Achou ${puzzle.placements.length} palavras no caça-palavras.`);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [finished]);
  useEffect(() => {
    setFound(new Set()); setStart(null); setCurrent(null);
    setHintsLeft(config.hints); setHintLetters(null); setMessage("");
    setMoveMode(false); setView({ scale: 0.85, x: 0, y: 0 });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [compact]);

  const cellKey = (row: number, col: number) => `${row},${col}`;
  const foundCells = new Set<string>();
  const hintCells = new Set<string>();
  for (const placement of puzzle.placements) {
    if (found.has(placement.letters)) {
      placement.cells.forEach((cell) => foundCells.add(cellKey(cell.row, cell.col)));
    }
    if (hintLetters === placement.letters && !found.has(placement.letters)) {
      placement.cells.forEach((cell) => hintCells.add(cellKey(cell.row, cell.col)));
    }
  }
  const selectionCells = new Set<string>();
  if (start && current && (start.row === current.row || start.col === current.col)) {
    const dr = Math.sign(current.row - start.row);
    const dc = Math.sign(current.col - start.col);
    const length = Math.max(Math.abs(current.row - start.row), Math.abs(current.col - start.col));
    for (let i = 0; i <= length; i += 1) {
      selectionCells.add(cellKey(start.row + dr * i, start.col + dc * i));
    }
  } else if (start) {
    selectionCells.add(cellKey(start.row, start.col));
  }

  function completeSelection(
    from: { row: number; col: number }, to: { row: number; col: number },
  ) {
    setStart(null);
    setCurrent(null);
    if (from.row !== to.row && from.col !== to.col) {
      setMessage("As palavras estão na horizontal ou na vertical. Tente de novo!");
      return;
    }
    const dr = Math.sign(to.row - from.row);
    const dc = Math.sign(to.col - from.col);
    const length = Math.max(Math.abs(to.row - from.row), Math.abs(to.col - from.col)) + 1;
    const selected = new Set(Array.from({ length }, (_, i) =>
      cellKey(from.row + dr * i, from.col + dc * i)));
    const hit = puzzle.placements.find((placement) =>
      !found.has(placement.letters)
      && placement.cells.length === selected.size
      && placement.cells.every((cell) => selected.has(cellKey(cell.row, cell.col))));
    if (hit) {
      setFound((value) => new Set(value).add(hit.letters));
      if (hintLetters === hit.letters) setHintLetters(null);
      setMessage(`Achou “${hit.word}”! 🎉`);
    } else if (length > 1) {
      setMessage("Não foi dessa vez. Olhe a lista e tente outra vez! 🙂");
    }
  }

  function cellFromPoint(x: number, y: number) {
    const target = document.elementFromPoint(x, y)
      ?.closest("[data-wordsearch-cell]") as HTMLElement | null;
    if (!target) return null;
    const [row, col] = String(target.dataset.wordsearchCell).split(",").map(Number);
    return Number.isFinite(row) && Number.isFinite(col) ? { row, col } : null;
  }

  // Toque curto marca a primeira letra e espera a última; arrastar
  // seleciona direto. No zoom, dois dedos são pinça e o modo mover
  // arrasta o quadro — nada disso mexe na página.
  function onPointerDown(event: React.PointerEvent<HTMLDivElement>) {
    if (finished) return;
    pointersRef.current.set(event.pointerId, { x: event.clientX, y: event.clientY });
    if (pointersRef.current.size === 2) {
      const [a, b] = [...pointersRef.current.values()];
      gestureRef.current = {
        type: "pinch",
        dist: Math.hypot(a.x - b.x, a.y - b.y),
        mid: { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 },
        view,
      };
      setCurrent(null);
      return;
    }
    if (zoomMode && moveMode) {
      gestureRef.current = { type: "pan", x: event.clientX, y: event.clientY, view };
      return;
    }
    const cell = cellFromPoint(event.clientX, event.clientY);
    if (!cell) return;
    if (start && (start.row !== cell.row || start.col !== cell.col)) {
      suppressClickRef.current = true;
      completeSelection(start, cell);
      return;
    }
    if (start && start.row === cell.row && start.col === cell.col) {
      suppressClickRef.current = true;
      setStart(null); setCurrent(null);
      return;
    }
    gestureRef.current = { type: "select", ...cell, dragging: false };
    setStart(cell);
    setCurrent(cell);
  }

  function onPointerMove(event: React.PointerEvent<HTMLDivElement>) {
    if (!pointersRef.current.has(event.pointerId)) return;
    pointersRef.current.set(event.pointerId, { x: event.clientX, y: event.clientY });
    const gesture = gestureRef.current;
    if (!gesture) return;
    if (gesture.type === "pinch" && pointersRef.current.size === 2) {
      const [a, b] = [...pointersRef.current.values()];
      const dist = Math.hypot(a.x - b.x, a.y - b.y);
      const mid = { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 };
      setView(clampView({
        scale: gesture.view.scale * (dist / gesture.dist),
        x: gesture.view.x + (mid.x - gesture.mid.x),
        y: gesture.view.y + (mid.y - gesture.mid.y),
      }));
    } else if (gesture.type === "pan") {
      setView(clampView({
        ...gesture.view,
        x: gesture.view.x + event.clientX - gesture.x,
        y: gesture.view.y + event.clientY - gesture.y,
      }));
    } else if (gesture.type === "select") {
      const cell = cellFromPoint(event.clientX, event.clientY);
      if (!cell) return;
      if (cell.row !== gesture.row || cell.col !== gesture.col) gesture.dragging = true;
      setCurrent(cell);
    }
  }

  function onPointerUp(event: React.PointerEvent<HTMLDivElement>) {
    pointersRef.current.delete(event.pointerId);
    if (pointersRef.current.size > 0) return;
    const gesture = gestureRef.current;
    gestureRef.current = null;
    if (!gesture) return;
    if (gesture.type === "select") {
      const cell = cellFromPoint(event.clientX, event.clientY) ?? current;
      if (gesture.dragging && cell
        && (cell.row !== gesture.row || cell.col !== gesture.col)) {
        suppressClickRef.current = true;
        completeSelection({ row: gesture.row, col: gesture.col }, cell);
      }
    } else {
      suppressClickRef.current = true;
    }
  }

  function clickCell(row: number, col: number) {
    // Teclado (Enter/Espaço) chega sem pointer; toque já foi tratado.
    if (suppressClickRef.current) { suppressClickRef.current = false; return; }
    if (finished) return;
    if (!start) { setStart({ row, col }); setCurrent({ row, col }); return; }
    if (start.row === row && start.col === col) {
      setStart(null); setCurrent(null); return;
    }
    completeSelection(start, { row, col });
  }

  function clampView(next: { scale: number; x: number; y: number }) {
    const scale = Math.min(1.6, Math.max(0.6, next.scale));
    const vp = viewportRef.current;
    const gridW = puzzle.size * 45 - 3;
    const gridH = puzzle.rows * 45 - 3;
    const vw = vp ? vp.clientWidth : 320;
    const vh = vp ? vp.clientHeight : 440;
    return {
      scale,
      x: Math.min(0, Math.max(Math.min(0, vw - gridW * scale), next.x)),
      y: Math.min(0, Math.max(Math.min(0, vh - gridH * scale), next.y)),
    };
  }
  function zoomBy(factor: number) {
    setView((value) => clampView({ ...value, scale: value.scale * factor }));
  }

  function useHint() {
    if (hintsLeft !== null && hintsLeft <= 0) return;
    const next = puzzle.placements.find((placement) => !found.has(placement.letters));
    if (!next) return;
    if (hintsLeft !== null) setHintsLeft(hintsLeft - 1);
    setHintLetters(next.letters);
    setMessage(`Dica: procure “${next.word}” onde está destacado.`);
  }

  if (!puzzle.placements.length) {
    return <p className="notice">Esta história ainda não tem palavras suficientes para o caça-palavras.</p>;
  }
  const grid = (
    <div className={[
        "child-wordsearch-grid",
        compact && !zoomMode ? "is-fit" : "",
        zoomMode ? "is-zoom" : "",
      ].filter(Boolean).join(" ")}
      role="group" aria-label="Grade do caça-palavras"
      style={{
        gridTemplateColumns: zoomMode
          ? `repeat(${puzzle.size}, 42px)`
          : `repeat(${puzzle.size}, minmax(0, 1fr))`,
        ...(zoomMode
          ? { transform: `translate(${view.x}px, ${view.y}px) scale(${view.scale})` }
          : {}),
      }}
      onPointerDown={onPointerDown}
      onPointerMove={onPointerMove}
      onPointerUp={onPointerUp}
      onPointerCancel={onPointerUp}>
      {puzzle.grid.map((row, rowIndex) => row.map((letter, colIndex) => {
        const key = cellKey(rowIndex, colIndex);
        return (
          <button key={key} type="button" data-wordsearch-cell={key}
            className={[
              "child-wordsearch-cell",
              foundCells.has(key) ? "is-found" : "",
              hintCells.has(key) ? "is-hint" : "",
              selectionCells.has(key) ? "is-selected" : "",
            ].filter(Boolean).join(" ")}
            aria-label={`Letra ${letter}, linha ${rowIndex + 1}, coluna ${colIndex + 1}`}
            onClick={() => clickCell(rowIndex, colIndex)}>
            {letter}
          </button>
        );
      }))}
    </div>
  );
  return (
    <div>
      <p className="child-game-hint">
        Ache as palavras da história: toque na primeira e na última letra, ou arraste.
        Achou {found.size} de {puzzle.placements.length}.
      </p>
      <ul className="child-wordsearch-words">
        {puzzle.placements.map((placement) => (
          <li key={placement.letters}
            className={found.has(placement.letters) ? "is-found" : ""}>
            {placement.word}
          </li>
        ))}
      </ul>
      {zoomMode && (
        <div className="child-zoom-controls" role="group" aria-label="Zoom do quadro">
          <button type="button" className="secondary-action" onClick={() => zoomBy(1.25)}>
            🔍 Aproximar
          </button>
          <button type="button" className="secondary-action" onClick={() => zoomBy(0.8)}>
            🔎 Afastar
          </button>
          <button type="button" className="secondary-action" aria-pressed={moveMode}
            onClick={() => setMoveMode((value) => !value)}>
            {moveMode ? "👆 Escolher letras" : "✋ Mover quadro"}
          </button>
          <span className="child-game-hint">
            {moveMode ? "Arraste para mover o quadro."
              : "Arraste sobre a palavra; dois dedos aproximam e movem."}
          </span>
        </div>
      )}
      {zoomMode
        ? <div className="child-wordsearch-viewport" ref={viewportRef}>{grid}</div>
        : grid}
      {message && <p role="status">{message}</p>}
      <div className="child-game-actions">
        <button type="button" className="secondary-action" onClick={useHint}
          disabled={finished || (hintsLeft !== null && hintsLeft <= 0)}>
          💡 Dica{hintsLeft === null ? "" : ` (restam ${hintsLeft})`}
        </button>
        <button type="button" className="secondary-action" onClick={() => {
          setRound((value) => value + 1); setFound(new Set()); setStart(null);
          setCurrent(null); setHintsLeft(config.hints); setHintLetters(null); setMessage("");
          setMoveMode(false); setView({ scale: 0.85, x: 0, y: 0 });
        }}>Jogar de novo</button>
      </div>
    </div>
  );
}

// Palavras cruzadas: uma caixinha por letra, dicas numeradas só em
// texto (sem emoji). Mostrar as respostas encerra a partida sem
// compartilhar — vale jogar de novo para valer.
function CrosswordGame({ words, level, onFinish }: {
  words: ChildWord[]; level: ChildLevel; onFinish: (result: string) => void;
}) {
  const [round, setRound] = useState(0);
  const puzzle = useMemo(() => buildCrossword(words, level), [words, level, round]);
  const [values, setValues] = useState<Record<string, string>>({});
  const [checked, setChecked] = useState(false);
  const [revealed, setRevealed] = useState(false);
  const [message, setMessage] = useState("");
  const inputsRef = useRef(new Map<string, HTMLInputElement>());
  const cellKey = (row: number, col: number) => `${row},${col}`;
  const numbers = new Map<string, number>();
  for (const entry of puzzle.entries) {
    numbers.set(cellKey(entry.row, entry.col), entry.number);
  }
  const allCorrect = puzzle.entries.length > 0 && puzzle.grid.every((row, rowIndex) =>
    row.every((letter, colIndex) => letter === null
      || childWordLetters(values[cellKey(rowIndex, colIndex)] ?? "") === letter));
  useEffect(() => {
    if (allCorrect && !revealed) {
      onFinish(`Completou as palavras cruzadas com ${puzzle.entries.length} palavras da história.`);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [allCorrect, revealed]);

  function advance(row: number, col: number) {
    const candidates = [
      [row, col + 1], [row + 1, col],
    ].filter(([r, c]) => puzzle.grid[r]?.[c]);
    const next = candidates[0];
    if (next) inputsRef.current.get(cellKey(next[0], next[1]))?.focus();
  }

  function check() {
    setChecked(true);
    let wrong = 0;
    let empty = 0;
    puzzle.grid.forEach((row, rowIndex) => row.forEach((letter, colIndex) => {
      if (!letter) return;
      const value = childWordLetters(values[cellKey(rowIndex, colIndex)] ?? "");
      if (!value) empty += 1;
      else if (value !== letter) wrong += 1;
    }));
    if (allCorrect) setMessage("Tudo certo! 🎉");
    else if (wrong) setMessage(`${wrong} ${wrong === 1 ? "letra está" : "letras estão"} erradas — marcadas em vermelho.`);
    else setMessage(`Faltam ${empty} ${empty === 1 ? "letra" : "letras"}. Você consegue!`);
  }

  function reveal() {
    const filled: Record<string, string> = {};
    puzzle.grid.forEach((row, rowIndex) => row.forEach((letter, colIndex) => {
      if (letter) filled[cellKey(rowIndex, colIndex)] = letter;
    }));
    setValues(filled);
    setRevealed(true);
    setChecked(false);
    setMessage("Respostas mostradas. Jogue de novo para completar sozinho e compartilhar!");
  }

  if (!puzzle.entries.length) {
    return <p className="notice">Esta história ainda não tem palavras suficientes para as cruzadas.</p>;
  }
  const across = puzzle.entries.filter((entry) => entry.direction === "across");
  const down = puzzle.entries.filter((entry) => entry.direction === "down");
  return (
    <div>
      <p className="child-game-hint">
        Complete as {puzzle.entries.length} palavras da história usando as dicas.
        {" "}Nível {CHILD_LEVEL_LABELS[level].toLowerCase()}, até {CROSSWORD_LEVELS[level].maxWords} palavras.
      </p>
      <div className="child-crossword-scroll">
        <div className="child-crossword-grid" role="group" aria-label="Grade das palavras cruzadas"
          style={{ gridTemplateColumns: `repeat(${puzzle.cols}, minmax(0, 1fr))` }}>
          {puzzle.grid.map((row, rowIndex) => row.map((letter, colIndex) => {
            const key = cellKey(rowIndex, colIndex);
            if (!letter) return <span key={key} className="child-crossword-block" aria-hidden="true" />;
            const value = values[key] ?? "";
            const wrong = checked && value
              && childWordLetters(value) !== letter;
            return (
              <span key={key} className="child-crossword-cell">
                {numbers.has(key) && (
                  <small className="child-crossword-number">{numbers.get(key)}</small>
                )}
                <input ref={(node) => {
                  if (node) inputsRef.current.set(key, node);
                  else inputsRef.current.delete(key);
                }}
                  className={wrong ? "is-wrong" : ""}
                  value={value} maxLength={1} autoComplete="off" autoCorrect="off"
                  spellCheck={false} inputMode="text" enterKeyHint="next"
                  autoCapitalize="characters" aria-label={`Letra da linha ${rowIndex + 1}, coluna ${colIndex + 1}`}
                  onChange={(event) => {
                    const next = event.target.value.slice(-1).toUpperCase();
                    setValues((old) => ({ ...old, [key]: next }));
                    setChecked(false);
                    if (next) advance(rowIndex, colIndex);
                  }} />
              </span>
            );
          }))}
        </div>
      </div>
      <div className="child-crossword-hints">
        {across.length > 0 && (
          <div>
            <h4>Horizontais</h4>
            <ol>
              {across.map((entry) => (
                <li key={`a-${entry.number}-${entry.letters}`} value={entry.number}>
                  {entry.hint} ({entry.letters.length} letras)
                </li>
              ))}
            </ol>
          </div>
        )}
        {down.length > 0 && (
          <div>
            <h4>Verticais</h4>
            <ol>
              {down.map((entry) => (
                <li key={`d-${entry.number}-${entry.letters}`} value={entry.number}>
                  {entry.hint} ({entry.letters.length} letras)
                </li>
              ))}
            </ol>
          </div>
        )}
      </div>
      {message && <p role="status">{message}</p>}
      <div className="child-game-actions">
        <button type="button" className="primary-action" onClick={check} disabled={revealed}>
          Conferir
        </button>
        <button type="button" className="secondary-action" onClick={reveal} disabled={revealed}>
          Mostrar respostas
        </button>
        <button type="button" className="secondary-action" onClick={() => {
          setRound((value) => value + 1); setValues({}); setChecked(false);
          setRevealed(false); setMessage("");
        }}>Jogar de novo</button>
      </div>
    </div>
  );
}

// Jogo da forca clássico: o desenho progride a cada erro, dica só em
// texto (sem emoji) e compartilhar só na vitória.
function HangmanGame({ words, level, onFinish }: {
  words: ChildWord[]; level: ChildLevel; onFinish: (result: string) => void;
}) {
  const config = HANGMAN_LEVELS[level];
  const pool = useMemo(() => buildHangmanPool(words, level), [words, level]);
  const [round, setRound] = useState(0);
  const target = useMemo(
    () => (pool.length ? pool[Math.floor(Math.random() * pool.length)] : null),
    [pool, round]);
  const [guessed, setGuessed] = useState<Set<string>>(new Set());
  const errors = target
    ? [...guessed].filter((letter) => !target.letters.includes(letter)).length
    : 0;
  const won = Boolean(target) && [...target!.letters].every((letter) => guessed.has(letter));
  const lost = Boolean(target) && !won && errors >= config.maxErrors;
  useEffect(() => {
    if (won && target) {
      onFinish(`Descobriu a palavra “${target.word}” no jogo da forca com ${errors} ${errors === 1 ? "erro" : "erros"}.`);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [won]);

  if (!target) {
    return <p className="notice">Esta história ainda não tem palavras suficientes para a forca.</p>;
  }
  const bodyParts = Math.round((errors / config.maxErrors) * 6);
  const parts = [
    <circle key="head" cx="140" cy="62" r="16" fill="none" />,
    <line key="body" x1="140" y1="78" x2="140" y2="122" />,
    <line key="arm-l" x1="140" y1="92" x2="116" y2="110" />,
    <line key="arm-r" x1="140" y1="92" x2="164" y2="110" />,
    <line key="leg-l" x1="140" y1="122" x2="120" y2="150" />,
    <line key="leg-r" x1="140" y1="122" x2="160" y2="150" />,
  ];
  return (
    <div>
      <p className="child-game-hint">
        Descubra a palavra da história letra por letra.
        Erros: {errors} de {config.maxErrors}.
      </p>
      <p className="child-hangman-hint">💡 Dica: {target.hint}</p>
      <div className="child-hangman-stage">
        <svg className="child-hangman-svg" viewBox="0 0 200 180" role="img"
          aria-label={`Desenho da forca com ${errors} de ${config.maxErrors} erros`}>
          <line x1="20" y1="168" x2="110" y2="168" />
          <line x1="45" y1="168" x2="45" y2="18" />
          <line x1="45" y1="18" x2="140" y2="18" />
          <line x1="45" y1="42" x2="72" y2="18" />
          <line x1="140" y1="18" x2="140" y2="46" />
          {parts.slice(0, bodyParts)}
          {lost && (
            <>
              <line x1="133" y1="56" x2="139" y2="62" />
              <line x1="139" y1="56" x2="133" y2="62" />
              <line x1="141" y1="56" x2="147" y2="62" />
              <line x1="147" y1="56" x2="141" y2="62" />
            </>
          )}
        </svg>
        <div className="child-hangman-word" aria-label={
          won || lost ? `Palavra: ${target.word}` : "Palavra escondida"}>
          {[...target.letters].map((letter, index) => (
            <span key={index} className="child-hangman-slot">
              {guessed.has(letter) || lost ? letter : ""}
            </span>
          ))}
        </div>
      </div>
      {won && <p role="status">Você descobriu: {target.word}! 🎉</p>}
      {lost && <p role="status">A palavra era “{target.word}”. Tente outra! 🙂</p>}
      <div className="child-hangman-keyboard" role="group" aria-label="Letras">
        {"ABCDEFGHIJKLMNOPQRSTUVWXYZ".split("").map((letter) => {
          const used = guessed.has(letter);
          const right = used && target.letters.includes(letter);
          return (
            <button key={letter} type="button" disabled={used || won || lost}
              className={`child-hangman-key${used ? (right ? " is-right" : " is-wrong") : ""}`}
              aria-label={`Letra ${letter}`}
              onClick={() => setGuessed((value) => new Set(value).add(letter))}>
              {letter}
            </button>
          );
        })}
      </div>
      <button type="button" className="secondary-action" onClick={() => {
        setRound((value) => value + 1); setGuessed(new Set());
      }}>{won || lost ? "Nova palavra" : "Trocar de palavra"}</button>
    </div>
  );
}

// Quem sou eu?: dica só em texto, opções só com a palavra — emoji aqui
// entregaria a resposta (beta do Ecclesia Kids).
function WhoAmIGame({ words, level, onFinish }: {
  words: ChildWord[]; level: ChildLevel; onFinish: (result: string) => void;
}) {
  const [round, setRound] = useState(0);
  const rounds = useMemo(() => buildWhoAmI(words, level), [words, level, round]);
  const [index, setIndex] = useState(0);
  const [score, setScore] = useState(0);
  const [picked, setPicked] = useState<string | null>(null);
  const finished = index >= rounds.length && rounds.length > 0;
  useEffect(() => {
    if (finished) onFinish(`Acertou ${score} de ${rounds.length} no Quem sou eu?.`);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [finished]);

  if (!rounds.length) return <p className="notice">Esta história ainda não tem palavras suficientes para o Quem sou eu?.</p>;
  if (finished) {
    return (
      <button type="button" className="secondary-action" onClick={() => {
        setRound((value) => value + 1); setIndex(0); setScore(0); setPicked(null);
      }}>Jogar de novo</button>
    );
  }
  const current = rounds[index];
  return (
    <div>
      <p className="child-game-hint">Rodada {index + 1} de {rounds.length} · Acertos: {score}</p>
      <h4 className="child-quiz-question">Quem sou eu? {current.hint}</h4>
      <div className="child-quiz-options">
        {current.options.map((option) => {
          const state = picked === null ? "" : option === current.word ? " is-right" : option === picked ? " is-wrong" : "";
          return (
            <button key={option} type="button" className={`child-quiz-option${state}`}
              disabled={picked !== null}
              onClick={() => {
                setPicked(option);
                if (option === current.word) setScore((value) => value + 1);
              }}>
              {option}
            </button>
          );
        })}
      </div>
      {picked !== null && (
        <>
          <p role="status">{picked === current.word ? "Isso mesmo! 🎉" : `Quase! Era: ${current.word}`}</p>
          <button type="button" className="primary-action" onClick={() => { setIndex((value) => value + 1); setPicked(null); }}>
            {index + 1 >= rounds.length ? "Ver resultado" : "Próxima rodada"}
          </button>
        </>
      )}
    </div>
  );
}

function QuizGame({ study, level, onFinish }: {
  study: any; level: ChildLevel; onFinish: (result: string) => void;
}) {
  const [round, setRound] = useState(0);
  const questions = useMemo(() => buildChildQuiz(study, level), [study, level, round]);
  const [index, setIndex] = useState(0);
  const [score, setScore] = useState(0);
  const [picked, setPicked] = useState<string | null>(null);
  const finished = index >= questions.length && questions.length > 0;
  useEffect(() => {
    if (finished) onFinish(`Acertou ${score} de ${questions.length} perguntas do quiz.`);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [finished]);

  if (!questions.length) return <p className="notice">O quiz desta história ainda não tem perguntas suficientes.</p>;
  if (finished) {
    return (
      <button type="button" className="secondary-action" onClick={() => {
        setRound((value) => value + 1); setIndex(0); setScore(0); setPicked(null);
      }}>Jogar de novo</button>
    );
  }
  const question = questions[index];
  return (
    <div>
      <p className="child-game-hint">Pergunta {index + 1} de {questions.length} · Acertos: {score}</p>
      <h4 className="child-quiz-question">{question.question}</h4>
      <div className="child-quiz-options">
        {question.options.map((option) => {
          const state = picked === null ? "" : option === question.answer ? " is-right" : option === picked ? " is-wrong" : "";
          return (
            <button key={option} type="button" className={`child-quiz-option${state}`}
              disabled={picked !== null}
              onClick={() => {
                setPicked(option);
                if (option === question.answer) setScore((value) => value + 1);
              }}>
              {option}
            </button>
          );
        })}
      </div>
      {picked !== null && (
        <>
          <p role="status">{picked === question.answer ? "Isso mesmo! 🎉" : `Quase! A resposta é: ${question.answer}`}</p>
          <button type="button" className="primary-action" onClick={() => { setIndex((value) => value + 1); setPicked(null); }}>
            {index + 1 >= questions.length ? "Ver resultado" : "Próxima pergunta"}
          </button>
        </>
      )}
    </div>
  );
}

function OrderGame({ study, onFinish }: { study: any; onFinish: (result: string) => void }) {
  const stages = useMemo(() => childStages(study), [study]);
  const [round, setRound] = useState(0);
  const options = useMemo(() => shuffled(stages.map((stage, index) => ({ ...stage, index }))),
    [stages, round]);
  const [picked, setPicked] = useState<number[]>([]);
  const [mistakes, setMistakes] = useState(0);
  const finished = picked.length === stages.length && stages.length > 0;
  useEffect(() => {
    if (finished) {
      onFinish(mistakes === 0
        ? "Colocou a história na ordem certa sem errar."
        : `Colocou a história na ordem certa com ${mistakes} ${mistakes === 1 ? "tentativa errada" : "tentativas erradas"}.`);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [finished]);

  if (stages.length < 3) return <p className="notice">Esta história ainda não tem etapas suficientes para ordenar.</p>;
  return (
    <div>
      <p className="child-game-hint">Toque nas partes na ordem em que acontecem na história.</p>
      <ol className="child-order-picked">
        {picked.map((stageIndex) => <li key={stageIndex}>{stages[stageIndex].title}</li>)}
      </ol>
      <div className="child-quiz-options">
        {options.filter((option) => !picked.includes(option.index)).map((option) => (
          <button key={option.index} type="button" className="child-quiz-option"
            onClick={() => {
              if (option.index === picked.length) setPicked((value) => [...value, option.index]);
              else setMistakes((value) => value + 1);
            }}>
            {option.title}
          </button>
        ))}
      </div>
      {mistakes > 0 && !finished && <p role="status">Essa parte vem depois. Tente outra! 🙂</p>}
      <button type="button" className="secondary-action" onClick={() => {
        setRound((value) => value + 1); setPicked([]); setMistakes(0);
      }}>Começar de novo</button>
    </div>
  );
}

export function ChildGames({ studyId, study, sceneImages, canDownloadPdf, registerHref, loginHref }: Props) {
  const [game, setGame] = useState<ChildGameKey>("memoria");
  const [levels, setLevels] = useState<Record<ChildGameKey, ChildLevel>>(CHILD_DEFAULT_LEVEL);
  const [memoryMode, setMemoryMode] = useState<ChildMemoryMode>("emojis");
  const [result, setResult] = useState("");
  const [library, setLibrary] = useState<ChildWordLibraryItem[]>([]);
  const [pdfBusy, setPdfBusy] = useState(false);
  const [pdfMessage, setPdfMessage] = useState("");
  const [invitedResult, setInvitedResult] = useState("");
  const sectionRef = useRef<HTMLElement>(null);
  const invited = useRef(false);

  // Biblioteca pública palavra→emoji/imagem, uma vez só. Falha
  // silenciosa: sem biblioteca os jogos nascem do estudo mesmo assim
  // (memória completa com inicial grande).
  useEffect(() => {
    let cancelled = false;
    fetch(resolveApiUrl("/api/v1/library/word-images"))
      .then((response) => (response.ok ? response.json() : []))
      .then((rows) => {
        if (cancelled || !Array.isArray(rows)) return;
        setLibrary(rows.map((row: any) => ({
          word: String(row?.word ?? ""),
          emoji: row?.emoji ?? null,
          image_url: row?.image_url ? resolveApiUrl(String(row.image_url)) : null,
        })).filter((row: ChildWordLibraryItem) => row.word));
      })
      .catch(() => { if (!cancelled) setLibrary([]); });
    return () => { cancelled = true; };
  }, []);

  // Link compartilhado (?jogo=caca&resultado=...#jogos) abre direto no
  // jogo certo, com convite — quem recebe joga sem login, como no
  // Ecclesia Kids.
  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const param = params.get("jogo");
    if (isChildGameKey(param)) {
      setGame(param);
      invited.current = true;
      setInvitedResult(sanitizeChildResult(params.get("resultado")));
      window.setTimeout(() => sectionRef.current?.scrollIntoView({ behavior: "smooth" }), 350);
    }
  }, []);

  const stages = useMemo(() => childStages(study), [study]);
  const uniqueImages = useMemo(() => {
    const images = Object.entries(sceneImages)
      .filter(([, image]) => image?.url)
      .sort(([a], [b]) => Number(a) - Number(b))
      .map(([, image]) => image);
    return [...new Map(images.map((image) => [image.url, image])).values()];
  }, [sceneImages]);
  const words = useMemo(() => childWords(study, library), [study, library]);
  const pairs = useMemo(
    () => memoryPairs(uniqueImages, words, levels.memoria, memoryMode),
    [uniqueImages, words, levels.memoria, memoryMode]);
  const maxPairs = useMemo(
    () => Math.max(
      memoryPairs(uniqueImages, words, "dificil", "emojis").length,
      memoryPairs(uniqueImages, words, "dificil", "cenas").length),
    [uniqueImages, words]);
  const letters = useMemo(() => letterWords(words), [words]);
  const hangmanPool = useMemo(() => buildHangmanPool(words, "facil"), [words]);
  const quizCount = useMemo(() => buildChildQuiz(study, "facil").length, [study]);

  // Jogo sem material não aparece: nada de aba que abre vazia.
  const available: ChildGameKey[] = [
    ...(maxPairs >= 3 ? ["memoria" as const] : []),
    ...(uniqueImages.length ? ["quebra" as const] : []),
    ...(letters.length >= 4 ? ["caca" as const] : []),
    ...(letters.length >= 3 ? ["cruzadas" as const] : []),
    ...(hangmanPool.length >= 2 ? ["forca" as const] : []),
    ...(quizCount ? ["quiz" as const] : []),
    ...(words.length >= 3 ? ["quem" as const] : []),
    ...(stages.length >= 3 ? ["ordem" as const] : []),
  ];
  const activeGame = available.includes(game) ? game : available[0];
  const activeLevel = activeGame ? levels[activeGame] : "facil";
  // Trocar de nível (ou a biblioteca chegar) reinicia a partida.
  const gameKey = `${activeGame}-${activeLevel}-${studyId}-${words.length}-${memoryMode}`;

  async function downloadPdf() {
    setPdfBusy(true);
    setPdfMessage("");
    try {
      const filename = await downloadApiFile(
        `/api/v1/library/studies/${studyId}/historia-infantil.pdf`,
        "historia-bereia-infantil.pdf");
      setPdfMessage(`História em PDF baixada (${filename}).`);
    } catch (error) {
      setPdfMessage(error instanceof Error ? error.message : "Não foi possível baixar o PDF agora.");
    } finally {
      setPdfBusy(false);
    }
  }

  if (!available.length) return null;
  return (
    <section id="jogos" ref={sectionRef} className="panel child-games" aria-label="Jogos da história">
      <div className="panel-heading">
        <div>
          <h3>🎮 Jogos da história</h3>
          <p>Depois de ler, jogue com as cenas e as partes desta história. Sem login, sem nota e sem ranking — só para brincar e lembrar.</p>
        </div>
        <span className="panel-hint">FAIXA INFANTIL</span>
      </div>
      {invited.current && (
        <p className="child-games-invite" role="status">
          🎉 Alguém terminou um jogo desta história!
          {invitedResult ? ` ${invitedResult}` : ""} Leia, jogue também e compartilhe o seu resultado.
        </p>
      )}
      <div className="child-games-tabs" role="tablist" aria-label="Escolher jogo">
        {available.map((key) => (
          <button key={key} type="button" role="tab" aria-selected={activeGame === key}
            className={activeGame === key ? "child-game-tab active" : "child-game-tab"}
            onClick={() => { setGame(key); setResult(""); }}>
            {CHILD_GAME_LABELS[key]}
          </button>
        ))}
      </div>
      {activeGame && CHILD_LEVELED_GAMES.includes(activeGame) && (
        <LevelSelector level={activeLevel} onChange={(next) => {
          setLevels((old) => ({ ...old, [activeGame]: next }));
          setResult("");
        }} />
      )}
      {activeGame === "memoria" && uniqueImages.length > 0 && (
        <div className="child-level-selector" role="group" aria-label="Cartas da memória">
          <span className="child-level-label">Cartas:</span>
          {(Object.keys(CHILD_MEMORY_MODE_LABELS) as ChildMemoryMode[]).map((mode) => (
            <button key={mode} type="button" aria-pressed={memoryMode === mode}
              className={memoryMode === mode ? "child-level-button active" : "child-level-button"}
              onClick={() => { setMemoryMode(mode); setResult(""); }}>
              {CHILD_MEMORY_MODE_LABELS[mode]}
            </button>
          ))}
        </div>
      )}
      {activeGame === "memoria" && (
        <MemoryGame key={gameKey} pairs={pairs} level={activeLevel}
          mode={memoryMode} onFinish={setResult} />
      )}
      {activeGame === "quebra" && uniqueImages.length > 0 && (
        <PuzzleGame key={gameKey} images={uniqueImages} level={activeLevel}
          title={study?.title ?? "História"} onFinish={setResult}
          onReset={() => setResult("")} />
      )}
      {activeGame === "caca" && (
        <WordSearchGame key={gameKey} words={words} level={activeLevel} onFinish={setResult} />
      )}
      {activeGame === "cruzadas" && (
        <CrosswordGame key={gameKey} words={words} level={activeLevel} onFinish={setResult} />
      )}
      {activeGame === "forca" && (
        <HangmanGame key={gameKey} words={words} level={activeLevel} onFinish={setResult} />
      )}
      {activeGame === "quiz" && (
        <QuizGame key={gameKey} study={study} level={activeLevel} onFinish={setResult} />
      )}
      {activeGame === "quem" && (
        <WhoAmIGame key={gameKey} words={words} level={activeLevel} onFinish={setResult} />
      )}
      {activeGame === "ordem" && (
        <OrderGame key={gameKey} study={study} onFinish={setResult} />
      )}
      {result && activeGame && (
        <ShareResult studyId={studyId} title={study?.title ?? "História bíblica"}
          passageLabel={study?.passage_label} game={activeGame} result={result}
          imageUrl={childImageThumb(uniqueImages[0]?.url, 768)} />
      )}
      <div className="child-games-pdf">
        <div>
          <strong>📄 História ilustrada em PDF</strong>
          <p>Capa, uma página por etapa com as ilustrações aprovadas e “Para pensar” no fim — para imprimir ou ler offline.</p>
        </div>
        {canDownloadPdf ? (
          <button type="button" className="secondary-action" disabled={pdfBusy} onClick={downloadPdf}>
            {pdfBusy ? "Gerando PDF…" : "Baixar história em PDF"}
          </button>
        ) : (
          <p className="study-actions-locked">
            Baixar o PDF é para quem tem conta.{" "}
            <a href={registerHref}>Criar conta gratuita</a> ou{" "}
            <a href={loginHref}>entrar</a> para liberar.
          </p>
        )}
      </div>
      {pdfMessage && <p role="status" className="notice">{pdfMessage}</p>}
      <p className="child-games-signature">{BEREIA_SIGNATURE} · <a href="/sobre">Sobre e direitos de uso</a></p>
    </section>
  );
}
