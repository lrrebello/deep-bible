"""Vitrine pública: infográfico e abas sem conta, completo só logado."""

from app.services.studies.public_access import (
    can_read_full_study, public_study_content,
)


def _content():
    return {
        "title": "Deus guarda quem abre a mão",
        "subtitle": "Um caminho devocional",
        "summary": "Resumo que fecha o arco.",
        "passage_label": "Gênesis 13",
        "translation": "ARA",
        "audience_age_group": "adult",
        "visual_purpose": "bastidor",
        "structure": [{"title": "Etapa", "reference": "Gn 13,1-4",
                       "explanation": "O que a etapa mostra."}],
        "visual_scenes": [{"title": "Cena", "caption": "Legenda do leitor.",
                           "image_brief": "briefing secreto"}],
        "interpretive_context": {
            "geographical_context": "Entre Betel e Ai.",
            "original_meaning": "O sentido para os primeiros ouvintes.",
            "literary_context": "Contexto literário completo.",
            "theological_context": "Contexto teológico completo.",
        },
        "characters": [{"name": "Abrão", "role": "Patriarca",
                        "notes": "Notas longas do estudo completo."}],
        "historical_context": [{"title": "Época", "period": "Patriarcas",
                                "content": "Texto completo do contexto."}],
        "cross_references": [{"reference": "Gn 12,7", "text": "Versículo.",
                              "relationship": "Relação explicada."}],
        "pastoral_reflections": ["Primeira reflexão do pôster.",
                                 "Segunda reflexão do estudo completo."],
        "theological_topics": [{"topic": "Confiança", "interpretations": [
            {"position": "Leitura", "explanation": "Explicação da aba."}]}],
        "historical_interpretations": [{
            "author": "Calvino", "summary": "Síntese.",
            "connection_to_passage": "Ligação.",
            "research_note": "nota de conferência"}],
        "traditions_and_evidence": [{"tradition_or_claim": "Tradição",
                                     "description": "Descrição.",
                                     "evidence": "Evidências."}],
        "geography": [{"place_name": "Betel", "note": "Lugar do relato."}],
        "visualizations": {
            "geography": {"points": [], "historical_atlas": {"key": "x"}},
            "infographic": [{"title": "derivado"}],
        },
        "exegetical_analysis": {"main_thesis": "Tese completa."},
        "near_context": {"preceding_events": [{"event": "Antes"}]},
        "original_language_notes": [{"original_text": "אברם"}],
        "text_observations": [{"title": "Observação", "content": "Texto."}],
        "limitations": ["Limitação."],
        "sources_to_verify": [{"source": "Fonte"}],
        "image_proposals": [{"data_base64": "segredo"}],
        "map_proposal": {"places": []},
        "generation_metadata": {"audience_age_group": "adult",
                                "model": "modelo-secreto"},
        "campo_novo_futuro": "não pode vazar por padrão",
    }


def test_public_content_is_infographic_and_tabs_only():
    public = public_study_content(_content())

    # Infográfico e abas continuam inteiros.
    assert public["title"] == "Deus guarda quem abre a mão"
    assert public["structure"][0]["explanation"] == "O que a etapa mostra."
    assert public["visual_scenes"][0]["caption"] == "Legenda do leitor."
    assert public["theological_topics"][0]["topic"] == "Confiança"
    assert public["historical_interpretations"][0]["author"] == "Calvino"
    assert public["traditions_and_evidence"][0]["evidence"] == "Evidências."
    assert public["geography"][0]["place_name"] == "Betel"
    assert public["visualizations"]["geography"]["historical_atlas"]
    assert public["pastoral_reflections"] == ["Primeira reflexão do pôster."]

    # Estudo completo e bastidor não saem do servidor.
    for key in ("exegetical_analysis", "near_context",
                "original_language_notes", "text_observations",
                "limitations", "sources_to_verify", "image_proposals",
                "map_proposal", "visual_purpose", "campo_novo_futuro"):
        assert key not in public
    assert "image_brief" not in public["visual_scenes"][0]
    assert "research_note" not in public["historical_interpretations"][0]
    assert "notes" not in public["characters"][0]
    assert "content" not in public["historical_context"][0]
    assert "relationship" not in public["cross_references"][0]
    assert "theological_context" not in public["interpretive_context"]
    assert "infographic" not in public["visualizations"]
    assert public["generation_metadata"] == {"audience_age_group": "adult"}


def test_public_content_does_not_mutate_original():
    content = _content()
    public_study_content(content)
    assert content["pastoral_reflections"][1].startswith("Segunda")
    assert content["visual_scenes"][0]["image_brief"] == "briefing secreto"


def test_pending_account_reads_full_rejected_does_not():
    assert can_read_full_study({"approval_status": "pending"}) is True
    assert can_read_full_study({"approval_status": "approved"}) is True
    assert can_read_full_study({"approval_status": "rejected"}) is False
    assert can_read_full_study(None) is False


def test_child_reader_is_slim_even_with_old_academic_content():
    """Infantil enxuto: história/jogos atravessam; academia antiga, não."""
    from app.services.studies.public_access import child_reader_content

    content = _content()
    content["audience_age_group"] = "child"
    content["visual_scenes"][0]["description"] = "Abrão reparte a terra com Ló."
    for public in (public_study_content(content), child_reader_content(content)):
        assert public["audience_format"] == "child_slim"
        assert public["theological_topics"] == []
        assert public["historical_interpretations"] == []
        assert public["traditions_and_evidence"] == []
        assert public["original_language_notes"] == []
        assert public["visual_scenes"][0]["description"]
        assert public["characters"][0]["name"] == "Abrão"
        assert len(public["pastoral_reflections"]) == 2
        assert "literary_context" not in public["interpretive_context"]
    # O conteúdo guardado não foi apagado pela projeção.
    assert content["theological_topics"]
