-- Mapas históricos gerados por IA e submetidos a revisão editorial independente.
CREATE TABLE IF NOT EXISTS study_maps (
  id BIGSERIAL PRIMARY KEY,
  study_id BIGINT NOT NULL REFERENCES shared_studies(id) ON DELETE CASCADE,
  revision_id BIGINT NOT NULL REFERENCES study_revisions(id) ON DELETE CASCADE,
  title VARCHAR(250) NOT NULL,
  event_description TEXT NOT NULL,
  map_type VARCHAR(40) NOT NULL,
  map_plan JSONB NOT NULL DEFAULT '{}'::jsonb,
  prompt TEXT NOT NULL,
  storage_filename VARCHAR(300) NOT NULL UNIQUE,
  model_name VARCHAR(100) NOT NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'pending'
    CHECK(status IN ('pending','approved','rejected')),
  created_by BIGINT REFERENCES app_users(id) ON DELETE SET NULL,
  reviewed_by BIGINT REFERENCES app_users(id) ON DELETE SET NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  reviewed_at TIMESTAMPTZ
);
CREATE INDEX IF NOT EXISTS idx_study_maps_study ON study_maps(study_id,status,created_at DESC);
CREATE INDEX IF NOT EXISTS idx_study_maps_revision ON study_maps(revision_id,status,created_at DESC);

INSERT INTO schema_migrations(version,description)
VALUES('007','Mapas históricos gerados por IA e revisão editorial independente')
ON CONFLICT(version) DO NOTHING;
