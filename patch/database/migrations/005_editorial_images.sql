-- Fluxo editorial visual: configuração segura do Nano Banana e ativos de imagem.
CREATE TABLE IF NOT EXISTS image_provider_configs (
  id SMALLINT PRIMARY KEY DEFAULT 1 CHECK(id=1),
  provider_slug VARCHAR(40) NOT NULL DEFAULT 'google_gemini',
  model_name VARCHAR(100) NOT NULL DEFAULT 'gemini-3.1-flash-image',
  encrypted_api_key TEXT,
  active BOOLEAN NOT NULL DEFAULT FALSE,
  updated_by BIGINT REFERENCES app_users(id) ON DELETE SET NULL,
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS study_images (
  id BIGSERIAL PRIMARY KEY,
  study_id BIGINT NOT NULL REFERENCES shared_studies(id) ON DELETE CASCADE,
  scene_index SMALLINT NOT NULL,
  title VARCHAR(250) NOT NULL,
  prompt TEXT NOT NULL,
  storage_filename VARCHAR(300) NOT NULL,
  public_url TEXT NOT NULL,
  model_name VARCHAR(100) NOT NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'pending'
    CHECK(status IN ('pending','approved','rejected')),
  created_by BIGINT REFERENCES app_users(id) ON DELETE SET NULL,
  reviewed_by BIGINT REFERENCES app_users(id) ON DELETE SET NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  reviewed_at TIMESTAMPTZ
);
CREATE INDEX IF NOT EXISTS idx_study_images_study ON study_images(study_id,scene_index,created_at DESC);

INSERT INTO schema_migrations(version,description)
VALUES('005','Central editorial visual e geração de imagens Gemini Nano Banana')
ON CONFLICT(version) DO NOTHING;
