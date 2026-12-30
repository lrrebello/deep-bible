// Cache de miniaturas e imagens da biblioteca de palavras são dados
// locais gerados em produção: nunca podem bloquear o atualizador
// (foi o que travou a atualização de 2026-12-30 com backend/storage/thumbs).
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const gitignore = readFileSync(new URL("../../.gitignore", import.meta.url), "utf8");
const updater = readFileSync(new URL("../../atualizar.sh", import.meta.url), "utf8");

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
console.log("updater-preserved-data ok");
