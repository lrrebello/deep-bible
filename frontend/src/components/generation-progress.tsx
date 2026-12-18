"use client";

/**
 * Painel de progresso das gerações (principal e Central Editorial).
 *
 * A barra é uma ESTIMATIVA a partir das etapas do pipeline: cada etapa
 * registrada pelo servidor conta como concluída quando a próxima começa,
 * e a etapa atual vale meia etapa. Repetições (retry de parte, nova
 * modalidade) são limitadas ao plano esperado, então a barra nunca passa
 * do total nem promete precisão de relógio — por isso o texto diz
 * "aproximadamente" e mostra "etapa X de Y".
 */
export type GenerationStage = { stage: string; label: string };

const BLOCKS = [
  "contexto_historico",
  "analise_literaria",
  "teologia",
  "linguas_originais",
  "tradicoes",
  "aplicacao",
];

/** Etapas esperadas de UMA modalidade do estudo completo. */
export const STUDY_GENERATION_PLAN: string[] = [
  "preparar",
  "ancoras",
  "verificacao:ancoras",
  ...BLOCKS.map((block) => `bloco:${block}`),
  ...BLOCKS.map((block) => `verificacao:${block}`),
  "sintese",
  "salvar",
  "concluido",
];

/** Etapas esperadas de "completar campos ausentes" da Central Editorial. */
export const COMPLETE_FIELDS_PLAN: string[] = [
  "preparar",
  "verificar_campos",
  "gerar_campos",
  "conferir_resultado",
  "salvar",
  "concluido",
];

/** Etapas esperadas de gerar/regenerar uma parte na Central Editorial. */
export function blockGenerationPlan(block: string): string[] {
  return [
    "preparar",
    `bloco:${block}`,
    `verificacao:${block}`,
    `bloco:${block}:concluido`,
    "concluido",
  ];
}

export function estimateProgress(
  stages: GenerationStage[],
  plan: string[],
): { percent: number; currentStep: number; totalSteps: number; currentLabel: string; doneLabels: string[] } {
  const totalSteps = Math.max(plan.length, 1);
  // Notificações repetidas da mesma etapa em sequência (ex.: âncoras
  // avisam duas vezes) contam uma vez só.
  const deduped = stages.filter((item, index) => index === 0 || item.stage !== stages[index - 1].stage);
  const expected = new Map<string, number>();
  for (const code of plan) expected.set(code, (expected.get(code) ?? 0) + 1);

  const completed = deduped.slice(0, -1);
  const counted = new Map<string, number>();
  let completedCount = 0;
  for (const item of completed) {
    const used = counted.get(item.stage) ?? 0;
    if (used < (expected.get(item.stage) ?? 0)) {
      counted.set(item.stage, used + 1);
      completedCount += 1;
    }
  }
  completedCount = Math.min(completedCount, totalSteps - 1);
  const current = deduped[deduped.length - 1];
  const percent = Math.min(99, Math.max(2, Math.round(((completedCount + 0.5) / totalSteps) * 100)));
  return {
    percent,
    currentStep: Math.min(completedCount + 1, totalSteps),
    totalSteps,
    currentLabel: current?.label || "Preparando a geração",
    doneLabels: completed.map((item) => item.label),
  };
}

export function GenerationProgress({
  stages,
  plan,
  elapsedSeconds,
  note,
}: {
  stages: GenerationStage[];
  plan: string[];
  elapsedSeconds?: number;
  note?: string;
}) {
  const { percent, currentStep, totalSteps, currentLabel, doneLabels } = estimateProgress(stages, plan);
  const mins = elapsedSeconds !== undefined ? Math.floor(elapsedSeconds / 60) : null;
  const secs = elapsedSeconds !== undefined ? elapsedSeconds % 60 : null;
  return (
    <div className="generation-progress" role="status" aria-live="polite">
      <div className="generation-progress-head">
        <strong>{currentLabel}</strong>
        <span>
          etapa {currentStep} de {totalSteps} · aproximadamente {percent}%
          {mins !== null && secs !== null ? ` · ${mins > 0 ? `${mins}min ` : ""}${secs}s decorridos` : ""}
        </span>
      </div>
      <div
        className="generation-progress-track"
        role="progressbar"
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={percent}
        aria-label={`Progresso aproximado da geração: ${percent}%`}
      >
        <i style={{ width: `${percent}%` }} />
      </div>
      {doneLabels.length > 0 && (
        <ul className="generation-progress-stages">
          {doneLabels.map((label, index) => (
            <li key={index}>✓ {label}</li>
          ))}
        </ul>
      )}
      {note && <p className="generation-progress-note">{note}</p>}
    </div>
  );
}
