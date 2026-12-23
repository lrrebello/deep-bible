import assert from "node:assert";
import { generationAccessFromUser } from "../src/lib/generation-access.ts";

// Pendente/recusado: trava explicada no início, sem gerar.
assert.equal(generationAccessFromUser({ approval_status: "pending", roles: [] }).state, "pending");
assert.equal(generationAccessFromUser({ approval_status: "pending", roles: ["contributor"] }).canGenerate, false);
assert.equal(generationAccessFromUser({ approval_status: "rejected", roles: [] }).state, "rejected");

// Leitor aprovado não gera; colaborador e acima geram; legado "user" gera.
assert.equal(generationAccessFromUser({ approval_status: "approved", roles: ["reader"] }).state, "reader");
assert.equal(generationAccessFromUser({ approval_status: "approved", roles: ["contributor"] }).canGenerate, true);
assert.equal(generationAccessFromUser({ approval_status: "approved", roles: ["reader", "reviewer"] }).canGenerate, true);
assert.equal(generationAccessFromUser({ approval_status: "approved", roles: ["user"] }).canGenerate, true);
assert.equal(generationAccessFromUser({ approval_status: "approved", roles: [] }).state, "no-role");

// Permissões expostas mandam sobre papéis.
assert.equal(generationAccessFromUser({ approval_status: "approved", roles: ["reader"], permissions: ["studies.request_generation"] }).canGenerate, true);
assert.equal(generationAccessFromUser({ approval_status: "approved", roles: ["contributor"], permissions: [{ slug: "studies.read_published" }] }).canGenerate, false);

// Sem dados, não inventa trava (backend decide).
assert.equal(generationAccessFromUser(null).state, "unknown");
assert.equal(generationAccessFromUser({}).canGenerate, true);

console.log("generation-access: ok");
