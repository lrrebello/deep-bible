"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { apiFetch } from "@/lib/api";

type ExternalPrompt = {
  audience_age_group: string;
  audience_label: string;
  passage_label: string;
  version_name: string;
  file_name: string;
  prompt: string;
};

type ImportedStudy = {
  study_id: number;
  title: string;
  passage_label: string;
  audience_age_group?: string;
  message?: string;
};

const audienceLabels: Record<string, string> = {
  adult: "Adultos",
  youth: "Jovens",
  child: "Crianças",
};

function errorMessage(data: any, fallback: string) {
  const detail = data?.detail;
  if (typeof detail === "string" && detail.trim()) return detail;
  if (detail && typeof detail.message === "string") return detail.message;
  return fallback;
}

export function ExternalJsonFlow({
  passageLabel,
  versionCode,
  versionName,
  audiences,
}: {
  passageLabel: string;
  versionCode: string;
  versionName: string;
  audiences: string[];
}) {
  const [canManage, setCanManage] = useState<boolean | null>(null);
  const [prompts, setPrompts] = useState<ExternalPrompt[]>([]);
  const [exporting, setExporting] = useState(false);
  const [promptMessage, setPromptMessage] = useState("");
  const [promptError, setPromptError] = useState("");
  const [importRaw, setImportRaw] = useState("");
  const [importFileName, setImportFileName] = useState("");
  const [importing, setImporting] = useState(false);
  const [importError, setImportError] = useState("");
  const [imported, setImported] = useState<ImportedStudy[]>([]);

  useEffect(() => {
    let alive = true;
    apiFetch("/api/v1/auth/me")
      .then(async (response) => (response.ok ? response.json() : null))
      .then((user) => {
        if (!alive) return;
        const roles: string[] = Array.isArray(user?.roles) ? user.roles : [];
        setCanManage(roles.some((role) => role === "editor_admin" || role === "superadmin"));
      })
      .catch(() => { if (alive) setCanManage(false); });
    return () => { alive = false; };
  }, []);

  // Mudou a escolha do passo 1, o prompt exportado não vale mais: limpar
  // para ninguém colar na IA externa um prompt de outra passagem/faixa.
  const selectionKey = `${passageLabel}|${versionCode}|${[...audiences].sort().join(",")}`;
  const restoredKeyRef = useRef<string | null>(null);
  // Reabrir o seletor (ele desmonta ao fechar) não apaga prompt exportado,
  // JSON colado nem a lista de importados da MESMA seleção: fica guardado
  // na aba e só volta se a seleção for exatamente a mesma.
  useEffect(() => {
    try {
      const saved = JSON.parse(window.sessionStorage.getItem("bep_external_json_flow") || "null");
      if (saved && saved.selectionKey === selectionKey) {
        restoredKeyRef.current = selectionKey;
        if (Array.isArray(saved.prompts)) setPrompts(saved.prompts);
        if (typeof saved.importRaw === "string") setImportRaw(saved.importRaw);
        if (typeof saved.importFileName === "string") setImportFileName(saved.importFileName);
        if (Array.isArray(saved.imported)) setImported(saved.imported);
      }
    } catch { /* guardado ilegível: começa limpo */ }
    // Só na montagem; troca de seleção depois disso limpa pelo efeito abaixo.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  useEffect(() => {
    if (restoredKeyRef.current === selectionKey) { restoredKeyRef.current = null; return; }
    setPrompts([]);
    setPromptMessage("");
    setPromptError("");
    // O JSON colado também é da seleção anterior: importar depois de trocar
    // a passagem rotulava o estudo com a passagem nova.
    setImportRaw("");
    setImportFileName("");
    setImportError("");
  }, [selectionKey]);
  useEffect(() => {
    try {
      window.sessionStorage.setItem("bep_external_json_flow", JSON.stringify({
        selectionKey, prompts, importRaw, importFileName, imported,
      }));
    } catch { /* JSON grande demais para o armazenamento da aba: vale só nesta montagem */ }
  }, [selectionKey, prompts, importRaw, importFileName, imported]);

  async function exportPrompts() {
    setExporting(true);
    setPromptError("");
    setPromptMessage("");
    try {
      const response = await apiFetch("/api/v1/editorial/studies/external-prompt", {
        method: "POST",
        body: JSON.stringify({
          passage_label: passageLabel,
          audiences,
          version_code: versionCode,
          version_name: versionName,
        }),
      });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(errorMessage(data, "Não foi possível gerar o prompt."));
      const list: ExternalPrompt[] = Array.isArray(data.prompts) ? data.prompts : [];
      if (!list.length) throw new Error("O sistema não devolveu nenhum prompt. Confira a passagem e as faixas marcadas.");
      setPrompts(list);
      setPromptMessage(
        list.length === 1
          ? "Prompt pronto. Copie ou baixe e cole na IA que você quiser; ela deve devolver somente o JSON do estudo."
          : `${list.length} prompts prontos, um para cada faixa. Gere um JSON separado para cada um, como no Apocalipse 12.`,
      );
    } catch (error) {
      setPromptError(error instanceof Error ? error.message : "Não foi possível gerar o prompt.");
    } finally {
      setExporting(false);
    }
  }

  async function copyPrompt(item: ExternalPrompt) {
    try {
      if (navigator.clipboard?.writeText) {
        await navigator.clipboard.writeText(item.prompt);
      } else {
        const textarea = document.createElement("textarea");
        textarea.value = item.prompt;
        textarea.style.position = "fixed";
        textarea.style.opacity = "0";
        document.body.appendChild(textarea);
        textarea.select();
        document.execCommand("copy");
        textarea.remove();
      }
      setPromptMessage(`Prompt de ${item.audience_label.toLowerCase()} copiado. Cole na IA externa e traga o JSON de volta para o passo 3.`);
      setPromptError("");
    } catch {
      setPromptError("Não foi possível copiar neste navegador. Baixe o arquivo do prompt ou abra a prévia e copie o texto.");
    }
  }

  function downloadPrompt(item: ExternalPrompt) {
    const url = URL.createObjectURL(new Blob([item.prompt], { type: "text/plain;charset=utf-8" }));
    const link = document.createElement("a");
    link.href = url;
    link.download = item.file_name;
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  async function importJson() {
    if (!importRaw.trim()) {
      setImportError("Escolha um arquivo .json ou cole o conteúdo devolvido pela IA antes de importar.");
      return;
    }
    if (repeatedAudience && !window.confirm(
      `Você já importou a faixa ${audienceLabels[repeatedAudience]} nesta cascata. ` +
      "Importar de novo cria outro rascunho da mesma faixa. Continuar?")) return;
    setImporting(true);
    setImportError("");
    try {
      const response = await apiFetch("/api/v1/editorial/studies/import-json", {
        method: "POST",
        body: JSON.stringify({
          raw_json: importRaw,
          passage_label: passageLabel || null,
          file_name: importFileName || null,
        }),
      });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(errorMessage(data, "Não foi possível importar o estudo."));
      setImported((current) => [...current, data as ImportedStudy]);
      setImportRaw("");
      setImportFileName("");
    } catch (error) {
      setImportError(error instanceof Error ? error.message : "Não foi possível importar o estudo.");
    } finally {
      setImporting(false);
    }
  }

  // Faixa do JSON colado/anexado (quando dá para ler): avisa antes de
  // importar a mesma faixa duas vezes nesta cascata.
  const pastedAudience = (() => {
    try {
      const parsed = JSON.parse(importRaw);
      const raw = String(parsed?.audience_age_group || parsed?.audience || "").toLowerCase();
      return audienceLabels[raw] ? raw : null;
    } catch { return null; }
  })();
  const repeatedAudience = pastedAudience
    && imported.some((study) => study.audience_age_group === pastedAudience)
    ? pastedAudience : null;

  const ready = Boolean(passageLabel && audiences.length);
  const blocked = canManage === false;

  return (
    <section className="external-json-flow" aria-label="Gerar estudo com IA externa por JSON">
      <div className="external-json-heading">
        <div>
          <span className="eyebrow">SEM GASTAR COTA DO SISTEMA</span>
          <h4>Gerar com IA externa, em cascata</h4>
          <p>
            Você já escolheu passagem, tradução e faixa. Agora exporte o prompt,
            gere o estudo na IA que quiser e importe o JSON aqui mesmo, sem
            trocar de página. O estudo nasce como rascunho aguardando revisão.
          </p>
        </div>
        <ol className="external-json-steps" aria-label="Passos do fluxo">
          <li><strong>1</strong> Escolher</li>
          <li><strong>2</strong> Exportar prompt</li>
          <li><strong>3</strong> Importar JSON</li>
        </ol>
      </div>

      {blocked && (
        <div className="notice" role="status">
          Este caminho usa a mesma permissão da importação na Central Editorial
          (equipe editorial). Sua conta pode gerar estudos aqui dentro, mas
          ainda não pode exportar o prompt nem importar o JSON.
        </div>
      )}

      <div className="external-json-grid">
        <article className="external-json-card">
          <h5><span>2</span> Exportar prompt</h5>
          <p>
            {ready
              ? <>Prompt padrão já preenchido para <strong>{passageLabel}</strong>, tradução <strong>{versionName}</strong>, faixa(s): <strong>{audiences.map((audience) => audienceLabels[audience] || audience).join(", ")}</strong>. Um prompt separado por faixa.</>
              : "Adicione pelo menos um trecho e marque uma faixa etária para liberar o prompt."}
          </p>
          <button
            type="button"
            className="primary-action"
            disabled={!ready || blocked || canManage === null || exporting}
            onClick={exportPrompts}
          >
            {exporting ? "Preparando prompt…" : prompts.length ? "Exportar prompt de novo" : "Exportar prompt"}
          </button>
          {promptMessage && <p className="external-json-message" role="status">{promptMessage}</p>}
          {promptError && <div className="error-banner" role="alert">{promptError}</div>}
          {prompts.map((item) => (
            <div className="external-prompt-item" key={item.audience_age_group}>
              <div>
                <strong>{item.audience_label}</strong>
                <small>{item.passage_label} · {item.version_name}</small>
              </div>
              <div className="external-prompt-actions">
                <button type="button" className="secondary-action" onClick={() => copyPrompt(item)}>
                  Copiar prompt
                </button>
                <button type="button" className="secondary-action" onClick={() => downloadPrompt(item)}>
                  Baixar arquivo
                </button>
              </div>
              <details>
                <summary>Ver o prompt</summary>
                <textarea readOnly rows={10} value={item.prompt} aria-label={`Prompt para ${item.audience_label}`} />
              </details>
            </div>
          ))}
        </article>

        <article className="external-json-card">
          <h5><span>3</span> Importar JSON</h5>
          <p>
            Cole a resposta da IA ou anexe o arquivo <strong>.json</strong>. Se
            você marcou mais de uma faixa, importe um JSON de cada vez; cada um
            vira um estudo separado, em rascunho para revisão.
          </p>
          <label className="external-json-field">
            Arquivo .json
            <input
              type="file"
              accept=".json,application/json"
              disabled={blocked || importing}
              onChange={async (event) => {
                const file = event.target.files?.[0];
                event.target.value = "";
                if (!file) return;
                if (file.size > 10_000_000) {
                  setImportError("Arquivo grande demais para importar (limite de 10 MB, já contando imagens embutidas). Comprima as imagens e tente de novo.");
                  return;
                }
                setImportFileName(file.name);
                setImportRaw(await file.text());
                setImportError("");
              }}
            />
          </label>
          <label className="external-json-field">
            Ou cole o JSON devolvido pela IA
            <textarea
              value={importRaw}
              rows={8}
              spellCheck={false}
              disabled={blocked || importing}
              placeholder='{"title": "…", "summary": "…", …}'
              onChange={(event) => { setImportRaw(event.target.value); setImportFileName(""); }}
            />
          </label>
          {importFileName && <p className="external-json-message">Arquivo selecionado: {importFileName}</p>}
          {repeatedAudience && (
            <div className="notice" role="status">
              Atenção: este JSON é da faixa <strong>{audienceLabels[repeatedAudience]}</strong>,
              que já foi importada aqui embaixo. Importar de novo cria outro rascunho da mesma faixa.
            </div>
          )}
          <button
            type="button"
            className="primary-action"
            disabled={blocked || canManage === null || importing || !importRaw.trim()}
            onClick={importJson}
          >
            {importing ? "Importando…" : "Importar como rascunho"}
          </button>
          {importError && <div className="error-banner" role="alert">{importError}</div>}
          {imported.length > 0 && (
            <div className="external-imported-list" role="status">
              {imported.map((study) => (
                <div className="external-imported-item" key={study.study_id}>
                  <div>
                    <strong>{study.title}</strong>{" "}
                    <span className="audience-badge">Importado</span>
                    <small>
                      {study.passage_label}
                      {study.audience_age_group ? ` · ${audienceLabels[study.audience_age_group] || study.audience_age_group}` : ""}
                      {" · rascunho aguardando revisão"}
                    </small>
                  </div>
                  <Link className="secondary-action" href={`/admin/editorial?estudo=${study.study_id}`}>
                    Abrir na manutenção
                  </Link>
                </div>
              ))}
              <p>Quer importar outra faixa? É só anexar o próximo JSON aqui em cima.</p>
            </div>
          )}
        </article>
      </div>
    </section>
  );
}
