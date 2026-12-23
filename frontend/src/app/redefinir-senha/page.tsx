"use client";

import Link from "next/link";
import { FormEvent, useEffect, useState } from "react";
import { clearSession, resolveApiUrl } from "@/lib/api";
import { ThemeToggle } from "@/components/layout/theme-toggle";

export default function RedefinirSenhaPage() {
  const [token, setToken] = useState("");
  const [ready, setReady] = useState(false);
  const [password, setPassword] = useState("");
  const [confirmation, setConfirmation] = useState("");
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const [done, setDone] = useState(false);

  useEffect(() => {
    const fromHash = new URLSearchParams(window.location.hash.replace(/^#/, ""));
    const fromQuery = new URLSearchParams(window.location.search);
    setToken(fromHash.get("token") || fromQuery.get("token") || "");
    setReady(true);
    // Tira o token da barra de endereço/histórico assim que a página abre:
    // ele continua só na memória desta aba até ser usado uma única vez.
    if (fromHash.has("token") || fromQuery.has("token")) {
      window.history.replaceState(null, "", window.location.pathname);
    }
  }, []);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (busy || done) return;
    setMessage("");
    if (password !== confirmation) {
      setMessage("As duas senhas não são iguais. Confira e tente de novo.");
      return;
    }
    setBusy(true);
    try {
      const response = await fetch(resolveApiUrl("/api/v1/auth/reset-password"), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ token, new_password: password }),
      });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) {
        const detail = Array.isArray(data.detail) ? data.detail[0]?.msg : data.detail;
        throw new Error(detail || "Não foi possível redefinir a senha. Peça um novo link e tente de novo.");
      }
      setDone(true);
      setToken("");
      setPassword("");
      setConfirmation("");
      // Sessões antigas foram encerradas no servidor; limpa a deste aparelho.
      clearSession();
      window.location.replace("/login?senha=redefinida");
    } catch (error) {
      const raw = error instanceof Error ? error.message : "";
      setMessage(/fetch|load failed|network/i.test(raw)
        ? "Não consegui falar com o servidor agora. Confira a conexão e tente de novo; o link continua válido até o prazo dele."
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
        <h1>Criar uma nova senha</h1>
        <p className="account-intro">
          Este link é de uso único e tem prazo. Ao confirmar, as sessões
          antigas da conta são encerradas e você entra com a nova senha.
        </p>
        {ready && !token ? (
          <>
            <div className="account-message" role="alert">
              Este link está incompleto, já foi usado ou expirou. Peça um novo
              na tela de entrada ou fale com o administrador.
            </div>
            <Link className="account-back" href="/login">Ir para a tela de entrada</Link>
          </>
        ) : (
          <form className="account-form" onSubmit={submit}>
            <label>Nova senha
              <input type="password" autoComplete="new-password" required minLength={10}
                value={password} onChange={(event) => setPassword(event.target.value)} />
              <small>A senha precisa ter pelo menos 10 caracteres.</small>
            </label>
            <label>Repita a nova senha
              <input type="password" autoComplete="new-password" required minLength={10}
                value={confirmation} onChange={(event) => setConfirmation(event.target.value)} />
            </label>
            {message && <div className="account-message" role="alert">{message}</div>}
            <button className="account-submit" type="submit" disabled={busy || done || !ready}>
              {busy ? "Aguarde…" : "Redefinir minha senha"}
            </button>
          </form>
        )}
        <Link className="account-back" href="/biblioteca">Voltar à biblioteca</Link>
      </section>
    </main>
  );
}
