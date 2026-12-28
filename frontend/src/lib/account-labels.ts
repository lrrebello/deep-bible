/** Nomes legíveis de papéis e faixas (nunca mostrar o slug cru). */

export const ROLE_LABELS: Record<string, string> = {
  user: "Usuário",
  reader: "Leitor",
  contributor: "Colaborador",
  reviewer: "Revisor",
  editor_admin: "Administrador editorial",
  superadmin: "Administrador geral",
};

export function roleLabel(slug: string): string {
  return ROLE_LABELS[slug] ?? slug.replace(/_/g, " ");
}

export const AUDIENCE_LABELS: Record<string, string> = {
  child: "Infantil (até 11 anos)",
  youth: "Jovem (12 a 18 anos)",
  adult: "Adulto (a partir de 19 anos)",
};

export function audienceLabel(audience: string | null | undefined): string {
  if (!audience) return "Sem faixa definida";
  return AUDIENCE_LABELS[audience] ?? audience;
}

export function approvalLabel(status: string | null | undefined): string {
  if (status === "pending") return "Aguardando aprovação";
  if (status === "rejected") return "Recusada";
  return "Aprovada";
}

export const ACCESS_EVENT_LABELS: Record<string, string> = {
  registered: "Conta criada",
  login_success: "Entrou",
  login_failed: "Tentativa recusada",
  password_reset_completed: "Senha redefinida",
};

export function accessEventLabel(event: string): string {
  return ACCESS_EVENT_LABELS[event] ?? event.replace(/_/g, " ");
}
