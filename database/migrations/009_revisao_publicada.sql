-- Separação entre revisão publicada (no ar) e revisão mais recente (trabalho).
--
-- Antes desta migração a leitura pública usava sempre a revisão mais recente,
-- então regenerar uma seção de estudo publicado alteraria o que está no ar.
-- Agora shared_studies.published_revision_id fixa a revisão publicada:
-- publicar/republicar atualiza a coluna, regenerar seção cria revisão nova
-- fora do ar e a biblioteca lê a revisão fixada (com fallback para a mais
-- recente quando a coluna está nula, comportamento anterior).
--
-- Idempotente: pode ser reaplicada sem efeito colateral.
-- Reversível (rollback manual):
--   ALTER TABLE shared_studies DROP COLUMN IF EXISTS published_revision_id;
--   DELETE FROM schema_migrations WHERE version = '009';
-- (o rollback volta a leitura pública para "revisão mais recente").

ALTER TABLE shared_studies
  ADD COLUMN IF NOT EXISTS published_revision_id BIGINT
    REFERENCES study_revisions(id) ON DELETE SET NULL;

CREATE INDEX IF NOT EXISTS idx_shared_studies_published_revision
  ON shared_studies(published_revision_id);

-- Backfill: estudo já publicado fixa a revisão mais recente atual, que é
-- exatamente o que a biblioteca servia antes desta migração.
UPDATE shared_studies s
SET published_revision_id = (
      SELECT r.id FROM study_revisions r
      WHERE r.study_id = s.id
      ORDER BY r.version_number DESC
      LIMIT 1
    )
WHERE s.status = 'published'
  AND s.published_revision_id IS NULL
  AND EXISTS (SELECT 1 FROM study_revisions r WHERE r.study_id = s.id);

INSERT INTO schema_migrations(version, description)
VALUES ('009', 'Revisão publicada fixada (published_revision_id) separada da revisão mais recente')
ON CONFLICT (version) DO NOTHING;
