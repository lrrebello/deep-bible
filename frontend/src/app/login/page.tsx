"use client";

import Link from "next/link";
import { FormEvent, useEffect, useState } from "react";
import { resolveApiUrl, saveSession } from "@/lib/api";
import { ThemeToggle } from "@/components/layout/theme-toggle";

type AuthMode = "login" | "register";

export default function LoginPage() {
  const [mode, setMode] = useState<AuthMode>("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [displayName, setDisplayName] = useState("");
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const [returnTo, setReturnTo] = useState("/biblioteca");

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const voltar = params.get("voltar") || "";
    // Só rota interna: nada de redirecionar para fora do Bereia.
    if (voltar.startsWith("/") && !voltar.startsWith("//")) setReturnTo(voltar);
    if (params.get("motivo") === "expirada") {
      setMessage("Sua sessão expirou. Entre de novo para continuar de onde estava.");
    }
  }, []);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setMessage("");
    setBusy(true);
    try {
      const endpoint = mode === "login" ? "/api/v1/auth/login" : "/api/v1/auth/register";
      const payload = mode === "login"
        ? { email, password }
        : { email, password, display_name: displayName };
      const response = await fetch(resolveApiUrl(endpoint), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) {
        const detail = Array.isArray(data.detail)
          ? data.detail[0]?.msg
          : data.detail;
        throw new Error(detail || "Não foi possível concluir o acesso. Confira e-mail e senha e tente de novo.");
      }
      saveSession(data.access_token, data.user);
      if (data.user?.approval_status === "pending") {
        setMessage("Conta criada e aguardando aprovação do administrador. Você já pode ler os estudos publicados; a geração de estudos é liberada depois da aprovação.");
        setBusy(false);
        return;
      }
      if (data.user?.approval_status === "rejected") {
        setMessage("Seu cadastro não foi aprovado pelo administrador. Você pode ler os estudos publicados; para pedir uma nova análise, fale com o administrador.");
        setBusy(false);
        return;
      }
      window.location.replace(returnTo);
    } catch (error) {
      const raw = error instanceof Error ? error.message : "";
      setMessage(/fetch|load failed|network/i.test(raw)
        ? "Não consegui falar com o servidor agora. Confira a conexão e tente de novo; sua senha não foi o problema."
        : raw || "Erro ao conectar com o servidor.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="account-shell">
      <div className="account-theme"><ThemeToggle /></div>
      <section className="account-card">
        <Link className="account-brand" href="/">✦ Bereia · Bíblia em Profundidade</Link>
        <div className="eyebrow">SUA ÁREA DE ESTUDO</div>
        <h1>{mode === "login" ? "Bem-vindo de volta" : "Crie sua conta"}</h1>
        <p className="account-intro">Acesse sua área para acompanhar estudos, anotações e recursos da biblioteca. Contas novas passam pela aprovação do administrador.</p>
        <div className="account-switch" role="tablist" aria-label="Tipo de acesso">
          <button type="button" className={mode === "login" ? "selected" : ""} onClick={() => { setMode("login"); setMessage(""); }}>Entrar</button>
          <button type="button" className={mode === "register" ? "selected" : ""} onClick={() => { setMode("register"); setMessage(""); }}>Criar conta</button>
        </div>
        <form className="account-form" onSubmit={submit}>
          {mode === "register" && <label>Nome completo<input autoComplete="name" required minLength={2} value={displayName} onChange={(event) => setDisplayName(event.target.value)} /></label>}
          <label>E-mail<input type="email" autoComplete="email" required value={email} onChange={(event) => setEmail(event.target.value)} /></label>
          <label>Senha<input type="password" autoComplete={mode === "login" ? "current-password" : "new-password"} required minLength={mode === "register" ? 10 : 1} value={password} onChange={(event) => setPassword(event.target.value)} />{mode === "register" && <small>A senha precisa ter pelo menos 10 caracteres.</small>}</label>
          {message && <div className="account-message" role="alert">{message}</div>}
          <button className="account-submit" type="submit" disabled={busy}>{busy ? "Aguarde…" : mode === "login" ? "Entrar na minha conta" : "Criar minha conta"}</button>
        </form>
        {mode === "login" && <p className="account-footnote">Esqueceu a senha? Fale com o administrador para redefinir o seu acesso.</p>}
        <p className="account-footnote">Novas contas ficam aguardando aprovação do administrador. Depois de aprovadas, recebem o papel definido por ele; gerar estudos com IA exige papel de colaborador ou acima.</p>
        <Link className="account-back" href="/biblioteca">Voltar à biblioteca</Link>
      </section>
    </main>
  );
}
