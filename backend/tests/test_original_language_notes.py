from app.services.ai.client import STUDY_RESPONSE_SCHEMA
from app.services.ai.study_prompt import SYSTEM_PROMPT
from app.services.studies.visualizations import build_visualizations


def test_original_language_notes_are_a_compact_structured_study_section():
    required = set(STUDY_RESPONSE_SCHEMA["required"])
    assert "original_language_notes" in required
    section = STUDY_RESPONSE_SCHEMA["properties"]["original_language_notes"]
    fields = set(section["items"]["required"])
    assert {
        "language", "kind", "original_text", "transliteration", "grammatical_form",
        "contextual_meaning", "translation_note", "interpretive_significance",
        "references", "confidence",
    }.issubset(fields)
    assert "maxItems" not in section
    assert section["items"]["properties"]["language"]["enum"] == ["greek", "hebrew", "aramaic"]
    assert section["items"]["properties"]["kind"]["enum"] == [
        "lexical", "grammatical", "literary", "textual_variant"
    ]


def test_original_language_guidance_uses_relevance_filter_and_requires_caution():
    assert "Não há quantidade mínima ou máxima" in SYSTEM_PROMPT
    assert "qual aspecto do sentido ou da interpretação fica concretamente mais claro" in SYSTEM_PROMPT
    assert "não deduza doutrina da raiz" in SYSTEM_PROMPT
    assert "agapáō/philéō" in SYSTEM_PROMPT
    assert "Esta seção pertence ao estudo completo, não ao resumo gráfico" in SYSTEM_PROMPT


def test_original_language_notes_do_not_leak_into_infographic_data():
    study = {
        "title": "Teste",
        "summary": "Resumo",
        "structure": [{"title": "Unidade", "reference": "João 21", "explanation": "Explicação"}],
        "original_language_notes": [{
            "language": "greek", "kind": "lexical", "original_text": "ἀγαπάω",
            "transliteration": "agapaō", "grammatical_form": "Verbo",
            "contextual_meaning": "Amar", "translation_note": "Nuance lexical",
            "interpretive_significance": "Ajuda a ler o diálogo", "references": ["João 21:15"],
            "confidence": "probable",
        }],
    }
    visualizations = build_visualizations(study)
    assert "original_language_notes" not in visualizations
    assert all("agapaō" not in str(item) for item in visualizations["infographic"])


def test_exegetical_analysis_is_a_required_argument_not_a_restatement():
    required = set(STUDY_RESPONSE_SCHEMA["required"])
    assert "exegetical_analysis" in required
    section = STUDY_RESPONSE_SCHEMA["properties"]["exegetical_analysis"]
    assert set(section["required"]) == {
        "central_question", "main_thesis", "development", "alternative_readings"
    }
    development = section["properties"]["development"]["items"]
    assert set(development["required"]) == {
        "reference", "observation", "reasoning", "interpretation", "limits"
    }
    assert "Não escreva apenas" in SYSTEM_PROMPT
    assert "EXEGESE: NÚCLEO DO ESTUDO" in SYSTEM_PROMPT


def test_prompt_requires_a_final_coherence_review():
    assert "REVISÃO DE COERÊNCIA ANTES DA RESPOSTA" in SYSTEM_PROMPT
    assert "cada interpretação importante está ligada a uma observação" in SYSTEM_PROMPT
    assert "aplicações decorrem do sentido original" in SYSTEM_PROMPT


def test_near_context_is_required_and_distinguishes_text_from_inference():
    required = set(STUDY_RESPONSE_SCHEMA["required"])
    assert "near_context" in required
    section = STUDY_RESPONSE_SCHEMA["properties"]["near_context"]
    assert set(section["required"]) == {
        "preceding_events", "later_developments", "character_trajectories", "narrative_echoes"
    }
    trajectory = section["properties"]["character_trajectories"]["items"]
    assert "textual_emotional_evidence" in trajectory["required"]
    assert "cautious_inference" in trajectory["required"]
    assert "trajetória dos personagens" in SYSTEM_PROMPT
    assert "Não invente episódios, falas, datas ou sentimentos" in SYSTEM_PROMPT


def test_context_fetcher_uses_selected_translation_and_limits_context_window():
    import inspect
    from app.api.v1.studies import _load_narrative_context
    source = inspect.getsource(_load_narrative_context)
    assert "range(max(1, start_chapter - 3), start_chapter)" in source
    assert "remaining_chars = 5000" in source
    assert "chosen = verses[-14:]" in source
    assert "chosen = verses[:14]" in source
    assert "payload.version_code" in source


