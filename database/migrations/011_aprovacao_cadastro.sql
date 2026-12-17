-- Cadastro novo nasce pendente de aprovação do administrador.
-- Contas existentes (inclusive os beta) são marcadas como aprovadas:
-- a coluna nasce com DEFAULT 'approved' para as linhas já existentes e
-- só depois o padrão passa a 'pending' para cadastros futuros.
ALTER TABLE app_users
    ADD COLUMN IF NOT EXISTS approval_status VARCHAR(20) NOT NULL DEFAULT 'approved'
        CHECK (approval_status IN ('pending', 'approved', 'rejected')),
    ADD COLUMN IF NOT EXISTS approval_decided_by BIGINT REFERENCES app_users(id) ON DELETE SET NULL,
    ADD COLUMN IF NOT EXISTS approval_decided_at TIMESTAMPTZ;
ALTER TABLE app_users ALTER COLUMN approval_status SET DEFAULT 'pending';
CREATE INDEX IF NOT EXISTS idx_app_users_approval_status ON app_users(approval_status);

-- Papel padrão seguro na aprovação: Leitor só consulta o publicado,
-- sem geração de IA. Gerar exige papel de Colaborador (ou acima),
-- escolhido pelo administrador na tela de aprovação.
INSERT INTO roles (slug, name, description) VALUES
 ('reader', 'Leitor', 'Consulta estudos publicados. Sem geração de estudos com IA.')
ON CONFLICT (slug) DO NOTHING;
INSERT INTO role_permissions (role_id, permission_id)
SELECT r.id, p.id FROM roles r CROSS JOIN permissions p
WHERE r.slug = 'reader' AND p.slug IN ('studies.read_published')
ON CONFLICT DO NOTHING;

-- Cadastro público não recebe mais papel automático. O papel é atribuído
-- pelo administrador ao aprovar a conta. (A migração 001 recria o gatilho
-- a cada atualização; esta, por vir depois, remove-o de novo.)
DROP TRIGGER IF EXISTS trg_assign_default_user_role ON app_users;
DROP FUNCTION IF EXISTS assign_default_user_role();

INSERT INTO schema_migrations (version, description)
VALUES ('011', 'Cadastro pendente de aprovação, papel Leitor sem geração e fim do papel automático')
ON CONFLICT (version) DO NOTHING;
