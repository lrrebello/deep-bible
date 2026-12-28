// Quem pode gerar estudo, a partir do /me — para a tela de novo estudo
// explicar a trava logo no início, em vez de a pessoa montar tudo e só
// descobrir no fim (auditoria de usabilidade, 2026-12-23).
// Regras do backend: cadastro pendente/recusado só lê o publicado;
// papel Leitor (reader) não gera; Colaborador (contributor) e acima
// geram (permissão studies.request_generation). "user" é papel legado
// que também tem a permissão. Isto é só apresentação: o backend
// continua validando cada geração.
export type GenerationAccessState =
  | "allowed" | "pending" | "rejected" | "reader" | "no-role" | "unknown";

export type GenerationAccess = {
  state: GenerationAccessState;
  canGenerate: boolean;
  title: string;
  explanation: string;
};

const GENERATING_ROLES = ["contributor", "reviewer", "editor_admin", "superadmin", "user"];

function permissionSlugs(user: Record<string, unknown>): string[] | null {
  const raw = user.permissions;
  if (!Array.isArray(raw) || raw.length === 0) return null;
  const slugs = raw
    .map((item) => (typeof item === "string" ? item : (item as { slug?: unknown })?.slug))
    .filter((slug): slug is string => typeof slug === "string");
  return slugs.length ? slugs : null;
}

export function generationAccessFromUser(user: unknown): GenerationAccess {
  if (!user || typeof user !== "object") {
    return { state: "unknown", canGenerate: true, title: "", explanation: "" };
  }
  const record = user as Record<string, unknown>;
  const approval = typeof record.approval_status === "string"
    ? record.approval_status.toLowerCase() : "";
  if (approval === "pending") {
    return {
      state: "pending", canGenerate: false,
      title: "Sua conta está aguardando aprovação",
      explanation: "Enquanto o administrador não aprova o cadastro, você já pode ler os estudos completos e baixar imagens e PDFs, mas ainda não pode gerar estudos novos. Não precisa montar nada aqui por enquanto — quando a conta for aprovada com papel de colaborador, esta tela libera a geração.",
    };
  }
  if (approval === "rejected") {
    return {
      state: "rejected", canGenerate: false,
      title: "Seu cadastro não foi aprovado",
      explanation: "Você pode ver o infográfico e as abas dos estudos publicados. Para gerar estudos ou pedir uma nova análise do cadastro, fale com o administrador.",
    };
  }
  // Se o /me um dia expuser permissões, elas mandam (é a regra do backend).
  const permissions = permissionSlugs(record);
  if (permissions) {
    if (permissions.includes("studies.request_generation")) {
      return { state: "allowed", canGenerate: true, title: "", explanation: "" };
    }
    return {
      state: "reader", canGenerate: false,
      title: "Sua conta é de leitor",
      explanation: "Contas de leitor leem os estudos publicados, mas não geram estudos novos. Se você quer colaborar gerando estudos, peça ao administrador para mudar seu papel para colaborador.",
    };
  }
  const roles = Array.isArray(record.roles)
    ? record.roles.filter((role): role is string => typeof role === "string")
    : null;
  if (roles === null) {
    // /me sem papéis: não inventa trava; o backend decide na geração.
    return { state: "unknown", canGenerate: true, title: "", explanation: "" };
  }
  if (roles.some((role) => GENERATING_ROLES.includes(role))) {
    return { state: "allowed", canGenerate: true, title: "", explanation: "" };
  }
  if (roles.includes("reader")) {
    return {
      state: "reader", canGenerate: false,
      title: "Sua conta é de leitor",
      explanation: "Contas de leitor leem os estudos publicados, mas não geram estudos novos. Se você quer colaborar gerando estudos, peça ao administrador para mudar seu papel para colaborador.",
    };
  }
  return {
    state: "no-role", canGenerate: false,
    title: "Sua conta ainda não tem papel de geração",
    explanation: "Você pode ler os estudos completos e baixar imagens e PDFs. Para gerar estudos novos, o administrador precisa atribuir um papel de colaborador (ou acima) à sua conta.",
  };
}
