-- "Onde estamos na história?" é contexto anterior, não geografia.
-- A caixa do pôster deriva de near_context.preceding_events (fonte já
-- revisada) em todos os estudos. Esta migração só faz o backfill material
-- onde a fonte de Gênesis 15 estava inadequada e corrige o título adulto
-- que deslocava o objeto da fé ("Crê nas estrelas" -> contar as estrelas
-- e confiar em Deus). Cria nova revisão a partir da publicada (ou da mais
-- recente, se não publicado), clona os mapas para a nova revisão e não
-- toca nas imagens (vinculadas ao estudo). Se houver revisão pendente em
-- estudo publicado, pula com aviso: não publica trabalho editorial por
-- acidente nem sobrescreve edição em andamento.
-- Reexecutada a cada atualização: idempotente pelo marcador e pelo conteúdo.
DO $$
DECLARE
    candidate RECORD;
    new_content JSONB;
    new_metadata JSONB;
    preceding JSONB;
    new_revision_id BIGINT;
    corrected INTEGER := 0;
    skipped INTEGER := 0;
    found_any BOOLEAN := FALSE;
    adult_old_title CONSTANT TEXT := 'Crê nas estrelas, dorme na aliança';
    adult_new_title CONSTANT TEXT := 'Conta as estrelas e confia em Deus';
