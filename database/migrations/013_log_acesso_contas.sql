-- Log de acesso às contas, com minimização de dados pessoais.
-- Guarda só o evento de autenticação, quando aconteceu, IP mascarado
-- (sem o trecho que identifica o aparelho na rede) e um resumo curto do
-- navegador/aparelho. Nunca guarda senha, token, e-mail digitado em
-- tentativa falha nem data de nascimento. Retenção: 180 dias, aplicada
-- pela aplicação a cada novo registro.
CREATE TABLE IF NOT EXISTS account_access_logs (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT REFERENCES app_users(id) ON DELETE CASCADE,
    event VARCHAR(40) NOT NULL CHECK (event IN (
        'registered', 'login_success', 'login_failed',
        'password_reset_completed'
    )),
    ip_masked VARCHAR(64),
    device_summary VARCHAR(120),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_account_access_logs_created
    ON account_access_logs(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_account_access_logs_user_created
    ON account_access_logs(user_id, created_at DESC);
