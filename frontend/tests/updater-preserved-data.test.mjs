// Cache de miniaturas e imagens da biblioteca de palavras são dados
// locais gerados em produção: nunca podem bloquear o atualizador
// (foi o que travou a atualização de 2026-12-30 com backend/storage/thumbs).
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const gitignore = readFileSync(new URL("../../.gitignore", import.meta.url), "utf8");
const updater = readFileSync(new URL("../../atualizar.sh", import.meta.url), "utf8");
const prodUpdater = readFileSync(
  new URL("../../atualizar-producao.sh", import.meta.url),
  "utf8",
);

for (const dir of [
  "backend/storage/study-images/",
  "backend/storage/thumbs/",
  "backend/storage/word-images/",
]) {
  assert.ok(gitignore.includes(dir), `.gitignore sem ${dir}`);
  assert.ok(
    updater.includes(`'^?? ${dir}'`),
    `atualizar.sh não ignora ${dir} na checagem de alterações locais`,
  );
}
// Upload editorial da biblioteca de palavras é preservado no pull,
// igual às imagens de estudo; miniatura é cache regenerável.
assert.ok(updater.includes('WORD_IMAGE_DIR="$ROOT_DIR/backend/storage/word-images"'));
assert.ok(updater.includes('"$BACKUP_DIR/word-images"'));
// +x em script versionado vira alteração local só de modo e o pull recusa
// sobrescrever quando a versão nova mexe no arquivo (travou 2026-12-30).
// Nenhum atualizador pode dar chmod em si mesmo nem no outro; diferença só
// de modo é desfeita antes do pull, conteúdo local continua bloqueando.
for (const [name, script] of [
  ["atualizar.sh", updater],
  ["atualizar-producao.sh", prodUpdater],
]) {
  assert.ok(!/^\s*chmod\s/m.test(script), `${name} não pode dar chmod`);
}
assert.ok(
  updater.includes('git diff HEAD -- "$script"'),
  "atualizar.sh precisa conferir conteúdo contra o HEAD (inclui staged)",
);
assert.ok(
  updater.includes('git restore --staged --worktree -- "$script"'),
  "atualizar.sh precisa desfazer diferença só de modo antes do pull",
);
console.log("updater-preserved-data ok");
