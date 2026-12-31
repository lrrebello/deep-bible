-- Gênesis 16: mapa regional honesto para Beer-Laai-Roi.
-- Lucas pediu usar a marcação já existente de localização possível/aproximada
-- em vez de deixar a aba Mapa vazia. O texto diz: fonte no caminho de Sur
-- (Gn 16,7), poço entre Cades e Berede (Gn 16,14) e ligação com o Neguebe
-- (Gn 24,62). Não diz o ponto exato. Berede não foi localizado com segurança;
-- ʿAin Muweilih é proposta não confirmada para o poço e Halutsa/Elusa é
-- associação posterior para Berede. Portanto: Berseba e Cades-Barneia entram
-- só como âncoras de orientação (não são paradas de Agar), Beer-Laai-Roi
-- entra como área possível tracejada já existente no mapa, centro apenas
-- visual e raio amplo de 35 km. Sem rota, sem visit_order, sem pino exato.
-- Aplica só aos estudos publicados 81/82/83 de Gênesis 16, na revisão
-- publicada de cada um, sem tocar conteúdo, imagens ou revisão. Idempotente:
-- se já houver mapa aprovado com locais verificados nessa revisão, não mexe.
DO $$
DECLARE
    candidate RECORD;
    map_title TEXT;
    event_text TEXT;
    uncertainty_text TEXT;
    beer_note TEXT;
    anchor_note TEXT;
    cades_note TEXT;
    plan JSONB;
    new_map_id BIGINT;
    inserted INTEGER := 0;
    skipped INTEGER := 0;
