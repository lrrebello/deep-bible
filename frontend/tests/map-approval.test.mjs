import assert from "node:assert";
import { mapApprovalBlockReason } from "../src/lib/map-approval.ts";

// Caso Gênesis 18: Manre e Sodoma sem ponto resolvido -> motivo claro.
const reason = mapApprovalBlockReason({
  imported_proposal: true,
  verified_locations: [],
  unresolved_places: [{ name: "Manre" }, { name: "Sodoma" }],
});
assert.match(reason, /Manre, Sodoma/);
assert.match(reason, /não pode ser aprovado/);
assert.match(reason, /Gere uma nova proposta/);

// Com ponto resolvido, aprova normalmente.
assert.equal(mapApprovalBlockReason({ imported_proposal: true, verified_locations: [{ name: "Hebrom" }] }), null);
// Mapa gerado pelo sistema não é bloqueado por esta regra.
assert.equal(mapApprovalBlockReason({ verified_locations: [] }), null);
assert.equal(mapApprovalBlockReason(null), null);

console.log("map-approval: ok");
