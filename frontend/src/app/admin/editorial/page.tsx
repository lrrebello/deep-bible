"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { apiFetch, downloadApiFile, getAccessToken, kidsStoryMissingWarning, kidsStoryReadiness, resolveApiUrl } from "@/lib/api";
import { AppHeader } from "@/components/layout/app-header";
import { InfographicSummary } from "@/components/study/infographic-summary";
import { IllustratedInfographic } from "@/components/study/illustrated-infographic";
import { StudyView } from "@/components/study/study-view";
import { HistoricalAtlas } from "@/components/maps/historical-atlas";
import { HistoricalJourneyMap } from "@/components/maps/historical-journey-map";
import { DynamicStudyMap } from "@/components/maps/dynamic-study-map";
import { MapEditPanel } from "@/components/maps/era-atlas-map";
import { EditorialStructuredFields } from "@/components/study/editorial-structured-fields";
import { GenerationProgress, COMPLETE_FIELDS_PLAN, blockGenerationPlan, type GenerationStage } from "@/components/generation-progress";
import { readUrlParam, writeUrlParams } from "@/lib/url-state";

/* ------------------------------------------------------------------ tipos */

type Audience = "adult" | "youth" | "child";

type StudyRow = {
  id: number;
  title: string;
  passage_label: string;
  status: string;
  audience_age_group?: string | null;
  author: string | null;
  version_number: number | null;
  generated_by_model: string | null;
  updated_at: string;
  deleted_at?: string | null;
  partes_aprovadas?: number | null;
  partes_total?: number | null;
  esperando_voce?: string | null;
};

type StudyDetail = {
  id: number;
  title: string;
  passage_label: string;
  status: string;
  audience_age_group?: string | null;
  deleted_at?: string | null;
  author: string | null;
  revision_id: number;
  version_number: number;
  content: any;
  generated_by_model: string | null;
  generation_metadata?: any;
  change_summary: string | null;
  published_revision_id?: number | null;
  has_pending_revision?: boolean;
  published_version_number?: number | null;
  pending_changed_fields?: string[];
  pending_review_decision?: string | null;
};

type ImageRow = { id: number; scene_index: number; title: string; prompt?: string; model_name?: string; public_url: string; status: string; created_by?: number };
type UploadItem = {
  key: string; file: File; preview: string; scene: number; caption: string;
  status: "queued" | "sending" | "done" | "error"; progress: number; error?: string;
};
type MapRow = {
  id: number; title: string; event_description: string; map_type: string; map_plan: any;
  public_url?: string | null; storage_filename?: string | null; status: string;
  model_name: string; created_by: number;
};
type CurrentUser = { id: number; email: string; roles?: string[] };
type GeographyPeriod = {
  id: string; order: number; period: string; references: string; status: string;
  note: string; mapped_places_count: number; coverage_percent: number; available_maps: string[];
};

type Proveniencia = {
  modelo?: string | null;
  gerado_em?: string | null;
  duracao_s?: number | null;
  itens_removidos?: number | null;
  itens_qualificados?: number | null;
  discordancias?: number | string | null;
  erro?: string | null;
};
type Bloco = { block: string; label: string; estado: string; itens: number; proveniencia?: Proveniencia | null };
type Complemento = { tipo: string; label: string; estado: string; detalhe?: string | null };
type ChecklistItem = { item: string; ok: boolean; detalhe?: string | null };
type HistoricoItem = { quando?: string | null; acao: string; ator?: string | null; detalhe?: string | null };
type Maintenance = {
  nucleo: {
    pergunta_central?: any; tese?: any; estrutura?: any; entidades?: any;
    decisoes_interpretativas?: any; pontos_discutidos?: any;
  } | null;
  blocos: Bloco[];
  complementos: Complemento[];
  checklist: ChecklistItem[];
  historico: HistoricoItem[];
  politica?: { nivel?: string | null; descricao?: string | null } | null;
};

/* ------------------------------------------------------------- constantes */

const statusLabel: Record<string, string> = {
  draft: "Rascunho", in_review: "Em revisão", changes_requested: "Correções solicitadas",
  published: "Publicado", archived: "Arquivado", deleted: "Excluído",
};

// Mesmo selo da biblioteca (PR #51): a mesma passagem pode existir em
// adulto, jovem e criança, e sem a faixa fica difícil achar o certo.
// Estudo antigo sem audience_age_group conta como adulto.
const AUDIENCE_LABELS: Record<Audience, string> = {
  adult: "Adultos", youth: "Jovens", child: "Crianças",
};

const audienceFilters: { value: "" | Audience; label: string }[] = [
  { value: "", label: "Todas" },
  { value: "adult", label: "Adultos" },
  { value: "youth", label: "Jovens" },
  { value: "child", label: "Crianças" },
];

function normalizeAudience(raw?: string | null): Audience {
  const key = String(raw || "")
    .normalize("NFD").replace(/[\u0300-\u036f]/g, "")
    .toLowerCase().trim();
  if (["child", "crianca", "criancas", "infantil"].includes(key)) return "child";
  if (["youth", "jovem", "jovens"].includes(key)) return "youth";
  return "adult";
}

const queueFilters: { value: string; label: string }[] = [
  { value: "waiting", label: "Esperando você" },
  { value: "all", label: "Todos" },
  { value: "draft", label: "Rascunhos" },
  { value: "in_review", label: "Em revisão" },
  { value: "changes_requested", label: "Correções" },
  { value: "published", label: "Publicados" },
  { value: "archived", label: "Arquivados" },
  { value: "deleted", label: "Excluídos" },
];

const pendingFieldLabels: Record<string, string> = {
  title: "título", subtitle: "subtítulo", summary: "resumo",
  visual_purpose: "objetivo visual (bastidor)",
  interpretive_context: "leitura contextual / sentido original",
  exegetical_analysis: "análise exegética / tese",
  study_plan: "plano do estudo", pastoral_reflections: "reflexões pastorais",
  theological_topics: "temas teológicos", historical_context: "contexto histórico",
  historical_interpretations: "interpretações históricas",
  traditions_and_evidence: "tradições e evidências",
  original_language_notes: "línguas originais", cross_references: "referências cruzadas",
  text_observations: "observações do texto", characters: "personagens",
  geography: "geografia", near_context: "contexto próximo",
  structure: "etapas da passagem", visual_scenes: "cenas e briefings de imagem",
  limitations: "limitações", sources_to_verify: "fontes a verificar",
};

const blockDefinitions: { block: string; label: string; hint: string; fields: string[] }[] = [
  { block: "contexto_historico", label: "Contexto histórico", hint: "O mundo do texto: época, lugares, costumes e acontecimentos.", fields: ["historical_context"] },
  { block: "analise_literaria", label: "Análise literária", hint: "Estrutura, gênero e leitura detalhada do texto.", fields: ["exegetical_analysis", "text_observations"] },
  { block: "teologia", label: "Teologia", hint: "Temas teológicos e história da interpretação.", fields: ["theological_topics", "historical_interpretations"] },
  { block: "linguas_originais", label: "Línguas originais", hint: "Termos no hebraico/grego só onde mudam a leitura.", fields: ["original_language_notes"] },
  { block: "tradicoes", label: "Tradições", hint: "Como as tradições leem a passagem, sem tratar uma posição como consenso.", fields: ["traditions_and_evidence"] },
  { block: "aplicacao", label: "Aplicação", hint: "Reflexão pastoral a partir do texto, separada da interpretação.", fields: ["pastoral_reflections"] },
];

/* --------------------------------------------------------------- helpers */

function normalizeEstado(estado?: string | null): string {
  return String(estado || "")
    .normalize("NFD").replace(/[\u0300-\u036f]/g, "")
    .toLowerCase().trim().replace(/[\s-]+/g, "_");
}

const estadoLabel: Record<string, string> = {
  nao_gerado: "Não gerado", nao_gerada: "Não gerada", not_generated: "Não gerado",
  ausente: "Não gerado", vazio: "Não gerado", pendente: "Pendente",
  gerando: "Gerando…", generating: "Gerando…",
  rascunho: "Rascunho", draft: "Rascunho",
  em_revisao: "Em revisão", in_review: "Em revisão",
  aguardando_aprovacao: "Aguardando aprovação", aguardando_parecer: "Aguardando parecer",
  pending: "Aguardando aprovação",
  aprovado: "Aprovado", aprovada: "Aprovada", approved: "Aprovado",
  pronto: "Pronto", pronta: "Pronta", ready: "Pronto", publicado: "Publicado",
  desatualizado: "Desatualizado", desatualizada: "Desatualizada", stale: "Desatualizado",
  rejeitado: "Rejeitado", rejeitada: "Rejeitada", rejected: "Rejeitado",
  erro: "Erro na geração", falhou: "Erro na geração", error: "Erro na geração",
  parcial: "Parcial", changes_requested: "Correções solicitadas",
};

function estadoTone(estado?: string | null): string {
  const e = normalizeEstado(estado);
  if (["aprovado", "aprovada", "approved", "pronto", "pronta", "ready", "publicado"].includes(e)) return "ok";
  if (["desatualizado", "desatualizada", "stale", "rejeitado", "rejeitada", "rejected", "erro", "falhou", "error", "changes_requested"].includes(e)) return "bad";
  if (["gerando", "generating"].includes(e)) return "info";
  if (["rascunho", "draft", "em_revisao", "in_review", "aguardando_aprovacao", "aguardando_parecer", "pending", "parcial", "pendente"].includes(e)) return "warn";
  return "muted";
}

function labelEstado(estado?: string | null): string {
  const e = normalizeEstado(estado);
  return estadoLabel[e] || (estado ? String(estado) : "Sem estado");
}

function isDesatualizado(estado?: string | null): boolean {
  return ["desatualizado", "desatualizada", "stale"].includes(normalizeEstado(estado));
}
function isNaoGerado(estado?: string | null): boolean {
  return ["nao_gerado", "nao_gerada", "not_generated", "ausente", "vazio", ""].includes(normalizeEstado(estado));
}
function isAprovado(estado?: string | null): boolean {
  return ["aprovado", "aprovada", "approved", "publicado"].includes(normalizeEstado(estado));
}

function formatDateTime(value?: string | null): string {
  if (!value) return "";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return String(value);
  return date.toLocaleString("pt-BR", { day: "2-digit", month: "2-digit", year: "numeric", hour: "2-digit", minute: "2-digit" });
}

function formatDuration(seconds?: number | null): string {
  if (seconds === null || seconds === undefined || !Number.isFinite(Number(seconds))) return "";
  const total = Math.round(Number(seconds));
  if (total < 60) return `${total}s`;
  return `${Math.floor(total / 60)}min ${String(total % 60).padStart(2, "0")}s`;
}

function asArray(value: any): any[] {
  if (Array.isArray(value)) return value;
  if (value === null || value === undefined || value === "") return [];
  return [value];
}

function countItems(value: any): number {
  if (Array.isArray(value)) return value.length;
  if (value && typeof value === "object") return Object.keys(value).length ? 1 : 0;
  if (typeof value === "string") return value.trim() ? 1 : 0;
  return value ? 1 : 0;
}

/** Texto legível de um valor do núcleo (string, lista ou objeto simples). */
function readableValue(value: any): string {
  if (value === null || value === undefined) return "";
  if (typeof value === "string") return value;
  if (typeof value === "number" || typeof value === "boolean") return String(value);
  if (Array.isArray(value)) return value.map(readableValue).filter(Boolean).join("; ");
  if (typeof value === "object") {
    const preferred = ["title", "name", "nome", "label", "reference", "referencia", "description", "descricao", "explanation", "explicacao", "summary", "resumo", "text", "texto"];
    const parts = preferred.map((key) => value[key]).filter((v) => typeof v === "string" && v.trim());
    if (parts.length) return parts.join(" — ");
    return Object.entries(value)
      .filter(([, v]) => typeof v === "string" || typeof v === "number")
      .map(([k, v]) => `${k}: ${v}`)
      .join("; ");
  }
  return String(value);
}

function ValueList({ value }: { value: any }) {
  const items = asArray(value).map(readableValue).filter(Boolean);
  if (!items.length) return <p className="admin-maint-muted">Nada registrado ainda.</p>;
  if (items.length === 1) return <p>{items[0]}</p>;
  return (
    <ul className="admin-maint-list">
      {items.map((item, index) => <li key={index}>{item}</li>)}
    </ul>
  );
}

function EstadoBadge({ estado }: { estado?: string | null }) {
  return <span className={`admin-maint-badge tone-${estadoTone(estado)}`}>{labelEstado(estado)}</span>;
}

/* ------------------------------------------- degradação sem /maintenance */

/**
 * Instalação antiga (sem GET .../maintenance): deriva núcleo, blocos,
 * complementos e checklist do detalhe já carregado, sem inventar aprovação —
 * o estado da parte acompanha o estado do estudo.
 */
function deriveMaintenance(detail: StudyDetail, images: ImageRow[], maps: MapRow[]): Maintenance {
  const content = detail.content || {};
  const plan = content.study_plan || {};
  const parteEstado = (itens: number) =>
    itens === 0 ? "nao_gerado"
      : detail.status === "published" ? "aprovado"
      : detail.status === "in_review" ? "em_revisao"
      : "rascunho";
  const modelo = detail.generation_metadata?.model || detail.generation_metadata?.modelo || detail.generated_by_model || null;

  const blocos = blockDefinitions.map((def) => {
    const itens = def.fields.reduce((sum, field) => sum + countItems(content[field]), 0);
    return {
      block: def.block, label: def.label, estado: parteEstado(itens), itens,
      proveniencia: itens ? { modelo } : null,
    };
  });

  const nucleo = {
    pergunta_central: plan.central_question || content.central_question || null,
    tese: plan.main_thesis || content.main_thesis || content.summary || null,
    estrutura: content.structure || plan.structure || null,
    entidades: content.characters || null,
    decisoes_interpretativas: plan.interpretive_decisions || content.interpretive_decisions || null,
    pontos_discutidos: content.traditions_and_evidence || content.limitations || null,
  };

  const checklist: ChecklistItem[] = [
    {
      item: "Núcleo definido (pergunta central e tese)",
      ok: Boolean(nucleo.pergunta_central && nucleo.tese),
      detalhe: nucleo.pergunta_central && nucleo.tese ? null : "Falta pergunta central ou tese no plano do estudo.",
    },
    {
      item: "Blocos de texto gerados",
      ok: blocos.every((b) => b.itens > 0),
      detalhe: blocos.filter((b) => b.itens === 0).map((b) => b.label).join(", ") || null,
    },
    {
      item: "Imagens aprovadas",
      ok: images.length > 0 && images.every((img) => img.status === "approved"),
      detalhe: images.length ? `${images.filter((i) => i.status === "approved").length} de ${images.length} aprovada(s).` : "Nenhuma imagem gerada.",
    },
    {
      item: "Mapa aprovado (quando houver mapa)",
      ok: maps.length === 0 || maps.some((m) => m.status === "approved"),
      detalhe: maps.length ? `${maps.filter((m) => m.status === "approved").length} de ${maps.length} aprovado(s).` : "Sem mapa gerado; não bloqueia por si só.",
    },
    {
      item: "Parecer editorial da versão atual",
      ok: detail.status === "published",
      detalhe: detail.status === "in_review" ? "Aguardando parecer." : detail.status === "published" ? null : "Envie para revisão para receber o parecer.",
    },
  ];

  return {
    nucleo: nucleo.pergunta_central || nucleo.tese || nucleo.estrutura ? nucleo : null,
    blocos,
    complementos: [],
    checklist,
    historico: detail.change_summary
      ? [{ quando: null, acao: `Versão ${detail.version_number}`, ator: detail.author, detalhe: detail.change_summary }]
      : [],
    politica: null,
  };
}

/* ---------------------------------------------------------------- página */