BEGIN
    FOR candidate IN
        SELECT
            s.id AS study_id,
            COALESCE(s.published_revision_id, latest.id) AS revision_id,
            CASE
                WHEN COALESCE(
                    base.content ->> 'audience_age_group',
                    base.content #>> '{generation_metadata,audience_age_group}',
                    base.generation_metadata ->> 'audience_age_group',
                    CASE s.id WHEN 83 THEN 'child' WHEN 82 THEN 'youth' ELSE 'adult' END
                ) IN ('child', 'crianca', 'criança', 'infantil') THEN 'child'
                WHEN COALESCE(
                    base.content ->> 'audience_age_group',
                    base.content #>> '{generation_metadata,audience_age_group}',
                    base.generation_metadata ->> 'audience_age_group',
                    CASE s.id WHEN 83 THEN 'child' WHEN 82 THEN 'youth' ELSE 'adult' END
                ) IN ('youth', 'jovem', 'jovens') THEN 'youth'
                ELSE 'adult'
            END AS audience
        FROM shared_studies s
        JOIN LATERAL (
            SELECT id FROM study_revisions
            WHERE study_id = s.id
            ORDER BY version_number DESC
            LIMIT 1
        ) latest ON TRUE
        JOIN study_revisions base
          ON base.id = COALESCE(s.published_revision_id, latest.id)
        WHERE s.id IN (81, 82, 83)
          AND s.deleted_at IS NULL
          AND s.status = 'published'
          AND (
              EXISTS (
                  SELECT 1
                  FROM study_passages sp
                  JOIN bible_books b ON b.id = sp.book_id
                  WHERE sp.study_id = s.id
                    AND b.canonical_order = 1
                    AND sp.chapter_start = 16
                    AND sp.chapter_end = 16
              )
              OR s.passage_label IN (
                  'Gênesis 16', 'Gênesis 16,1-16', 'Gênesis 16:1-16',
                  'Gn 16', 'Gn 16,1-16'
              )
          )
        ORDER BY s.id
        FOR UPDATE OF s
    LOOP
        IF EXISTS (
            SELECT 1 FROM study_maps m
            WHERE m.study_id = candidate.study_id
              AND m.revision_id = candidate.revision_id
              AND m.status = 'approved'
              AND jsonb_typeof(m.map_plan -> 'verified_locations') = 'array'
              AND jsonb_array_length(m.map_plan -> 'verified_locations') > 0
        ) THEN
            skipped := skipped + 1;
            RAISE NOTICE '019: estudo % já tem mapa aprovado com locais na revisão publicada; nada alterado.',
                candidate.study_id;
            CONTINUE;
        END IF;

        IF candidate.audience = 'child' THEN
            map_title := 'Onde Agar foi encontrada?';
            event_text := 'Agar fugiu para o deserto e Deus a encontrou junto a uma fonte no caminho de Sur.';
            uncertainty_text := 'O círculo tracejado mostra a região onde o poço pode ter ficado. Ninguém sabe o lugar exato: o meio do círculo não é o poço. Berseba e Cades ajudam a se orientar no mapa; a Bíblia não diz que Agar passou por essas cidades.';
            beer_note := 'Poço ligado ao encontro de Agar com Deus. A Bíblia diz que ele ficava entre Cades e Berede, mas hoje ninguém sabe o lugar exato. O círculo mostra só a região possível.';
            anchor_note := 'Cidade conhecida ao norte, só para ajudar a se orientar. A Bíblia não diz que Agar passou por Berseba neste capítulo.';
            cades_note := 'Lugar do deserto citado para situar o poço. Também ajuda a se orientar; não é uma parada de Agar na história.';
        ELSIF candidate.audience = 'youth' THEN
            map_title := 'Agar no caminho de Sur — área possível';
            event_text := 'Agar foge em direção ao Egito, é encontrada junto a uma fonte no caminho de Sur e o poço recebe o nome Beer-Laai-Roi.';
            uncertainty_text := 'O texto situa a fonte no caminho de Sur e o poço entre Cades e Berede, no Neguebe. Como Berede não foi localizado com segurança e ʿAin Muweilih é só uma proposta para o poço, a área tracejada mostra a região possível; o centro é apenas referência visual, não o ponto exato nem uma rota de Agar.';
            beer_note := 'Área possível do poço, não ponto exato. ʿAin Muweilih, a oeste da área de Cades, foi proposto, mas sem confirmação.';
            anchor_note := 'Âncora conhecida ao norte para orientação. Gênesis 16 não afirma que Agar passou por Berseba.';
            cades_note := 'Marco citado em Gn 16,14. Cades-Barneia é geralmente associado à área de Tell el-Qudeirat/ʿAin el-Qudeirat, com ʿAin Qedeis como alternativa; aqui é só referência, não parada de Agar.';
        ELSE
            map_title := 'Agar no caminho de Sur e Beer-Laai-Roi — área possível';
            event_text := 'Fuga de Agar em direção ao Egito, encontro junto à fonte no caminho de Sur e nomeação do poço Beer-Laai-Roi, situado pelo texto entre Cades e Berede.';
            uncertainty_text := 'O que o texto diz: fonte no caminho de Sur (Gn 16,7), poço entre Cades e Berede (Gn 16,14) e ligação posterior com o Neguebe (Gn 24,62; 25,11). O que é proposta: ʿAin Muweilih, a oeste da área de Cades, para o poço, sem confirmação por inscrição ou escavação; Halutsa/Elusa como associação posterior de Berede nos Targuns. O que é inferência visual: o centro da área tracejada apenas resume esse corredor ao sul de Berseba. Não é o ponto do poço, não cobre todas as propostas extremas e não desenha a rota de Agar.';
            beer_note := 'Área possível, não ponto exato: centro visual no corredor ao sul de Berseba, entre a área de Cades e as propostas ligadas a Berede/Elusa; ʿAin Muweilih permanece proposta não confirmada.';
            anchor_note := 'Âncora geográfica conhecida ao norte. Gênesis 16 não nomeia Berseba nem afirma passagem de Agar por ali; serve só para orientação regional.';
            cades_note := 'Marco textual de Gn 16,14, não parada de Agar. A identificação predominante de Cades-Barneia fica na área de Tell el-Qudeirat/ʿAin el-Qudeirat; ʿAin Qedeis é alternativa registrada.';
        END IF;

        plan := jsonb_build_object(
            'event', map_title,
            'map_type', 'regional_context',
            'period_label', 'Patriarcas — deserto ao sul de Canaã',
            'route_stages', jsonb_build_array(
                jsonb_build_object(
                    'place', 'Berseba', 'reference', 'Âncora de orientação',
                    'confidence', 'high', 'identification_basis', 'archaeological_identification',
                    'geographic_role', 'historical_reference', 'note', anchor_note
                ),
                jsonb_build_object(
                    'place', 'Beer-Laai-Roi (área possível)', 'reference', 'Gn 16,7.14',
                    'confidence', 'disputed', 'uncertainty_radius_m', 35000,
                    'identification_basis', 'regional_marker',
                    'geographic_role', 'narrative_setting', 'note', beer_note
                ),
                jsonb_build_object(
                    'place', 'Cades-Barneia', 'reference', 'Gn 16,14',
                    'confidence', 'disputed', 'uncertainty_radius_m', 8000,
                    'identification_basis', 'scholarly_hypothesis',
                    'geographic_role', 'historical_reference', 'note', cades_note
                )
            ),
            'context_places', jsonb_build_array(
                jsonb_build_object(
                    'name', 'Berede', 'reference', 'Gn 16,14',
                    'confidence', 'disputed', 'identification_basis', 'scholarly_hypothesis',
                    'geographic_role', 'historical_reference',
                    'note', 'Segundo marco do versículo, sem localização segura; por isso não recebe ponto próprio. Associações posteriores incluem Halutsa/Elusa.'
                ),
                jsonb_build_object(
                    'name', 'Caminho de Sur', 'reference', 'Gn 16,7',
                    'confidence', 'approximate', 'identification_basis', 'biblical_text',
                    'geographic_role', 'journey_stop',
                    'note', 'Rota desértica em direção à fronteira do Egito; o traçado exato não é desenhado.'
                )
            ),
            'verified_locations', jsonb_build_array(
                jsonb_build_object(
                    'id', 'beersheba', 'name', 'Berseba',
                    'modern_name', 'Tel Be''er Sheva (sítio antigo)',
                    'modern_region', 'Distrito Sul, Israel',
                    'latitude', 31.2445, 'longitude', 34.8408,
                    'confidence', 'high', 'uncertainty_radius_m', 0,
                    'identification_basis', 'archaeological_identification',
                    'geographic_role', 'historical_reference',
                    'passage', 'Âncora de orientação', 'note', anchor_note,
                    'sources', '[]'::jsonb,
                    'coordinate_origin', 'editorial_catalog', 'catalog_place_id', 'beersheba'
                ),
                jsonb_build_object(
                    'id', 'beer-lahai-roi-area', 'name', 'Beer-Laai-Roi (área possível)',
                    'modern_name', 'Centro visual no Neguebe meridional; ʿAin Muweilih é proposta não confirmada',
                    'modern_region', 'Deserto ao sul de Berseba, entre a área de Cades e o caminho de Sur',
                    'latitude', 30.8400, 'longitude', 34.4500,
                    'confidence', 'disputed', 'uncertainty_radius_m', 35000,
                    'identification_basis', 'regional_marker',
                    'geographic_role', 'narrative_setting',
                    'passage', 'Gn 16,7.14', 'note', beer_note,
                    'sources', jsonb_build_array(
                        jsonb_build_object(
                            'label', 'BiblicalTraining Library – Beer Lahai Roi',
                            'url', 'https://www.biblicaltraining.org/library/beer-lahai-roi',
                            'note', 'Resume caminho de Sur, entre Cades e Berede e Neguebe; ʿAin Muweilih é proposta sem confirmação e o local exato permanece incerto.',
                            'source_type', 'modern_reference', 'evidence_role', 'alternative_hypothesis'
                        ),
                        jsonb_build_object(
                            'label', 'BiblicalTraining Library – Bered',
                            'url', 'https://www.biblicaltraining.org/library/bered',
                            'note', 'Berede não foi localizado com certeza; associações a Hagra/Sur e Halutsa/Elusa são tradições posteriores.',
                            'source_type', 'modern_reference', 'evidence_role', 'alternative_hypothesis'
                        ),
                        jsonb_build_object(
                            'label', 'OpenBible.info – Ain Muweileh',
                            'url', 'https://www.openbible.info/geo/modern/m9398f2',
                            'note', 'Coordenadas de ʿAin Muweileh e associação de baixa confiança com Beer-Laai-Roi.',
                            'source_type', 'modern_reference', 'evidence_role', 'alternative_hypothesis'
                        )
                    ),
                    'coordinate_origin', 'editorial_catalog', 'catalog_place_id', 'beer-lahai-roi-area'
                ),
                jsonb_build_object(
                    'id', 'kadesh-barnea', 'name', 'Cades-Barneia',
                    'modern_name', 'Tell el-Qudeirat (identificação proposta)',
                    'modern_region', 'Nordeste da península do Sinai, Egito',
                    'latitude', 30.6540, 'longitude', 34.4376,
                    'confidence', 'disputed', 'uncertainty_radius_m', 8000,
                    'identification_basis', 'scholarly_hypothesis',
                    'geographic_role', 'historical_reference',
                    'passage', 'Gn 16,14', 'note', cades_note,
                    'sources', jsonb_build_array(
                        jsonb_build_object(
                            'label', 'Israel Antiquities Authority – Excavations at Kadesh Barnea (Tell el-Qudeirat), 1976–1982',
                            'url', 'https://publications.iaa.org.il/iaareports/44/',
                            'note', 'Relatório oficial das escavações no sítio identificado como Cades-Barneia, sem eliminar propostas alternativas.',
                            'source_type', 'archaeology', 'evidence_role', 'supports_location'
                        ),
                        jsonb_build_object(
                            'label', 'Biblical Archaeology Society – Tell el-Qudeirat (Kadesh Barnea)',
                            'url', 'https://biblical-archaeology.org/en/locations/tell-el-qudeirat-kadesh-barnea/',
                            'note', 'Resume a identificação predominante e registra alternativas como Ein Qadis.',
                            'source_type', 'academic_research', 'evidence_role', 'alternative_hypothesis'
                        )
                    ),
                    'coordinate_origin', 'editorial_catalog', 'catalog_place_id', 'kadesh-barnea'
                )
            ),
            'alternative_routes', jsonb_build_array(
                jsonb_build_object(
                    'name', 'Proposta ʿAin Muweilih',
                    'description', 'Fonte a oeste da área de Cades, proposta desde o século XIX para Beer-Laai-Roi; encaixe geral com o texto, sem inscrição ou escavação que confirme.',
                    'confidence', 'disputed'
                ),
                jsonb_build_object(
                    'name', 'Berede como Halutsa/Elusa',
                    'description', 'Associação dos Targuns palestinos; Elusa é conhecida do período helenístico em diante, por isso é tradição posterior, não prova do lugar nos dias de Abraão.',
                    'confidence', 'disputed'
                )
            ),
            'uncertainty_note', uncertainty_text,
            'references', jsonb_build_array('Gn 16,7', 'Gn 16,14', 'Gn 24,62', 'Gn 25,11'),
            'visual_brief', '',
            'route_is_schematic', FALSE,
            'render_mode', 'modern_geographic',
            'imported_proposal', FALSE,
            'unresolved_places', '[]'::jsonb,
            'coordinate_status', 'curated_possible_area',
            'provenance', jsonb_build_object(
                'origin', 'curated_catalog_migration_019',
                'audience', candidate.audience,
                'rule', 'Área possível existente no mapa; centro visual, raio amplo, sem rota e sem ponto exato.'
            )
        );

        INSERT INTO study_maps (
            study_id, revision_id, title, event_description, map_type,
            map_plan, prompt, storage_filename, model_name, status,
            created_by, reviewed_by, created_at, reviewed_at
        ) VALUES (
            candidate.study_id, candidate.revision_id, map_title, event_text,
            'regional_context', plan,
            'Curadoria editorial 019: área possível de Beer-Laai-Roi a partir de Gn 16,7.14 e Gn 24,62, com âncoras Berseba/Cades-Barneia, sem rota nem ponto exato. Sem geração por IA.',
            NULL, 'curadoria-editorial', 'approved',
            NULL, NULL, NOW(), NOW()
        )
        RETURNING id INTO new_map_id;

        INSERT INTO audit_logs (actor_user_id, action, entity_type, entity_id, details)
        VALUES (
            NULL, 'study.map_curated_area_approved', 'shared_study',
            candidate.study_id::text,
            jsonb_build_object(
                'migration', '019', 'audience', candidate.audience,
                'revision_id', candidate.revision_id, 'map_id', new_map_id,
                'place', 'Beer-Laai-Roi (área possível)',
                'uncertainty_radius_m', 35000
            )
        );

        inserted := inserted + 1;
        RAISE NOTICE '019: estudo % (%) ganhou mapa regional aprovado % na revisão publicada %.',
            candidate.study_id, candidate.audience, new_map_id, candidate.revision_id;
    END LOOP;

    RAISE NOTICE '019: % mapa(s) de Gênesis 16 inserido(s), % pulado(s) por já haver mapa aprovado.',
        inserted, skipped;
END $$;

INSERT INTO schema_migrations (version, description)
VALUES ('019', 'Gênesis 16: Beer-Laai-Roi como área possível tracejada, sem ponto exato nem rota')
ON CONFLICT (version) DO NOTHING;
