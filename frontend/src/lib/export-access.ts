// Exportação para o Ecclesia/PDF da história é trabalho administrativo:
// só editor_admin/superadmin veem a seção no estudo publicado. Leitor,
// colaborador, revisor e visitante leem e compartilham, sem exportar.
export const EXPORT_ROLES = ["editor_admin", "superadmin"];

export function canExportStudy(user: unknown): boolean {
  if (!user || typeof user !== "object") return false;
  const record = user as Record<string, unknown>;
  if (record.approval_status && record.approval_status !== "approved") return false;
  const roles = Array.isArray(record.roles) ? record.roles : [];
  return roles.some((role) => typeof role === "string" && EXPORT_ROLES.includes(role));
}
