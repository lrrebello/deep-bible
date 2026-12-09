"use client";
import Link from "next/link";
import {useEffect,useState} from "react";
import {apiFetch,getAccessToken,clearSession} from "@/lib/api";

const GEMINI_MODELS:[string,string][]=[["gemini-3.1-flash-image","Nano Banana 2 · gemini-3.1-flash-image"],["gemini-3-pro-image","Nano Banana Pro · gemini-3-pro-image"],["gemini-nano-banana-2.1","Nano Banana 2.1 · gemini-nano-banana-2.1"]];
const CF_DEFAULT="@cf/black-forest-labs/flux-1-schnell";

export default function ImageAdminPage(){
 const [provider,setProvider]=useState("google_gemini"),[model,setModel]=useState("gemini-3.1-flash-image"),[key,setKey]=useState(""),[account,setAccount]=useState(""),[active,setActive]=useState(false),[hasKey,setHasKey]=useState(false),[savedProvider,setSavedProvider]=useState("google_gemini"),[cfModels,setCfModels]=useState<Record<string,string>>({[CF_DEFAULT]:"FLUX.1 schnell"}),[busy,setBusy]=useState(false),[message,setMessage]=useState(""),[error,setError]=useState("");
 async function load(){const r=await apiFetch("/api/v1/admin/images/config");const d=await r.json();if(!r.ok)throw new Error(d.detail||"Falha ao carregar configuração.");setProvider(d.provider);setSavedProvider(d.provider);setModel(d.model_name);setActive(d.active);setHasKey(d.has_api_key);setAccount(d.account_id||"");if(d.cloudflare_models)setCfModels(d.cloudflare_models);}
 useEffect(()=>{if(!getAccessToken()){window.location.replace("/login");return;}load().catch(e=>setError(e.message));},[]);
 function chooseProvider(value:string){setProvider(value);setKey("");setMessage("");setModel(value==="cloudflare"?CF_DEFAULT:"gemini-3.1-flash-image");}
 async function save(){setBusy(true);setError("");setMessage("");try{const r=await apiFetch("/api/v1/admin/images/config",{method:"PUT",body:JSON.stringify({provider,model_name:model,api_key:key||null,account_id:provider==="cloudflare"?account||null:null,active})});const d=await r.json();if(!r.ok)throw new Error(typeof d.detail==="string"?d.detail:"Dados inválidos. Confira os campos.");setMessage("Configuração salva com segurança.");setKey("");await load();}catch(e){setError(e instanceof Error?e.message:"Erro.");}finally{setBusy(false);}}
 async function test(){setBusy(true);setError("");setMessage("");try{const r=await apiFetch("/api/v1/admin/images/test",{method:"POST"});const d=await r.json();if(!r.ok)throw new Error(typeof d.detail==="string"?d.detail:"Falha no teste.");setMessage(`Conexão funcionando: uma imagem de teste foi gerada (${Math.round(d.bytes/1024)} KB) e descartada.`);}catch(e){setError(e instanceof Error?e.message:"Erro.");}finally{setBusy(false);}}
 const isCf=provider==="cloudflare";
 const sameAsSaved=provider===savedProvider;
 return <main className="admin-shell"><header className="admin-topbar"><Link className="account-brand" href="/">✦ Bíblia em Profundidade</Link><div><Link href="/admin/editorial">Central Editorial</Link><Link href="/admin">Administração</Link><button onClick={()=>{clearSession();window.location.href="/login";}}>Sair</button></div></header>
 <section className="admin-heading"><div className="eyebrow">CONFIGURAÇÃO DO PROVEDOR VISUAL</div><h1>Geração de imagens</h1><p>Escolha o provedor que desenha as ilustrações das cenas. A chave é criptografada no backend e nunca é exibida novamente.</p></section>
 {message&&<div className="admin-alert success">{message}</div>}{error&&<div className="admin-alert" role="alert">{error}</div>}
 <section className="admin-panel">
  <div className="bible-field"><label>Provedor de imagens</label><select value={provider} onChange={e=>chooseProvider(e.target.value)}><option value="google_gemini">Google Gemini · Nano Banana (pago)</option><option value="cloudflare">Cloudflare Workers AI · FLUX (cota gratuita diária)</option></select></div>
  {isCf?<>
   <div className="bible-field"><label>Modelo Cloudflare</label><select value={model} onChange={e=>setModel(e.target.value)}>{Object.entries(cfModels).map(([id,label])=><option key={id} value={id}>{label}</option>)}</select></div>
   <div className="bible-field"><label>Account ID do Cloudflare</label><input value={account} onChange={e=>setAccount(e.target.value)} placeholder="32 caracteres, painel Cloudflare → Workers AI" autoComplete="off"/></div>
   <div className="bible-field"><label>Token de API do Cloudflare {hasKey&&sameAsSaved?"(já cadastrado; vazio mantém o atual)":""}</label><input type="password" autoComplete="new-password" value={key} onChange={e=>setKey(e.target.value)} placeholder="Token com permissão Workers AI"/></div>
  </>:<>
   <div className="bible-field"><label>Modelo Gemini</label><select value={model} onChange={e=>setModel(e.target.value)}>{GEMINI_MODELS.map(([id,label])=><option key={id} value={id}>{label}</option>)}</select></div>
   <div className="bible-field"><label>Chave Gemini API {hasKey&&sameAsSaved?"(já cadastrada; vazio mantém a atual)":""}</label><input type="password" autoComplete="new-password" value={key} onChange={e=>setKey(e.target.value)} placeholder="Cole aqui sua chave da Google AI Studio"/></div>
  </>}
  <label><input type="checkbox" checked={active} onChange={e=>setActive(e.target.checked)}/> Ativar geração de imagens</label>
  <div className="bible-actions"><button className="primary-action" disabled={busy} onClick={save}>{busy?"Aguarde…":"Salvar configuração"}</button><button className="secondary-action" disabled={busy||!hasKey||!sameAsSaved} onClick={test} title="Salve antes de testar">Testar conexão</button></div>
 </section>
 <p className="admin-note">{isCf?"Cloudflare: a cota gratuita é diária e renova às 00:00 UTC. As imagens saem em formato quadrado. O teste gera uma imagem simples e a descarta; consome uma geração da cota.":"Gemini: a geração de imagens pela API pode exigir cobrança ativa no projeto Google."} O sistema guarda uma única configuração: ao trocar de provedor, a chave anterior é substituída. Não compartilhe sua chave em mensagens.</p></main>;
}
