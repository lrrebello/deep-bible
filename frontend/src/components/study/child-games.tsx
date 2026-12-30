"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import { downloadApiFile } from "@/lib/api";
import {
  BEREIA_SIGNATURE, CHILD_GAME_LABELS, buildChildGameShareText,
  buildChildGameUrl, buildChildQuiz, childCharacters, childStages,
  createChildGameCard, isChildGameKey, shuffled,
  type ChildGameKey,
} from "@/lib/child-games";

// Jogos da faixa infantil dentro do estudo publicado do Bereia.
// Jogar é público, sem login: só usa etapas, personagens e imagens
// aprovadas que a vitrine já mostra. Nada é guardado no servidor —
// sem nome da criança, sem nota, sem ranking. Compartilhar aparece
// no fim do jogo, com cartão assinado e link para este estudo já no
// jogo certo. O PDF da história é download: com conta (vitrine).

type Props = {
  studyId: string;
  study: any;
  sceneImages: Record<number, { url: string; title: string }>;
  canDownloadPdf: boolean;
  registerHref: string;
  loginHref: string;
};

function ShareResult({ studyId, title, passageLabel, game, result }: {
  studyId: string; title: string; passageLabel?: string;
  game: ChildGameKey; result: string;
}) {
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const url = buildChildGameUrl(
    typeof window === "undefined" ? "" : window.location.origin, studyId, game);
  const shareText = buildChildGameShareText(title, game, result);

  async function share() {
    setBusy(true);
    setMessage("");
    try {
      const card = await createChildGameCard({ title, passageLabel, game, result });
      const nav = navigator as Navigator & { canShare?: (data: ShareData) => boolean };
      // Com arquivo, o link vai dentro do texto: destinos que descartam
      // um dos campos (Facebook) não ficam só com a imagem ou só o link.
      if (card && nav.share && nav.canShare?.({ files: [card] })) {
        await nav.share({ title, text: `${shareText}\n${url}`, files: [card] });
        return;
      }
      if (nav.share) {
        await nav.share({ title, text: shareText, url });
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
      const card = await createChildGameCard({ title, passageLabel, game, result });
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

type MemoryCard = { id: number; pair: string; label: string; imageUrl?: string };

function MemoryGame({ pairs, onFinish }: {
  pairs: { pair: string; label: string; imageUrl?: string }[];
  onFinish: (result: string) => void;
}) {
  const [round, setRound] = useState(0);
  const cards = useMemo<MemoryCard[]>(() => shuffled(
    pairs.flatMap((item) => [item, item]).map((item, index) => ({ ...item, id: index })),
  ), [pairs, round]);
  const [open, setOpen] = useState<number[]>([]);
  const [matched, setMatched] = useState<Set<string>>(new Set());
  const [attempts, setAttempts] = useState(0);
  const finished = matched.size === pairs.length && pairs.length > 0;
  useEffect(() => {
    if (finished) onFinish(`Achou ${pairs.length} pares em ${attempts} tentativas.`);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [finished]);

  function flip(card: MemoryCard) {
    if (open.includes(card.id) || matched.has(card.pair) || open.length >= 2) return;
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

  return (
    <div>
      <p className="child-game-hint">Toque em duas cartas e ache os pares da história. Tentativas: {attempts}</p>
      <div className="child-memory-grid">
        {cards.map((card) => {
          const visible = open.includes(card.id) || matched.has(card.pair);
          return (
            <button key={card.id} type="button" className={`child-memory-card${visible ? " is-open" : ""}${matched.has(card.pair) ? " is-matched" : ""}`}
              aria-label={visible ? card.label : "Carta virada"} onClick={() => flip(card)}>
              {visible
                ? (card.imageUrl
                  ? <img src={card.imageUrl} alt={card.label} />
                  : <span>{card.label}</span>)
                : <span aria-hidden="true">✦</span>}
            </button>
          );
        })}
      </div>
      <button type="button" className="secondary-action" onClick={() => {
        setRound((value) => value + 1); setOpen([]); setMatched(new Set()); setAttempts(0);
      }}>Jogar de novo</button>
    </div>
  );
}

function PuzzleGame({ imageUrl, title, onFinish }: {
  imageUrl: string; title: string; onFinish: (result: string) => void;
}) {
  const SIZE = 3;
  const solved = Array.from({ length: SIZE * SIZE }, (_, index) => index);
  const [round, setRound] = useState(0);
  const [tiles, setTiles] = useState<number[]>(() => shuffled(solved));
  const [selected, setSelected] = useState<number | null>(null);
  const [moves, setMoves] = useState(0);
  const finished = tiles.every((tile, index) => tile === index) && moves > 0;
  useEffect(() => {
    if (finished) onFinish(`Montou o quebra-cabeça em ${moves} movimentos.`);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [finished]);

  function tap(position: number) {
    if (finished) return;
    if (selected === null) { setSelected(position); return; }
    if (selected === position) { setSelected(null); return; }
    const next = [...tiles];
    [next[selected], next[position]] = [next[position], next[selected]];
    setTiles(next);
    setSelected(null);
    setMoves((value) => value + 1);
  }

  return (
    <div>
      <p className="child-game-hint">Toque em duas peças para trocar de lugar e montar a cena. Movimentos: {moves}</p>
      <div className="child-puzzle-grid" role="group" aria-label={`Quebra-cabeça: ${title}`}>
        {tiles.map((tile, position) => (
          <button key={`${round}-${position}`} type="button"
            className={`child-puzzle-tile${selected === position ? " is-selected" : ""}${tile === position ? " is-right" : ""}`}
            aria-label={`Peça na posição ${position + 1}${selected === position ? ", selecionada" : ""}`}
            style={{
              backgroundImage: `url("${imageUrl}")`,
              backgroundSize: `${SIZE * 100}% ${SIZE * 100}%`,
              backgroundPosition: `${(tile % SIZE) * 50}% ${Math.floor(tile / SIZE) * 50}%`,
            }}
            onClick={() => tap(position)} />
        ))}
      </div>
      <button type="button" className="secondary-action" onClick={() => {
        setRound((value) => value + 1); setTiles(shuffled(solved)); setSelected(null); setMoves(0);
      }}>Embaralhar de novo</button>
    </div>
  );
}

function QuizGame({ study, onFinish }: { study: any; onFinish: (result: string) => void }) {
  const [round, setRound] = useState(0);
  const questions = useMemo(() => buildChildQuiz(study), [study, round]);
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
  const [result, setResult] = useState("");
  const [pdfBusy, setPdfBusy] = useState(false);
  const [pdfMessage, setPdfMessage] = useState("");
  const sectionRef = useRef<HTMLElement>(null);
  const invited = useRef(false);

  // Link compartilhado (?jogo=quebra#jogos) abre direto no jogo certo,
  // com convite — quem recebe joga sem login, como no Ecclesia Kids.
  useEffect(() => {
    const param = new URLSearchParams(window.location.search).get("jogo");
    if (isChildGameKey(param)) {
      setGame(param);
      invited.current = true;
      window.setTimeout(() => sectionRef.current?.scrollIntoView({ behavior: "smooth" }), 350);
    }
  }, []);

  const stages = childStages(study);
  const characters = childCharacters(study);
  const images = Object.entries(sceneImages)
    .filter(([, image]) => image?.url)
    .sort(([a], [b]) => Number(a) - Number(b))
    .map(([, image]) => image);
  const uniqueImages = [...new Map(images.map((image) => [image.url, image])).values()];
  const memoryPairs = uniqueImages.length >= 3
    ? uniqueImages.slice(0, 6).map((image, index) => ({
        pair: `img-${index}`, label: image.title || stages[index]?.title || `Cena ${index + 1}`,
        imageUrl: image.url,
      }))
    : [...characters.map((c) => ({ pair: `char-${c.name}`, label: c.name })),
       ...stages.map((s) => ({ pair: `stage-${s.title}`, label: s.title }))].slice(0, 6);
  const available: ChildGameKey[] = [
    ...(memoryPairs.length >= 3 ? ["memoria" as const] : []),
    ...(uniqueImages.length ? ["quebra" as const] : []),
    ...(buildChildQuiz(study).length ? ["quiz" as const] : []),
    ...(stages.length >= 3 ? ["ordem" as const] : []),
  ];
  const activeGame = available.includes(game) ? game : available[0];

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
          🎉 Alguém terminou um jogo desta história! Leia, jogue também e compartilhe o seu resultado.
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
      {activeGame === "memoria" && (
        <MemoryGame key={`memoria-${studyId}`} pairs={memoryPairs} onFinish={setResult} />
      )}
      {activeGame === "quebra" && uniqueImages[0] && (
        <PuzzleGame key={`quebra-${studyId}`} imageUrl={uniqueImages[0].url}
          title={study?.title ?? "História"} onFinish={setResult} />
      )}
      {activeGame === "quiz" && (
        <QuizGame key={`quiz-${studyId}`} study={study} onFinish={setResult} />
      )}
      {activeGame === "ordem" && (
        <OrderGame key={`ordem-${studyId}`} study={study} onFinish={setResult} />
      )}
      {result && activeGame && (
        <ShareResult studyId={studyId} title={study?.title ?? "História bíblica"}
          passageLabel={study?.passage_label} game={activeGame} result={result} />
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
