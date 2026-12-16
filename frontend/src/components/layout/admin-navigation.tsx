"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { clearSession } from "@/lib/api";
import { ThemeToggle } from "@/components/layout/theme-toggle";

const links = [
  { href: "/admin", label: "Administração" },
  { href: "/admin/editorial", label: "Central editorial" },
  { href: "/admin/ia", label: "Inteligência artificial" },
  { href: "/admin/imagens", label: "Imagens" },
];

export function AdminNavigation() {
  const pathname = usePathname();
  function signOut() {
    clearSession();
    window.location.href = "/login";
  }
  return (
    <header className="admin-topbar">
      <Link className="account-brand" href="/">✦ Bereia · Bíblia em Profundidade</Link>
      <nav className="admin-navigation" aria-label="Navegação administrativa">\n        <ThemeToggle />
        {links.map((link) => (
          <Link key={link.href} href={link.href} aria-current={pathname === link.href ? "page" : undefined}
            className={pathname === link.href ? "admin-nav-link active" : "admin-nav-link"}>
            {link.label}
          </Link>
        ))}
        <Link className="admin-nav-link" href="/">Voltar ao estudo</Link>
        <button type="button" className="admin-nav-logout" onClick={signOut}>Sair</button>
      </nav>
    </header>
  );
}
