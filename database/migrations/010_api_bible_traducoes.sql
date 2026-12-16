-- Traduções modernas via API.Bible (fonte externa licenciada).
-- Plano gratuito: uso não comercial, 5.000 chamadas/mês, até 3 traduções
-- licenciadas escolhidas na conta. Cache local renovado a cada 14 dias
-- (termos exigem renovação em no máximo 30 dias). Sem treinar IA com o texto.
ALTER TABLE bible_versions ADD COLUMN IF NOT EXISTS source_provider VARCHAR(40) NOT NULL DEFAULT 'local';
ALTER TABLE bible_versions ADD COLUMN IF NOT EXISTS external_id VARCHAR(80);
ALTER TABLE bible_versions ADD COLUMN IF NOT EXISTS attribution TEXT;

CREATE TABLE IF NOT EXISTS bible_api_configs (
    id SMALLINT PRIMARY KEY CHECK (id = 1),
    encrypted_api_key TEXT,
    is_active BOOLEAN NOT NULL DEFAULT FALSE,
    updated_by BIGINT REFERENCES app_users(id) ON DELETE SET NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS bible_text_cache (
    id BIGSERIAL PRIMARY KEY,
    version_code VARCHAR(30) NOT NULL,
    book_abbreviation VARCHAR(20) NOT NULL,
    chapter SMALLINT NOT NULL,
    verses JSONB NOT NULL,
    copyright TEXT,
    fetched_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (version_code, book_abbreviation, chapter)
);

INSERT INTO bible_versions
    (code, name, language_code, publisher, license_name, license_url,
     can_display_full_text, is_active, source_provider, attribution)
VALUES
    ('NVT', 'Nova Versão Transformadora (NVT)', 'pt-BR', 'Tyndale House Publishers',
     'API.Bible — licença padrão (plano gratuito não comercial)', 'https://api.bible',
     TRUE, TRUE, 'api_bible',
     'Texto bíblico da Nova Versão Transformadora (NVT), © Tyndale House Publishers, via API.Bible.'),
    ('ARA', 'Almeida Revista e Atualizada (ARA)', 'pt-BR', 'Sociedade Bíblica do Brasil',
     'API.Bible — licença padrão (plano gratuito não comercial)', 'https://api.bible',
     TRUE, TRUE, 'api_bible',
     'Texto bíblico da Almeida Revista e Atualizada (ARA), © Sociedade Bíblica do Brasil, via API.Bible.'),
    ('NAA', 'Nova Almeida Atualizada (NAA)', 'pt-BR', 'Sociedade Bíblica do Brasil',
     'API.Bible — licença padrão (plano gratuito não comercial)', 'https://api.bible',
     TRUE, TRUE, 'api_bible',
     'Texto bíblico da Nova Almeida Atualizada (NAA), © Sociedade Bíblica do Brasil, via API.Bible.'),
    ('BLT', 'Bíblia Livre Para Todos (BLT)', 'pt-BR', 'API.Bible (acesso aberto)',
     'API.Bible — acesso aberto', 'https://api.bible',
     TRUE, TRUE, 'api_bible',
     'Texto bíblico da Bíblia Livre Para Todos (BLT), via API.Bible.'),
    ('ONBV', 'Nova Bíblia Viva (ONBV)', 'pt-BR', 'Biblica (acesso aberto)',
     'API.Bible — acesso aberto', 'https://api.bible',
     TRUE, TRUE, 'api_bible',
     'Texto bíblico da Nova Bíblia Viva (ONBV), © Biblica, via API.Bible.'),
    ('NVI', 'Nova Versão Internacional (NVI)', 'pt-BR', 'Biblica',
     'API.Bible — aguardando licença especial da Biblica', 'https://api.bible',
     FALSE, FALSE, 'api_bible',
     'Texto bíblico da Nova Versão Internacional (NVI), © Biblica, via API.Bible.')
ON CONFLICT (code) DO UPDATE SET
    name=EXCLUDED.name, language_code=EXCLUDED.language_code,
    publisher=EXCLUDED.publisher, license_name=EXCLUDED.license_name,
    license_url=EXCLUDED.license_url,
    can_display_full_text=EXCLUDED.can_display_full_text,
    is_active=EXCLUDED.is_active, source_provider=EXCLUDED.source_provider,
    attribution=EXCLUDED.attribution;

INSERT INTO schema_migrations (version, description)
VALUES ('010','Traduções modernas via API.Bible com cache renovável')
ON CONFLICT (version) DO NOTHING;