BEGIN
    FOR candidate IN
        SELECT
            s.id AS study_id,
            s.title AS study_title,
            s.status,
            s.published_revision_id,
            latest.id AS latest_revision_id,
            base.id AS base_revision_id,
            base.content AS base_content,
            base.generation_metadata AS base_metadata,
            base.generated_by_model,
            CASE
                WHEN COALESCE(
                    base.content ->> 'audience_age_group',
                    base.content #>> '{generation_metadata,audience_age_group}',
                    base.generation_metadata ->> 'audience_age_group',
                    'adult'
                ) IN ('child', 'crianca', 'criança', 'infantil') THEN 'child'
                WHEN COALESCE(
                    base.content ->> 'audience_age_group',
                    base.content #>> '{generation_metadata,audience_age_group}',
                    base.generation_metadata ->> 'audience_age_group',
                    'adult'
                ) IN ('youth', 'jovem', 'jovens') THEN 'youth'
                ELSE 'adult'
            END AS audience
        FROM shared_studies s
        JOIN LATERAL (
            SELECT id, content, generation_metadata, generated_by_model
            FROM study_revisions
            WHERE study_id = s.id
            ORDER BY version_number DESC
            LIMIT 1
        ) latest ON TRUE
        JOIN study_revisions base
          ON base.id = COALESCE(s.published_revision_id, latest.id)
        WHERE s.deleted_at IS NULL
          AND (
              EXISTS (
                  SELECT 1
                  FROM study_passages sp
                  JOIN bible_books b ON b.id = sp.book_id
                  WHERE sp.study_id = s.id
                    AND b.canonical_order = 1
                    AND sp.chapter_start = 15 AND sp.verse_start = 1
                    AND sp.chapter_end = 15 AND sp.verse_end = 21
              )
              OR s.passage_label IN (
                  'Gênesis 15,1-21', 'Gênesis 15:1-21', 'Gn 15,1-21'
              )
          )
        ORDER BY s.id
        FOR UPDATE OF s
    LOOP
        found_any := TRUE;

        IF candidate.status = 'published'
           AND candidate.published_revision_id IS NOT NULL
           AND candidate.latest_revision_id <> candidate.published_revision_id THEN
            skipped := skipped + 1;
            RAISE NOTICE '018: estudo % (Gênesis 15, %) pulado: há revisão pendente (%) além da publicada (%). Correção editorial manual necessária antes de republicar.',
                candidate.study_id, candidate.audience,
                candidate.latest_revision_id, candidate.published_revision_id;
            CONTINUE;
        END IF;

        IF COALESCE(candidate.base_metadata, '{}'::jsonb)
               ? 'previous_context_correction_2026_12_30' THEN
            CONTINUE;
        END IF;

        new_content := candidate.base_content;
        -- Campo geográfico antigo do infográfico não alimenta mais a caixa.
        new_content := new_content #- '{editorial_infographics,illustrated,where}';
        IF NOT (new_content ? 'near_context')
           OR jsonb_typeof(new_content -> 'near_context') <> 'object' THEN
            new_content := jsonb_set(new_content, '{near_context}', '{}'::jsonb, TRUE);
        END IF;
        preceding := COALESCE(new_content #> '{near_context,preceding_events}', '[]'::jsonb);
        IF jsonb_typeof(preceding) <> 'array' THEN
            preceding := '[]'::jsonb;
        END IF;

        IF candidate.audience = 'adult' THEN
            IF new_content ->> 'title' = adult_old_title THEN
                new_content := jsonb_set(new_content, '{title}',
                                         to_jsonb(adult_new_title), TRUE);
            ELSIF new_content ->> 'title' IS DISTINCT FROM adult_new_title THEN
                RAISE NOTICE '018: estudo % (Gênesis 15 adulto): título atual "%" preservado (não é o título antigo conhecido); confira editorialmente se ele desloca o objeto da fé.',
                    candidate.study_id, new_content ->> 'title';
            END IF;
            SELECT COALESCE(jsonb_agg(
                CASE
                    WHEN item ->> 'reference' LIKE 'Gn 14%'
                         AND COALESCE(item ->> 'connection', '') NOT LIKE '%sem filho%'
                    THEN jsonb_set(item, '{connection}', to_jsonb(
                        '“Depois destes acontecimentos” abre Gn 15. Abrão volta da vitória ainda sem filho e sem herdeiro: descendência e terra prometidas seguem por cumprir, e é nessa espera que Deus se apresenta como escudo e recompensa.'::text), TRUE)
                    ELSE item
                END ORDER BY ordinality), '[]'::jsonb)
            INTO preceding
            FROM jsonb_array_elements(preceding) WITH ORDINALITY AS t(item, ordinality);
        ELSIF candidate.audience = 'youth' THEN
            SELECT COALESCE(jsonb_agg(
                CASE
                    WHEN item ->> 'reference' LIKE 'Gn 14%'
                         AND COALESCE(item ->> 'connection', '') NOT LIKE '%sem filho%'
                    THEN jsonb_set(item, '{connection}', to_jsonb(
                        'Logo depois, Deus se apresenta como escudo e grande galardão. A vitória não resolveu a espera: Abrão continua sem filho e sem ver a promessa cumprida.'::text), TRUE)
                    ELSE item
                END ORDER BY ordinality), '[]'::jsonb)
            INTO preceding
            FROM jsonb_array_elements(preceding) WITH ORDINALITY AS t(item, ordinality);
        ELSE
            -- Infantil: a fonte era vaga ("viagem difícil") e não nomeava
            -- resgate, bênção nem a espera. Substitui só se ainda estiver
            -- inadequada; edição posterior adequada é preservada.
            IF preceding::text NOT LIKE '%Melquisedeque%'
               OR preceding::text NOT LIKE '%sem filho%' THEN
                preceding := jsonb_build_array(jsonb_build_object(
                    'reference', 'Gn 14,14-24',
                    'event', 'Abrão resgatou seu sobrinho Ló e, na volta, Melquisedeque o abençoou; Abrão não quis as riquezas do rei de Sodoma.',
                    'connection', 'Mas ele ainda não tinha filho e esperava Deus cumprir a promessa.',
                    'evidence_level', 'explicit'
                ));
            END IF;
        END IF;
        new_content := jsonb_set(new_content, '{near_context,preceding_events}',
                                 preceding, TRUE);

        IF new_content = candidate.base_content
           AND NOT (candidate.audience = 'adult'
                    AND candidate.study_title = adult_old_title) THEN
            CONTINUE;
        END IF;

        new_metadata := COALESCE(candidate.base_metadata, '{}'::jsonb)
            || jsonb_build_object(
                'previous_context_correction_2026_12_30', jsonb_build_object(
                    'audience', candidate.audience,
                    'base_revision_id', candidate.base_revision_id,
                    'rule', 'Onde estamos na história deriva de near_context.preceding_events; geografia fica no mapa.'
                )
            );

        INSERT INTO study_revisions (
            study_id, version_number, content, generated_by_model,
            generation_metadata, created_by, change_summary
        )
        SELECT candidate.study_id,
               COALESCE(MAX(version_number), 0) + 1,
               new_content,
               candidate.generated_by_model,
               new_metadata,
               NULL,
               'Correção 018: contexto anterior de Gênesis 15 (depois de Gn 14, Abrão ainda sem filho/herdeiro) e título adulto claro, sem deslocar o objeto da fé.'
        FROM study_revisions
        WHERE study_id = candidate.study_id
        RETURNING id INTO new_revision_id;

        -- Mapa continua visível na manutenção e no pôster: clona as linhas
        -- da revisão base para a nova (vetorial renderiza pelo map_plan;
        -- storage_filename nulo evita duplicar arquivo/unicidade).
        INSERT INTO study_maps (
            study_id, revision_id, title, event_description, map_type,
            map_plan, prompt, storage_filename, model_name, status,
            created_by, reviewed_by, created_at, reviewed_at
        )
        SELECT study_id, new_revision_id, title, event_description, map_type,
               map_plan, prompt, NULL, model_name, status,
               created_by, reviewed_by, created_at, reviewed_at
        FROM study_maps
        WHERE study_id = candidate.study_id
          AND revision_id = candidate.base_revision_id;

        UPDATE shared_studies
        SET title = CASE
                WHEN candidate.audience = 'adult' AND title = adult_old_title
                     AND new_content ->> 'title' IN (adult_old_title, adult_new_title)
                THEN adult_new_title ELSE title END,
            published_revision_id = CASE
                WHEN status = 'published' THEN new_revision_id
                ELSE published_revision_id END,
            updated_at = NOW()
        WHERE id = candidate.study_id;

        INSERT INTO audit_logs (actor_user_id, action, entity_type, entity_id, details)
        VALUES (
            NULL,
            'study.previous_context_corrected',
            'shared_study',
            candidate.study_id::text,
            jsonb_build_object(
                'migration', '018',
                'audience', candidate.audience,
                'base_revision_id', candidate.base_revision_id,
                'new_revision_id', new_revision_id,
                'published', candidate.status = 'published'
            )
        );

        corrected := corrected + 1;
        RAISE NOTICE '018: estudo % (Gênesis 15, %) corrigido na revisão %.',
            candidate.study_id, candidate.audience, new_revision_id;
    END LOOP;

    IF NOT found_any THEN
        RAISE NOTICE '018: nenhum estudo de Gênesis 15,1-21 encontrado; nada a corrigir.';
    END IF;
    RAISE NOTICE '018: % estudo(s) de Gênesis 15 corrigido(s), % pulado(s) por revisão pendente.',
        corrected, skipped;
END $$;

INSERT INTO schema_migrations (version, description)
VALUES ('018', 'Onde estamos na história: contexto anterior de Gênesis 15 e título adulto claro')
ON CONFLICT (version) DO NOTHING;
