-- Bíblia em Profundidade: biblioteca compartilhada, permissões e revisão editorial.
CREATE TABLE IF NOT EXISTS schema_migrations (version VARCHAR(30) PRIMARY KEY, description TEXT NOT NULL, applied_at TIMESTAMPTZ NOT NULL DEFAULT NOW());
-- Idempotente: pode ser executado novamente sem apagar dados existentes.

CREATE TABLE IF NOT EXISTS app_users (
    id BIGSERIAL PRIMARY KEY,
    email VARCHAR(320) NOT NULL UNIQUE,
    display_name VARCHAR(160) NOT NULL,
    password_hash TEXT NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    email_verified BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS roles (
    id BIGSERIAL PRIMARY KEY,
    slug VARCHAR(60) NOT NULL UNIQUE,
    name VARCHAR(120) NOT NULL,
    description TEXT,
    is_system BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS permissions (
    id BIGSERIAL PRIMARY KEY,
    slug VARCHAR(100) NOT NULL UNIQUE,
    description TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS user_roles (
    user_id BIGINT NOT NULL REFERENCES app_users(id) ON DELETE CASCADE,
    role_id BIGINT NOT NULL REFERENCES roles(id) ON DELETE RESTRICT,
    assigned_by BIGINT REFERENCES app_users(id) ON DELETE SET NULL,
    assigned_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (user_id, role_id)
);

CREATE TABLE IF NOT EXISTS role_permissions (
    role_id BIGINT NOT NULL REFERENCES roles(id) ON DELETE CASCADE,
    permission_id BIGINT NOT NULL REFERENCES permissions(id) ON DELETE CASCADE,
    PRIMARY KEY (role_id, permission_id)
);

CREATE TABLE IF NOT EXISTS reviewer_specialties (
    id BIGSERIAL PRIMARY KEY,
    slug VARCHAR(80) NOT NULL UNIQUE,
    name VARCHAR(140) NOT NULL,
    description TEXT
);

CREATE TABLE IF NOT EXISTS user_specialties (
    user_id BIGINT NOT NULL REFERENCES app_users(id) ON DELETE CASCADE,
    specialty_id BIGINT NOT NULL REFERENCES reviewer_specialties(id) ON DELETE CASCADE,
    assigned_by BIGINT REFERENCES app_users(id) ON DELETE SET NULL,
    assigned_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (user_id, specialty_id)
);

-- Catálogo preparado para seleção de traduções e passagens.
CREATE TABLE IF NOT EXISTS bible_versions (
    id BIGSERIAL PRIMARY KEY,
    code VARCHAR(30) NOT NULL UNIQUE,
    name VARCHAR(180) NOT NULL,
    language_code VARCHAR(12) NOT NULL DEFAULT 'pt-BR',
    publisher VARCHAR(250),
    license_name VARCHAR(250),
    license_url TEXT,
    can_display_full_text BOOLEAN NOT NULL DEFAULT FALSE,
    is_active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS bible_books (
    id BIGSERIAL PRIMARY KEY,
    canonical_order SMALLINT NOT NULL UNIQUE,
    name VARCHAR(80) NOT NULL,
    abbreviation VARCHAR(20) NOT NULL UNIQUE,
    testament VARCHAR(2) NOT NULL CHECK (testament IN ('AT', 'NT')),
    chapter_count SMALLINT NOT NULL CHECK (chapter_count > 0)
);

CREATE TABLE IF NOT EXISTS bible_verses (
    id BIGSERIAL PRIMARY KEY,
    version_id BIGINT NOT NULL REFERENCES bible_versions(id) ON DELETE CASCADE,
    book_id BIGINT NOT NULL REFERENCES bible_books(id) ON DELETE CASCADE,
    chapter SMALLINT NOT NULL CHECK (chapter > 0),
    verse SMALLINT NOT NULL CHECK (verse > 0),
    text TEXT NOT NULL,
    UNIQUE (version_id, book_id, chapter, verse)
);
CREATE INDEX IF NOT EXISTS idx_bible_verses_reference ON bible_verses(book_id, chapter, verse);

-- Estudos compartilhados: cache_key representa a combinação exata de escopo e metodologia.
CREATE TABLE IF NOT EXISTS shared_studies (
    id BIGSERIAL PRIMARY KEY,
    cache_key CHAR(64) NOT NULL UNIQUE,
    title VARCHAR(250) NOT NULL,
    passage_label VARCHAR(500) NOT NULL,
    version_id BIGINT REFERENCES bible_versions(id) ON DELETE SET NULL,
    methodology_version VARCHAR(40) NOT NULL DEFAULT '1',
    prompt_version VARCHAR(40) NOT NULL DEFAULT '1',
    theological_scope JSONB NOT NULL DEFAULT '{}'::jsonb,
    status VARCHAR(30) NOT NULL DEFAULT 'draft'
        CHECK (status IN ('draft', 'generating', 'in_review', 'changes_requested', 'published', 'archived')),
    visibility VARCHAR(20) NOT NULL DEFAULT 'private'
        CHECK (visibility IN ('private', 'shared')),
    created_by BIGINT REFERENCES app_users(id) ON DELETE SET NULL,
    published_by BIGINT REFERENCES app_users(id) ON DELETE SET NULL,
    published_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_shared_studies_status ON shared_studies(status, updated_at DESC);
CREATE INDEX IF NOT EXISTS idx_shared_studies_passage ON shared_studies(passage_label);

CREATE TABLE IF NOT EXISTS study_passages (
    id BIGSERIAL PRIMARY KEY,
    study_id BIGINT NOT NULL REFERENCES shared_studies(id) ON DELETE CASCADE,
    book_id BIGINT NOT NULL REFERENCES bible_books(id),
    chapter_start SMALLINT NOT NULL,
    verse_start SMALLINT NOT NULL,
    chapter_end SMALLINT NOT NULL,
    verse_end SMALLINT NOT NULL,
    position SMALLINT NOT NULL DEFAULT 1,
    CHECK (chapter_start > 0 AND verse_start > 0 AND chapter_end > 0 AND verse_end > 0),
    UNIQUE (study_id, position)
);

CREATE TABLE IF NOT EXISTS study_revisions (
    id BIGSERIAL PRIMARY KEY,
    study_id BIGINT NOT NULL REFERENCES shared_studies(id) ON DELETE CASCADE,
    version_number INTEGER NOT NULL,
    content JSONB NOT NULL,
    generated_by_model VARCHAR(160),
    generation_metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_by BIGINT REFERENCES app_users(id) ON DELETE SET NULL,
    change_summary TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (study_id, version_number)
);
CREATE INDEX IF NOT EXISTS idx_study_revisions_study ON study_revisions(study_id, version_number DESC);

CREATE TABLE IF NOT EXISTS study_reviews (
    id BIGSERIAL PRIMARY KEY,
    study_id BIGINT NOT NULL REFERENCES shared_studies(id) ON DELETE CASCADE,
    revision_id BIGINT NOT NULL REFERENCES study_revisions(id) ON DELETE CASCADE,
    reviewer_id BIGINT NOT NULL REFERENCES app_users(id) ON DELETE RESTRICT,
    specialty_id BIGINT REFERENCES reviewer_specialties(id) ON DELETE SET NULL,
    decision VARCHAR(30) NOT NULL CHECK (decision IN ('approved', 'changes_requested', 'rejected', 'comment')),
    comments TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_study_reviews_study ON study_reviews(study_id, created_at DESC);

CREATE TABLE IF NOT EXISTS study_change_suggestions (
    id BIGSERIAL PRIMARY KEY,
    study_id BIGINT NOT NULL REFERENCES shared_studies(id) ON DELETE CASCADE,
    revision_id BIGINT REFERENCES study_revisions(id) ON DELETE SET NULL,
    suggested_by BIGINT NOT NULL REFERENCES app_users(id) ON DELETE RESTRICT,
    suggestion TEXT NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'accepted', 'rejected')),
    reviewed_by BIGINT REFERENCES app_users(id) ON DELETE SET NULL,
    reviewed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_study_suggestions_status ON study_change_suggestions(status, created_at DESC);

CREATE TABLE IF NOT EXISTS user_study_notes (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES app_users(id) ON DELETE CASCADE,
    study_id BIGINT NOT NULL REFERENCES shared_studies(id) ON DELETE CASCADE,
    note_title VARCHAR(180),
    note_content TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_user_study_notes_owner ON user_study_notes(user_id, study_id);

CREATE TABLE IF NOT EXISTS user_saved_studies (
    user_id BIGINT NOT NULL REFERENCES app_users(id) ON DELETE CASCADE,
    study_id BIGINT NOT NULL REFERENCES shared_studies(id) ON DELETE CASCADE,
    saved_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (user_id, study_id)
);

CREATE TABLE IF NOT EXISTS audit_logs (
    id BIGSERIAL PRIMARY KEY,
    actor_user_id BIGINT REFERENCES app_users(id) ON DELETE SET NULL,
    action VARCHAR(120) NOT NULL,
    entity_type VARCHAR(80) NOT NULL,
    entity_id VARCHAR(80),
    details JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_audit_logs_created ON audit_logs(created_at DESC);

-- Papéis padrão. Atribuição de funções privilegiadas nunca é feita no cadastro público.
INSERT INTO roles (slug, name, description) VALUES
 ('user', 'Usuário', 'Consulta estudos publicados e mantém anotações pessoais.'),
 ('contributor', 'Colaborador', 'Propõe correções e envia referências para revisão.'),
 ('reviewer', 'Revisor', 'Revisa conteúdos dentro das especialidades autorizadas.'),
 ('editor_admin', 'Administrador editorial', 'Gerencia fluxo editorial e publicações.'),
 ('superadmin', 'Administrador geral', 'Gerencia usuários, permissões e configurações.')
ON CONFLICT (slug) DO NOTHING;

INSERT INTO permissions (slug, description) VALUES
 ('studies.read_published', 'Consultar estudos publicados'),
 ('studies.create_draft', 'Criar rascunhos de estudo'),
 ('studies.suggest_changes', 'Sugerir alterações em estudos'),
 ('studies.submit_review', 'Enviar estudos para revisão'),
 ('studies.review', 'Revisar estudos nas especialidades autorizadas'),
 ('studies.publish', 'Publicar estudos aprovados'),
 ('studies.manage', 'Gerenciar, atualizar e arquivar estudos'),
 ('users.manage_roles', 'Gerenciar papéis de usuários'),
 ('system.manage', 'Gerenciar configurações gerais do sistema'),
 ('audit.read', 'Consultar histórico de auditoria')
ON CONFLICT (slug) DO NOTHING;

-- Usuário e colaborador: permissões de leitura e contribuição. Revisor: revisão.
INSERT INTO role_permissions (role_id, permission_id)
SELECT r.id, p.id FROM roles r CROSS JOIN permissions p
WHERE r.slug = 'user' AND p.slug IN ('studies.read_published')
ON CONFLICT DO NOTHING;
INSERT INTO role_permissions (role_id, permission_id)
SELECT r.id, p.id FROM roles r CROSS JOIN permissions p
WHERE r.slug = 'contributor' AND p.slug IN ('studies.read_published','studies.create_draft','studies.suggest_changes','studies.submit_review')
ON CONFLICT DO NOTHING;
INSERT INTO role_permissions (role_id, permission_id)
SELECT r.id, p.id FROM roles r CROSS JOIN permissions p
WHERE r.slug = 'reviewer' AND p.slug IN ('studies.read_published','studies.review')
ON CONFLICT DO NOTHING;
INSERT INTO role_permissions (role_id, permission_id)
SELECT r.id, p.id FROM roles r CROSS JOIN permissions p
WHERE r.slug = 'editor_admin' AND p.slug IN ('studies.read_published','studies.create_draft','studies.suggest_changes','studies.submit_review','studies.review','studies.publish','studies.manage','audit.read')
ON CONFLICT DO NOTHING;
INSERT INTO role_permissions (role_id, permission_id)
SELECT r.id, p.id FROM roles r CROSS JOIN permissions p
WHERE r.slug = 'superadmin'
ON CONFLICT DO NOTHING;

INSERT INTO reviewer_specialties (slug, name, description) VALUES
 ('biblical-languages', 'Línguas bíblicas', 'Hebraico, aramaico e grego bíblico.'),
 ('historical-context', 'Contexto histórico', 'História, geografia e contexto do mundo bíblico.'),
 ('systematic-theology', 'Teologia sistemática', 'Doutrinas, tradições e debates teológicos.'),
 ('church-history', 'História da Igreja', 'História do cristianismo e fontes históricas.'),
 ('biblical-studies', 'Estudos bíblicos', 'Exegese, hermenêutica e análise literária.')
ON CONFLICT (slug) DO NOTHING;

-- Toda conta nova recebe somente o papel básico. Administradores devem atribuir os demais papéis.
CREATE OR REPLACE FUNCTION assign_default_user_role() RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO user_roles (user_id, role_id)
    SELECT NEW.id, id FROM roles WHERE slug = 'user'
    ON CONFLICT DO NOTHING;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
DROP TRIGGER IF EXISTS trg_assign_default_user_role ON app_users;
CREATE TRIGGER trg_assign_default_user_role
AFTER INSERT ON app_users FOR EACH ROW EXECUTE FUNCTION assign_default_user_role();

INSERT INTO schema_migrations (version, description)
VALUES ('001', 'Biblioteca compartilhada, papéis, permissões, revisões e catálogo bíblico')
ON CONFLICT (version) DO NOTHING;
