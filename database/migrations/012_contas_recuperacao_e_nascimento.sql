-- Contas: recuperação de senha segura e data de nascimento opcional.
-- Idempotente: pode rodar de novo a cada atualização sem apagar dados.
--
-- date_of_birth é opcional e serve só para sugerir a faixa da biblioteca
-- (infantil até 11, jovem de 12 a 18, adulto a partir de 19); não bloqueia
-- nenhuma leitura. A validação fina (não futura, idade plausível) é da API.
-- token_version invalida sessões antigas: ao redefinir a senha ele sobe e
-- os JWT emitidos antes (com a versão anterior) deixam de ser aceitos.
ALTER TABLE app_users
    ADD COLUMN IF NOT EXISTS date_of_birth DATE,
    ADD COLUMN IF NOT EXISTS token_version INTEGER NOT NULL DEFAULT 0;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'app_users_date_of_birth_plausivel'
          AND conrelid = 'app_users'::regclass
    ) THEN
        ALTER TABLE app_users
            ADD CONSTRAINT app_users_date_of_birth_plausivel
            CHECK (date_of_birth IS NULL OR date_of_birth >= DATE '1900-01-01');
    END IF;
END $$;

-- Tokens de redefinição de senha: guarda SÓ o hash (HMAC-SHA256 com a
-- SECRET_KEY). O token em claro existe uma única vez, no link entregue à
-- pessoa (e-mail ou mão do administrador); nunca vai para log/auditoria.
-- Uso único (used_at), validade curta (expires_at) e revogação quando um
-- link novo é gerado ou a senha é trocada (revoked_at).
CREATE TABLE IF NOT EXISTS password_reset_tokens (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES app_users(id) ON DELETE CASCADE,
    token_hash CHAR(64) NOT NULL UNIQUE,
    source VARCHAR(20) NOT NULL DEFAULT 'admin'
        CHECK (source IN ('admin', 'email')),
    created_by_user_id BIGINT REFERENCES app_users(id) ON DELETE SET NULL,
    expires_at TIMESTAMPTZ NOT NULL,
    used_at TIMESTAMPTZ,
    revoked_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_password_reset_tokens_user
    ON password_reset_tokens(user_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_password_reset_tokens_expiry
    ON password_reset_tokens(expires_at) WHERE used_at IS NULL AND revoked_at IS NULL;

INSERT INTO schema_migrations (version, description)
VALUES ('012', 'Recuperação de senha por link de uso único, data de nascimento opcional e invalidação de sessões')
ON CONFLICT (version) DO NOTHING;
