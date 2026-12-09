-- Exclusão lógica e recuperação de estudos, preservando revisões, imagens e auditoria.
ALTER TABLE shared_studies
  ADD COLUMN IF NOT EXISTS deleted_at TIMESTAMPTZ,
  ADD COLUMN IF NOT EXISTS deleted_by BIGINT REFERENCES app_users(id) ON DELETE SET NULL,
  ADD COLUMN IF NOT EXISTS deleted_previous_status VARCHAR(30),
  ADD COLUMN IF NOT EXISTS deleted_previous_visibility VARCHAR(20);

CREATE INDEX IF NOT EXISTS idx_shared_studies_deleted
  ON shared_studies(deleted_at, updated_at DESC);

INSERT INTO schema_migrations(version, description)
VALUES ('006', 'Exclusão lógica, restauração e retirada de publicação de estudos')
ON CONFLICT (version) DO NOTHING;
