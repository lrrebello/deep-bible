"use client";

import Link from "next/link";
import { FormEvent, useEffect, useState } from "react";
import { apiFetch, clearSession, getAccessToken, saveSession } from "@/lib/api";
import { accessEventLabel, approvalLabel, audienceLabel, roleLabel } from "@/lib/account-labels";
import { ThemeToggle } from "@/components/layout/theme-toggle";

function localToday(): string {
  const now = new Date();
  const pad = (value: number) => String(value).padStart(2, "0");
  return `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`;
}

type Profile = {
  id: number;
  email: string;
  display_name: string;
  approval_status?: string;
  roles: string[];
  date_of_birth?: string | null;
  audience_age_group?: string | null;
};

type AccessLog = {
  event: string;
  ip_masked?: string | null;
  device_summary?: string | null;
  created_at: string;
};

export default function PerfilPage() {
  const [profile, setProfile] = useState<Profile | null>(null);
  const [displayName, setDisplayName] = useState("");
  const [dateOfBirth, setDateOfBirth] = useState("");
  const [message, setMessage] = useState("");
  const [messageOk, setMessageOk] = useState(false);
  const [busy, setBusy] = useState(false);
  const [loading, setLoading] = useState(true);
  const [accessLogs, setAccessLogs] = useState<AccessLog[]>([]);

  useEffect(() => {
    if (!getAccessToken()) {
      window.location.replace("/login?voltar=%2Fperfil");
      return;
    }
    apiFetch("/api/v1/auth/me")
      .then(async (response) => {
        const data = await response.json().catch(() => ({}));
        if (response.status === 401) {
          clearSession();
          window.location.replace("/login?voltar=%2Fperfil&motivo=expirada");
          return;
        }
        if (!response.ok) throw new Error(data.detail || "Não foi possível carregar seu perfil.");
        setProfile(data);
        setDisplayName(data.display_name || "");
        setDateOfBirth(data.date_of_birth || "");
        apiFetch("/api/v1/auth/me/access-logs")
          .then(async (logsResponse) => {
            if (logsResponse.ok) setAccessLogs(await logsResponse.json());
          })
          .catch(() => {});
      })
      .catch((error) => {
        const raw = error instanceof Error ? error.message : "";
        setMessage(/fetch|load failed|network/i.test(raw)
          ? "Não consegui falar com o servidor agora. Confira a conexão e recarregue a página."
          : raw || "Erro ao carregar o perfil.");
      })
      .finally(() => setLoading(false));
  }, []);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (busy || !profile) return;
    setMessage("");
    setMessageOk(false);
    if (dateOfBirth && dateOfBirth > localToday()) {
      setMessage("A data de nascimento não pode estar no futuro. Confira ou deixe o campo vazio.");
      return;
    }
    setBusy(true);
    try {
      const response = await apiFetch("/api/v1/auth/me", {
        method: "PATCH",
        body: JSON.stringify({
          display_name: displayName.trim(),
          date_of_birth: dateOfBirth || null,
        }),
      });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) {
        const detail = Array.isArray(data.detail) ? data.detail[0]?.msg : data.detail;
        throw new Error(detail || "Não foi possível salvar seu perfil.");
      }
      setProfile(data);
      setDisplayName(data.display_name || "");
      setDateOfBirth(data.date_of_birth || "");
      const token = getAccessToken();
      if (token) {
        const { date_of_birth: _omitBirthDate, ...storedUser } = data;
        saveSession(token, storedUser);
      }
      setMessageOk(true);
      setMessage("Perfil salvo.");
    } catch (error) {
      const raw = error instanceof Error ? error.message : "";
      setMessage(/fetch|load failed|network/i.test(raw)
        ? "Não consegui falar com o servidor agora. Confira a conexão e tente de novo."
        : raw || "Erro ao salvar o perfil.");
    } finally {
      setBusy(false);
    }
  }

  function signOut() {
    clearSession();
    window.location.href = "/login";
  }

  return (
    <main className="account-shell">
      <div className="account-theme"><ThemeToggle /></div>
      <section className="account-card">
        <Link className="account-brand" href="/">✦ Bereia · Bíblia em Profundidade</Link>
        <div className="eyebrow">SUA CONTA</div>
        <h1>Meu perfil</h1>
        {loading ? (
          <p className="account-intro">Carregando seu perfil…</p>
        ) : profile ? (
          <>
            <p className="account-intro">{profile.email} · {approvalLabel(profile.approval_status)}</p>
            <div className="account-detail-list">
              <span>Papéis: {profile.roles.length ? profile.roles.map(roleLabel).join(", ") : "nenhum ainda"}</span>
              <span>Faixa da biblioteca: {audienceLabel(profile.audience_age_group)}</span>
            </div>
            <form className="account-form" onSubmit={submit}>
              <label>Nome
                <input autoComplete="name" required minLength={2} value={displayName}
                  onChange={(event) => setDisplayName(event.target.value)} />
              </label>
              <label>Data de nascimento (opcional)
                <input type="date" autoComplete="bday" value={dateOfBirth}
                  onChange={(event) => setDateOfBirth(event.target.value)} />
                <small>
                  Serve só para a biblioteca já abrir na sua faixa (infantil até 11 anos,
                  jovem de 12 a 18 anos, adulto a partir de 19). Não impede ver as outras
                  faixas. Para apagar, deixe o campo vazio e salve.
                </small>
              </label>
              {message && <div className={messageOk ? "account-message is-success" : "account-message"} role="alert">{message}</div>}
              <button className="account-submit" type="submit"
                disabled={busy || (displayName.trim() === (profile.display_name || "") && dateOfBirth === (profile.date_of_birth || ""))}>
                {busy ? "Salvando…" : "Salvar perfil"}
              </button>
            </form>
            <section className="profile-access-logs" aria-label="Acessos recentes da sua conta">
              <h2>Acessos recentes da sua conta</h2>
              <p>Só você e a administração veem isto. Guardamos por até 180 dias, com IP mascarado e aparelho resumido — sem senha nem localização precisa.</p>
              {accessLogs.length ? (
                <ul>
                  {accessLogs.map((log, index) => (
                    <li key={`${log.created_at}-${index}`}>
                      <strong>{accessEventLabel(log.event)}</strong>
                      <span>{new Date(log.created_at).toLocaleString("pt-BR")}{log.device_summary ? ` · ${log.device_summary}` : ""}{log.ip_masked ? ` · IP ${log.ip_masked}` : ""}</span>
                    </li>
                  ))}
                </ul>
              ) : <p>Nenhum acesso registrado ainda. O registro começa a partir da atualização do sistema.</p>}
            </section>
            <p className="account-footnote">
              Esqueceu a senha? Saia e use “Esqueci minha senha” na tela de entrada,
              ou peça um link ao administrador.
            </p>
            {profile.roles.includes("superadmin") && (
              <Link className="account-back" href="/admin">Administração de usuários</Link>
            )}
            <button type="button" className="account-text-button" onClick={signOut}>Sair da conta</button>
          </>
        ) : (
          message && <div className="account-message" role="alert">{message}</div>
        )}
        <Link className="account-back" href="/biblioteca">Voltar à biblioteca</Link>
      </section>
    </main>
  );
}
