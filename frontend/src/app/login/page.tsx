"use client";

import Link from "next/link";
import { FormEvent, useEffect, useState } from "react";
import { getAccessToken, resolveApiUrl, saveSession } from "@/lib/api";
import { ThemeToggle } from "@/components/layout/theme-toggle";

type AuthMode = "login" | "register" | "forgot";

function localToday(): string {
  const now = new Date();
  const pad = (value: number) => String(value).padStart(2, "0");
  return `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`;
}

const BIRTH_DATE_PURPOSE =
  "Opcional. Serve só para a biblioteca já abrir na sua faixa (infantil até 11 anos, jovem de 12 a 18 anos, adulto a partir de 19). Não impede ver as outras faixas, e você pode apagar depois no seu perfil.";

export default function LoginPage() {
  const [mode, setMode] = useState<AuthMode>("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [displayName, setDisplayName] = useState("");
  const [dateOfBirth, setDateOfBirth] = useState("");
  const [message, setMessage] = useState("");
  const [messageOk, setMessageOk] = useState(false);
  const [busy, setBusy] = useState(false);
  const [returnTo, setReturnTo] = useState("/biblioteca");
  const [hasSession, setHasSession] = useState(false);
  // Já conectado: atalho em vez de formulário (o formulário só volta se a
  // pessoa pedir entrar com outra conta, ou se a sessão expirou).
  const [showForm, setShowForm] = useState(false);

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const voltar = params.get("voltar") || "";
    // Só rota interna: nada de redirecionar para fora do Bereia.
    if (voltar.startsWith("/") && !voltar.startsWith("//")) setReturnTo(voltar);
    if (params.get("modo") === "cadastro") setMode("register");
    if (params.get("motivo") === "expirada" || params.get("senha") === "redefinida") setShowForm(true);
    if (params.get("motivo") === "expirada") {
      setMessage("Sua sessão expirou. Entre de novo para continuar de onde estava.");
    }
    if (params.get("senha") === "redefinida") {
      setMessageOk(true);
      setMessage("Senha redefinida. Entre com a nova senha.");
    }
    setHasSession(Boolean(getAccessToken()));
  }, []);

  function switchMode(next: AuthMode) {
    if (busy) return;
    setMode(next);
    setMessage("");
    setMessageOk(false);
  }

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (busy) return;
    setMessage("");
    setMessageOk(false);
    if (mode === "register" && dateOfBirth && dateOfBirth > localToday()) {
      setMessage("A data de nascimento não pode estar no futuro. Confira ou deixe o campo vazio.");
      return;
    }
    setBusy(true);
    try {
      const endpoint = mode === "login"
        ? "/api/v1/auth/login"
        : mode === "register"
          ? "/api/v1/auth/register"
          : "/api/v1/auth/forgot-password";
      const payload = mode === "login"
        ? { email, password }
        : mode === "register"
          ? { email, password, display_name: displayName, ...(dateOfBirth ? { date_of_birth: dateOfBirth } : {}) }
          : { email };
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
      if (mode === "forgot") {
        // Resposta neutra do servidor: não diz se o e-mail tem conta.
        setMessageOk(true);
        setMessage(data.message || "Se houver uma conta com esse e-mail, você receberá as instruções para redefinir a senha.");
        return;
      }
      // Não guarda a data de nascimento no aparelho; ela fica só no servidor
      // e no /me quando a própria pessoa abre o perfil/biblioteca.
      const { date_of_birth: _omitBirthDate, ...storedUser } = data.user ?? {};
      saveSession(data.access_token, storedUser);
      // Conta pendente já lê o estudo completo e baixa arquivos:
      // volta direto para onde a pessoa estava. Aprovação é só para
      // gerar estudos novos e usar a área interna.
      if (data.user?.approval_status === "rejected") {
        setMessage("Seu cadastro não foi aprovado pelo administrador. Você pode ver o infográfico e as abas dos estudos publicados; para pedir uma nova análise, fale com o administrador.");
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

  const alreadyLoggedIn = hasSession && !showForm;
  const heading = alreadyLoggedIn
    ? "Você já está conectado"
    : mode === "login"
    ? "Bem-vindo de volta"
    : mode === "register"
      ? "Crie sua conta"
      : "Recuperar a senha";
  const intro = alreadyLoggedIn
    ? "Sua sessão neste aparelho continua ativa. É só seguir para onde queria ir — ou entrar com outra conta, se for o caso."
    : mode === "forgot"
    ? "Informe o e-mail da conta. Se houver uma conta com ele, enviaremos as instruções para criar uma nova senha. O administrador também pode gerar um link para você."
    : mode === "register"
      ? "Conta gratuita: com ela você lê os estudos completos, lê a passagem dentro do estudo e baixa imagens e PDFs. Gerar estudos novos passa pela aprovação do administrador."
      : "Acesse sua área para ler os estudos completos, baixar imagens e PDFs e acompanhar seus estudos.";

  return (
    <main className="account-shell">
      <div className="account-theme"><ThemeToggle /></div>
      <section className="account-card">
        <Link className="account-brand" href="/">✦ Bereia · Bíblia em Profundidade</Link>
        <div className="eyebrow">SUA ÁREA DE ESTUDO</div>
        <h1>{heading}</h1>
        <p className="account-intro">{intro}</p>
        {alreadyLoggedIn ? (
          <>
            <Link className="account-submit" href={returnTo} style={{ display: "block", textAlign: "center", textDecoration: "none" }}>
              Continuar
            </Link>
            <Link className="account-back" href="/perfil">Meu perfil</Link>
            <button type="button" className="account-text-button" onClick={() => setShowForm(true)}>
              Entrar com outra conta
            </button>
          </>
        ) : (
        <>
        {mode !== "forgot" && (
          <div className="account-switch" role="tablist" aria-label="Tipo de acesso">
            <button type="button" className={mode === "login" ? "selected" : ""} disabled={busy} onClick={() => switchMode("login")}>Entrar</button>
            <button type="button" className={mode === "register" ? "selected" : ""} disabled={busy} onClick={() => switchMode("register")}>Criar conta</button>
          </div>
        )}
        <form className="account-form" onSubmit={submit}>
          {mode === "register" && <label>Nome completo<input autoComplete="name" required minLength={2} value={displayName} onChange={(event) => setDisplayName(event.target.value)} /></label>}
          <label>E-mail<input type="email" autoComplete="email" required value={email} onChange={(event) => setEmail(event.target.value)} /></label>
          {mode !== "forgot" && <label>Senha<input type="password" autoComplete={mode === "login" ? "current-password" : "new-password"} required minLength={mode === "register" ? 10 : 1} value={password} onChange={(event) => setPassword(event.target.value)} />{mode === "register" && <small>A senha precisa ter pelo menos 10 caracteres.</small>}</label>}
          {mode === "register" && (
            <label>Data de nascimento (opcional)
              <input type="date" autoComplete="bday" value={dateOfBirth} onChange={(event) => setDateOfBirth(event.target.value)} />
              <small>{BIRTH_DATE_PURPOSE}</small>
            </label>
          )}
          {message && <div className={messageOk ? "account-message is-success" : "account-message"} role="alert">{message}</div>}
          <button className="account-submit" type="submit" disabled={busy}>
            {busy ? "Aguarde…" : mode === "login" ? "Entrar na minha conta" : mode === "register" ? "Criar minha conta" : "Enviar instruções"}
          </button>
        </form>
        {mode === "login" && (
          <button type="button" className="account-text-button" disabled={busy} onClick={() => switchMode("forgot")}>
            Esqueci minha senha
          </button>
        )}
        {mode === "forgot" && (
          <button type="button" className="account-text-button" disabled={busy} onClick={() => switchMode("login")}>
            Voltar para entrar
          </button>
        )}
        </>
        )}
        <Link className="account-back" href="/biblioteca">Voltar à biblioteca</Link>
      </section>
    </main>
  );
}