export default function EditorialPage() {
  const [status, setStatus] = useState("waiting");
  const [rows, setRows] = useState<StudyRow[]>([]);
  const [queueLoading, setQueueLoading] = useState(true);
  const [selected, setSelected] = useState<StudyDetail | null>(null);
  const [maintenance, setMaintenance] = useState<Maintenance | null>(null);
  const [maintenanceFallback, setMaintenanceFallback] = useState(false);
  const [waitingHint, setWaitingHint] = useState<string | null>(null);
  const [search, setSearch] = useState("");
  const [audienceFilter, setAudienceFilter] = useState<"" | Audience>("");
  const [images, setImages] = useState<ImageRow[]>([]);
  const [imagePreviews, setImagePreviews] = useState<Record<number, string>>({});
  const [maps, setMaps] = useState<MapRow[]>([]);
  const [mapPreviews, setMapPreviews] = useState<Record<number, string>>({});
  const [busy, setBusy] = useState(false);
  // Fila de upload: selecionar todas as imagens de uma vez, conferir a cena
  // de cada uma e enviar em sequência sem sair do lugar. Antes era uma por
  // vez e cada envio limpava a galeria (clearStudyScopedState), a página
  // encolhia, a rolagem caía para baixo de todas as imagens e era preciso
  // subir de novo a cada imagem.
  const [uploadQueue, setUploadQueue] = useState<UploadItem[]>([]);
  const [uploading, setUploading] = useState(false);
  const [preferredUploadScene, setPreferredUploadScene] = useState<number | null>(null);
  const [kidsExporting, setKidsExporting] = useState(false);
  // Remonta o <input type="file"> ao limpar: sem isso o navegador continua
  // mostrando o nome do arquivo escolhido para o estudo anterior.
  const [uploadInputKey, setUploadInputKey] = useState(0);
  // Sequência de aberturas: resposta atrasada de um estudo não pode
  // sobrescrever a tela do estudo aberto depois dele.
  const openStudySeq = useRef(0);

  /**
   * Limpa tudo que pertence ao estudo aberto (galeria, mapas e o formulário
   * de upload). Sem isso, ao importar/abrir outro estudo — ex.: Apocalipse 12
   * jovem e depois o infantil — a imagem escolhida/enviada para um estudo
   * continuava carregada no formulário do outro, pronta para ser enviada
   * para o estudo errado. O backend sempre filtrou por study_id; o vazamento
   * era só este estado da tela sobrevivendo à troca de estudo.
   */
  function clearStudyScopedState() {
    setImages([]);
    setImagePreviews({});
    setMaps([]);
    setMapPreviews({});
    setUploadQueue((old) => { old.forEach((item) => URL.revokeObjectURL(item.preview)); return []; });
    setPreferredUploadScene(null);
    setUploadInputKey((key) => key + 1);
    setRevisionImportRaw("");
    setRevisionImportFileName("");
    setRevisionImportSummary("Conteúdo substituído por JSON importado");
    setRevisionImageMapping({});
  }
  const [generatingKey, setGeneratingKey] = useState<string | null>(null);
  // Fila na URL (?estado=&busca=&faixa=&estudo=): voltar preserva busca,
  // filtros e o estudo aberto; a rolagem da fila é restaurada ao voltar.
  const [urlReady, setUrlReady] = useState(false);
  const queueScrollRef = useRef<number | null>(null);
  const selectedIdRef = useRef<number | null>(null);
  useEffect(() => { selectedIdRef.current = selected?.id ?? null; }, [selected?.id]);
  // Geração síncrona (sem job no backend: teologia, infográficos, cenas,
  // imagem, mapa): estado guardado na aba para, se a tela fechar no meio,
  // avisar e oferecer verificar o resultado antes de gerar de novo (cota).
  type SyncGeneration = { key: string; label: string; studyId: number | null; startedAt: number };
  const [syncGen, setSyncGen] = useState<SyncGeneration | null>(null);
  const [pendingSyncGen, setPendingSyncGen] = useState<SyncGeneration | null>(null);
  const generationLockRef = useRef(false);
  const GENERATION_LABELS: Record<string, string> = {
    "teologia-completa": "área teológica completa",
    "infografico-resumo": "infográfico de visão geral",
    "infografico-ilustrado": "infográfico ilustrado",
    cenas: "cenas e briefings", mapa: "proposta de mapa",
    "completar-campos": "completar campos ausentes",
  };
  const generationLabel = (key: string) =>
    GENERATION_LABELS[key] ?? (key.startsWith("imagem:") ? "imagem da cena"
      : key.startsWith("bloco:") ? `parte “${key.slice(6).replaceAll("_", " ")}”` : key);

  /** Trava de clique duplo + registro persistente da geração síncrona. */
  function beginSyncGeneration(key: string): boolean {
    if (generationLockRef.current) return false;
    generationLockRef.current = true;
    const record: SyncGeneration = {
      key, label: generationLabel(key), studyId: selected?.id ?? null, startedAt: Date.now(),
    };
    try { window.sessionStorage.setItem("editorial-sync-generation", JSON.stringify(record)); } catch { /* ok */ }
    setSyncGen(record);
    setGenProgress({ key, stages: [{ stage: "gerar", label: `Gerando ${record.label}…` }], startedAt: record.startedAt });
    setGenElapsed(0);
    return true;
  }
  function endSyncGeneration() {
    generationLockRef.current = false;
    try { window.sessionStorage.removeItem("editorial-sync-generation"); } catch { /* ok */ }
    setSyncGen(null);
    setGenProgress(null);
  }
  // Tela reaberta com geração síncrona registrada: ela pode ter sido
  // interrompida no fechamento (ou concluído no servidor). Não regenera
  // sozinha — oferece verificar o estudo antes de gastar cota de novo.
  useEffect(() => {
    try {
      const saved = JSON.parse(window.sessionStorage.getItem("editorial-sync-generation") || "null");
      if (saved?.key) setPendingSyncGen(saved);
    } catch { /* registro ilegível */ }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  const [genProgress, setGenProgress] = useState<{ key: string; stages: GenerationStage[]; startedAt: number } | null>(null);
  const [genElapsed, setGenElapsed] = useState(0);

  useEffect(() => {
    if (!genProgress) return;
    const t = window.setInterval(() => setGenElapsed(Math.floor((Date.now() - genProgress.startedAt) / 1000)), 1000);
    return () => window.clearInterval(t);
  }, [genProgress]);

  /**
   * Dispara a geração como job em segundo plano no backend e acompanha por
   * polling. A requisição não fica aberta durante minutos (no celular ela
   * cai com "Load failed"); fechar/recarregar a tela não mata a geração.
   * Devolve um objeto com a mesma cara de Response para quem chamou.
   */
  async function withProgress(key: string, start: (progressToken: string) => Promise<Response>) {
    if (generationLockRef.current) {
      return { ok: false, json: async () => ({ detail: "Já há uma geração em andamento nesta tela. Aguarde terminar antes de gerar outra parte, para não gastar cota duas vezes." }) };
    }
    generationLockRef.current = true;
    const token = `ed-${Date.now()}-${Math.random().toString(36).slice(2, 10)}`;
    try {
      window.sessionStorage.setItem("editorial-job", JSON.stringify({
        key, token, studyId: selected?.id ?? null, startedAt: Date.now(),
      }));
    } catch { /* ok */ }
    setGenProgress({ key, stages: [], startedAt: Date.now() });
    setGenElapsed(0);
    try {
      const started = await start(token);
      const startedData = await started.json().catch(() => ({}));
      if (!started.ok) return { ok: false, json: async () => startedData };
      // Sem job (resposta síncrona antiga): usa o resultado direto.
      if (startedData.status !== "running") return { ok: true, json: async () => startedData };
      for (;;) {
        await new Promise((resolve) => window.setTimeout(resolve, 2000));
        let d: any = null;
        try {
          const r = await apiFetch(`/api/v1/editorial/studies/generate/progress/${token}`);
          if (r.ok) d = await r.json();
        } catch { /* rede oscilou; o job segue no backend, tenta de novo */ }
        if (!d) continue;
        if (Array.isArray(d.stages)) {
          const labels = d.stages.map((item: any) => ({ stage: String(item.stage || ""), label: String(item.label || item.stage || "Gerando…") }));
          setGenProgress((prev) => (prev && prev.key === key ? { ...prev, stages: labels } : prev));
        }
        if (d.status === "done") return { ok: true, json: async () => d.result || {} };
        if (d.status === "error") return { ok: false, json: async () => ({ detail: d.error || "A geração não pôde ser concluída." }) };
        if (d.status === "unknown") {
          return { ok: false, json: async () => ({ detail: "Não encontrei essa geração no servidor (ele pode ter reiniciado). Confira o estudo antes de gerar de novo, para não gastar cota duas vezes." }) };
        }
      }
    } finally {
      generationLockRef.current = false;
      setGenProgress(null);
      try { window.sessionStorage.removeItem("editorial-job"); } catch { /* ok */ }
    }
  }

  // Ao voltar para a tela, retoma o acompanhamento de um job em andamento
  // e, ao terminar, reabre o estudo para conferir o resultado na hora.
  useEffect(() => {
    let saved: { key: string; token: string; studyId?: number | null; startedAt?: number } | null = null;
    try { saved = JSON.parse(window.sessionStorage.getItem("editorial-job") || "null"); } catch { saved = null; }
    if (!saved?.token) return;
    let alive = true;
    generationLockRef.current = true;
    setGeneratingKey(saved.key);
    setGenProgress({ key: saved.key, stages: [], startedAt: saved.startedAt ?? Date.now() });
    (async () => {
      for (;;) {
        if (!alive) return;
        let d: any = null;
        try {
          const r = await apiFetch(`/api/v1/editorial/studies/generate/progress/${saved!.token}`);
          if (r.ok) d = await r.json();
        } catch { /* tenta de novo */ }
        if (d && Array.isArray(d.stages)) {
          const labels = d.stages.map((item: any) => ({ stage: String(item.stage || ""), label: String(item.label || item.stage || "Gerando…") }));
          setGenProgress((prev) => (prev ? { ...prev, stages: labels } : prev));
        }
        if (d?.status === "done") {
          setMessage("A geração que estava em andamento terminou. O estudo foi recarregado para conferir o resultado.");
          if (saved!.studyId) await openStudy(saved!.studyId);
          break;
        }
        if (d?.status === "error" || d?.status === "unknown") {
          setError(d?.status === "error"
            ? (d.error || "A geração em andamento não pôde ser concluída.")
            : "Não encontrei a geração em andamento no servidor (ele pode ter reiniciado). Confira o estudo antes de gerar de novo, para não gastar cota duas vezes.");
          break;
        }
        await new Promise((resolve) => window.setTimeout(resolve, 2000));
      }
      generationLockRef.current = false;
      setGeneratingKey(null);
      setGenProgress(null);
      try { window.sessionStorage.removeItem("editorial-job"); } catch { /* ok */ }
    })();
    return () => { alive = false; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  function progressPanel(key: string) {
    if (!genProgress || genProgress.key !== key) return null;
    // Geração síncrona: sem etapas do servidor, o painel é honesto —
    // tempo decorrido, aviso para não fechar e nada de % inventado.
    if (syncGen?.key === key) {
      const mins = Math.floor(genElapsed / 60);
      const secs = genElapsed % 60;
      return (
        <div className="generation-progress" role="status" aria-live="polite">
          <div className="generation-progress-head">
            <strong>Gerando {syncGen.label}…</strong>
            <span>{mins > 0 ? `${mins}min ` : ""}{secs}s decorridos</span>
          </div>
          <div className="generation-progress-track is-indeterminate" role="progressbar" aria-label={`Gerando ${syncGen.label}`}>
            <i />
          </div>
          <p className="generation-progress-note">
            Esta geração roda com a tela aberta: <strong>não feche nem recarregue</strong> até
            terminar. Se fechar, ao voltar avisamos para conferir o resultado antes de gerar de novo.
          </p>
        </div>
      );
    }
    const plan = key === "completar-campos"
      ? COMPLETE_FIELDS_PLAN
      : blockGenerationPlan(key.replace(/^bloco:/, ""));
    return (
      <GenerationProgress
        stages={genProgress.stages}
        plan={plan}
        elapsedSeconds={genElapsed}
        note="A geração roda no servidor: fechar ou recarregar esta tela não a interrompe. Ao voltar, retomamos o acompanhamento e recarregamos o estudo."
      />
    );
  }
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [comment, setComment] = useState("");
  const [currentUser, setCurrentUser] = useState<CurrentUser | null>(null);
  const [editorDirty, setEditorDirty] = useState(false);
  const editorDirtyRef = useRef(false);
  useEffect(() => { editorDirtyRef.current = editorDirty; }, [editorDirty]);
  // Fechar/recarregar com edição não salva pede confirmação do navegador.
  useEffect(() => {
    if (!editorDirty && !syncGen) return;
    const warn = (event: BeforeUnloadEvent) => { event.preventDefault(); };
    window.addEventListener("beforeunload", warn);
    return () => window.removeEventListener("beforeunload", warn);
  }, [editorDirty, syncGen]);
  const [geographyCoverage, setGeographyCoverage] = useState<GeographyPeriod[]>([]);
  const [previewOpen, setPreviewOpen] = useState(false);
  const [importOpen, setImportOpen] = useState(false);
  const [importRaw, setImportRaw] = useState("");
  const [importPassage, setImportPassage] = useState("");
  const [importFileName, setImportFileName] = useState("");
  const [importing, setImporting] = useState(false);
  const [revisionImportRaw, setRevisionImportRaw] = useState("");
  const [revisionImportFileName, setRevisionImportFileName] = useState("");
  const [revisionImportSummary, setRevisionImportSummary] = useState("Conteúdo substituído por JSON importado");
  const [revisionImageMapping, setRevisionImageMapping] = useState<Record<number, number | null>>({});
  const [revisionImporting, setRevisionImporting] = useState(false);
  const [editingMapId, setEditingMapId] = useState<number | null>(null);

  useEffect(() => { setEditingMapId(null); }, [selected?.id]);

  const filteredRows = rows.filter((row) => {
    const audience = normalizeAudience(row.audience_age_group);
    if (audienceFilter && audience !== audienceFilter) return false;
    return `${row.title} ${row.passage_label} ${row.author || ""} ${row.id} ${row.esperando_voce || ""} ${AUDIENCE_LABELS[audience]}`
      .toLowerCase().includes(search.trim().toLowerCase());
  });
  const isTestAdmin = currentUser?.email?.toLowerCase() === "lrrebello@gmail.com";
  const canManageStudies = Boolean(currentUser?.roles?.some((role) => role === "editor_admin" || role === "superadmin"));
  const canReviewMaps = Boolean(
    currentUser?.roles?.some((role) => role === "reviewer" || role === "editor_admin" || role === "superadmin")
    || (isTestAdmin && currentUser?.roles?.includes("superadmin")));

  const load = useCallback(async () => {
    setQueueLoading(true);
    try {
      const r = await apiFetch(`/api/v1/editorial/queue?status=${status}`);
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || "Falha ao carregar fila editorial.");
      setRows(Array.isArray(d) ? d : []);
    } finally {
      setQueueLoading(false);
    }
  }, [status]);

  useEffect(() => {
    if (!getAccessToken()) { window.location.replace("/login"); return; }
    apiFetch("/api/v1/auth/me").then((r) => (r.ok ? r.json() : null)).then(setCurrentUser).catch(() => setCurrentUser(null));
    apiFetch("/api/v1/editorial/geography/coverage").then((r) => (r.ok ? r.json() : [])).then(setGeographyCoverage).catch(() => setGeographyCoverage([]));
  }, []);
  useEffect(() => {
    if (!urlReady || !getAccessToken()) return;
    load().catch((e) => setError(e.message));
  }, [load, urlReady]);

  // Estado da fila na URL: lê ao abrir (inclui o ?estudo= do fluxo em
  // cascata de Novo estudo) e acompanha voltar/avançar do navegador.
  useEffect(() => {
    if (!getAccessToken()) return;
    const estado = readUrlParam("estado");
    if (estado && queueFilters.some((filter) => filter.value === estado)) setStatus(estado);
    const busca = readUrlParam("busca");
    if (busca) setSearch(busca);
    const faixa = readUrlParam("faixa");
    if (faixa === "adult" || faixa === "youth" || faixa === "child") setAudienceFilter(faixa);
    setUrlReady(true);
    const id = Number(readUrlParam("estudo"));
    if (Number.isInteger(id) && id > 0) {
      openStudy(id, null).catch(() => setError("Não foi possível abrir o estudo importado. Ele está na fila de rascunhos."));
    }
    const onPopState = () => {
      const nextEstado = readUrlParam("estado");
      setStatus(nextEstado && queueFilters.some((filter) => filter.value === nextEstado) ? nextEstado : "waiting");
      setSearch(readUrlParam("busca") ?? "");
      const nextFaixa = readUrlParam("faixa");
      setAudienceFilter(nextFaixa === "adult" || nextFaixa === "youth" || nextFaixa === "child" ? nextFaixa : "");
      const nextId = Number(readUrlParam("estudo"));
      const leavingStudy = selectedIdRef.current !== null
        && !(Number.isInteger(nextId) && nextId === selectedIdRef.current);
      if (leavingStudy && editorDirtyRef.current
        && !window.confirm("Há alterações não salvas neste estudo. Sair mesmo assim?")) {
        // Fica no estudo: devolve o parâmetro à URL.
        writeUrlParams({ estudo: String(selectedIdRef.current) }, "push");
        return;
      }
      if (Number.isInteger(nextId) && nextId > 0) {
        if (selectedIdRef.current !== nextId) openStudy(nextId, null).catch(() => {});
      } else if (selectedIdRef.current !== null) {
        closeToQueue();
      }
    };
    window.addEventListener("popstate", onPopState);
    return () => window.removeEventListener("popstate", onPopState);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  /** Fecha o estudo e volta à fila restaurando a rolagem de onde saiu. */
  function closeToQueue() {
    openStudySeq.current += 1;
    setSelected(null); setMaintenance(null); setWaitingHint(null);
    clearStudyScopedState();
    setComment(""); setError(""); setEditorDirty(false);
    load().catch((e) => setError(e.message));
    const restore = queueScrollRef.current;
    if (restore !== null) {
      queueScrollRef.current = null;
      // A fila remonta e recarrega: tenta restaurar em alguns quadros.
      let tries = 0;
      const attempt = () => {
        window.scrollTo(0, restore);
        tries += 1;
        if (tries < 8 && Math.abs(window.scrollY - restore) > 4) {
          window.setTimeout(attempt, 120);
        }
      };
      requestAnimationFrame(attempt);
    }
  }

  const imagePreviewCache = useRef<Record<number, string>>({});
  useEffect(() => {
    let cancelled = false;
    (async () => {
      const cache = imagePreviewCache.current;
      const wanted = new Set(images.map((img) => img.id));
      Object.keys(cache).forEach((key) => {
        if (!wanted.has(Number(key))) { URL.revokeObjectURL(cache[Number(key)]); delete cache[Number(key)]; }
      });
      const missing = images.filter((img) => !cache[img.id]);
      await Promise.all(missing.map(async (img) => {
        try {
          const response = await apiFetch(img.public_url);
          if (response.ok) cache[img.id] = URL.createObjectURL(await response.blob());
        } catch { /* prévia indisponível para esta imagem */ }
      }));
      if (!cancelled) setImagePreviews({ ...cache });
    })();
    return () => { cancelled = true; };
  }, [images]);

  const mapPreviewCache = useRef<Record<number, string>>({});
  useEffect(() => {
    let cancelled = false;
    (async () => {
      const cache = mapPreviewCache.current;
      const wanted = new Set(maps.map((item) => item.id));
      Object.keys(cache).forEach((key) => {
        if (!wanted.has(Number(key))) { URL.revokeObjectURL(cache[Number(key)]); delete cache[Number(key)]; }
      });
      const missing = maps.filter((item) => item.storage_filename && item.public_url && !cache[item.id]);
      await Promise.all(missing.map(async (item) => {
        try {
          const response = await apiFetch(item.public_url!);
          if (response.ok) cache[item.id] = URL.createObjectURL(await response.blob());
        } catch { /* prévia indisponível para este mapa */ }
      }));
      if (!cancelled) setMapPreviews({ ...cache });
    })();
    return () => { cancelled = true; };
  }, [maps]);

  async function manageStudy(id: number, operation: "delete" | "restore" | "unpublish") {
    const prompts = {
      delete: "Este estudo será retirado do acervo ativo. O conteúdo, as versões e as imagens serão preservados e poderão ser restaurados. Deseja continuar?",
      restore: "Deseja restaurar este estudo ao estado anterior à exclusão?",
      unpublish: "Este estudo deixará de aparecer na biblioteca pública e voltará a ser um rascunho privado. Deseja continuar?",
    };
    if (!window.confirm(prompts[operation])) return;
    setBusy(true); setError(""); setMessage("");
    try {
      const method = operation === "delete" ? "DELETE" : "POST";
      const suffix = operation === "delete" ? "" : operation === "restore" ? "/restore" : "/unpublish";
      const r = await apiFetch(`/api/v1/editorial/studies/${id}${suffix}`, { method });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || "Não foi possível concluir a ação.");
      setMessage(operation === "delete"
        ? "Estudo excluído do acervo ativo. Ele poderá ser restaurado."
        : operation === "restore" ? "Estudo restaurado com sucesso."
        : "Estudo despublicado e mantido como rascunho privado.");
      if (selected?.id === id) { openStudySeq.current += 1; setSelected(null); setMaintenance(null); setWaitingHint(null); clearStudyScopedState(); writeUrlParams({ estudo: null }, "replace"); }
      await load();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Erro ao atualizar o estudo.");
    } finally { setBusy(false); }
  }

  async function importStudyJson() {
    if (!importRaw.trim()) { setError("Escolha um arquivo .json ou cole o conteúdo do estudo antes de importar."); return; }
    setImporting(true); setError(""); setMessage("");
    try {
      const r = await apiFetch("/api/v1/editorial/studies/import-json", {
        method: "POST",
        body: JSON.stringify({
          raw_json: importRaw,
          passage_label: importPassage.trim() || null,
          file_name: importFileName || null,
        }),
      });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || "Não foi possível importar o estudo.");
      setMessage(d.message || "Estudo importado como rascunho privado, aguardando revisão editorial.");
      setImportRaw(""); setImportPassage(""); setImportFileName(""); setImportOpen(false);
      setStatus("draft"); writeUrlParams({ estado: "draft" }, "replace");
      await load();
      await openStudy(d.study_id, null);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Erro ao importar o estudo.");
    } finally { setImporting(false); }
  }

  function parseRevisionImport(raw: string) {
    try {
      const parsed = JSON.parse(raw);
      const content = parsed?.content && typeof parsed.content === "object" ? parsed.content : parsed;
      return content && typeof content === "object" ? content : null;
    } catch { return null; }
  }

  function prepareRevisionImport(raw: string, fileName = "") {
    setRevisionImportRaw(raw);
    setRevisionImportFileName(fileName);
    const content = parseRevisionImport(raw);
    const scenes = Array.isArray(content?.visual_scenes) ? content.visual_scenes : [];
    const mapping: Record<number, number | null> = {};
    images.filter((img) => img.status === "approved").forEach((img) => {
      mapping[img.id] = img.scene_index >= -1 && img.scene_index < scenes.length ? img.scene_index : null;
    });
    setRevisionImageMapping(mapping);
  }

  async function importRevisionJson() {
    if (!selected || !revisionImportRaw.trim()) return;
    if (editorDirty) { setError("Há alterações não salvas neste estudo. Salve ou volte à fila antes de importar a revisão, para nada ser descartado em silêncio."); return; }
    setRevisionImporting(true); setError(""); setMessage("");
    try {
      const r = await apiFetch(`/api/v1/editorial/studies/${selected.id}/revision/import-json`, {
        method: "POST",
        body: JSON.stringify({
          raw_json: revisionImportRaw,
          file_name: revisionImportFileName || null,
          change_summary: revisionImportSummary.trim() || "Conteúdo substituído por JSON importado",
          image_scene_mapping: revisionImageMapping,
        }),
      });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || "Não foi possível importar a revisão.");
      setMessage(d.message || "Nova versão importada como revisão pendente do mesmo estudo.");
      setRevisionImportRaw(""); setRevisionImportFileName(""); setRevisionImageMapping({});
      await openStudy(selected.id);
      await load();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Erro ao importar a revisão.");
    } finally { setRevisionImporting(false); }
  }

  async function openStudy(id: number, hint?: string | null) {
    if (selectedIdRef.current === null) queueScrollRef.current = window.scrollY;
    if (readUrlParam("estudo") !== String(id)) writeUrlParams({ estudo: String(id) }, "push");
    const seq = ++openStudySeq.current;
    setBusy(true); setError("");
    if (hint !== undefined) setWaitingHint(hint);
    // Troca de estudo: nada do estudo anterior (imagem, mapa, arquivo
    // escolhido no upload) pode aparecer na tela do novo.
    if (selected?.id !== id) clearStudyScopedState();
    try {
      const [r, ir, mr, maintR] = await Promise.all([
        apiFetch(`/api/v1/editorial/studies/${id}`),
        apiFetch(`/api/v1/admin/images/studies/${id}`),
        apiFetch(`/api/v1/admin/images/studies/${id}/maps`),
        apiFetch(`/api/v1/editorial/studies/${id}/maintenance`).catch(() => null),
      ]);
      const d = await r.json();
      if (seq !== openStudySeq.current) return; // outro estudo foi aberto depois
      if (!r.ok) throw new Error(d.detail || "Falha ao abrir estudo.");
      const imageRows: ImageRow[] = ir.ok ? await ir.json() : [];
      const mapRows: MapRow[] = mr.ok ? await mr.json() : [];
      setSelected(d);
      setEditorDirty(false);
      setImages(imageRows);
      setMaps(mapRows);
      if (selected?.id !== id) setPreviewOpen(false);
      if (maintR && maintR.ok) {
        const maint = await maintR.json();
        if (seq !== openStudySeq.current) return;
        const derived = deriveMaintenance(d, imageRows, mapRows);
        setMaintenance({
          nucleo: maint.nucleo ?? derived.nucleo,
          blocos: Array.isArray(maint.blocos) && maint.blocos.length ? maint.blocos : derived.blocos,
          complementos: Array.isArray(maint.complementos) ? maint.complementos : [],
          checklist: Array.isArray(maint.checklist) && maint.checklist.length ? maint.checklist : derived.checklist,
          historico: Array.isArray(maint.historico) ? maint.historico : [],
          politica: maint.politica ?? null,
        });
        setMaintenanceFallback(false);
      } else {
        // Instalação antiga sem o endpoint: deriva do detalhe, sem travar a tela.
        setMaintenance(deriveMaintenance(d, imageRows, mapRows));
        setMaintenanceFallback(true);
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : "Erro ao abrir estudo.");
    } finally { setBusy(false); }
  }

  function backToQueue() {
    if (editorDirty && !window.confirm("Há alterações não salvas neste estudo. Voltar à fila mesmo assim?")) return;
    writeUrlParams({ estudo: null }, "push");
    closeToQueue();
  }

  async function action(path: string, body: any, success = "Ação registrada com sucesso.") {
    if (!selected) return;
    setBusy(true); setError(""); setMessage("");
    try {
      // Edição não salva entra junto: publicar/aprovar nunca descarta o
      // rascunho em silêncio.
      await savePendingEdits();
      const r = await apiFetch(path, { method: "POST", body: JSON.stringify(body) });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || "Ação não concluída.");
      setMessage(success);
      setComment("");
      await load();
      await openStudy(selected.id);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Erro.");
    } finally { setBusy(false); }
  }

  function updateContentField(field: string, value: any) {
    if (!selected) return;
    setSelected({ ...selected, content: { ...selected.content, [field]: value } });
    setEditorDirty(true);
  }

  async function savePendingEdits() {
    if (!selected || !editorDirty) return;
    if (selected.status === "archived" || selected.deleted_at) {
      throw new Error("Há alterações não salvas, mas estudo arquivado/excluído não pode ser editado. Descarte as alterações voltando à fila.");
    }
    const saved = await apiFetch("/api/v1/editorial/studies/" + selected.id + "/revision", {
      method: "PUT",
      body: JSON.stringify({ content: selected.content, change_summary: "Salvar edições antes da geração editorial" }),
    });
    const data = await saved.json();
    if (!saved.ok) throw new Error(data.detail || "Não foi possível salvar as edições pendentes.");
    setEditorDirty(false);
  }

  async function saveRevision() {
    if (!selected) return;
    setBusy(true); setError("");
    try {
      const r = await apiFetch(`/api/v1/editorial/studies/${selected.id}/revision`, {
        method: "PUT",
        body: JSON.stringify({ content: selected.content, change_summary: "Edição editorial do conteúdo" }),
      });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || "Falha ao salvar revisão.");
      setMessage(d.message || `Nova versão ${d.version_number} salva como rascunho. Ela ainda precisa passar pela revisão antes de ir ao ar.`);
      await openStudy(selected.id);
      await load();
    } catch (e) {
      setError(e instanceof Error ? e.message : "JSON inválido.");
    } finally { setBusy(false); }
  }

  /** Gera/regenera um bloco de texto pelo endpoint de manutenção. */
  async function generateBlock(bloco: Bloco) {
    if (!selected) return;
    if (!window.confirm(isAprovado(bloco.estado)
      ? `Regenerar “${bloco.label}”? Isso consome cota de IA do sistema. A nova versão nasce como rascunho e volta a precisar de aprovação; o que está aprovado/publicado não muda até lá.`
      : `Gerar “${bloco.label}” consome cota de IA do sistema (a cota gratuita do dia é curta). Gerar agora?`)) return;
    setBusy(true); setGeneratingKey(`bloco:${bloco.block}`); setError(""); setMessage("");
    try {
      await savePendingEdits();
      const r = await withProgress(`bloco:${bloco.block}`, (token) =>
        apiFetch(`/api/v1/editorial/studies/${selected.id}/blocks/${bloco.block}/generate?progress_token=${token}`, { method: "POST" }));
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || `Não foi possível gerar “${bloco.label}”. Nada foi alterado nas outras partes.`);
      const parts: string[] = [];
      parts.push(d.message || `“${bloco.label}” gerado.`);
      if (d.version_number) parts.push(`Nova versão ${d.version_number} salva como rascunho, aguardando revisão.`);
      if (d.published_unchanged) {
        parts.push("Atenção: esta parte NÃO foi ao ar. O estudo publicado continua exatamente como estava; ela só aparece para o leitor depois de aprovada e republicada.");
      }
      setMessage(parts.join(" "));
      await openStudy(selected.id);
      await load();
    } catch (e) {
      setError(e instanceof Error ? e.message : `Falha ao gerar “${bloco.label}”.`);
    } finally { setBusy(false); setGeneratingKey(null); }
  }

  async function generateImage(index: number) {
    if (!selected) return;
    if (!window.confirm("Gerar esta imagem consome cota do provedor de imagens configurado. Para não gastar cota, envie uma imagem pronta em “Enviar imagem”. Gerar mesmo assim?")) return;
    if (!beginSyncGeneration(`imagem:${index}`)) return;
    setBusy(true); setGeneratingKey(`imagem:${index}`); setError("");
    try {
      await savePendingEdits();
      const r = await apiFetch(`/api/v1/admin/images/studies/${selected.id}/generate`, {
        method: "POST", body: JSON.stringify({ scene_index: index, aspect_ratio: "16:9" }),
      });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || "Falha ao gerar imagem.");
      setMessage("Imagem gerada e enviada para aprovação visual. Ela só fica pública depois de aprovada.");
      await openStudy(selected.id);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Falha na geração.");
    } finally { endSyncGeneration(); setBusy(false); setGeneratingKey(null); }
  }

  function sceneCaption(index: number) {
    const sceneList: any[] = selected?.content?.visual_scenes || [];
    return index === -1 ? "Cena central do infográfico" : (sceneList[index]?.title || `Cena ${index + 1}`);
  }

  function chooseUploadScene(index: number) {
    setPreferredUploadScene(index);
    document.getElementById("admin-image-upload")?.scrollIntoView({ behavior: "smooth", block: "center" });
  }

  /**
   * Acrescenta arquivos à fila já com a cena sugerida: pelo número no nome
   * (00 = cena central, 01 = cena 1…) ou pela próxima cena ainda sem imagem
   * e sem item na fila. A cena continua trocável em cada item antes de enviar.
   */
  function addUploadFiles(files: FileList | null) {
    if (!files?.length) return;
    const sceneList: any[] = selected?.content?.visual_scenes || [];
    const taken = new Set<number>([
      ...images.filter((img) => img.status !== "rejected").map((img) => img.scene_index),
      ...uploadQueue.filter((item) => item.status !== "done").map((item) => item.scene),
    ]);
    const rejected: string[] = [];
    const items: UploadItem[] = [];
    Array.from(files).forEach((file) => {
      if (!["image/png", "image/jpeg", "image/webp"].includes(file.type)) {
        rejected.push(`“${file.name}” não é PNG, JPEG ou WebP`);
        return;
      }
      if (file.size > 8_000_000) {
        rejected.push(`“${file.name}” passa de 8 MB`);
        return;
      }
      const numbered = file.name.match(/^(\d{1,2})\D/);
      let scene: number | null = null;
      if (numbered) {
        const n = Number(numbered[1]);
        if (n === 0) scene = -1;
        else if (n - 1 < sceneList.length) scene = n - 1;
      }
      if (scene === null && preferredUploadScene !== null && !taken.has(preferredUploadScene)) {
        scene = preferredUploadScene;
      }
      if (scene === null) {
        const order = [-1, ...sceneList.map((_: any, index: number) => index)];
        scene = order.find((candidate) => !taken.has(candidate)) ?? -1;
      }
      taken.add(scene);
      items.push({
        key: `${file.name}-${file.size}-${Date.now()}-${items.length}`,
        file, preview: URL.createObjectURL(file), scene,
        caption: sceneCaption(scene), status: "queued", progress: 0,
      });
    });
    if (items.length) setUploadQueue((old) => [...old, ...items]);
    setPreferredUploadScene(null);
    setUploadInputKey((key) => key + 1);
    if (rejected.length) {
      setError(`Não entraram na fila: ${rejected.join("; ")}. Exporte num formato aceito, comprima se preciso e selecione de novo.`);
    } else if (items.length) {
      setError("");
    }
  }

  function updateUploadItem(key: string, patch: Partial<UploadItem>) {
    setUploadQueue((old) => old.map((item) => item.key === key ? { ...item, ...patch } : item));
  }

  function removeUploadItem(key: string) {
    setUploadQueue((old) => {
      old.filter((item) => item.key === key).forEach((item) => URL.revokeObjectURL(item.preview));
      return old.filter((item) => item.key !== key);
    });
  }

  /**
   * Envia a fila em sequência, no mesmo lugar da página: a galeria não é
   * limpa durante o envio e, ao recarregar o estudo no fim, a rolagem é
   * devolvida ao ponto do formulário de upload.
   */
  async function uploadQueuedImages() {
    if (!selected || uploading) return;
    const pending = uploadQueue.filter((item) => item.status === "queued" || item.status === "error");
    if (!pending.length) return;
    const anchor = document.getElementById("admin-image-upload");
    const anchorTop = anchor ? anchor.getBoundingClientRect().top : null;
    setUploading(true); setBusy(true); setError(""); setMessage("");
    let sent = 0;
    try {
      await savePendingEdits();
      for (const item of pending) {
        updateUploadItem(item.key, { status: "sending", progress: 0, error: undefined });
        try {
          const form = new FormData();
          form.append("file", item.file);
          form.append("scene_index", String(item.scene));
          form.append("caption", item.caption.trim() || sceneCaption(item.scene));
          form.append("alt_text", item.caption.trim() || sceneCaption(item.scene));
          const result = await new Promise<{ ok: boolean; data: any }>((resolve, reject) => {
            const xhr = new XMLHttpRequest();
            xhr.open("POST", resolveApiUrl(`/api/v1/admin/images/studies/${selected.id}/upload`));
            const token = getAccessToken();
            if (token) xhr.setRequestHeader("Authorization", `Bearer ${token}`);
            xhr.upload.onprogress = (event) => {
              if (event.lengthComputable) {
                updateUploadItem(item.key, { progress: Math.round((event.loaded / event.total) * 100) });
              }
            };
            xhr.onload = () => {
              let data: any = {};
              try { data = JSON.parse(xhr.responseText || "{}"); } catch { /* resposta sem JSON */ }
              resolve({ ok: xhr.status >= 200 && xhr.status < 300, data });
            };
            xhr.onerror = () => reject(new Error("Falha de rede ao enviar. Confira a conexão e tente de novo; esta imagem não foi salva."));
            xhr.send(form);
          });
          if (!result.ok) throw new Error(result.data.detail || "Não foi possível enviar esta imagem. Nada foi salvo.");
          sent += 1;
          updateUploadItem(item.key, { status: "done", progress: 100 });
        } catch (e) {
          updateUploadItem(item.key, {
            status: "error", progress: 0,
            error: e instanceof Error ? e.message : "Falha ao enviar esta imagem.",
          });
        }
      }
      if (sent) {
        await openStudy(selected.id);
        setMessage(sent === 1
          ? "Imagem enviada e aguardando aprovação, na galeria abaixo."
          : `${sent} imagens enviadas e aguardando aprovação, na galeria abaixo.`);
        // Itens enviados saem da fila; os que falharam ficam para tentar de novo.
        setUploadQueue((old) => {
          old.filter((item) => item.status === "done").forEach((item) => URL.revokeObjectURL(item.preview));
          return old.filter((item) => item.status !== "done");
        });
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : "Falha ao enviar as imagens.");
    } finally {
      setUploading(false); setBusy(false);
      if (anchorTop !== null) {
        requestAnimationFrame(() => {
          const current = document.getElementById("admin-image-upload");
          if (current) window.scrollBy(0, current.getBoundingClientRect().top - anchorTop);
        });
      }
    }
  }

  /** História Kids em PDF para importar no Ecclesia (sem IA, sem token). */
  async function exportKidsStory() {
    if (!selected) return;
    setKidsExporting(true); setError(""); setMessage("");
    try {
      await savePendingEdits();
      const readiness = await kidsStoryReadiness(selected.id, true);
      const warning = kidsStoryMissingWarning(readiness);
      if (warning && !window.confirm(warning)) return;
      const filename = await downloadApiFile(
        `/api/v1/library/studies/${selected.id}/kids-story.pdf?working=true`,
        readiness.filename || "historia-kids.pdf");
      setMessage(`História Kids exportada (${filename}). No Ecclesia, a professora importa o PDF no Espaço Kids, confirma a capa, gera quiz e palavras dos jogos, revisa e publica.`);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Falha ao exportar a história Kids.");
    } finally { setKidsExporting(false); }
  }

  async function runEditorialGeneration(path: string, success: string, key: string, quotaAlreadyConfirmed = false) {
    if (!selected) return;
    if (!quotaAlreadyConfirmed && !window.confirm(`Gerar ${generationLabel(key)} consome cota de IA do sistema (a cota gratuita do dia é curta). Gerar agora?`)) return;
    const isJob = key === "completar-campos";
    if (!isJob && !beginSyncGeneration(key)) return;
    setBusy(true); setGeneratingKey(key); setError(""); setMessage("");
    try {
      await savePendingEdits();
      const r = key === "completar-campos"
        ? await withProgress(key, (token) => apiFetch(`${path}?progress_token=${token}`, { method: "POST" }))
        : await apiFetch(path, { method: "POST" });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || "Falha na geração editorial.");
      const counts = d.generated_fields || {};
      const completed = d.completed_fields || [];
      const countSummary = completed.length
        ? ` Campos preenchidos (${completed.length}): ${completed.join(", ")}.`
        : Object.keys(counts).length
          ? ` Resultado: ${counts.theological_topics || 0} temas, ${counts.historical_interpretations || 0} comentários históricos e ${counts.historical_context || 0} itens de contexto.`
          : "";
      setMessage(d.already_complete
        ? `${success} Todos os campos previstos já estão preenchidos.`
        : `${success}${countSummary} A versão ${d.version_number} foi salva como rascunho e precisará ser revisada novamente.`);
      await openStudy(selected.id);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Falha na geração editorial.");
    } finally { if (!isJob) endSyncGeneration(); setBusy(false); setGeneratingKey(null); }
  }

  const generateTheology = () => selected && runEditorialGeneration(
    `/api/v1/editorial/studies/${selected.id}/theology/generate`,
    "Área teológica gerada: temas, perspectivas, contexto e história da interpretação.", "teologia-completa");
  const generateSummaryInfographic = () => selected && runEditorialGeneration(
    `/api/v1/editorial/studies/${selected.id}/infographics/summary/generate`,
    "Infográfico de visão geral gerado.", "infografico-resumo");
  const generateIllustratedInfographic = () => selected && runEditorialGeneration(
    `/api/v1/editorial/studies/${selected.id}/infographics/illustrated/generate`,
    "Infográfico ilustrado para PDF gerado.", "infografico-ilustrado");
  async function generateVisualScenes() {
    if (!selected) return;
    const hasScenes = (selected.content?.visual_scenes || []).length > 0;
    if (hasScenes
      && !window.confirm("Atualizar as cenas consome cota de IA e pode alterar a ordem dos briefings. As imagens já geradas serão preservadas na galeria, mas podem não corresponder às novas cenas. Continuar?")) return;
    await runEditorialGeneration(
      `/api/v1/editorial/studies/${selected.id}/visual-scenes/generate`,
      "Roteiro visual e textos-chave para as imagens preparados.", "cenas", hasScenes);
  }
  const completeMissingFields = () => selected && runEditorialGeneration(
    `/api/v1/editorial/studies/${selected.id}/complete-missing`,
    "Complementação dos campos ausentes concluída.", "completar-campos");

  async function generateMap() {
    if (!selected) return;
    if (!window.confirm("Gerar a proposta de mapa consome cota de IA do sistema. Gerar agora?")) return;
    if (!beginSyncGeneration("mapa")) return;
    setBusy(true); setGeneratingKey("mapa"); setError(""); setMessage("");
    try {
      await savePendingEdits();
      const r = await apiFetch(`/api/v1/admin/images/studies/${selected.id}/maps/generate`, {
        method: "POST", body: JSON.stringify({ aspect_ratio: "16:9" }),
      });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || "Falha ao gerar mapa.");
      setMessage("Mapa vetorial preparado e enviado para avaliação editorial independente.");
      await openStudy(selected.id);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Falha na geração do mapa.");
    } finally { endSyncGeneration(); setBusy(false); setGeneratingKey(null); }
  }

  async function reviewMap(id: number, decision: string) {
    if (!selected) return;
    if (decision === "rejected" && !window.confirm("Rejeitar este mapa? Ele não será exibido e uma nova proposta precisará ser gerada.")) return;
    setBusy(true); setError("");
    try {
      const r = await apiFetch(`/api/v1/admin/images/maps/${id}/review?decision=${decision}`, { method: "POST" });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || "Falha ao avaliar mapa.");
      setMessage(decision === "approved"
        ? "Mapa aprovado. Ele poderá acompanhar a publicação do estudo."
        : "Mapa rejeitado; ele não será exibido na biblioteca.");
      await openStudy(selected.id);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Erro ao avaliar mapa.");
    } finally { setBusy(false); }
  }

  async function reviewImage(id: number, decision: string) {
    if (!selected) return;
    if (decision === "rejected" && !window.confirm("Rejeitar esta imagem? Ela não será exibida publicamente.")) return;
    setBusy(true);
    try {
      const r = await apiFetch(`/api/v1/admin/images/${id}/review?decision=${decision}`, { method: "POST" });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || "Falha ao avaliar imagem.");
      setMessage(decision === "approved" ? "Imagem aprovada." : "Imagem rejeitada; ela não será exibida publicamente.");
      await openStudy(selected.id);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Erro.");
    } finally { setBusy(false); }
  }

  /** Aprova de uma vez todas as imagens pendentes que esta conta pode aprovar. */
  async function approveAllPendingImages() {
    if (!selected) return;
    const approvable = images.filter((img) => img.status === "pending"
      && (img.created_by !== currentUser?.id || isTestAdmin));
    if (!approvable.length) return;
    const ownPending = images.filter((img) => img.status === "pending").length - approvable.length;
    if (!window.confirm(
      `Aprovar ${approvable.length} imagem(ns) pendente(s) de uma vez? Confira a galeria antes: ` +
      "imagem aprovada acompanha a publicação do estudo." +
      (ownPending > 0 ? ` ${ownPending} imagem(ns) sua(s) fica(m) de fora — quem enviou não aprova o próprio material.` : ""))) return;
    setBusy(true); setError(""); setMessage("");
    let approved = 0;
    const failures: string[] = [];
    try {
      for (const img of approvable) {
        const r = await apiFetch(`/api/v1/admin/images/${img.id}/review?decision=approved`, { method: "POST" });
        if (r.ok) approved += 1;
        else {
          const d = await r.json().catch(() => ({}));
          failures.push(`“${img.title}”: ${d.detail || "não foi possível aprovar"}`);
        }
      }
      await openStudy(selected.id);
      if (approved) setMessage(`${approved} imagem(ns) aprovada(s).`);
      if (failures.length) setError(`Não aprovadas: ${failures.join("; ")}`);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Erro ao aprovar as imagens.");
    } finally { setBusy(false); }
  }

  function openPreview() {
    const preview = document.getElementById("admin-maint-preview") as HTMLDetailsElement | null;
    if (preview) {
      preview.open = true;
      setPreviewOpen(true);
      preview.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }

  /* ------------------------------------------------- complementos (cartões) */

  const content = selected?.content || {};
  const scenes: any[] = content.visual_scenes || [];
  const approvedImages = images.filter((img) => img.status === "approved").length;
  const pendingImages = images.filter((img) => img.status === "pending").length;
  const selectedAudience = normalizeAudience(selected?.audience_age_group
    || content.audience_age_group
    || content.generation_metadata?.audience_age_group
    || selected?.generation_metadata?.audience_age_group);
  const isChildStudy = selectedAudience === "child";
  const approvedSceneIndexes = new Set(
    images.filter((img) => img.status === "approved").map((img) => img.scene_index));
  // Estado da imagem de cada cena, para o editor ver de relance o que falta.
  const sceneImageStatus = (sceneIndex: number) => {
    const rows = images.filter((img) => img.scene_index === sceneIndex && img.status !== "rejected");
    if (rows.some((img) => img.status === "approved")) return { label: "imagem aprovada", tone: "ok" };
    if (rows.length) return { label: "imagem aguardando aprovação", tone: "pendente" };
    return { label: "sem imagem", tone: "falta" };
  };
  const kidsMissingScenes = scenes
    .map((scene: any, index: number) => ({ index, title: scene.title || `Cena ${index + 1}` }))
    .filter((scene) => !approvedSceneIndexes.has(scene.index));
  const kidsCoverMissing = !approvedSceneIndexes.has(-1);
  const approvedMaps = maps.filter((m) => m.status === "approved").length;
  const pendingMaps = maps.filter((m) => m.status === "pending").length;
  const infographics = content.editorial_infographics || {};
  const hasSummaryInfographic = Boolean(infographics.summary && Object.keys(infographics.summary).length);
  const hasIllustratedInfographic = Boolean(infographics.illustrated && Object.keys(infographics.illustrated).length);
  const parteEstadoAtual = selected?.status === "published" ? "aprovado"
    : selected?.status === "in_review" ? "em_revisao" : "rascunho";

  type ComplementCard = Complemento & { canonical: string };
  const knownComplements: ComplementCard[] = selected ? [
    {
      canonical: "cenas", tipo: "cenas", label: "Cenas e briefings",
      estado: scenes.length ? parteEstadoAtual : "nao_gerado",
      detalhe: scenes.length ? `${scenes.length} cena(s) preparada(s) com texto-chave para as imagens.` : "Roteiro visual ainda não preparado; isso não gera imagens.",
    },
    {
      canonical: "imagens", tipo: "imagens", label: "Imagens das cenas",
      estado: pendingImages ? "aguardando_aprovacao" : approvedImages ? "aprovado" : images.length ? "rascunho" : "nao_gerado",
      detalhe: images.length
        ? `${approvedImages} aprovada(s), ${pendingImages} aguardando aprovação, ${images.length} no total. Ilustração é representação artística, não evidência histórica.`
        : scenes.length ? `${scenes.length} cena(s) com briefing, nenhuma imagem gerada ainda.` : "Prepare as cenas para gerar as imagens.",
    },
    {
      canonical: "mapa", tipo: "mapa", label: "Mapa geográfico",
      estado: pendingMaps ? "aguardando_aprovacao" : approvedMaps ? "aprovado" : maps.length ? "rascunho" : "nao_gerado",
      detalhe: maps.length
        ? `${approvedMaps} aprovado(s), ${pendingMaps} aguardando avaliação. Identificações incertas e rotas esquemáticas são sinalizadas.`
        : "Nenhum mapa gerado para esta versão.",
    },
    {
      canonical: "infograficos", tipo: "infograficos", label: "Infográficos",
      estado: hasSummaryInfographic || hasIllustratedInfographic ? parteEstadoAtual : "nao_gerado",
      detalhe: `Visão geral: ${hasSummaryInfographic ? "gerado" : "não gerado"} · Prancha ilustrada (PDF): ${hasIllustratedInfographic ? "gerada" : "não gerada"}.`,
    },
    {
      canonical: "linha_do_tempo", tipo: "linha_do_tempo", label: "Linha do tempo",
      estado: (content.structure || []).length ? "pronto" : "nao_gerado",
      detalhe: "Montada a partir do catálogo de eventos e da estrutura do estudo. Datas são aproximadas e controvérsias, preservadas.",
    },
  ] : [];

  const complementAliases: Record<string, string> = {
    imagem: "imagens", image: "imagens", images: "imagens",
    mapa_geografico: "mapa", maps: "mapa", geografia: "mapa",
    cena: "cenas", visual_scenes: "cenas", roteiro_visual: "cenas",
    infografico: "infograficos", infographic: "infograficos", infographics: "infograficos",
    timeline: "linha_do_tempo", cronologia: "linha_do_tempo",
    visualizacoes: "linha_do_tempo", visualizacao: "linha_do_tempo",
  };
  const complementCards: ComplementCard[] = (() => {
    const cards = knownComplements.map((card) => ({ ...card }));
    for (const item of maintenance?.complementos || []) {
      const canonical = complementAliases[normalizeEstado(item.tipo)] || normalizeEstado(item.tipo);
      const existing = cards.find((card) => card.canonical === canonical);
      if (existing) {
        // Selo próprio de cada complemento: o estado genérico do estudo
        // (ex.: "em revisão" para todos) não sobrescreve o estado real
        // calculado aqui. Só desatualizado/erro do servidor prevalece.
        if (item.estado && (isDesatualizado(item.estado)
          || ["erro", "falhou", "error", "rejeitado", "rejeitada"].includes(normalizeEstado(item.estado)))) {
          existing.estado = item.estado;
        }
      } else {
        cards.push({ ...item, canonical });
      }
    }
    return cards;
  })();

  const blocos: Bloco[] = maintenance?.blocos?.length
    ? blockDefinitions.map((def) => maintenance.blocos.find((b) => b.block === def.block)
      || { block: def.block, label: def.label, estado: "nao_gerado", itens: 0, proveniencia: null })
      .concat(maintenance.blocos.filter((b) => !blockDefinitions.some((def) => def.block === b.block)))
    : [];
  const checklist: ChecklistItem[] = maintenance?.checklist || [];
  const checklistPendentes = checklist.filter((item) => !item.ok).length;

  const studyStatus = selected?.deleted_at ? "deleted" : selected?.status || "";
  const hasPendingRevision = Boolean(selected?.has_pending_revision)
    && studyStatus === "published";
  const pendingApproved = selected?.pending_review_decision === "approved";
  const canSubmit = studyStatus === "draft" || studyStatus === "changes_requested"
    || hasPendingRevision;
  const canReview = studyStatus === "in_review" || hasPendingRevision;
  const canPublishDirect = isTestAdmin && (studyStatus === "draft" || studyStatus === "changes_requested");
  // Parecer aprovado da versão atual: o item do checklist (servidor) ou a
  // decisão registrada sobre a revisão pendente. Estar "em revisão" não basta.
  const parecerAprovado = pendingApproved
    || checklist.some((item) => /parecer/i.test(item.item) && item.ok);
  const canPublish = hasPendingRevision
    ? (pendingApproved || isTestAdmin)
    : (studyStatus === "in_review" && (parecerAprovado || isTestAdmin)) || canPublishDirect;
  const publishPendencias = [
    ...checklist.filter((item) => !item.ok).map((item) => item.detalhe ? `${item.item} — ${item.detalhe}` : item.item),
    ...(pendingImages ? [`${pendingImages} imagem(ns) ainda aguardando aprovação (não acompanha(m) a publicação)`] : []),
    ...(pendingMaps ? [`${pendingMaps} mapa(s) ainda aguardando avaliação (não acompanha(m) a publicação)`] : []),
    ...(editorDirty ? ["Há alterações não salvas nesta tela — elas serão salvas como nova versão antes de publicar, e essa versão nova não terá parecer"] : []),
  ];
  function confirmPublish() {
    if (!selected || !canPublish) return;
    // Sem parecer aprovado (só conta de testes) ou com pendências na lista:
    // confirmação explícita listando o que falta, nunca publicação silenciosa.
    if ((!parecerAprovado && !pendingApproved) || publishPendencias.length) {
      const lines = publishPendencias.length
        ? publishPendencias.map((item) => `• ${item}`).join("\n")
        : "• Ainda sem parecer de aprovação da versão atual.";
      if (!window.confirm(
        `${hasPendingRevision ? "Republicar" : "Publicar"} mesmo assim? Pendências:\n${lines}\n\nSó as partes aprovadas acompanham a publicação.`)) return;
    }
    action(`/api/v1/editorial/studies/${selected.id}/publish`, {},
      hasPendingRevision
        ? "Revisão nova republicada. Agora o leitor vê a versão corrigida."
        : "Estudo publicado. Só as partes aprovadas acompanham a publicação.");
  }
  // Âncora para Imagens/Mapa também abre o bloco recolhido do cartão.
  function openAnchorDetails(anchor: string) {
    const details = document.querySelector(`${anchor} details`) as HTMLDetailsElement | null;
    if (details) details.open = true;
  }
  // Âncora da seção de cada item do checklist (links na lista de verificação).
  function checklistAnchor(item: ChecklistItem): string {
    const text = `${item.item} ${item.detalhe || ""}`.toLowerCase();
    if (/imagem|cena/.test(text)) return "#maint-imagens";
    if (/mapa/.test(text)) return "#maint-mapa";
    if (/n[úu]cleo|pergunta central|tese/.test(text)) return "#maint-nucleo";
    if (/parecer|publica|vers[ãa]o no ar|revis[ãa]o nova/.test(text)) return "#maint-publicacao";
    return "#maint-partes";
  }
  const publishBlockReason = !selected ? ""
    : hasPendingRevision ? (pendingApproved || isTestAdmin
      ? "Revisão pendente aprovada: republicar troca a versão no ar pela nova. Até lá, o leitor continua vendo a versão publicada."
      : "Há uma revisão nova fora do ar. Envie para revisão e aguarde o parecer aprovado antes de republicar; a versão no ar não muda até lá.")
    : studyStatus === "published" ? "Este estudo já está publicado e não há revisão nova aguardando decisão. Editar ou gerar uma parte cria uma revisão fora do ar para aprovar e republicar."
    : studyStatus === "deleted" ? "Estudo excluído: restaure antes de publicar."
    : studyStatus === "archived" ? "Estudo arquivado: ele não pode ser publicado neste estado."
    : studyStatus === "in_review" && !parecerAprovado && !isTestAdmin
      ? "Falta o parecer de aprovação da versão atual: registre “Aprovar conteúdo” acima e o botão de publicar libera. Estar em revisão, sozinho, não publica."
    : canPublish ? (checklistPendentes
      ? `Há ${checklistPendentes} item(ns) da lista ainda não atendido(s) — ao publicar, pedimos confirmação listando as pendências; partes não aprovadas ficam fora do ar.`
      : "")
    : canPublishDirect ? "Publicação direta liberada só para a conta de testes; o fluxo normal exige envio para revisão e parecer aprovado."
    : "Para publicar, envie o estudo para revisão e aguarde o parecer aprovado da versão atual.";
  const reviewBlockReason = !selected || canReview ? ""
    : studyStatus === "published" ? "Sem revisão nova fora do ar, não há parecer a registrar. Edite ou gere uma parte para criar a revisão pendente."
    : "O parecer (aprovar, solicitar correções ou reprovar) só pode ser registrado com o estudo em revisão.";
  const submitBlockReason = !selected || canSubmit ? ""
    : studyStatus === "in_review" ? "Já está em revisão, aguardando parecer."
    : studyStatus === "published" ? "Sem revisão nova fora do ar, não há o que enviar. Edite ou gere uma parte primeiro."
    : "Só rascunho ou estudo com correções solicitadas pode ser enviado para revisão.";
  const saveBlockReason = !selected ? ""
    : studyStatus === "archived"
      ? "Estudo arquivado não pode ser editado."
      : studyStatus === "deleted" ? "Restaure o estudo antes de editar." : "";

  const sceneImages = Object.fromEntries(
    images.filter((img) => img.status === "approved" && imagePreviews[img.id])
      .map((img) => [img.scene_index, { url: imagePreviews[img.id], title: img.title }]));

  /* ------------------------------------------------------------ render */

  return (
    <main className="admin-shell">
      <AppHeader />
      <section className={`admin-heading ${selected ? "editorial-heading-active" : ""}`}>
        <div className="eyebrow">PUBLICAÇÃO E CONTROLE DE QUALIDADE</div>
        <h1>{selected ? "Manutenção do estudo" : "Central Editorial"}</h1>
        <p>{selected
          ? "Núcleo primeiro, depois cada parte com estado próprio: gerar, revisar e publicar sem mexer no que já está no ar."
          : "Comece pelo que espera você. Abra um estudo para ver o núcleo, as partes e o que falta para publicar."}</p>
      </section>

      {message && (
        <div className="admin-toast success" role="status">
          <span>{message}</span>
          <button type="button" aria-label="Fechar aviso" onClick={() => setMessage("")}>×</button>
        </div>
      )}
      {error && (
        <div className="admin-toast erro" role="alert">
          <span>{error}</span>
          <button type="button" aria-label="Fechar aviso" onClick={() => setError("")}>×</button>
        </div>
      )}

      {pendingSyncGen && !syncGen && (
        <div className="admin-toast erro editorial-generation-banner" role="alert">
          <span>
            A geração de <strong>{pendingSyncGen.label}</strong> estava em andamento quando esta
            tela foi fechada ou recarregada. Ela pode ter sido interrompida — ou concluída no
            servidor. Confira o estudo antes de gerar de novo, para não gastar cota duas vezes.
          </span>
          <span className="editorial-generation-banner-actions">
            {pendingSyncGen.studyId && (
              <button type="button" className="secondary-action" onClick={async () => {
                const studyId = pendingSyncGen.studyId;
                try { window.sessionStorage.removeItem("editorial-sync-generation"); } catch { /* ok */ }
                setPendingSyncGen(null);
                if (studyId) await openStudy(studyId);
                setMessage("Estudo recarregado: confira se a geração entrou antes de gerar de novo.");
              }}>Verificar resultado</button>
            )}
            <button type="button" className="secondary-action" onClick={() => {
              try { window.sessionStorage.removeItem("editorial-sync-generation"); } catch { /* ok */ }
              setPendingSyncGen(null);
            }}>Descartar aviso</button>
          </span>
        </div>
      )}
      {genProgress && (
        <div className="admin-toast editorial-generation-banner" role="status">
          <span>
            Gerando <strong>{generationLabel(genProgress.key)}</strong>
            {syncGen ? " — não feche nem recarregue esta tela até terminar." : " no servidor — pode fechar esta tela; ao voltar, retomamos o acompanhamento."}
          </span>
        </div>
      )}

      {!selected && (
        <>
          <section className="admin-panel editorial-queue">
            <div className="admin-panel-head editorial-queue-head">
              <div>
                <h2>Fila de estudos</h2>
                <p>{queueLoading ? "Carregando…" : `${filteredRows.length} de ${rows.length} estudo(s)`}</p>
              </div>
              <div className="editorial-queue-controls">
                <input type="search" value={search} onChange={(e) => { setSearch(e.target.value); writeUrlParams({ busca: e.target.value.trim() || null }, "replace"); }}
                  placeholder="Buscar por passagem, título ou autor…" aria-label="Buscar estudos" />
                {canManageStudies && (
                  <button type="button" className="secondary-action" aria-expanded={importOpen}
                    onClick={() => setImportOpen((open) => !open)}>
                    Importar estudo (JSON)
                  </button>
                )}
              </div>
            </div>
            {importOpen && canManageStudies && (
              <div className="admin-import-json">
                <p>
                  Alimente um estudo completo a partir de um arquivo JSON no formato do Bereia.
                  Ele nasce como <strong>rascunho privado aguardando revisão editorial</strong> — nunca publica direto.
                  O pacote pode trazer também <strong>proposta de mapa</strong> e <strong>imagens embutidas</strong>:
                  entram como propostas pendentes, para aprovação separada aqui na Central Editorial.
                </p>
                <label>
                  Arquivo .json
                  <input type="file" accept=".json,application/json"
                    onChange={async (e) => {
                      const file = e.target.files?.[0];
                      if (!file) return;
                      if (file.size > 10_000_000) {
                        setError("Arquivo grande demais para importar (limite de 10 MB, já contando imagens embutidas). Comprima as imagens e tente de novo.");
                        return;
                      }
                      setImportFileName(file.name);
                      setImportRaw(await file.text());
                      setError("");
                    }} />
                </label>
                <label>
                  Ou cole o conteúdo do JSON
                  <textarea value={importRaw} rows={8} spellCheck={false}
                    placeholder='{"title": "…", "summary": "…", …}'
                    onChange={(e) => { setImportRaw(e.target.value); setImportFileName(""); }} />
                </label>
                <label>
                  Passagem (se o JSON não trouxer)
                  <input type="text" value={importPassage} placeholder="Ex.: João 18–21"
                    onChange={(e) => setImportPassage(e.target.value)} />
                </label>
                <div className="admin-maint-actions">
                  <button type="button" className="primary-action" disabled={importing || !importRaw.trim()}
                    onClick={importStudyJson}>
                    {importing ? "Importando…" : "Importar como rascunho"}
                  </button>
                  <button type="button" className="secondary-action" disabled={importing}
                    onClick={() => setImportOpen(false)}>
                    Cancelar
                  </button>
                </div>
                {importFileName && <p className="admin-maint-meta">Arquivo selecionado: {importFileName}</p>}
              </div>
            )}
            <div className="admin-maint-filters" role="group" aria-label="Filtrar estudos por estado">
              <span className="admin-maint-filter-label">Estado</span>
              {queueFilters.map((filter) => (
                <button key={filter.value} type="button" className="admin-maint-chip"
                  aria-pressed={status === filter.value}
                  onClick={() => { setStatus(filter.value); writeUrlParams({ estado: filter.value === "waiting" ? null : filter.value }, "push"); }}>
                  {filter.label}
                </button>
              ))}
            </div>
            <div className="admin-maint-filters" role="group" aria-label="Filtrar estudos por faixa etária">
              <span className="admin-maint-filter-label">Faixa etária</span>
              {audienceFilters.map((filter) => (
                <button key={filter.value || "all"} type="button" className="admin-maint-chip"
                  aria-pressed={audienceFilter === filter.value}
                  onClick={() => { setAudienceFilter(filter.value); writeUrlParams({ faixa: filter.value || null }, "push"); }}>
                  {filter.label}
                </button>
              ))}
            </div>
            <div className="admin-maint-queue-grid">
              {filteredRows.map((row) => {
                const total = row.partes_total ?? null;
                const aprovadas = row.partes_aprovadas ?? null;
                const percent = total && aprovadas !== null ? Math.min(100, Math.round((aprovadas / total) * 100)) : 0;
                return (
                  <article key={row.id}
                    className={`admin-maint-study-card ${row.esperando_voce ? "is-waiting" : ""}`}>
                    <div className="admin-maint-card-top">
                      <span className="admin-maint-passage">{row.passage_label}</span>
                      <span className="admin-maint-card-badges">
                        <span className="audience-badge">
                          {AUDIENCE_LABELS[normalizeAudience(row.audience_age_group)]}
                        </span>
                        <span className={`admin-maint-badge tone-${row.deleted_at ? "bad" : row.status === "published" ? "ok" : row.status === "in_review" || row.status === "changes_requested" ? "warn" : "muted"}`}>
                          {statusLabel[row.deleted_at ? "deleted" : row.status] || row.status}
                        </span>
                      </span>
                    </div>
                    <h3>
                      <button type="button" className="admin-maint-title-button"
                        onClick={() => openStudy(row.id, row.esperando_voce || null)}>
                        {row.title}
                      </button>
                    </h3>
                    <p className="admin-maint-meta">
                      {row.author || "Autor indisponível"} · versão {row.version_number || 1}
                      {row.updated_at ? ` · atualizado em ${formatDateTime(row.updated_at)}` : ""}
                    </p>
                    {row.esperando_voce && (
                      <p className="admin-maint-waiting">Esperando você: {row.esperando_voce}</p>
                    )}
                    {total !== null && total > 0 && aprovadas !== null ? (
                      <div className="admin-maint-progress">
                        <span className="admin-maint-progress-bar" aria-hidden="true">
                          <i style={{ width: `${percent}%` }} />
                        </span>
                        <span>{aprovadas} de {total} partes aprovadas</span>
                      </div>
                    ) : (
                      <p className="admin-maint-meta">Partes aprovadas: ainda sem contagem nesta instalação.</p>
                    )}
                    <div className="admin-maint-actions">
                      <button type="button" className="primary-action" disabled={busy}
                        onClick={() => openStudy(row.id, row.esperando_voce || null)}>
                        Abrir manutenção
                      </button>
                      {row.deleted_at ? (
                        canManageStudies && (
                          <button type="button" className="secondary-action" disabled={busy}
                            onClick={() => manageStudy(row.id, "restore")}>Restaurar</button>
                        )
                      ) : canManageStudies && (
                        <>
                          {row.status === "published" && (
                            <button type="button" className="secondary-action" disabled={busy}
                              onClick={() => manageStudy(row.id, "unpublish")}>Despublicar</button>
                          )}
                          <button type="button" className="account-text-button" style={{ margin: 0 }} disabled={busy}
                            onClick={() => manageStudy(row.id, "delete")}>Excluir…</button>
                        </>
                      )}
                    </div>
                  </article>
                );
              })}
            </div>
            {!queueLoading && !filteredRows.length && (
              <p className="admin-empty">
                {rows.length
                  ? "Nenhum estudo corresponde à busca e aos filtros."
                  : status === "waiting"
                    ? "Nada esperando você agora. Use “Todos” para ver o acervo inteiro."
                    : "Nenhum estudo neste filtro."}
              </p>
            )}
          </section>

          <details className="admin-maint-details admin-maint-inventory">
            <summary>Inventário cronológico dos mapas (controle interno do catálogo)</summary>
            <p className="admin-maint-muted">
              Controle interno da preparação do catálogo de geografia — não faz parte da revisão de um estudo.
              “Parcial” não significa cobertura completa.
            </p>
            <div className="geography-coverage-list">
              {geographyCoverage.map((period) => (
                <article className="geography-coverage-item" key={period.id}>
                  <div>
                    <strong>{period.order}. {period.period}</strong>
                    <small>{period.references}</small>
                    <p>{period.note}</p>
                  </div>
                  <div className="geography-coverage-status">
                    <span className={`coverage-${period.status}`}>
                      {period.status === "partial" ? "Parcial" : period.status === "not_started" ? "Não iniciado" : "Sem localização cartográfica segura"}
                    </span>
                    <small>{period.mapped_places_count} localidades no catálogo</small>
                  </div>
                </article>
              ))}
              {!geographyCoverage.length && <p className="admin-empty">Inventário indisponível no momento.</p>}
            </div>
          </details>
        </>
      )}

      {selected && (
        <section className="admin-maint-detail">
          <div className="admin-maint-detail-head">
            <div>
              <div className="eyebrow">{selected.passage_label}</div>
              <h2>{selected.title}</h2>
              <p className="admin-maint-meta">
                <span className="audience-badge">{AUDIENCE_LABELS[selectedAudience]}</span>{" "}
                <span className={`admin-maint-badge tone-${studyStatus === "published" ? "ok" : studyStatus === "deleted" ? "bad" : studyStatus === "in_review" || studyStatus === "changes_requested" ? "warn" : "muted"}`}>
                  {statusLabel[studyStatus] || studyStatus}
                </span>{" "}
                {selected.author || "Autor indisponível"} · versão {selected.version_number}
                {selected.generated_by_model ? ` · modelo ${selected.generated_by_model}` : ""}
                {editorDirty ? " · alterações não salvas" : ""}
              </p>
              {waitingHint && <p className="admin-maint-waiting">Esperando você: {waitingHint}</p>}
            </div>
            <button type="button" className="editorial-back-button" onClick={backToQueue}>
              ← Voltar à fila
            </button>
          </div>

          <nav className="tabbar" aria-label="Seções da manutenção"
            style={{ position: "sticky", top: 0, zIndex: 20, overflowX: "auto" }}>
            <a className="header-link" href="#maint-nucleo">Núcleo</a>
            <a className="header-link" href="#maint-partes">Partes</a>
            <a className="header-link" href="#maint-imagens" onClick={() => openAnchorDetails("#maint-imagens")}>Imagens</a>
            <a className="header-link" href="#maint-mapa" onClick={() => openAnchorDetails("#maint-mapa")}>Mapa</a>
            <a className="header-link" href="#maint-publicacao">Publicação</a>
            {editorDirty && <span className="admin-maint-waiting">Alterações não salvas</span>}
          </nav>

          {studyStatus === "published" && !hasPendingRevision && (
            <div className="admin-maint-alert info">
              Este estudo está no ar. Editar, gerar ou regenerar uma parte aqui <strong>não muda o que o leitor vê</strong>:
              a alteração nasce como revisão nova fora do ar e só entra depois de aprovada e republicada,
              sem precisar despublicar.
            </div>
          )}
          {hasPendingRevision && (
            <div className="admin-maint-alert info" role="status">
              <strong>Há uma revisão nova aguardando decisão</strong>
              {selected.published_version_number
                ? <> — versão {selected.version_number} fora do ar, versão {selected.published_version_number} continua publicada</>
                : <> — versão {selected.version_number} fora do ar</>}.
              {" "}O leitor continua vendo a versão publicada; nada muda no ar até aprovar e republicar
              na seção Publicação, no fim desta tela.
              {selected.pending_changed_fields?.length ? (
                <> Campos alterados em relação à versão no ar:{" "}
                  {selected.pending_changed_fields
                    .map((field) => pendingFieldLabels[field] || field).join(", ")}.</>
              ) : null}
              {selected.pending_review_decision ? (
                <> Parecer mais recente sobre esta revisão:{" "}
                  {selected.pending_review_decision === "approved" ? "aprovado"
                    : selected.pending_review_decision === "changes_requested" ? "correções solicitadas"
                    : selected.pending_review_decision === "rejected" ? "reprovado" : "comentário registrado"}.</>
              ) : <> Ainda sem parecer sobre esta revisão.</>}
            </div>
          )}
          {maintenanceFallback && (
            <div className="admin-maint-alert info">
              O servidor ainda não oferece o resumo de manutenção deste estudo; os estados abaixo foram
              derivados do conteúdo atual e podem estar menos precisos.
            </div>
          )}

          {/* ------------------------------------------------------ núcleo */}
          <section className="admin-maint-core" id="maint-nucleo" style={{ scrollMarginTop: 72 }} aria-label="Núcleo do estudo">
            <div className="eyebrow">NÚCLEO — A BASE DE TODAS AS PARTES</div>
            {maintenance?.nucleo ? (
              <>
                {readableValue(maintenance.nucleo.pergunta_central) && (
                  <p className="admin-maint-question">
                    <strong>Pergunta central:</strong> {readableValue(maintenance.nucleo.pergunta_central)}
                  </p>
                )}
                {readableValue(maintenance.nucleo.tese) && (
                  <p><strong>Tese:</strong> {readableValue(maintenance.nucleo.tese)}</p>
                )}
                {asArray(maintenance.nucleo.estrutura).length > 0 && (
                  <>
                    <h3>Estrutura</h3>
                    <ValueList value={maintenance.nucleo.estrutura} />
                  </>
                )}
                <details className="admin-maint-details">
                  <summary>Âncoras de consistência (entidades, decisões e pontos discutidos)</summary>
                  <h4>Entidades</h4>
                  <ValueList value={maintenance.nucleo.entidades} />
                  <h4>Decisões interpretativas</h4>
                  <ValueList value={maintenance.nucleo.decisoes_interpretativas} />
                  <h4>Pontos discutidos</h4>
                  <ValueList value={maintenance.nucleo.pontos_discutidos} />
                </details>
              </>
            ) : (
              <p className="admin-maint-muted">
                Núcleo ainda não registrado para este estudo. A pergunta central e a tese podem ser
                conferidas no plano do estudo, dentro dos campos estruturados recolhidos abaixo.
              </p>
            )}
          </section>

          {isChildStudy && (
          <section className="admin-maint-alert info" aria-label="História Kids para o Ecclesia">
            <strong>História Kids para o Ecclesia</strong>
            <p>
              Exporta capa, uma página por etapa com a imagem aprovada da cena e a página
              “Para pensar”, em PDF com texto extraível para a professora importar no
              Espaço Kids do Ecclesia — lá ela confirma a capa, gera quiz e palavras
              dos jogos, revisa e publica.
            </p>
            {(kidsCoverMissing || kidsMissingScenes.length > 0) && (
              <p role="status">
                <strong>Aviso:</strong>{" "}
                {kidsCoverMissing ? "a capa está sem imagem central aprovada" : ""}
                {kidsCoverMissing && kidsMissingScenes.length ? "; " : ""}
                {kidsMissingScenes.length
                  ? `sem imagem aprovada: ${kidsMissingScenes.map((scene) => scene.title).join(", ")}`
                  : ""}
                . Essas páginas saem só com texto.
              </p>
            )}
            <div className="admin-maint-actions">
              <button type="button" className="secondary-action"
                disabled={busy || kidsExporting || studyStatus === "deleted"}
                onClick={exportKidsStory}>
                {kidsExporting ? "Exportando…" : "Exportar história Kids (PDF)"}
              </button>
            </div>
          </section>
          )}

          {/* ------------------------------------------- edição básica */}
          <details className="admin-maint-details">
            <summary>
              Editar título, subtítulo e resumo{editorDirty ? " · alterações não salvas" : ""}
            </summary>
            <div className="admin-maint-form">
              <div className="bible-field">
                <label htmlFor="maint-title">Título</label>
                <input id="maint-title" value={content.title || ""}
                  disabled={busy} onChange={(e) => updateContentField("title", e.target.value)} />
              </div>
              <div className="bible-field">
                <label htmlFor="maint-subtitle">Subtítulo</label>
                <input id="maint-subtitle" value={content.subtitle || ""}
                  disabled={busy} onChange={(e) => updateContentField("subtitle", e.target.value)} />
              </div>
              <div className="bible-field">
                <label htmlFor="maint-summary">Resumo</label>
                <textarea id="maint-summary" rows={5} value={content.summary || ""}
                  disabled={busy} onChange={(e) => updateContentField("summary", e.target.value)} />
              </div>
              <div className="bible-field">
                <label htmlFor="maint-visual-purpose">Objetivo visual do estudo</label>
                <textarea id="maint-visual-purpose" rows={2} value={content.visual_purpose || ""}
                  disabled={busy} onChange={(e) => updateContentField("visual_purpose", e.target.value)} />
              </div>
              <div className="admin-maint-actions">
                <button type="button" className="primary-action"
                  disabled={busy || !editorDirty || Boolean(saveBlockReason)} onClick={saveRevision}>
                  {editorDirty ? "Salvar nova versão" : "Sem alterações para salvar"}
                </button>
                {saveBlockReason && <span className="admin-maint-muted">{saveBlockReason}</span>}
              </div>
            </div>
          </details>

          {/* ------------------------------------------------------ blocos */}
          <h2 className="admin-maint-section-title" id="maint-partes" style={{ scrollMarginTop: 72 }}>Partes do texto</h2>
          <p className="admin-maint-section-hint">
            Cada parte é gerada sob demanda, com estado próprio. Falha numa parte não derruba o estudo,
            e regenerar uma parte aprovada a devolve a rascunho até nova aprovação.
          </p>
          <div className="editorial-completion-action">
            <div>
              <strong>Completar campos ausentes</strong>
              <p>Verifica o estudo inteiro e solicita à IA apenas os campos que ainda estão vazios.</p>
            </div>
            <button type="button" className="secondary-action" disabled={busy || studyStatus === "deleted"} onClick={completeMissingFields}>
              {generatingKey === "completar-campos" ? "Gerando…" : "Completar campos ausentes"}
            </button>
          </div>
          {progressPanel("completar-campos")}
          <div className="admin-maint-grid">
            {blocos.map((bloco) => {
              const def = blockDefinitions.find((d) => d.block === bloco.block);
              const generating = generatingKey === `bloco:${bloco.block}`;
              const prov = bloco.proveniencia;
              return (
                <article key={bloco.block}
                  className={`admin-maint-card ${isDesatualizado(bloco.estado) ? "is-stale" : ""}`}>
                  <div className="admin-maint-card-head">
                    <h3>{bloco.label || def?.label || bloco.block}</h3>
                    <EstadoBadge estado={generating ? "gerando" : bloco.estado} />
                  </div>
                  {def?.hint && <p className="admin-maint-muted">{def.hint}</p>}
                  <p className="admin-maint-meta">
                    {bloco.itens > 0 ? `${bloco.itens} item(ns) nesta parte` : "Nenhum item gerado ainda"}
                  </p>
                  {isDesatualizado(bloco.estado) && (
                    <div className="admin-maint-alert warn">
                      Esta parte ficou desatualizada em relação ao núcleo atual. Ela não entra numa
                      publicação até ser regenerada e aprovada de novo.
                    </div>
                  )}
                  {prov?.erro && (
                    <div className="admin-maint-alert warn">
                      A última geração falhou: {prov.erro} As outras partes não foram afetadas; tente de novo.
                    </div>
                  )}
                  {generating && progressPanel(`bloco:${bloco.block}`)}
                  <div className="admin-maint-actions">
                    <button type="button"
                      className={isNaoGerado(bloco.estado) || bloco.itens === 0 ? "primary-action" : "secondary-action"}
                      disabled={busy || studyStatus === "deleted"}
                      onClick={() => generateBlock(bloco)}>
                      {generating ? "Gerando…"
                        : isNaoGerado(bloco.estado) || bloco.itens === 0 ? "Gerar agora"
                        : isDesatualizado(bloco.estado) ? "Regenerar com o núcleo atual"
                        : isAprovado(bloco.estado) ? "Regenerar (volta a rascunho)"
                        : "Regenerar"}
                    </button>
                    {studyStatus === "deleted" && (
                      <span className="admin-maint-muted">Restaure o estudo para gerar partes.</span>
                    )}
                  </div>
                  {prov && ([prov.modelo, prov.gerado_em].some((v) => typeof v === "string" && v.trim() !== "" && v.trim() !== "—")
                    || [prov.duracao_s, prov.itens_removidos, prov.itens_qualificados]
                      .some((v) => typeof v === "number" && v > 0)
                    || (prov.discordancias !== null && prov.discordancias !== undefined
                      && String(prov.discordancias).trim() !== "" && String(prov.discordancias).trim() !== "0")) ? (
                    <details className="admin-maint-details admin-maint-prov">
                      <summary>Proveniência</summary>
                      <dl>
                        {prov.modelo && <><dt>Modelo</dt><dd>{prov.modelo}</dd></>}
                        {prov.gerado_em && <><dt>Gerado em</dt><dd>{formatDateTime(prov.gerado_em)}</dd></>}
                        {prov.duracao_s ? <><dt>Duração</dt><dd>{formatDuration(prov.duracao_s)}</dd></> : null}
                        {prov.itens_removidos ? <><dt>Itens removidos na verificação</dt><dd>{prov.itens_removidos}</dd></> : null}
                        {prov.itens_qualificados ? <><dt>Itens qualificados</dt><dd>{prov.itens_qualificados}</dd></> : null}
                        {prov.discordancias ? <><dt>Discordâncias registradas</dt><dd>{prov.discordancias}</dd></> : null}
                      </dl>
                    </details>
                  ) : null}

                  {bloco.block !== "teologia" && def && def.fields.some((field) => countItems(content[field]) > 0) && (
                    <details className="admin-maint-details">
                      <summary>Prévia do conteúdo atual</summary>
                      {def.fields.map((field) => {
                        const text = readableValue(content[field]);
                        if (!text) return null;
                        return (
                          <p key={field} className="admin-maint-muted">
                            {text.length > 700 ? `${text.slice(0, 700)}…` : text}
                          </p>
                        );
                      })}
                    </details>
                  )}

                  {bloco.block === "teologia" && (
                    <details className="admin-maint-details">
                      <summary>Conteúdo teológico atual e geração completa</summary>
                      <p className="admin-maint-muted">
                        Geração independente da área teológica inteira: contextualização, temas,
                        divergências entre tradições e comentários históricos de autores cristãos.
                      </p>
                      <div className="admin-maint-actions">
                        <button type="button" className="secondary-action" disabled={busy} onClick={generateTheology}>
                          {generatingKey === "teologia-completa" ? "Gerando…" : "Gerar / atualizar área teológica completa"}
                        </button>
                      </div>
                      {progressPanel("teologia-completa")}
                      <div className="editorial-theology-preview">
                        <h4>Temas teológicos</h4>
                        {(content.theological_topics || []).map((item: any, index: number) => (
                          <article key={index}>
                            <strong>{item.topic}</strong>
                            {(item.interpretations || []).map((view: any, i: number) => (
                              <p key={i}><b>{view.position}:</b> {view.explanation}</p>
                            ))}
                          </article>
                        ))}
                        {!(content.theological_topics || []).length && (
                          <p className="admin-empty">Ainda não há temas teológicos gerados.</p>
                        )}
                        <h4>História da interpretação · comentários de teólogos</h4>
                        {(content.historical_interpretations || []).map((item: any, index: number) => (
                          <article key={index}>
                            <strong>{item.author} · {item.work}</strong>
                            <p>{item.summary}</p>
                            <p>{item.connection_to_passage}</p>
                            <small>
                              {item.period} · {item.tradition} · {item.locator || "Localizador a conferir"} ·{" "}
                              {item.verification_status === "needs_verification"
                                ? "Referência pendente de verificação" : item.verification_status}
                            </small>
                            {item.research_note && <p>{item.research_note}</p>}
                          </article>
                        ))}
                        {!(content.historical_interpretations || []).length && (
                          <p className="admin-empty">Ainda não há comentários de intérpretes gerados.</p>
                        )}
                      </div>
                    </details>
                  )}
                </article>
              );
            })}
          </div>

          {/* ------------------------------------------------ complementos */}
          <h2 className="admin-maint-section-title">Complementos</h2>
          <p className="admin-maint-section-hint">
            Cenas, imagens, mapa, infográficos e linha do tempo no mesmo padrão das partes:
            gerar, revisar e aprovar separadamente. Só complemento aprovado acompanha a publicação.
          </p>
          <div className="admin-maint-grid">
            {complementCards.map((card) => (
              <article key={card.canonical}
                id={card.canonical === "imagens" ? "maint-imagens" : card.canonical === "mapa" ? "maint-mapa" : undefined}
                style={{ scrollMarginTop: 72 }}
                className={`admin-maint-card ${["mapa", "infograficos", "imagens"].includes(card.canonical) ? "is-wide" : ""} ${isDesatualizado(card.estado) ? "is-stale" : ""}`}>
                <div className="admin-maint-card-head">
                  <h3>{card.label}</h3>
                  <EstadoBadge estado={card.estado} />
                </div>
                {card.detalhe && <p className="admin-maint-muted">{card.detalhe}</p>}
                {isDesatualizado(card.estado) && (
                  <div className="admin-maint-alert warn">
                    Este complemento ficou desatualizado em relação ao núcleo atual e precisa ser
                    regenerado/reaprovado antes de acompanhar uma publicação.
                  </div>
                )}

                {card.canonical === "imagens" && (
                  <details className="admin-maint-details" key={`imagens-${selected.id}`} ref={(el) => { if (el && !el.dataset.init) { el.open = pendingImages > 0; el.dataset.init = "1"; } }}>
                    <summary>Cenas, geração e aprovação de imagens</summary>
                    <p className="admin-maint-muted">
                      Cada imagem é gerada a partir do briefing da cena — ou enviada manualmente,
                      gerada fora do sistema, sem gastar token — e entra aguardando aprovação.
                      Quem gerou ou enviou não aprova o próprio material.
                    </p>
                    <div className="admin-image-upload" id="admin-image-upload">
                      <strong>Enviar imagens manualmente</strong>
                      <p className="admin-maint-muted">
                        Selecione <strong>todas as imagens de uma vez</strong> (PNG, JPEG ou WebP
                        até 8 MB cada). A cena de cada uma é sugerida pelo número no nome do
                        arquivo (00 = cena central, 01 = cena 1…) ou pela próxima cena sem
                        imagem — confira e troque se precisar. <strong>Selecionar não envia
                        nada</strong>: elas só entram neste estudo ao clicar em “Enviar”.
                        Cada imagem nasce pendente e só fica pública depois de aprovada por
                        outra pessoa. Trocar de estudo limpa esta fila.
                      </p>
                      <label>
                        Arquivos das imagens
                        <input key={uploadInputKey} type="file" multiple accept="image/png,image/jpeg,image/webp"
                          disabled={uploading}
                          onChange={(e) => addUploadFiles(e.target.files)} />
                      </label>
                      {preferredUploadScene !== null && !uploadQueue.length && (
                        <p className="admin-maint-muted" role="status">
                          Próxima imagem selecionada vai para: <strong>{sceneCaption(preferredUploadScene)}</strong>.
                        </p>
                      )}
                      {uploadQueue.length > 0 && (
                        <div className="admin-upload-queue">
                          {uploadQueue.map((item) => (
                            <article key={item.key} className={`admin-upload-item is-${item.status}`}>
                              <img src={item.preview} alt="" />
                              <div className="admin-upload-item-fields">
                                <strong title={item.file.name}>{item.file.name}</strong>
                                <label>
                                  Cena
                                  <select value={item.scene} disabled={uploading || item.status === "done"}
                                    onChange={(e) => {
                                      const scene = Number(e.target.value);
                                      updateUploadItem(item.key, { scene, caption: sceneCaption(scene) });
                                    }}>
                                    <option value={-1}>Cena central do infográfico</option>
                                    {scenes.map((scene: any, index: number) => (
                                      <option key={index} value={index}>{scene.title || `Cena ${index + 1}`}</option>
                                    ))}
                                  </select>
                                </label>
                                <label>
                                  Legenda
                                  <input type="text" value={item.caption} maxLength={250}
                                    disabled={uploading || item.status === "done"}
                                    onChange={(e) => updateUploadItem(item.key, { caption: e.target.value })} />
                                </label>
                                {item.status === "sending" && (
                                  <div className="admin-maint-progress" role="status">
                                    <span>Enviando… {item.progress}%</span>
                                    <span className="admin-maint-progress-bar"><i style={{ width: `${item.progress}%` }} /></span>
                                  </div>
                                )}
                                {item.status === "done" && <p className="admin-upload-status ok" role="status">Enviada, aguardando aprovação.</p>}
                                {item.status === "error" && <p className="admin-upload-status erro" role="alert">{item.error}</p>}
                              </div>
                              {item.status !== "done" && (
                                <button type="button" className="secondary-action" disabled={uploading}
                                  onClick={() => removeUploadItem(item.key)}>
                                  Remover
                                </button>
                              )}
                            </article>
                          ))}
                        </div>
                      )}
                      <button type="button" className="secondary-action"
                        disabled={uploading || !uploadQueue.some((item) => item.status === "queued" || item.status === "error")}
                        onClick={uploadQueuedImages}>
                        {uploading
                          ? `Enviando ${uploadQueue.filter((item) => item.status === "done").length + 1} de ${uploadQueue.length}…`
                          : uploadQueue.length > 1
                            ? `Enviar ${uploadQueue.filter((item) => item.status !== "done").length} imagens para aprovação`
                            : "Enviar imagem para aprovação"}
                      </button>
                    </div>
                    <article className="admin-user editorial-scene-row">
                      <div style={{ flex: 1, minWidth: 0 }}>
                        <strong>Cena central do infográfico <span className={`scene-image-status is-${sceneImageStatus(-1).tone}`}>{sceneImageStatus(-1).label}</span></strong>
                        <p>Ilustração própria da prancha, gerada e aprovada separadamente — o infográfico não depende da imagem principal do estudo (ela entra só como reserva).</p>
                      </div>
                      <button type="button" className="secondary-action" disabled={busy}
                        onClick={() => generateImage(-1)}>
                        {generatingKey === "imagem:-1" ? "Gerando…" : "Gerar cena do infográfico"}
                      </button>
                      <button type="button" className="secondary-action" disabled={busy}
                        onClick={() => chooseUploadScene(-1)}>
                        Enviar imagem
                      </button>
                    </article>
                    {progressPanel("imagem:-1")}
                    {scenes.map((scene: any, index: number) => (
                      <div key={index}>
                      <article className="admin-user editorial-scene-row">
                        <div style={{ flex: 1, minWidth: 0 }}>
                          <strong>{scene.title || scene.description?.slice(0, 90) || `Cena ${index + 1} — briefing incompleto`} <span className={`scene-image-status is-${sceneImageStatus(index).tone}`}>{sceneImageStatus(index).label}</span></strong>
                          <p><b>Referência:</b> {scene.reference || selected.passage_label}</p>
                          {scene.description && <p>{scene.description}</p>}
                          <details>
                            <summary>Briefing da cena (texto-chave para geração)</summary>
                            <p>{scene.image_brief || scene.image_prompt || "Briefing ainda não preparado. Atualize as cenas no cartão “Cenas e briefings”."}</p>
                          </details>
                          {(!scene.image_brief && !scene.image_prompt) && (
                            <p className="admin-alert">
                              Esta cena ainda não tem briefing suficiente; a geração da imagem ficará
                              bloqueada até atualizar as cenas.
                            </p>
                          )}
                        </div>
                        <button type="button" className="secondary-action"
                          disabled={busy || (!scene.image_brief && !scene.image_prompt && !scene.description)}
                          onClick={() => generateImage(index)}>
                          {generatingKey === `imagem:${index}` ? "Gerando…" : "Gerar esta imagem"}
                        </button>
                        <button type="button" className="secondary-action" disabled={busy}
                          onClick={() => chooseUploadScene(index)}>
                          Enviar imagem
                        </button>
                      </article>
                      {progressPanel(`imagem:${index}`)}
                      </div>
                    ))}
                    {!scenes.length && (
                      <p className="admin-empty">
                        As cenas ainda não foram preparadas. Use o cartão “Cenas e briefings” para gerar
                        os textos-chave; isso não gera imagens.
                      </p>
                    )}
                    {pendingImages > 0 && (
                      <div className="admin-maint-actions">
                        <button type="button" className="primary-action" disabled={busy}
                          onClick={approveAllPendingImages}>
                          Aprovar todas as {pendingImages} pendente(s)
                        </button>
                        <span className="admin-maint-muted">
                          Pede confirmação antes; imagem sua fica de fora.
                        </span>
                      </div>
                    )}
                    <div className="scene-gallery-grid">
                      {images.map((img) => (
                        <article className="scene-card" key={img.id}>
                          {imagePreviews[img.id]
                            ? <img src={imagePreviews[img.id]} alt={img.title} style={{ width: "100%", borderRadius: 12 }} />
                            : <p className="admin-maint-muted">Pré-visualização indisponível.</p>}
                          <h4>{img.title}</h4>
                          <small>Status: {labelEstado(img.status)}{img.model_name ? ` · ${img.model_name}` : ""}</small>
                          {(img.prompt?.startsWith("Imagem importada por JSON") || img.prompt?.startsWith("Imagem enviada manualmente")) && (
                            <details>
                              <summary>Proveniência e legenda</summary>
                              <p>{img.prompt}</p>
                            </details>
                          )}
                          {img.status === "pending" && (img.created_by !== currentUser?.id || isTestAdmin) && (
                            <div className="bible-actions">
                              <button type="button" className="primary-action" disabled={busy} onClick={() => reviewImage(img.id, "approved")}>Aprovar imagem</button>
                              <button type="button" className="secondary-action" disabled={busy} onClick={() => reviewImage(img.id, "rejected")}>Rejeitar imagem</button>
                            </div>
                          )}
                          {img.status === "pending" && img.created_by === currentUser?.id && !isTestAdmin && (
                            <small>Aguardando avaliação de outra pessoa: quem gerou ou enviou a imagem não aprova o próprio material.</small>
                          )}
                        </article>
                      ))}
                    </div>
                  </details>
                )}

                {card.canonical === "mapa" && (
                  <details className="admin-maint-details" key={`mapa-${selected.id}`} ref={(el) => { if (el && !el.dataset.init) { el.open = pendingMaps > 0; el.dataset.init = "1"; } }}>
                    <summary>Geração e avaliação do mapa</summary>
                    <p className="admin-maint-muted">
                      A IA identifica o acontecimento e organiza as referências; a aplicação monta o mapa
                      com localidades do catálogo editorial compartilhado. Identificações incertas e rotas
                      esquemáticas são sinalizadas, e cada mapa passa por aprovação independente.
                    </p>
                    <p className="map-edit-rule" role="note">
                      {selected.status === "published"
                        ? "Estudo publicado: corrigir ou regenerar o mapa não vai ao ar sozinho. "
                          + "A revisão publicada continua fixada; a correção/regeneração nasce como "
                          + "proposta e só entra depois de aprovação separada e republicação."
                        : "Correção ou regeneração do mapa não vai ao ar sozinha: vira proposta e "
                          + "precisa da aprovação separada de outra pessoa antes de acompanhar a publicação."}
                    </p>
                    <div className="admin-maint-actions">
                      <button type="button" className="secondary-action" disabled={busy} onClick={generateMap}>
                        {generatingKey === "mapa" ? "Gerando…" : maps.length ? "Gerar nova proposta de mapa" : "Gerar proposta de mapa"}
                      </button>
                    </div>
                    {progressPanel("mapa")}
                    {maps.length === 0 && (
                      <p className="admin-empty">
                        Nenhum mapa gerado para esta versão. Se o estudo não tiver um acontecimento
                        geográfico suficientemente definido, a geração será recusada com uma explicação.
                      </p>
                    )}
                    <div className="scene-gallery-grid">
                      {maps.map((item) => (
                        <article className="scene-card scene-map-card" key={item.id}>
                          {item.map_plan?.verified_locations?.length
                            ? <DynamicStudyMap title={item.title} eventDescription={item.event_description} mapPlan={item.map_plan} />
                            : item.map_plan?.atlas_key === "abraham-journey"
                              ? <HistoricalJourneyMap atlasKey="abraham-journey" eventContext={item.map_plan} />
                              : item.map_plan?.atlas_key
                                ? <HistoricalAtlas atlasKey={item.map_plan.atlas_key as any} eventContext={item.map_plan} />
                                : item.map_plan?.imported_proposal
                                  ? <div className="notice">
                                      <p><strong>Proposta de mapa importada por JSON, sem coordenadas.</strong> Os lugares abaixo foram propostos sem ponto no mapa (identificação sem consenso ou simbólica). Para aprovar um mapa, gere uma nova proposta a partir destes lugares ou rejeite esta.</p>
                                      <ul>
                                        {(item.map_plan.context_places || []).map((place: any, placeIndex: number) => (
                                          <li key={placeIndex}><strong>{place.name}</strong>{place.reference ? ` (${place.reference})` : ""}{place.note ? ` — ${place.note}` : ""}</li>
                                        ))}
                                      </ul>
                                      {item.map_plan.uncertainty_note && <p>{item.map_plan.uncertainty_note}</p>}
                                    </div>
                                  : mapPreviews[item.id]
                                    ? <img src={mapPreviews[item.id]} alt={item.title} style={{ width: "100%", borderRadius: 12 }} />
                                    : <p className="notice">Mapa legado sem identificação geográfica. Gere uma nova proposta para esta versão.</p>}
                          <div className="scene-map-meta">
                            <small>Status: {labelEstado(item.status)} · {item.model_name}</small>
                            {item.map_plan?.imported_proposal && item.map_plan?.verified_locations?.length > 0 && (
                              <small>{item.map_plan.verified_locations.some((loc: any) => loc.coordinate_origin === "editorial_catalog") ? "Pontos resolvidos no catálogo editorial a partir dos lugares do JSON — confira a sequência antes de aprovar." : "Coordenadas propostas por IA externa na importação — confira cada ponto antes de aprovar; não vieram do catálogo editorial."}</small>
                            )}
                            {item.map_plan?.unresolved_places?.length > 0 && (
                              <div className="notice" role="alert">
                                <p><strong>Lugar sem ponto no catálogo:</strong> {item.map_plan.unresolved_places.map((place: any) => place.name).join(", ")}. Ficou sem marcador, sem coordenada inventada. Gere uma nova proposta de mapa ou cadastre o lugar no catálogo antes de aprovar este ponto.</p>
                              </div>
                            )}
                            {item.status === "pending" && canReviewMaps && (item.created_by !== currentUser?.id || isTestAdmin) && (
                              <div className="bible-actions">
                                <button type="button" className="primary-action" disabled={busy || (item.map_plan?.imported_proposal && !item.map_plan?.verified_locations?.length)} onClick={() => reviewMap(item.id, "approved")}>Aprovar mapa</button>
                                <button type="button" className="secondary-action" disabled={busy} onClick={() => reviewMap(item.id, "rejected")}>Rejeitar mapa</button>
                              </div>
                            )}
                            {item.status === "pending" && !(canReviewMaps && (item.created_by !== currentUser?.id || isTestAdmin)) && (
                              <small>Aguardando avaliação de outra pessoa: quem gerou o mapa não aprova o próprio material.</small>
                            )}
                            {item.map_plan?.verified_locations?.length > 0 && (
                              <div className="bible-actions">
                                <button type="button" className="secondary-action"
                                  aria-expanded={editingMapId === item.id}
                                  onClick={() => setEditingMapId(editingMapId === item.id ? null : item.id)}>
                                  {editingMapId === item.id ? "Fechar edição do mapa" : "Editar pontos do mapa"}
                                </button>
                              </div>
                            )}
                          </div>
                          {editingMapId === item.id && item.map_plan?.verified_locations?.length > 0 && (
                            <MapEditPanel
                              key={item.id}
                              mapId={item.id}
                              locations={item.map_plan.verified_locations}
                              studyPublished={selected.status === "published"}
                              mapStatus={item.status}
                            />
                          )}
                        </article>
                      ))}
                    </div>
                  </details>
                )}

                {card.canonical === "cenas" && (
                  <div className="admin-maint-actions">
                    <button type="button" className="secondary-action" disabled={busy} onClick={generateVisualScenes}>
                      {generatingKey === "cenas" ? "Gerando…"
                        : scenes.length ? "Preparar / atualizar cenas e textos" : "Preparar cenas e textos para imagens"}
                    </button>
                    {progressPanel("cenas")}
                  </div>
                )}

                {card.canonical === "infograficos" && (
                  <details className="admin-maint-details">
                    <summary>Geração e pré-visualização dos infográficos</summary>
                    <p className="admin-maint-muted">
                      Cada formato tem seu próprio resumo, ajustado ao espaço disponível no layout.
                    </p>
                    <div className="admin-maint-actions">
                      <button type="button" className="secondary-action" disabled={busy} onClick={generateSummaryInfographic}>
                        {generatingKey === "infografico-resumo" ? "Gerando…" : "Gerar infográfico de visão geral"}
                      </button>
                      <button type="button" className="secondary-action" disabled={busy} onClick={generateIllustratedInfographic}>
                        {generatingKey === "infografico-ilustrado" ? "Gerando…" : "Gerar infográfico ilustrado (PDF)"}
                      </button>
                    </div>
                    {progressPanel("infografico-resumo")}
                    {progressPanel("infografico-ilustrado")}
                    <div className="editorial-infographic-preview">
                      <h4>Visão geral</h4>
                      <InfographicSummary study={content} visualizations={content.visualizations || {}} sceneImages={sceneImages} />
                    </div>
                    <div className="editorial-infographic-preview">
                      <h4>Prancha ilustrada · PDF</h4>
                      <IllustratedInfographic study={content} sceneImages={sceneImages} />
                    </div>
                  </details>
                )}

                {card.canonical === "linha_do_tempo" && (
                  <div className="admin-maint-actions">
                    <button type="button" className="secondary-action" onClick={openPreview}>
                      Ver na prévia completa
                    </button>
                  </div>
                )}
              </article>
            ))}
          </div>

          {/* -------------------------------------------------- publicação */}
          <h2 className="admin-maint-section-title" id="maint-publicacao" style={{ scrollMarginTop: 72 }}>Publicação</h2>
          <p className="admin-maint-section-hint">
            O que já está pronto, o que falta e o que fica fora do ar — antes de apertar qualquer botão.
          </p>
          <section className="admin-maint-card admin-maint-publish">
            {checklist.length ? (
              <ul className="admin-maint-checklist">
                {checklist.map((item, index) => (
                  <li key={index} className={item.ok ? "is-ok" : "is-pending"}>
                    <span className="admin-maint-check-mark" aria-hidden="true">{item.ok ? "✓" : "!"}</span>
                    <span>
                      <a className="header-link" style={{ minHeight: 0, padding: 0 }} href={checklistAnchor(item)} onClick={() => openAnchorDetails(checklistAnchor(item))}>{item.item}</a>
                      {item.detalhe && <small>{item.detalhe}</small>}
                    </span>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="admin-maint-muted">Lista de verificação indisponível para este estudo.</p>
            )}
            {maintenance?.politica && (maintenance.politica.nivel || maintenance.politica.descricao) && (
              <p className="admin-maint-muted">
                <strong>Política editorial{maintenance.politica.nivel ? ` (${maintenance.politica.nivel})` : ""}:</strong>{" "}
                {maintenance.politica.descricao}
              </p>
            )}

            <div className="bible-field">
              <label htmlFor="maint-comment">Observações do revisor</label>
              <textarea id="maint-comment" rows={3} value={comment}
                onChange={(e) => setComment(e.target.value)}
                placeholder="Registre fontes a conferir, correções ou justificativa…" />
            </div>

            <div className="admin-maint-actions">
              <button type="button" className="secondary-action" disabled={busy || !canSubmit}
                onClick={() => action(`/api/v1/editorial/studies/${selected.id}/submit`, {},
                  hasPendingRevision
                    ? "Revisão nova enviada para revisão. O estudo publicado continua no ar sem alterações."
                    : "Estudo enviado para revisão. Agora ele aguarda o parecer de um revisor.")}>
                {hasPendingRevision ? "Enviar revisão nova para revisão" : "Enviar para revisão"}
              </button>
              <button type="button" className="secondary-action" disabled={busy || !canReview}
                onClick={() => action(`/api/v1/editorial/studies/${selected.id}/review`,
                  { decision: "approved", comments: comment || "Aprovado para publicação." },
                  "Conteúdo aprovado. A publicação continua sendo um passo separado.")}>
                Aprovar conteúdo
              </button>
              <button type="button" className="secondary-action" disabled={busy || !canReview}
                onClick={() => action(`/api/v1/editorial/studies/${selected.id}/review`,
                  { decision: "changes_requested", comments: comment || "Correções necessárias." },
                  "Correções solicitadas e registradas para o autor.")}>
                Solicitar correções
              </button>
              <button type="button" className="secondary-action" disabled={busy || !canReview}
                onClick={() => action(`/api/v1/editorial/studies/${selected.id}/review`,
                  { decision: "rejected", comments: comment || "Reprovado." },
                  "Estudo reprovado no parecer editorial.")}>
                Reprovar
              </button>
              <button type="button" className="primary-action"
                disabled={busy || !canPublish}
                onClick={confirmPublish}>
                {hasPendingRevision ? "Republicar revisão aprovada"
                  : canPublishDirect && !canReview ? "Publicar direto (modo de testes)" : "Publicar versão aprovada"}
              </button>
            </div>
            {(submitBlockReason || reviewBlockReason || publishBlockReason) && (
              <ul className="admin-maint-block-reasons">
                {submitBlockReason && <li><strong>Enviar para revisão:</strong> {submitBlockReason}</li>}
                {reviewBlockReason && <li><strong>Parecer:</strong> {reviewBlockReason}</li>}
                {publishBlockReason && <li><strong>Publicar:</strong> {publishBlockReason}</li>}
              </ul>
            )}
            <p className="admin-maint-muted">
              A aprovação do conteúdo, das imagens e dos mapas é registrada separadamente. O autor não pode
              revisar o próprio estudo, exceto a conta de teste explicitamente autorizada.
            </p>

            <div className="admin-maint-actions admin-maint-danger-zone">
              {studyStatus === "deleted" ? (
                canManageStudies && (
                  <button type="button" className="secondary-action" disabled={busy}
                    onClick={() => manageStudy(selected.id, "restore")}>Restaurar estudo</button>
                )
              ) : canManageStudies && (
                <>
                  {studyStatus === "published" && (
                    <button type="button" className="secondary-action" disabled={busy}
                      onClick={() => manageStudy(selected.id, "unpublish")}>Despublicar</button>
                  )}
                  <button type="button" className="secondary-action" disabled={busy}
                    onClick={() => manageStudy(selected.id, "delete")}>Excluir estudo</button>
                </>
              )}
            </div>
          </section>

          {/* --------------------------------------- edição avançada recolhida */}
          <h2 className="admin-maint-section-title">Conteúdo completo e edição detalhada</h2>
          <details className="admin-maint-details">
            <summary>Campos estruturados{editorDirty ? " · alterações não salvas" : ""}</summary>
            <EditorialStructuredFields
              content={content}
              onChange={(nextContent) => { setSelected({ ...selected, content: nextContent }); setEditorDirty(true); }}
              disabled={busy}
            />
            <div className="admin-maint-actions">
              <button type="button" className="primary-action"
                disabled={busy || !editorDirty || Boolean(saveBlockReason)} onClick={saveRevision}>
                {editorDirty ? "Salvar nova versão" : "Sem alterações para salvar"}
              </button>
              {saveBlockReason && <span className="admin-maint-muted">{saveBlockReason}</span>}
            </div>
          </details>

          <details className="admin-maint-details" id="admin-maint-preview"
            onToggle={(e) => setPreviewOpen(e.currentTarget.open)}>
            <summary>Prévia completa do estudo · mesma apresentação da biblioteca</summary>
            <p className="admin-maint-muted">
              Use as abas da prévia para percorrer infográficos, linha do tempo, geografia,
              teologia e as demais seções como o leitor as vê.
            </p>
            {previewOpen ? (
              <StudyView key={selected.id} result={{
                study_id: String(selected.id), status: selected.status, study: content,
                visualizations: content.visualizations || {}, origin: "library", editorialPreview: true,
              }} />
            ) : (
              <p className="admin-maint-muted">Abrindo a prévia…</p>
            )}
          </details>

          <details className="admin-maint-details">
            <summary>Modo avançado · JSON completo (uso excepcional)</summary>
            <p className="admin-maint-muted">
              Para substituir o conteúdo inteiro, importe o arquivo JSON: ele entra como
              revisão pendente deste mesmo estudo, sem criar estudo novo e sem despublicar.
              As imagens aprovadas são preservadas e o remapeamento só é aplicado na republicação.
            </p>
            <div className="admin-import-json">
              <label>
                Arquivo .json da nova versão
                <input type="file" accept=".json,application/json" disabled={busy || revisionImporting}
                  onChange={async (e) => {
                    const file = e.target.files?.[0];
                    if (!file) return;
                    if (file.size > 10_000_000) {
                      setError("Arquivo grande demais para importar (limite de 10 MB, já contando imagens embutidas).");
                      return;
                    }
                    prepareRevisionImport(await file.text(), file.name);
                    setError("");
                  }} />
              </label>
              <label>
                Ou cole o conteúdo do JSON
                <textarea value={revisionImportRaw} rows={6} spellCheck={false}
                  placeholder='{"title": "…", "summary": "…", …}'
                  onChange={(e) => prepareRevisionImport(e.target.value)} />
              </label>
              <label>
                Resumo da alteração
                <input type="text" value={revisionImportSummary}
                  onChange={(e) => setRevisionImportSummary(e.target.value)} />
              </label>
              {(() => {
                const parsed = parseRevisionImport(revisionImportRaw);
                const scenes = Array.isArray(parsed?.visual_scenes) ? parsed.visual_scenes : [];
                const approved = images.filter((img) => img.status === "approved");
                if (!revisionImportRaw.trim()) return null;
                if (!parsed) return <p className="admin-maint-meta">JSON ainda não reconhecido; confira o arquivo ou o texto colado.</p>;
                return (
                  <>
                    <p className="admin-maint-meta">
                      Nova versão: <strong>{parsed.title || "sem título"}</strong> · {scenes.length} cena(s).
                      {approved.length ? " Confira para onde vai cada imagem aprovada:" : " Sem imagens aprovadas para preservar."}
                    </p>
                    {approved.map((img) => (
                      <label key={img.id}>
                        Imagem aprovada: {img.title}
                        <select
                          value={revisionImageMapping[img.id] === null || revisionImageMapping[img.id] === undefined ? "" : String(revisionImageMapping[img.id])}
                          onChange={(e) => setRevisionImageMapping((old) => ({
                            ...old,
                            [img.id]: e.target.value === "" ? null : Number(e.target.value),
                          }))}>
                          <option value="">Guardar sem usar nesta revisão</option>
                          <option value="-1">Cena central do infográfico</option>
                          {scenes.map((scene: any, index: number) => (
                            <option key={index} value={index}>
                              Cena {index + 1}: {scene?.title || scene?.reference || "sem título"}
                            </option>
                          ))}
                        </select>
                      </label>
                    ))}
                  </>
                );
              })()}
              <div className="admin-maint-actions">
                <button type="button" className="primary-action"
                  disabled={busy || revisionImporting || !revisionImportRaw.trim() || editorDirty || Boolean(saveBlockReason)}
                  onClick={importRevisionJson}>
                  {revisionImporting ? "Importando revisão…" : "Importar como revisão deste estudo"}
                </button>
                {editorDirty && <span className="admin-maint-muted">Salve as alterações pendentes antes de importar.</span>}
              </div>
              {revisionImportFileName && <p className="admin-maint-meta">Arquivo selecionado: {revisionImportFileName}</p>}
            </div>
            <p className="admin-maint-muted">
              Edição manual do JSON atual: o texto só é aplicado ao sair do campo e ainda precisa ser salvo como nova versão.
            </p>
            <textarea
              key={`${selected.id}-${selected.revision_id}-${selected.version_number}`}
              rows={18}
              defaultValue={JSON.stringify(content, null, 2)}
              onBlur={(e) => {
                try {
                  const parsed = JSON.parse(e.target.value);
                  setSelected({ ...selected, content: parsed });
                  setEditorDirty(true);
                  setError("");
                  setMessage("JSON aplicado à edição. Salve uma nova versão para registrar a alteração.");
                } catch {
                  setError("JSON inválido no modo avançado; nada foi aplicado.");
                }
              }}
              className="admin-maint-json"
            />
            <div className="admin-maint-actions">
              <button type="button" className="primary-action"
                disabled={busy || !editorDirty || Boolean(saveBlockReason)} onClick={saveRevision}>
                {editorDirty ? "Salvar nova versão" : "Sem alterações para salvar"}
              </button>
              {saveBlockReason && <span className="admin-maint-muted">{saveBlockReason}</span>}
            </div>
          </details>

          {/* ---------------------------------------------------- histórico */}
          <details className="admin-maint-details">
            <summary>Histórico do estudo</summary>
            {maintenance?.historico?.length ? (
              <ul className="admin-maint-history">
                {maintenance.historico.map((item, index) => (
                  <li key={index}>
                    {item.quando && <time>{formatDateTime(item.quando)}</time>}
                    <span>
                      <strong>{item.acao}</strong>
                      {item.ator ? ` · ${item.ator}` : ""}
                      {item.detalhe && <small>{item.detalhe}</small>}
                    </span>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="admin-maint-muted">Nenhum registro de histórico disponível para este estudo.</p>
            )}
          </details>
        </section>
      )}

      <p className="admin-note">
        Nada é editado em silêncio no que já foi publicado: gerar, regenerar e salvar criam rascunho ou nova
        versão, e só a aprovação seguida de publicação leva a parte ao ar.
      </p>
    </main>
  );
}
