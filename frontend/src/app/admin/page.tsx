"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import { apiFetch, clearSession, getAccessToken } from "@/lib/api";
import { AppHeader } from "@/components/layout/app-header";

type AdminUser = {
  id: number;
  email: string;
  display_name: string;
  is_active: boolean;
  approval_status?: string;
  created_at: string;
  roles: string[];
};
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
  }, []);

  useEffect(() => {
    if (!getAccessToken()) {
      window.location.replace("/login");
      return;
    }
    loadData().catch((reason) => setError(reason instanceof Error ? reason.message : "Falha ao carregar a administração.")).finally(() => setLoading(false));
  }, [loadData]);

  const filteredUsers = useMemo(() => {
    const term = search.trim().toLocaleLowerCase("pt-BR");
    if (!term) return users;
    return users.filter((user) => `${user.display_name} ${user.email}`.toLocaleLowerCase("pt-BR").includes(term));
  }, [users, search]);

  const [approvalRoles, setApprovalRoles] = useState<Record<number, string>>({});
  const pendingUsers = users.filter((user) => user.approval_status === "pending");

  async function decideApproval(userId: number, decision: "approved" | "rejected") {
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
    }
  }

  async function changeRole(userId: number, roleSlug: string, action: "add" | "remove") {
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
        {currentUser && <small>Conectado como {currentUser.display_name} · {currentUser.roles.join(", ")}</small>}
      </section>
      {message && <div className="admin-alert success">{message}</div>}
      {error && <div className="admin-alert" role="alert">{error}</div>}
      {loading ? <div className="loading">Carregando painel…</div> : !error || users.length > 0 ? (
        <>
        <section className="admin-panel">
          <div className="admin-panel-head"><div><h2>Aguardando aprovação</h2><p>{pendingUsers.length} cadastro(s) novo(s). Sem aprovação, a conta só lê os estudos publicados e não gera nada com IA.</p></div></div>
          <div className="admin-user-list">
            {pendingUsers.map((user) => (
              <article className="admin-user" key={user.id}>
                <div className="admin-user-main"><div className="admin-avatar">{user.display_name.trim().charAt(0).toLocaleUpperCase("pt-BR")}</div><div><h3>{user.display_name}</h3><p>{user.email}</p><small>Cadastro em {new Date(user.created_at).toLocaleDateString("pt-BR")}</small></div></div>
                <div className="admin-role-actions"><label htmlFor={`approval-role-${user.id}`}>Papel ao aprovar</label><div><select id={`approval-role-${user.id}`} value={approvalRoles[user.id] ?? "reader"} onChange={(event) => setApprovalRoles((previous) => ({ ...previous, [user.id]: event.target.value }))}>{roles.filter((role) => role.slug !== "superadmin" || currentUser?.roles.includes("superadmin")).map((role) => <option value={role.slug} key={role.slug}>{role.name}{role.slug === "reader" ? " (sem geração)" : role.slug === "contributor" ? " (pode gerar)" : ""}</option>)}</select><button type="button" onClick={() => decideApproval(user.id, "approved")}>Aprovar</button><button type="button" onClick={() => { if (window.confirm(`Recusar o cadastro de ${user.display_name}?`)) decideApproval(user.id, "rejected"); }}>Recusar</button></div></div>
              </article>
            ))}
            {pendingUsers.length === 0 && <p className="admin-empty">Nenhum cadastro aguardando aprovação.</p>}
          </div>
        </section>
        <section className="admin-panel">
          <div className="admin-panel-head"><div><h2>Contas cadastradas</h2><p>{users.length} usuário(s) no sistema</p></div><input aria-label="Buscar usuário" placeholder="Buscar por nome ou e-mail" value={search} onChange={(event) => setSearch(event.target.value)} /></div>
          <div className="admin-user-list">
            {filteredUsers.map((user) => (
              <article className="admin-user" key={user.id}>
                <div className="admin-user-main"><div className="admin-avatar">{user.display_name.trim().charAt(0).toLocaleUpperCase("pt-BR")}</div><div><h3>{user.display_name}</h3><p>{user.email}</p><small>Conta #{user.id} · {new Date(user.created_at).toLocaleDateString("pt-BR")}</small></div></div>
                <div className="admin-user-meta"><span className={user.is_active ? "status-active" : "status-inactive"}>{!user.is_active ? "Desativada" : user.approval_status === "pending" ? "Aguardando aprovação" : user.approval_status === "rejected" ? "Recusada" : "Ativa"}</span><div className="role-chips">{user.roles.map((role) => <span className="role-chip" key={role}>{role}</span>)}</div></div>
                <div className="admin-role-actions"><label htmlFor={`role-${user.id}`}>Adicionar papel</label><div><select id={`role-${user.id}`} value={selectedRoles[user.id] ?? ""} onChange={(event) => setSelectedRoles((previous) => ({ ...previous, [user.id]: event.target.value }))}><option value="">Selecione…</option>{roles.filter((role) => !user.roles.includes(role.slug) && (role.slug !== "superadmin" || currentUser?.roles.includes("superadmin"))).map((role) => <option value={role.slug} key={role.slug}>{role.name}</option>)}</select><button type="button" disabled={!selectedRoles[user.id]} onClick={() => changeRole(user.id, selectedRoles[user.id], "add")}>Atribuir</button></div></div>
                {user.roles.length > 0 && <div className="admin-revoke-actions"><span>Remover papel:</span>{user.roles.filter((role) => role !== "user").map((role) => <button type="button" key={role} onClick={() => { if (window.confirm(`Remover o papel ${role} de ${user.display_name}?`)) changeRole(user.id, role, "remove"); }}>− {role}</button>)}</div>}
              </article>
            ))}
            {filteredUsers.length === 0 && <p className="admin-empty">Nenhum usuário encontrado.</p>}
          </div>
        </section>
        </>
      ) : null}
      <p className="admin-note">As permissões são verificadas pelo backend. Esta tela não concede acesso por conta própria; cada alteração é validada pelo servidor. O primeiro administrador geral continua sendo criado pelo procedimento local documentado no README.</p>
    </main>
  );
}
