import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";

const read = (p) => fs.readFileSync(new URL(p, import.meta.url), "utf8");

test("perfil editável fica explícito no cabeçalho", () => {
  const header = read("../src/components/layout/app-header.tsx");
  assert.ok(header.includes("Meu perfil"));
  assert.ok(header.includes('href="/perfil"'));
  const profile = read("../src/app/perfil/page.tsx");
  assert.ok(profile.includes("Data de nascimento (opcional)"));
  assert.ok(profile.includes('method: "PATCH"'));
  assert.ok(profile.includes("Acessos recentes da sua conta"));
  assert.ok(profile.includes("/api/v1/auth/me/access-logs"));
});

test("administração mostra log de acesso com aviso de privacidade", () => {
  const admin = read("../src/app/admin/page.tsx");
  assert.ok(admin.includes("Log de acesso"));
  assert.ok(admin.includes("/api/v1/admin/access-logs"));
  assert.ok(admin.includes("IP vai mascarado"));
  assert.ok(admin.includes("último acesso em"));
  const css = read("../src/app/globals.css");
  assert.ok(css.includes(".access-log-item"));
  assert.ok(css.includes(':root[data-theme="dark"] .access-log-item'));
});
