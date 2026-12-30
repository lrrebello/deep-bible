"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { Suspense, useCallback, useEffect, useMemo, useState } from "react";
import { apiFetch, getAccessToken } from "@/lib/api";
import {
  audienceLabel, groupDaysByBook, initialDay, progressPercent,
  type ReadingPlan,
} from "@/lib/reading-plan";
import { AppHeader } from "@/components/layout/app-header";

/**
 * Plano de leitura em 365 dias: área separada da biblioteca de estudos.
 * Cada dia traz a passagem sequencial (sem misturar livros), uma breve
 * introdução do que será lido e as verdades práticas, só isso, e o link
 * para o estudo aprofundado gerado por IA que cruza aqueles capítulos.
 * Marcar o dia como lido guarda o progresso na conta de quem lê.
 */
function ReadingPlanPage() {
  const searchParams = useSearchParams();
  const [plan, setPlan] = useState<ReadingPlan | null>(null);
  const [selected, setSelected] = useState<number | null>(null);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  const load = useCallback(async () => {
    const response = await apiFetch("/api/v1/reading-plan");
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      throw new Error(data.detail || "Não foi possível carregar o plano de leitura.");
    }
    return data as ReadingPlan;
  }, []);

  useEffect(() => {
    let cancelled = false;
    load()
      .then((data) => {
        if (cancelled) return;
        setPlan(data);
        setSelected((current) =>
          current ?? initialDay(data, searchParams.get("dia")));
      })
      .catch((err: Error) => {
        if (!cancelled) setError(err.message);
      });
    return () => { cancelled = true; };
    // searchParams só define o dia inicial; trocar de dia é estado local.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [load]);

  const groups = useMemo(
    () => (plan ? groupDaysByBook(plan.days) : []), [plan]);
  const day = plan && selected
    ? plan.days.find((entry) => entry.day === selected) ?? null
    : null;

  async function toggleCompleted() {
    if (!plan || !day || saving) return;
    setSaving(true);
    setError("");
    try {
      const response = await apiFetch(
        `/api/v1/reading-plan/days/${day.day}/progress`,
        { method: "PUT", body: JSON.stringify({ completed: !day.completed }) });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) {
        throw new Error(data.detail || "Não foi possível guardar o seu progresso.");
      }
      setPlan((current) => current && {
        ...current,
        completed_count: data.completed_count,
        days: current.days.map((entry) => entry.day === day.day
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
        <div className="eyebrow"><span />PLANO DE LEITURA</div>
        <h1>A Bíblia toda em <em>365 dias</em></h1>
        <p>
          Um dia de cada vez, na ordem dos livros, sem misturar um livro com
          outro: de 1 a 4 capítulos por dia, com uma breve introdução do que
          será lido e as verdades práticas. Quer ir além? O estudo
          aprofundado gerado por IA aparece aqui quando já existir.
        </p>
        {plan && (
          <div className="plano-progresso" aria-label="Seu progresso no plano">
            <div className="plano-progresso-barra">
              <span style={{ width: `${progressPercent(plan)}%` }} />
            </div>
            <small>
              {plan.logged_in
                ? `${plan.completed_count} de ${plan.total_days} dias lidos (${progressPercent(plan)}%)`
                : "Entre na sua conta para guardar o seu progresso dia a dia."}
            </small>
          </div>
        )}
      </section>

      {error && <div className="error-banner" role="alert">{error}</div>}
      {!plan && !error && <div className="loading">Carregando o plano…</div>}

      {plan && day && (
        <section className="plano-dia" aria-label={`Dia ${day.day} do plano`}>
          <div className="plano-dia-cabecalho">
            <div>
              <small>DIA {day.day} DE {plan.total_days} · {day.testament === "AT" ? "ANTIGO TESTAMENTO" : "NOVO TESTAMENTO"}</small>
              <h2>{day.title ?? day.reference}</h2>
              <p className="plano-referencia">
                {day.reference} · {day.chapter_count}{" "}
                {day.chapter_count === 1 ? "capítulo" : "capítulos"}
              </p>
            </div>
            {day.completed && <span className="plano-lido-selo">✓ Lido</span>}
          </div>

          {day.has_content ? (
            <>
              <div className="plano-introducao">
                <small>ANTES DE LER</small>
                {(day.introduction ?? day.summary ?? "")
                  .split(/\n\s*\n/)
                  .filter(Boolean)
                  .map((paragraph) => (
                    <p key={paragraph}>{paragraph}</p>
                  ))}
              </div>
              <div className="plano-verdades">
                <small>VERDADES PRÁTICAS</small>
                <ul>
                  {(day.practical_truths?.length
                    ? day.practical_truths
                    : [day.reflection].filter(Boolean)
                  ).map((truth) => (
                    <li key={truth}>{truth}</li>
                  ))}
                </ul>
              </div>
            </>
          ) : (
            <p className="plano-resumo">
              A introdução deste dia ainda está em preparação — ela entra
              em lotes, à frente da leitura. A passagem de hoje é{" "}
              <strong>{day.reference}</strong>: leia na sua Bíblia e marque o
              dia como lido quando terminar.
            </p>
          )}

          {day.studies.length > 0 && (
            <div className="plano-estudos">
              <small>ESTUDO APROFUNDADO GERADO POR IA</small>
              <div className="plano-estudos-lista">
                {day.studies.map((study) => (
                  <Link key={study.id} className="plano-estudo-link"
                        href={`/estudo/${study.id}`}>
                    <strong>{study.title}</strong>
                    <span>
                      {study.passage_label} · {audienceLabel(study.audience_age_group)}
                    </span>
                  </Link>
                ))}
              </div>
            </div>
          )}

          <div className="plano-dia-acoes">
            <button type="button" className="plano-nav-botao"
                    disabled={day.day <= 1}
                    onClick={() => setSelected(day.day - 1)}>
              ← Dia anterior
            </button>
            {plan.logged_in || getAccessToken() ? (
              <button type="button" className="plano-marcar-botao"
                      disabled={saving} onClick={toggleCompleted}>
                {day.completed ? "Desmarcar como lido" : "✓ Marcar como lido"}
              </button>
            ) : (
              <Link className="plano-marcar-botao"
                    href={`/login?voltar=${encodeURIComponent(`/plano-365?dia=${day.day}`)}`}>
                Entrar para guardar o progresso
              </Link>
            )}
            <button type="button" className="plano-nav-botao"
                    disabled={day.day >= plan.total_days}
                    onClick={() => setSelected(day.day + 1)}>
              Próximo dia →
            </button>
          </div>
        </section>
      )}

      {plan && (
        <section className="plano-calendario" aria-label="Calendário do plano por livro">
          <h2>O ano inteiro, livro a livro</h2>
          <p>
            Toque num dia para abrir a leitura dele.{" "}
            {plan.days_with_content} dias já têm introdução e verdades
            práticas; os próximos lotes entram à frente da sua leitura.
          </p>
          {groups.map((group) => (
            <div key={group.book_order} className="plano-livro">
              <div className="plano-livro-cabecalho">
                <strong>{group.book_name}</strong>
                <small>
                  dias {group.days[0].day}–{group.days[group.days.length - 1].day}
                  {group.completed_count > 0 &&
                    ` · ${group.completed_count}/${group.days.length} lidos`}
                </small>
              </div>
              <div className="plano-dias">
                {group.days.map((entry) => (
                  <button key={entry.day} type="button"
                          className={[
                            "plano-dia-chip",
                            entry.completed ? "lido" : "",
                            entry.day === selected ? "ativo" : "",
                            entry.has_content ? "" : "sem-resumo",
                          ].join(" ").trim()}
                          title={`Dia ${entry.day}: ${entry.reference}${entry.has_content ? "" : " (introdução em preparação)"}`}
                          aria-label={`Dia ${entry.day}: ${entry.reference}`}
                          onClick={() => {
                            setSelected(entry.day);
                            window.scrollTo({ top: 0, behavior: "smooth" });
                          }}>
                    {entry.completed ? "✓" : entry.day}
                  </button>
                ))}
              </div>
            </div>
          ))}
        </section>
      )}

      <footer>
        <span>✦ Bereia · Bíblia em Profundidade</span>
        <span>Plano de leitura — um dia de cada vez, sem pressa e sem culpa.</span>
      </footer>
    </main>
  );
}

export default function Page() {
  return (
    <Suspense fallback={<main className="app-shell"><div className="loading">Carregando o plano…</div></main>}>
      <ReadingPlanPage />
    </Suspense>
  );
}
