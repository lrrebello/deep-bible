-- Configuração segura de provedores e permissões para solicitar estudos.
CREATE TABLE IF NOT EXISTS ai_provider_configs (
    id BIGSERIAL PRIMARY KEY,
    provider_slug VARCHAR(40) NOT NULL UNIQUE,
    display_name VARCHAR(120) NOT NULL,
    base_url TEXT NOT NULL,
    model_name VARCHAR(160) NOT NULL,
    encrypted_api_key TEXT,
    is_active BOOLEAN NOT NULL DEFAULT FALSE,
    is_primary BOOLEAN NOT NULL DEFAULT FALSE,
    updated_by BIGINT REFERENCES app_users(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE UNIQUE INDEX IF NOT EXISTS uq_ai_provider_single_primary ON ai_provider_configs (is_primary) WHERE is_primary=TRUE;

INSERT INTO permissions (slug, description) VALUES
 ('studies.request_generation', 'Solicitar geração de estudos bíblicos'),
 ('ai.manage', 'Gerenciar provedores e modelos de inteligência artificial')
ON CONFLICT (slug) DO NOTHING;

-- Usuários comuns podem solicitar estudos. A administração de IA fica restrita ao administrador geral.
INSERT INTO role_permissions (role_id, permission_id)
SELECT r.id, p.id FROM roles r CROSS JOIN permissions p
WHERE r.slug IN ('user','contributor','reviewer','editor_admin','superadmin')
  AND p.slug='studies.request_generation'
ON CONFLICT DO NOTHING;
INSERT INTO role_permissions (role_id, permission_id)
SELECT r.id, p.id FROM roles r CROSS JOIN permissions p
WHERE r.slug='superadmin' AND p.slug='ai.manage'
ON CONFLICT DO NOTHING;

INSERT INTO schema_migrations (version, description)
VALUES ('004','Configuração criptografada de provedores de IA e solicitação de geração de estudos')
ON CONFLICT (version) DO NOTHING;