def test_parser_rejects_studies_without_contextual_exegesis():
    import pytest
    from app.api.v1.studies import _parse_json_response

    with pytest.raises(RuntimeError, match="seções obrigatórias"):
        _parse_json_response('{"title":"Teste","summary":"Resumo"}')


def test_parser_rejects_an_empty_exegetical_argument():
    import json
    import pytest
    from app.api.v1.studies import _parse_json_response

    payload = {
        "title": "Teste",
        "summary": "Resumo",
        "interpretive_context": {},
        "exegetical_analysis": {
            "central_question": "Pergunta",
            "main_thesis": "Tese",
            "development": [],
        },
        "near_context": {
            "preceding_events": [], "later_developments": [],
            "character_trajectories": [], "narrative_echoes": [],
        },
    }
    with pytest.raises(RuntimeError, match="análise exegética veio incompleta"):
        _parse_json_response(json.dumps(payload))


def test_map_planning_is_excluded_from_initial_study_generation():
    assert "geography_map" not in STUDY_RESPONSE_SCHEMA["properties"]
    assert "geography_map" not in STUDY_RESPONSE_SCHEMA["required"]
    assert "A primeira geração do estudo não deve planejar nem descrever mapas." in SYSTEM_PROMPT
    assert "Não produza geography_map" in SYSTEM_PROMPT
    assert "geography: inclua apenas lugares relevantes" in SYSTEM_PROMPT


def test_study_request_does_not_duplicate_audience_guidance():
    import inspect
    from app.services.ai.study_prompt import build_messages

    messages = build_messages("João 21:15–17", "NAA", "Texto bíblico", "adult", [])
    assert "audience_guidance" not in messages[1]["content"]
    assert "instruction" not in messages[1]["content"]
    assert "PÚBLICO: adulto" in messages[0]["content"]


def test_traditions_array_is_always_required_even_when_empty():
    from app.services.ai.client import STUDY_RESPONSE_SCHEMA

    assert "traditions_and_evidence" in STUDY_RESPONSE_SCHEMA["required"]
    assert 'A chave "traditions_and_evidence" DEVE aparecer sempre no JSON principal.' in SYSTEM_PROMPT
    assert '"traditions_and_evidence": []' in SYSTEM_PROMPT
    assert "Nunca omita a chave" in SYSTEM_PROMPT



def test_structural_planner_has_a_small_strict_schema_and_adapts_by_genre():
    from app.services.ai.study_planner import STUDY_PLAN_SCHEMA, build_study_plan_messages, parse_study_plan

    required = set(STUDY_PLAN_SCHEMA["required"])
    assert required == {
        "selection_scope", "dominant_genres", "primary_focus", "central_question",
        "units", "method_focus", "deemphasize",
        "title", "subtitle", "summary", "main_thesis", "interpretive_context",
    }
    messages = build_study_plan_messages(
        "João 18–21",
        [{"reference": "João 18–21", "book_id": 43, "chapter_start": 18, "chapter_end": 21}],
        "Texto bíblico",
    )
    assert "NÃO escreva o estudo" in messages[0]["content"]
    assert "restauração de Pedro" in messages[0]["content"]
    import json
    plan = parse_study_plan(json.dumps({
        "selection_scope": "multi_chapter",
        "dominant_genres": ["narrativa"],
        "primary_focus": "Prisão, morte e ressurreição de Jesus",
        "central_question": "Como João apresenta a paixão e a vitória de Jesus?",
        "units": [
            {"reference": "João 18–20", "title": "Paixão e ressurreição", "role": "central"},
            {"reference": "João 21:15–17", "title": "Restauração de Pedro", "role": "secondary"},
        ],
        "method_focus": ["progressão narrativa", "ecos literários"],
        "deemphasize": ["Não transformar Pedro no tema principal da seleção"],
    }))
    assert plan["units"][1]["role"] == "secondary"


def test_full_study_prompt_receives_structural_plan():
    from app.services.ai.study_prompt import build_messages

    plan = {"primary_focus": "Prisão, morte e ressurreição de Jesus", "units": []}
    messages = build_messages("João 18–21", "NAA", "Texto bíblico", "adult", [], plan)
    assert "structural_study_plan" in messages[1]["content"]
    assert "Prisão, morte e ressurreição de Jesus" in messages[1]["content"]
