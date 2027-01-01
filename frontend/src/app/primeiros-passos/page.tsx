"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { Suspense, useCallback, useEffect, useState } from "react";
import { apiFetch, getAccessToken } from "@/lib/api";
import {
  canManageFirstSteps, firstStepSharePath, firstStepShareText,
  initialStep, parseFirstStepContent,
  trailProgressPercent, type FirstStep, type FirstStepsTrail,
} from "@/lib/first-steps";
import { AppHeader } from "@/components/layout/app-header";

/**
 * Trilha Primeiros Passos: área separada para novos convertidos.
 * Não é faixa etária nem estudo aprofundado: 10 passos em ordem, em
 * linguagem adulta simples, sem exegese nem textos originais, com
 * prática da semana e perguntas para conversar com quem discipula.
 * Marcar o passo como feito guarda o progresso na conta, sem nota
 * nem ranking.
 */


/**
 * Compartilhar o passo aberto, no padrão do Bereia (nativo do
 * aparelho, WhatsApp, Facebook e copiar link), com link direto para
 * o passo. Sem progresso pessoal nem dado de quem compartilha.
 */
function ShareFirstStep({ step }: { step: FirstStep }) {
  const [canNativeShare, setCanNativeShare] = useState(false);
  const [message, setMessage] = useState("");

  useEffect(() => {
    setCanNativeShare(typeof navigator !== "undefined" && "share" in navigator);
    setMessage("");
  }, [step.step]);

  const url = typeof window === "undefined"
    ? firstStepSharePath(step)
    : `${window.location.origin}${firstStepSharePath(step)}`;
  const text = firstStepShareText(step);
  const whatsappUrl = `https://wa.me/?text=${encodeURIComponent(`${text}\n${url}`)}`;
  const facebookUrl = `https://www.facebook.com/sharer/sharer.php?u=${encodeURIComponent(url)}`;

  async function copyLink(): Promise<boolean> {
    try {
      await navigator.clipboard.writeText(url);
      return true;
    } catch {
      const area = document.createElement("textarea");
      area.value = url;
      area.style.position = "fixed";
      area.style.opacity = "0";
      document.body.appendChild(area);
      area.select();
      let copied = false;
      try { copied = document.execCommand("copy"); } catch { copied = false; }
      area.remove();
      return copied;
    }
  }

  async function shareNative() {
    setMessage("");
    try {
      await navigator.share({ title: step.title, text, url });
    } catch (error) {
      if ((error as Error)?.name !== "AbortError") {
        setMessage(await copyLink()
          ? "Não deu para abrir o compartilhamento; o link foi copiado."
          : "Não deu para compartilhar agora. Copie o endereço da página.");
      }
    }
  }

  return (
    <div className="share-study">
      <span className="share-study-label">Compartilhar este passo</span>
      <div className="share-study-actions">
        {canNativeShare && (
          <button type="button" className="share-button share-button-native"
                  onClick={shareNative}>
            Compartilhar…
          </button>
        )}
        <a className="share-button share-button-whatsapp" href={whatsappUrl}
           target="_blank" rel="noopener noreferrer">WhatsApp</a>
        <a className="share-button share-button-facebook" href={facebookUrl}
           target="_blank" rel="noopener noreferrer">Facebook</a>
        <button type="button" className="share-button" onClick={async () =>
          setMessage(await copyLink() ? "Link copiado." : "Não deu para copiar o link.")}>
          Copiar link
        </button>
      </div>
      {message && <p role="status" className="share-study-message">{message}</p>}
    </div>
  );
}

/**
 * Tela editorial da trilha, dentro da própria área Primeiros Passos
 * (não fica em Novo estudo, para não misturar prompts nem faixas).
 * Visível só para quem tem studies.manage. O tema e a passagem já
 * vêm do passo escolhido: copiar o prompt separado, gerar no Claude
 * pago, colar o JSON (ou enviar o arquivo), conferir a prévia e
 * salvar no passo. O conteúdo atual continua no ar até salvar.
 */
