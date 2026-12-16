"use client";

import { useEffect, useState } from "react";
import { apiFetch, getAccessToken, clearSession } from "@/lib/api";
import { AppHeader } from "@/components/layout/app-header";

type Provider = { provider_slug: string; display_name: string; base_url: string; model_name: string; is_active: boolean; is_primary: boolean; has_api_key: boolean; masked_api_key: string };

export default function AIAdminPage() {
  const [providers, setProviders] = useState<Provider[]>([]);
  const [selected, setSelected] = useState("gemini");
  const [model, setModel] = useState("gemini-3.5-flash");
  const [baseUrl, setBaseUrl] = useState("https://generativelanguage.googleapis.com/v1beta/openai");
  const [apiKey, setApiKey] = useState("");
  const [active, setActive] = useState(false);
  const [primary, setPrimary] = useState(false);
  const [clearKey, setClearKey] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [bibleKey, setBibleKey] = useState("");
  const [bibleHasKey, setBibleHasKey] = useState(false);
  const [bibleActive, setBibleActive] = useState(false);

  async function load() {
    const response = await apiFetch("/api/v1/admin/ai/providers");
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Não foi possível carregar as configurações de IA.");
    setProviders(data);
    const item = data.find((p: Provider) => p.provider_slug === selected) || data[0];
    if (item) { setSelected(item.provider_slug); setModel(item.model_name); setBaseUrl(item.base_url); setActive(item.is_active); setPrimary(item.is_primary); setApiKey(""); setClearKey(false); }
  }
  async function loadBible() {
    const response = await apiFetch("/api/v1/admin/ai/bible-api");
    const data = await response.json();
    if (response.ok) { setBibleHasKey(Boolean(data.has_api_key)); setBibleActive(Boolean(data.is_active)); }
  }
  useEffect(() => { if (!getAccessToken()) { window.location.replace("/login"); return; } load().catch(e => setError(e.message)); loadBible().catch(() => {}); }, []);
  function choose(slug: string) { const item = providers.find(p => p.provider_slug === slug); if (!item) return; setSelected(slug); setModel(item.model_name); setBaseUrl(item.base_url); setActive(item.is_active); setPrimary(item.is_primary); setApiKey(""); setClearKey(false); setMessage(""); setError(""); }
  async function save() {
    setBusy(true); setError(""); setMessage("");
    try {
      const response = await apiFetch(`/api/v1/admin/ai/providers/${selected}`, { method: "PUT", body: JSON.stringify({ model_name: model, base_url: baseUrl, api_key: apiKey || null, is_active: active, is_primary: primary, clear_api_key: clearKey }) });
      const data = await response.json(); if (!response.ok) throw new Error(data.detail || "Falha ao salvar.");
      setMessage("Configuração salva. A chave foi armazenada de forma criptografada e não será exibida novamente."); await load();
    } catch (e) { setError(e instanceof Error ? e.message : "Erro ao salvar."); } finally { setBusy(false); }
  }
  async function test() {
    setBusy(true); setError(""); setMessage("");
    try { const response = await apiFetch(`/api/v1/admin/ai/providers/${selected}/test`, { method: "POST" }); const data = await response.json(); if (!response.ok) throw new Error(data.detail || "Falha no teste."); setMessage(`Conexão validada com ${data.provider} usando ${data.model}.`); }
    catch (e) { setError(e instanceof Error ? e.message : "Erro ao testar conexão."); } finally { setBusy(false); }
  }
  async function saveBible() {
    setBusy(true); setError(""); setMessage("");
    try {
      const response = await apiFetch("/api/v1/admin/ai/bible-api", { method: "PUT", body: JSON.stringify({ api_key: bibleKey || null, is_active: bibleActive }) });
      const data = await response.json(); if (!response.ok) throw new Error(data.detail || "Falha ao salvar a chave da API.Bible.");
      setMessage("Chave da API.Bible salva de forma criptografada."); setBibleKey(""); await loadBible();
    } catch (e) { setError(e instanceof Error ? e.message : "Erro ao salvar."); } finally { setBusy(false); }
  }
  async function testBible() {
    setBusy(true); setError(""); setMessage("");
    try { const response = await apiFetch("/api/v1/admin/ai/bible-api/test", { method: "POST" }); const data = await response.json(); if (!response.ok) throw new Error(data.detail || "Falha no teste."); setMessage(`API.Bible conectada: ${data.portuguese_bibles} traduções em português acessíveis.`); }
    catch (e) { setError(e instanceof Error ? e.message : "Erro ao testar a API.Bible."); } finally { setBusy(false); }
  }
  return <main className="admin-shell"><AppHeader /><section className="admin-heading"><div className="eyebrow">CONFIGURAÇÕES DO SISTEMA</div><h1>Inteligência artificial</h1><p>Configure os provedores que serão usados para gerar os estudos. As chaves são criptografadas no backend e nunca são devolvidas ao navegador.</p></section>{message && <div className="admin-alert success">{message}</div>}{error && <div className="admin-alert" role="alert">{error}</div>}<section className="admin-panel"><div className="admin-panel-head"><div><h2>Provedores</h2><p>Escolha um provedor para configurar.</p></div><select value={selected} onChange={e => choose(e.target.value)}>{providers.map(p => <option key={p.provider_slug} value={p.provider_slug}>{p.display_name}</option>)}</select></div><div className="admin-user-list"><article className="admin-user"><div className="bible-field"><label>URL base da API (HTTPS)</label><input value={baseUrl} onChange={e => setBaseUrl(e.target.value)} placeholder="https://generativelanguage.googleapis.com/v1beta/openai" /></div><div className="bible-field"><label>Nome do modelo</label><input value={model} onChange={e => setModel(e.target.value)} placeholder="Nome exato do modelo" /></div><div className="bible-field"><label>Chave de API {providers.find(p => p.provider_slug === selected)?.has_api_key ? "(já cadastrada; deixe vazio para manter)" : ""}</label><input type="password" autoComplete="new-password" value={apiKey} onChange={e => setApiKey(e.target.value)} placeholder={providers.find(p => p.provider_slug === selected)?.masked_api_key || "Cole sua chave de API"} /></div><label><input type="checkbox" checked={active} onChange={e => setActive(e.target.checked)} /> Provedor ativo</label><label><input type="checkbox" checked={primary} onChange={e => setPrimary(e.target.checked)} /> Usar como provedor principal</label><label><input type="checkbox" checked={clearKey} onChange={e => setClearKey(e.target.checked)} /> Apagar a chave atualmente cadastrada</label><div className="bible-actions"><button className="primary-action" onClick={save} disabled={busy}>{busy ? "Aguarde…" : "Salvar configuração"}</button><button className="secondary-action" onClick={test} disabled={busy || !providers.find(p => p.provider_slug === selected)?.has_api_key}>Testar conexão</button></div></article></div></section><section className="admin-panel"><div className="admin-panel-head"><div><h2>Traduções modernas (API.Bible)</h2><p>NVT, ARA, NAA, BLT e ONBV vêm da API.Bible (plano gratuito não comercial). Crie a conta em api.bible, escolha até 3 traduções licenciadas e cole a chave aqui. A NVI aguarda licença especial e fica inativa até liberar.</p></div></div><div className="admin-user-list"><article className="admin-user"><div className="bible-field"><label>Chave da API.Bible {bibleHasKey ? "(já cadastrada; deixe vazio para manter)" : ""}</label><input type="password" autoComplete="new-password" value={bibleKey} onChange={e => setBibleKey(e.target.value)} placeholder={bibleHasKey ? "••••••••" : "Cole sua chave da API.Bible"} /></div><label><input type="checkbox" checked={bibleActive} onChange={e => setBibleActive(e.target.checked)} /> Traduções da API.Bible ativas</label><div className="bible-actions"><button className="primary-action" onClick={saveBible} disabled={busy}>{busy ? "Aguarde…" : "Salvar chave"}</button><button className="secondary-action" onClick={testBible} disabled={busy || !bibleHasKey}>Testar conexão</button></div></article></div></section><p className="admin-note">O Gemini (modelo gemini-3.5-flash) é o gerador recomendado: nas auditorias de precisão ele errou bem menos que o Groq. Cole a chave da Google AI Studio, marque ativo e principal, salve e teste a conexão. O Groq continua disponível como alternativa. Para Meta Llama, você pode usar um serviço que ofereça endpoint compatível com OpenAI, configurando a URL e o modelo correspondentes. A Meta AI do WhatsApp não é uma API de geração diretamente configurável aqui.</p></main>;
}
