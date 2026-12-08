-- Integração inicial de traduções abertas em português brasileiro.
-- BPM e Almeida 1911 são identificadas como domínio público pela fonte.
-- NVA usa Creative Commons BY-SA 4.0 e exige atribuição/compartilhamento pela mesma licença.
-- A ACF não é incluída: a detentora permite citações limitadas, mas não a reprodução integral
-- de livros ou de mais de 1.100 versículos sem autorização específica.
UPDATE bible_versions SET is_active=FALSE WHERE code='REF';

INSERT INTO bible_versions
    (code, name, language_code, publisher, license_name, license_url, can_display_full_text, is_active)
VALUES
    ('BPM', 'Bíblia Portuguesa Mundial (BPM)', 'pt-BR', 'eBible.org',
     'Domínio público; tradução em revisão', 'https://ebible.org/Scriptures/details.php?id=porbrbsl', TRUE, TRUE),
    ('ALM1911', 'Almeida 1911', 'pt-BR', 'Edição de 1911',
     'Domínio público', 'https://api.midvash.com/pt-br', TRUE, TRUE),
    ('NVA', 'Nova Versão de Acesso Livre (NVA)', 'pt-BR', 'BíbliaNVA',
     'Creative Commons Atribuição-CompartilhaIgual 4.0 (CC BY-SA 4.0)',
     'https://www.biblianva.com.br/', TRUE, TRUE)
ON CONFLICT (code) DO UPDATE SET
    name=EXCLUDED.name, language_code=EXCLUDED.language_code,
    publisher=EXCLUDED.publisher, license_name=EXCLUDED.license_name,
    license_url=EXCLUDED.license_url, can_display_full_text=EXCLUDED.can_display_full_text,
    is_active=TRUE;

INSERT INTO schema_migrations (version, description)
VALUES ('003','Integração de traduções bíblicas em português com licenças abertas')
ON CONFLICT (version) DO NOTHING;