function FirstStepsEditorial({ steps, onSaved }: {
  steps: FirstStep[];
  onSaved: () => Promise<void>;
}) {
  const [canManage, setCanManage] = useState<boolean | null>(null);
  const [stepNumber, setStepNumber] = useState(1);
  const [prompt, setPrompt] = useState("");
  const [raw, setRaw] = useState("");
  const [fileName, setFileName] = useState("");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    let alive = true;
    apiFetch("/api/v1/auth/me")
      .then(async (response) => (response.ok ? response.json() : null))
      .then((user) => { if (alive) setCanManage(canManageFirstSteps(user)); })
      .catch(() => { if (alive) setCanManage(false); });
    return () => { alive = false; };
  }, []);

  const entry = steps.find((item) => item.step === stepNumber) ?? steps[0];
  const parsed = raw.trim() ? parseFirstStepContent(raw) : null;
  const preview = parsed && "content" in parsed ? parsed.content : null;

  if (!canManage) return null;

  function chooseStep(next: number) {
    // Prompt e JSON são do passo anterior: limpar para ninguém salvar
    // conteúdo de um passo em outro.
    setStepNumber(next);
    setPrompt("");
    setRaw("");
    setFileName("");
    setMessage("");
    setError("");
  }

  async function copyPrompt() {
    setBusy(true);
    setError("");
    setMessage("");
    try {
      const response = await apiFetch(
        `/api/v1/first-steps/steps/${entry.step}/prompt`);
      const data = await response.json().catch(() => ({}));
      if (!response.ok || typeof data.prompt !== "string") {
        throw new Error(data.detail || "Não foi possível buscar o prompt deste passo.");
      }
      setPrompt(data.prompt);
      try {
        await navigator.clipboard.writeText(data.prompt);
        setMessage(`Prompt do passo ${entry.step} copiado. Cole no Claude pago, gere e traga o JSON de volta aqui.`);
      } catch {
        setMessage("O navegador não deixou copiar sozinho: o prompt está logo abaixo, selecione e copie.");
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Não foi possível buscar o prompt deste passo.");
    } finally {
      setBusy(false);
    }
  }

  async function readFile(file: File | undefined) {
    if (!file) return;
    setError("");
    setMessage("");
    try {
      setRaw(await file.text());
      setFileName(file.name);
    } catch {
      setError("Não consegui ler esse arquivo. Tente colar o JSON direto na caixa abaixo.");
    }
  }

  async function save() {
    if (!preview || busy) return;
    setBusy(true);
    setError("");
    setMessage("");
    try {
      const response = await apiFetch(
        `/api/v1/first-steps/steps/${entry.step}/content`,
        { method: "PUT", body: JSON.stringify(preview) });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string" && data.detail
            ? data.detail
            : "Não foi possível salvar o conteúdo deste passo.");
      }
      await onSaved();
      setMessage(`Passo ${entry.step} (${entry.title}) atualizado. O conteúdo novo já está na trilha acima.`);
      setRaw("");
      setFileName("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Não foi possível salvar o conteúdo deste passo.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="plano-dia primeiros-passos-editorial"
             aria-label="Gerar e importar conteúdo da trilha">
      <div className="plano-dia-cabecalho">
        <div>
          <small>ÁREA EDITORIAL · SÓ PARA QUEM EDITA</small>
          <h2>Gerar conteúdo de um passo</h2>
          <p className="plano-referencia">
            Aqui dentro de Primeiros Passos, separado de Novo estudo.
            O tema e a passagem já vêm do passo: escolha o passo, copie
            o prompt, gere no Claude pago e cole o JSON de volta. O
            conteúdo atual continua no ar até você salvar.
          </p>
        </div>
      </div>

      <label className="primeiros-passos-campo">
        <span>1. Escolha o passo</span>
        <select value={entry.step} disabled={busy}
                onChange={(event) => chooseStep(Number(event.target.value))}>
          {steps.map((item) => (
            <option key={item.step} value={item.step}>
              Passo {item.step} — {item.title} ({item.reference})
            </option>
          ))}
        </select>
      </label>

      <div className="plano-dia-acoes">
        <button type="button" className="plano-marcar-botao"
                disabled={busy} onClick={copyPrompt}>
          2. Copiar prompt do passo {entry.step}
        </button>
      </div>
      {prompt && (
        <label className="primeiros-passos-campo">
          <span>Prompt separado deste passo (para colar no Claude)</span>
          <textarea readOnly rows={8} value={prompt} />
        </label>
      )}

      <label className="primeiros-passos-campo">
        <span>3. Cole o JSON gerado{fileName ? ` (arquivo: ${fileName})` : ""}</span>
        <textarea rows={10} value={raw} disabled={busy}
                  placeholder='{"objective": "...", "introduction": "...", "practical_truth": "...", "weekly_practice": "...", "questions": ["...", "...", "..."]}'
                  onChange={(event) => { setRaw(event.target.value); setFileName(""); }} />
      </label>
      <label className="primeiros-passos-campo">
        <span>…ou envie o arquivo .json</span>
        <input type="file" accept=".json,application/json" disabled={busy}
               onChange={(event) => readFile(event.target.files?.[0])} />
      </label>

      {parsed && "error" in parsed && (
        <div className="error-banner" role="alert">{parsed.error}</div>
      )}
      {error && <div className="error-banner" role="alert">{error}</div>}
      {message && <p className="plano-resumo" role="status">{message}</p>}

      {preview && (
        <div className="primeiros-passos-previa" aria-label="Prévia do conteúdo">
          <small>PRÉVIA — CONFIRA ANTES DE SALVAR NO PASSO {entry.step}</small>
          <div className="plano-introducao">
            <small>OBJETIVO</small>
            <p>{preview.objective}</p>
          </div>
          <div className="plano-introducao">
            <small>O QUE A PASSAGEM MOSTRA</small>
            {preview.introduction.split(/\n\s*\n/).filter(Boolean)
              .map((paragraph) => <p key={paragraph}>{paragraph}</p>)}
          </div>
          <div className="plano-verdades">
            <small>VERDADE PRÁTICA</small>
            <ul><li>{preview.practical_truth}</li></ul>
          </div>
          <div className="plano-introducao">
            <small>PRÁTICA DA SEMANA</small>
            <p>{preview.weekly_practice}</p>
          </div>
          {preview.questions.length > 0 && (
            <div className="plano-verdades">
              <small>PARA CONVERSAR COM QUEM DISCIPULA VOCÊ</small>
              <ul>
                {preview.questions.map((question) => (
                  <li key={question}>{question}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}

      <div className="plano-dia-acoes">
        <button type="button" className="plano-marcar-botao"
                disabled={busy || !preview} onClick={save}>
          {busy ? "Salvando…" : `4. Salvar no passo ${entry.step}`}
        </button>
      </div>
    </section>
  );
}

function FirstStepsPage() {
  const searchParams = useSearchParams();
  const [trail, setTrail] = useState<FirstStepsTrail | null>(null);
  const [selected, setSelected] = useState<number | null>(null);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  const load = useCallback(async () => {
    const response = await apiFetch("/api/v1/first-steps");
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      throw new Error(data.detail || "Não foi possível carregar a trilha.");
    }
    return data as FirstStepsTrail;
  }, []);

  useEffect(() => {
    let cancelled = false;
    load()
      .then((data) => {
        if (cancelled) return;
        setTrail(data);
        setSelected((current) =>
          current ?? initialStep(data, searchParams.get("passo")));
      })
      .catch((err: Error) => {
        if (!cancelled) setError(err.message);
      });
    return () => { cancelled = true; };
    // searchParams só define o passo inicial; trocar de passo é estado local.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [load]);

  const step = trail && selected
    ? trail.steps.find((entry) => entry.step === selected) ?? null
    : null;

  async function toggleCompleted() {
    if (!trail || !step || saving) return;
    setSaving(true);
    setError("");
    try {
      const response = await apiFetch(
        `/api/v1/first-steps/steps/${step.step}/progress`,
        { method: "PUT", body: JSON.stringify({ completed: !step.completed }) });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) {
        throw new Error(data.detail || "Não foi possível guardar o seu progresso.");
      }
      setTrail((current) => current && {
        ...current,
        completed_count: data.completed_count,
        steps: current.steps.map((entry) => entry.step === step.step
          ? { ...entry, completed: !entry.completed }
          : entry),
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Não foi possível guardar o seu progresso.");
    } finally {
      setSaving(false);
    }
  }

  return (
    <main className="app-shell">
      <div className="ambient ambient-one" />
      <div className="ambient ambient-two" />
      <AppHeader />
      <section className="plano-hero">
        <div className="eyebrow"><span />PRIMEIROS PASSOS</div>
        <h1>Começando a caminhar <em>com Jesus</em></h1>
        <p>
          Uma trilha de 10 passos para quem está começando na fé, em
          linguagem simples e sem pressa: quem é Jesus, arrependimento,
          oração, Bíblia, igreja, batismo, ceia e perseverança. Cada
          passo traz a passagem, a verdade prática, uma prática para a
          semana e perguntas para conversar com quem discipula você.
        </p>
        {trail && (
          <div className="plano-progresso" aria-label="Seu progresso na trilha">
            <div className="plano-progresso-barra">
              <span style={{ width: `${trailProgressPercent(trail)}%` }} />
            </div>
            <small>
              {trail.logged_in
                ? `${trail.completed_count} de ${trail.total_steps} passos feitos (${trailProgressPercent(trail)}%)`
                : "Entre na sua conta para guardar o seu progresso passo a passo."}
            </small>
          </div>
        )}
      </section>

      {error && <div className="error-banner" role="alert">{error}</div>}
      {!trail && !error && <div className="loading">Carregando a trilha…</div>}

      {trail && step && (
        <section className="plano-dia" aria-label={`Passo ${step.step} da trilha`}>
          <div className="plano-dia-cabecalho">
            <div>
              <small>PASSO {step.step} DE {trail.total_steps}</small>
              <h2>{step.title}</h2>
              <p className="plano-referencia">{step.reference}</p>
            </div>
            {step.completed && <span className="plano-lido-selo">✓ Feito</span>}
          </div>

          {step.has_content ? (
            <>
              {step.objective && (
                <div className="plano-introducao">
                  <small>OBJETIVO</small>
                  <p>{step.objective}</p>
                </div>
              )}
              <div className="plano-introducao">
                <small>O QUE A PASSAGEM MOSTRA</small>
                {(step.introduction ?? "")
                  .split(/\n\s*\n/)
                  .filter(Boolean)
                  .map((paragraph) => (
                    <p key={paragraph}>{paragraph}</p>
                  ))}
              </div>
              {step.practical_truth && (
                <div className="plano-verdades">
                  <small>VERDADE PRÁTICA</small>
                  <ul><li>{step.practical_truth}</li></ul>
                </div>
              )}
              {step.weekly_practice && (
                <div className="plano-introducao">
                  <small>PRÁTICA DA SEMANA</small>
                  <p>{step.weekly_practice}</p>
                </div>
              )}
              {step.questions.length > 0 && (
                <div className="plano-verdades">
                  <small>PARA CONVERSAR COM QUEM DISCIPULA VOCÊ</small>
                  <ul>
                    {step.questions.map((question) => (
                      <li key={question}>{question}</li>
                    ))}
                  </ul>
                </div>
              )}
            </>
          ) : (
            <p className="plano-resumo">
              O conteúdo deste passo ainda está em preparação. A passagem
              é <strong>{step.reference}</strong>: leia na sua Bíblia e
              converse sobre ela com quem discipula você.
            </p>
          )}

          {step.studies.length > 0 && (
            <div className="plano-estudos">
              <small>QUER IR MAIS FUNDO? ESTUDO APROFUNDADO</small>
              <div className="plano-estudos-lista">
                {step.studies.map((study) => (
                  <Link key={study.id} className="plano-estudo-link"
                        href={`/estudo/${study.id}`}>
                    <strong>{study.title}</strong>
                    <span>{study.passage_label} · Adultos</span>
                  </Link>
                ))}
              </div>
            </div>
          )}

          <p className="plano-resumo">
            Para ler a Bíblia toda com calma, um dia de cada vez, conheça
            o <Link href="/plano-365">plano de leitura de 365 dias</Link>.
          </p>

          <ShareFirstStep step={step} />

          <div className="plano-dia-acoes">
            <button type="button" className="plano-nav-botao"
                    disabled={step.step <= 1}
                    onClick={() => setSelected(step.step - 1)}>
              ← Passo anterior
            </button>
            {trail.logged_in || getAccessToken() ? (
              <button type="button" className="plano-marcar-botao"
                      disabled={saving} onClick={toggleCompleted}>
                {step.completed ? "Desmarcar como feito" : "✓ Marcar como feito"}
              </button>
            ) : (
              <Link className="plano-marcar-botao"
                    href={`/login?voltar=${encodeURIComponent(`/primeiros-passos?passo=${step.step}`)}`}>
                Entrar para guardar o progresso
              </Link>
            )}
            <button type="button" className="plano-nav-botao"
                    disabled={step.step >= trail.total_steps}
                    onClick={() => setSelected(step.step + 1)}>
              Próximo passo →
            </button>
          </div>
        </section>
      )}

      {trail && (
        <section className="plano-calendario" aria-label="Os 10 passos da trilha">
          <h2>A trilha inteira</h2>
          <p>Toque num passo para abrir. Faça no seu ritmo, sem pressa e sem nota.</p>
          <div className="primeiros-passos-lista">
            {trail.steps.map((entry) => (
              <button key={entry.step} type="button"
                      className={`primeiros-passos-item${entry.step === selected ? " ativo" : ""}`}
                      onClick={() => setSelected(entry.step)}>
                <strong>{entry.step}. {entry.title}</strong>
                <span>{entry.reference}{entry.completed ? " · ✓ feito" : ""}</span>
              </button>
            ))}
          </div>
        </section>
      )}

      {trail && (
        <FirstStepsEditorial steps={trail.steps}
                             onSaved={async () => setTrail(await load())} />
      )}
    </main>
  );
}

export default function Page() {
  return (
    <Suspense fallback={<main className="app-shell"><div className="loading">Carregando a trilha…</div></main>}>
      <FirstStepsPage />
    </Suspense>
  );
}
