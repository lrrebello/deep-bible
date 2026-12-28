"use client";

import Link from "next/link";
import { useCallback, useEffect, useMemo, useState } from "react";
import { apiFetch, clearSession, getAccessToken } from "@/lib/api";
import { accessEventLabel, audienceLabel, roleLabel } from "@/lib/account-labels";
import { AppHeader } from "@/components/layout/app-header";

type AdminUser = {
  id: number;
  email: string;
  display_name: string;
  is_active: boolean;
  approval_status?: string;
  created_at: string;
  roles: string[];
  audience_age_group?: string | null;
  last_login_at?: string | null;
};
type AccessLog = {
  id: number; user_id: number; display_name: string; email: string;
  event: string; ip_masked?: string | null; device_summary?: string | null;
  created_at: string;
};
type ResetLink = { url: string; expiresAt: string };
type Role = { slug: string; name: string; description: string | null };
type CurrentUser = { id: number; email: string; display_name: string; roles: string[] };

export default function AdminPage() {
  const [currentUser, setCurrentUser] = useState<CurrentUser | null>(null);
  const [users, setUsers] = useState<AdminUser[]>([]);
  const [roles, setRoles] = useState<Role[]>([]);
  const [selectedRoles, setSelectedRoles] = useState<Record<number, string>>({});
  const [search, setSearch] = useState("");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  // Trava de clique duplo: uma ação por vez em toda a tela.
  const [busyAction, setBusyAction] = useState<string | null>(null);
  const [resetLinks, setResetLinks] = useState<Record<number, ResetLink>>({});
  const [accessLogs, setAccessLogs] = useState<AccessLog[]>([]);
  const [accessEvent, setAccessEvent] = useState("");
  const [accessSearch, setAccessSearch] = useState("");

  const loadData = useCallback(async () => {
    const [meResponse, usersResponse, rolesResponse] = await Promise.all([
      apiFetch("/api/v1/auth/me"),
      apiFetch("/api/v1/admin/users"),
      apiFetch("/api/v1/admin/roles"),
    ]);
    if (meResponse.status === 401 || usersResponse.status === 401) throw new Error("Sua sessão expirou. Entre novamente.");
    const me = await meResponse.json();
    if (!meResponse.ok) throw new Error(me.detail || "Não foi possível validar sua sessão.");
    if (!usersResponse.ok) {
      const data = await usersResponse.json();
      throw new Error(data.detail || "Você não tem permissão para administrar usuários.");
    }
    if (!rolesResponse.ok) throw new Error("Não foi possível carregar os papéis disponíveis.");
    setCurrentUser(me);
    setUsers(await usersResponse.json());
    setRoles(await rolesResponse.json());
    const logsResponse = await apiFetch("/api/v1/admin/access-logs?limit=100");
    if (logsResponse.ok) {
      const logs = await logsResponse.json();
      setAccessLogs(Array.isArray(logs) ? logs : logs.items ?? []);
    }
  }, []);

  useEffect(() => {
    if (!getAccessToken()) {
      window.location.replace("/login");
      return;
    }
    loadData().catch((reason) => setError(reason instanceof Error ? reason.message : "Falha ao carregar a administração.")).finally(() => setLoading(false));
  }, [loadData]);

  const filteredUsers = useMemo(() => {
    // Quem aguarda aprovação aparece só no painel acima — sem repetir aqui.
    const decided = users.filter((user) => user.approval_status !== "pending");
    const term = search.trim().toLocaleLowerCase("pt-BR");
    if (!term) return decided;
    return decided.filter((user) => `${user.display_name} ${user.email}`.toLocaleLowerCase("pt-BR").includes(term));
  }, [users, search]);

  const [approvalRoles, setApprovalRoles] = useState<Record<number, string>>({});
  const pendingUsers = users.filter((user) => user.approval_status === "pending");

  async function decideApproval(userId: number, decision: "approved" | "rejected") {
    if (busyAction) return;
    setBusyAction(`approval-${userId}`);
    setMessage("");
    setError("");
    try {
      const response = await apiFetch(`/api/v1/admin/users/${userId}/approval`, {
        method: "POST",
        body: JSON.stringify({ decision, role_slug: approvalRoles[userId] ?? "reader" }),
      });
      const data = await response.json().catch(() => null);
      if (!response.ok) throw new Error(data?.detail || "Não foi possível registrar a decisão.");
      setMessage(decision === "approved" ? "Cadastro aprovado." : "Cadastro recusado.");
      await loadData();
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Erro ao registrar a decisão.");
    } finally {
      setBusyAction(null);
    }
  }

  async function changeRole(userId: number, roleSlug: string, action: "add" | "remove") {
    if (busyAction) return;
    setBusyAction(`role-${userId}-${action}`);
    setMessage("");
    setError("");
    try {
      const response = action === "add"
        ? await apiFetch(`/api/v1/admin/users/${userId}/roles`, { method: "POST", body: JSON.stringify({ role_slug: roleSlug }) })
        : await apiFetch(`/api/v1/admin/users/${userId}/roles/${encodeURIComponent(roleSlug)}`, { method: "DELETE" });
      const data = response.status === 204 ? null : await response.json().catch(() => null);
      if (!response.ok) throw new Error(data?.detail || "Não foi possível atualizar o papel.");
      setMessage(action === "add" ? "Papel atribuído com sucesso." : "Papel removido com sucesso.");
      await loadData();
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Erro ao atualizar o papel.");
    } finally {
      setBusyAction(null);
    }
  }

  async function generateResetLink(user: AdminUser) {
    if (busyAction) return;
    const confirmed = window.confirm(
      `Gerar um link de redefinição de senha para ${user.display_name}? ` +
      "O link é de uso único, tem prazo, e gerar outro invalida o anterior. " +
      "Entregue o link só à pessoa dona da conta.");
    if (!confirmed) return;
    setBusyAction(`reset-${user.id}`);
    setMessage("");
    setError("");
    try {
      const response = await apiFetch(`/api/v1/admin/users/${user.id}/password-reset-link`, {
        method: "POST",
      });
      const data = await response.json().catch(() => null);
      if (!response.ok) throw new Error(data?.detail || "Não foi possível gerar o link.");
      const url = `${window.location.origin}${data.reset_path}`;
      setResetLinks((previous) => ({
        ...previous,
        [user.id]: { url, expiresAt: data.expires_at },
      }));
      setMessage(`Link gerado para ${user.display_name}. Copie e entregue só a essa pessoa.`);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Erro ao gerar o link.");
    } finally {
      setBusyAction(null);
    }
  }

  async function copyResetLink(userId: number) {
    const link = resetLinks[userId];
    if (!link) return;
    try {
      await navigator.clipboard.writeText(link.url);
      setMessage("Link copiado.");
      setError("");
    } catch {
      setError("Não consegui copiar automaticamente. Toque no campo do link, selecione tudo e copie.");
    }
  }

  async function filterAccessLogs(event: string, search: string) {
    setAccessEvent(event);
    setAccessSearch(search);
    const params = new URLSearchParams({ limit: "100" });
    if (event) params.set("event", event);
    if (search.trim()) params.set("search", search.trim());
    try {
      const response = await apiFetch(`/api/v1/admin/access-logs?${params.toString()}`);
      if (!response.ok) throw new Error("Não foi possível carregar o log de acesso.");
      const logs = await response.json();
      setAccessLogs(Array.isArray(logs) ? logs : logs.items ?? []);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Erro ao carregar o log de acesso.");
    }
  }

  function signOut() {
    clearSession();
    window.location.href = "/login";
  }

  return (
    <main className="admin-shell">
      <AppHeader />
      <section className="admin-heading">
        <div className="eyebrow">PAINEL RESTRITO</div>
        <h1>Administração de usuários</h1>
        <p>Gerencie os papéis e acompanhe quem tem acesso às funções da plataforma.</p>
        {currentUser && <small>Conectado como {currentUser.display_name} · {currentUser.roles.map(roleLabel).join(", ")}</small>}
        <p><Link className="header-link" href="/perfil">Meu perfil</Link></p>
      </section>
      {message && <div className="admin-alert success">{message}</div>}
      {error && <div className="admin-alert" role="alert">{error}</div>}
      {loading ? <div className="loading">Carregando painel…</div> : !error || users.length > 0 ? (
        <>
        <section className="admin-panel">
          <div className="admin-panel-head"><div><h2>Aguardando aprovação</h2><p>{pendingUsers.length} cadastro(s) novo(s). Sem aprovação, a conta já lê os estudos completos e baixa arquivos, mas não gera nada com IA.</p></div></div>
          <div className="admin-user-list">
            {pendingUsers.map((user) => (
              <article className="admin-user" key={user.id}>
                <div className="admin-user-main"><div className="admin-avatar">{user.display_name.trim().charAt(0).toLocaleUpperCase("pt-BR")}</div><div><h3>{user.display_name}</h3><p>{user.email}</p><small>Cadastro em {new Date(user.created_at).toLocaleDateString("pt-BR")}</small></div></div>
                <div className="admin-role-actions"><label htmlFor={`approval-role-${user.id}`}>Papel ao aprovar</label><div><select id={`approval-role-${user.id}`} value={approvalRoles[user.id] ?? "reader"} onChange={(event) => setApprovalRoles((previous) => ({ ...previous, [user.id]: event.target.value }))}>{roles.filter((role) => role.slug !== "superadmin" || currentUser?.roles.includes("superadmin")).map((role) => <option value={role.slug} key={role.slug}>{roleLabel(role.slug)}</option>)}</select><button type="button" disabled={busyAction !== null} onClick={() => decideApproval(user.id, "approved")}>{busyAction === `approval-${user.id}` ? "Aguarde…" : "Aprovar"}</button><button type="button" disabled={busyAction !== null} onClick={() => { if (window.confirm(`Recusar o cadastro de ${user.display_name}?`)) decideApproval(user.id, "rejected"); }}>Recusar</button></div></div>
              </article>
            ))}
            {pendingUsers.length === 0 && <p className="admin-empty">Nenhum cadastro aguardando aprovação.</p>}
          </div>
        </section>
        <section className="admin-panel">
          <div className="admin-panel-head"><div><h2>Contas cadastradas</h2><p>{filteredUsers.length} conta(s) decidida(s) — quem aguarda aprovação fica só no painel acima</p></div><input aria-label="Buscar usuário" placeholder="Buscar por nome ou e-mail" value={search} onChange={(event) => setSearch(event.target.value)} /></div>
          <div className="admin-user-list">
            {filteredUsers.map((user) => (
              <article className="admin-user" key={user.id}>
                <div className="admin-user-main"><div className="admin-avatar">{user.display_name.trim().charAt(0).toLocaleUpperCase("pt-BR")}</div><div><h3>{user.display_name}</h3><p>{user.email}</p><small>Conta #{user.id} · cadastro em {new Date(user.created_at).toLocaleDateString("pt-BR")}{user.last_login_at ? ` · último acesso em ${new Date(user.last_login_at).toLocaleString("pt-BR")}` : " · ainda não entrou"}</small></div></div>
                <div className="admin-user-meta"><span className={user.is_active ? "status-active" : "status-inactive"}>{!user.is_active ? "Desativada" : user.approval_status === "pending" ? "Aguardando aprovação" : user.approval_status === "rejected" ? "Recusada" : "Ativa"}</span><div className="role-chips">{user.roles.map((role) => <span className="role-chip" key={role}>{roleLabel(role)}</span>)}</div><small>{audienceLabel(user.audience_age_group)}</small></div>
                <div className="admin-role-actions"><label htmlFor={`role-${user.id}`}>Adicionar papel</label><div><select id={`role-${user.id}`} value={selectedRoles[user.id] ?? ""} onChange={(event) => setSelectedRoles((previous) => ({ ...previous, [user.id]: event.target.value }))}><option value="">Selecione…</option>{roles.filter((role) => !user.roles.includes(role.slug) && (role.slug !== "superadmin" || currentUser?.roles.includes("superadmin"))).map((role) => <option value={role.slug} key={role.slug}>{roleLabel(role.slug)}</option>)}</select><button type="button" disabled={!selectedRoles[user.id] || busyAction !== null} onClick={() => changeRole(user.id, selectedRoles[user.id], "add")}>{busyAction === `role-${user.id}-add` ? "Aguarde…" : "Atribuir"}</button></div></div>
                {user.roles.length > 0 && <div className="admin-revoke-actions"><span>Remover papel:</span>{user.roles.filter((role) => role !== "user").map((role) => <button type="button" key={role} disabled={busyAction !== null} onClick={() => { if (window.confirm(`Remover o papel ${roleLabel(role)} de ${user.display_name}?`)) changeRole(user.id, role, "remove"); }}>− {roleLabel(role)}</button>)}</div>}
                <div className="account-reset-actions">
                  <button type="button" className="account-text-button" style={{ margin: 0, justifySelf: "start" }}
                    disabled={busyAction !== null || !user.is_active} onClick={() => generateResetLink(user)}>
                    {busyAction === `reset-${user.id}` ? "Gerando link…" : resetLinks[user.id] ? "Gerar novo link de senha…" : "Redefinir senha…"}
                  </button>
                  {resetLinks[user.id] && (
                    <div className="account-reset-result">
                      <input readOnly value={resetLinks[user.id].url} aria-label={`Link de redefinição para ${user.display_name}`}
                        onFocus={(event) => event.target.select()} />
                      <button type="button" className="account-text-button" style={{ margin: 0 }} onClick={() => copyResetLink(user.id)}>Copiar link</button>
                      <small>
                        Uso único, válido até {new Date(resetLinks[user.id].expiresAt).toLocaleString("pt-BR")}.
                        Entregue só a {user.display_name}; gerar outro link invalida este.
                      </small>
                    </div>
                  )}
                </div>
              </article>
            ))}
            {filteredUsers.length === 0 && <p className="admin-empty">Nenhum usuário encontrado.</p>}
          </div>
        </section>
        <section className="admin-panel">
          <div className="admin-panel-head"><div><h2>Log de acesso</h2><p>Quem entrou, tentou entrar ou redefiniu a senha nos últimos 180 dias. Por privacidade, o IP vai mascarado, o aparelho é só um resumo e nada de senha, token ou data de nascimento aparece aqui.</p></div></div>
          <div className="access-log-filters">
            <label>Evento
              <select value={accessEvent} onChange={(event) => filterAccessLogs(event.target.value, accessSearch)}>
                <option value="">Todos</option>
                <option value="login_success">Entrou</option>
                <option value="login_failed">Tentativa recusada</option>
                <option value="registered">Conta criada</option>
                <option value="password_reset_completed">Senha redefinida</option>
              </select>
            </label>
            <label>Buscar pessoa
              <input aria-label="Buscar no log de acesso" placeholder="Nome ou e-mail" value={accessSearch}
                onChange={(event) => setAccessSearch(event.target.value)}
                onKeyDown={(event) => { if (event.key === "Enter") filterAccessLogs(accessEvent, accessSearch); }} />
            </label>
            <button type="button" onClick={() => filterAccessLogs(accessEvent, accessSearch)}>Buscar</button>
          </div>
          <div className="access-log-list">
            {accessLogs.map((log) => (
              <article className="access-log-item" key={log.id}>
                <div><strong>{accessEventLabel(log.event)}</strong><span>{log.display_name} · {log.email}</span></div>
                <small>{new Date(log.created_at).toLocaleString("pt-BR")}{log.device_summary ? ` · ${log.device_summary}` : ""}{log.ip_masked ? ` · IP ${log.ip_masked}` : ""}</small>
              </article>
            ))}
            {accessLogs.length === 0 && <p className="admin-empty">Nenhum acesso registrado nesse filtro ainda. O registro começa a partir da atualização do sistema.</p>}
          </div>
        </section>
        </>
      ) : null}
      <p className="admin-note">As permissões são verificadas pelo backend. Esta tela não concede acesso por conta própria; cada alteração é validada pelo servidor. O primeiro administrador geral continua sendo criado pelo procedimento local documentado no README.</p>
    </main>
  );
}
