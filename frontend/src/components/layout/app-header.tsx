"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import { apiFetch, clearSession, getAccessToken } from "@/lib/api";
import { ThemeToggle } from "@/components/layout/theme-toggle";

type CurrentUser = { id: number; email: string; display_name: string; roles: string[] };

const EDITORIAL_ROLES = ["reviewer", "editor_admin", "superadmin"];

/**
 * Cabeçalho compacto da aplicação.
 * A exibição dos links de administração é apenas conveniência visual:
 * o backend continua validando todas as permissões.
 */
export function AppHeader() {
  const [user, setUser] = useState<CurrentUser | null>(null);
  const [checked, setChecked] = useState(false);
  const [menuOpen, setMenuOpen] = useState(false);
  const pathname = usePathname();

  useEffect(() => {
    if (!getAccessToken()) { setChecked(true); return; }
    apiFetch("/api/v1/auth/me")
      .then(async (response) => {
        if (response.status === 401) { clearSession(); return null; }
        if (!response.ok) return null;
        return (await response.json()) as CurrentUser;
      })
      .then((data) => setUser(data))
      .catch(() => setUser(null))
      .finally(() => setChecked(true));
  }, []);

  const roles = user?.roles ?? [];
  const canEditorial = roles.some((role) => EDITORIAL_ROLES.includes(role));
  const canAdmin = roles.includes("superadmin");
  const canUseEditorial = canEditorial || canAdmin;

  function logout() {
    clearSession();
    setUser(null);
    setMenuOpen(false);
    window.location.href = "/";
  }

  return (
    <header className="app-header">
      <Link className="brand" href="/" aria-label="Bereia — Bíblia em Profundidade, início">
        <span className="brand-mark">✦</span>
        <span className="brand-text"><strong>Bereia</strong><small>BÍBLIA EM PROFUNDIDADE</small></span>
      </Link>
      <ThemeToggle />
      <button type="button" className="header-menu-button" aria-expanded={menuOpen} aria-controls="header-nav" onClick={() => setMenuOpen((open) => !open)}>
        {menuOpen ? "Fechar" : "Menu"}
      </button>
      <nav id="header-nav" className={menuOpen ? "header-nav open" : "header-nav"} aria-label="Navegação principal">
        <Link className={pathname === "/biblioteca" || pathname.startsWith("/estudo/") ? "header-link active" : "header-link"} href="/biblioteca" onClick={() => setMenuOpen(false)}>Biblioteca</Link>
        {user && <Link className={pathname.startsWith("/novo-estudo") ? "header-link active" : "header-link"} href="/novo-estudo" onClick={() => setMenuOpen(false)}>Novo estudo</Link>}
        <Link className={pathname.startsWith("/plano-365") ? "header-link active" : "header-link"} href="/plano-365" onClick={() => setMenuOpen(false)}>Plano 365 dias</Link>
        <Link className={pathname.startsWith("/primeiros-passos") ? "header-link active" : "header-link"} href="/primeiros-passos" onClick={() => setMenuOpen(false)}>Primeiros passos</Link>
        <Link className={pathname.startsWith("/linha-do-tempo") ? "header-link active" : "header-link"} href="/linha-do-tempo" onClick={() => setMenuOpen(false)}>Linha do tempo</Link>
        <Link className={pathname.startsWith("/atlas") ? "header-link active" : "header-link"} href="/atlas" onClick={() => setMenuOpen(false)}>Atlas</Link>
        <Link className={pathname.startsWith("/arvore-genealogica") ? "header-link active" : "header-link"} href="/arvore-genealogica" onClick={() => setMenuOpen(false)}>Árvore genealógica</Link>
        <Link className={pathname.startsWith("/calendario-judaico") ? "header-link active" : "header-link"} href="/calendario-judaico" onClick={() => setMenuOpen(false)}>Calendário judaico</Link>
        <Link className={pathname.startsWith("/sobre") ? "header-link active" : "header-link"} href="/sobre" onClick={() => setMenuOpen(false)}>Sobre</Link>
        {canUseEditorial && <Link className={pathname.startsWith("/admin/editorial") ? "header-link active" : "header-link"} href="/admin/editorial" onClick={() => setMenuOpen(false)}>Central Editorial</Link>}
        {canUseEditorial && <Link className={pathname.startsWith("/admin/ia") ? "header-link active" : "header-link"} href="/admin/ia" onClick={() => setMenuOpen(false)}>Inteligência artificial</Link>}
        {canUseEditorial && <Link className={pathname.startsWith("/admin/imagens") ? "header-link active" : "header-link"} href="/admin/imagens" onClick={() => setMenuOpen(false)}>Imagens</Link>}
        {canUseEditorial && <Link className={pathname.startsWith("/admin/palavras-kids") ? "header-link active" : "header-link"} href="/admin/palavras-kids" onClick={() => setMenuOpen(false)}>Palavras Kids</Link>}
        {canAdmin && <Link className={pathname === "/admin" ? "header-link active" : "header-link"} href="/admin" onClick={() => setMenuOpen(false)}>Administração</Link>}
        {checked && (user
          ? <span className="header-account"><Link className="header-user" href="/perfil" title={`${user.email} — meu perfil`} onClick={() => setMenuOpen(false)}>{user.display_name} · Meu perfil</Link><button type="button" className="header-link header-logout" onClick={logout}>Sair</button></span>
          : <Link className="header-cta" href="/login" onClick={() => setMenuOpen(false)}>Entrar / Criar conta</Link>)}
      </nav>
    </header>
  );
}
