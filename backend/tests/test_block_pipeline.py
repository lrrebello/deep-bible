"""Testes do pipeline por blocos (chat_completion e validators mockados).

validators.py é de outra frente e pode ainda não existir: aqui os dois
validadores são sempre mockados via monkeypatch nos globais do módulo.
"""
import copy
import json
import re

import pytest

from app.services.ai import block_pipeline
from app.services.ai.block_pipeline import BLOCK_ORDER, generate_block_study

PASSAGES = [{
    "reference": "João 19–21",
    "text": (
        "João 19\n30. Está consumado.\n\n"
        "João 21\n15. Apascenta os meus cordeiros.\n"
        "17. Senhor, tu sabes tudo; tu sabes que te amo."
    ),
}]

ANCHORS = {
    "pergunta_central": (
        "Como a restauração de Pedro responde às suas negações sem apagar "
        "o custo do discipulado anunciado no texto?"
    ),
    "tese": (
        "O texto apresenta a restauração de Pedro como graça que o "
        "recomissiona ao cuidado do rebanho, ligando perdão e missão em vez "
        "de tratar a queda como ponto final."
    ),
    "estrutura": [
        {"referencia": "Jo 19,30", "titulo": "Consumação",
         "funcao_no_argumento": "Fecha a missão de Jesus na cruz."},
        {"referencia": "Jo 21,15-17", "titulo": "Restauração",
         "funcao_no_argumento": "Recomissiona Pedro após as negações."},
    ],
    "entidades": [
        {"nome": "Jesus", "papel_no_texto": "Ressuscitado que restaura Pedro.", "nota": ""},
        {"nome": "Pedro", "papel_no_texto": "Discípulo restaurado e recomissionado.",
         "nota": "Negou Jesus três vezes antes da crucificação."},
    ],
    "decisoes_interpretativas": ["Ler Jo 21 como restauração, não como punição."],
    "pontos_discutidos": ["Sentido da alternância de verbos de amor em Jo 21."],
    "contexto_anterior": [
        {"referencia": "Jo 18,1-40",
         "acontecimento": "Pedro negou Jesus três vezes na noite da prisão.",
         "conexao": "A restauração encontra Pedro depois da queda, não antes dela."},
    ],
}

BLOCK_RESPONSES = {
    "contexto_historico": {
        "afirmacoes": [
            {"afirmacao": "A crucificação era execução sob autoridade romana.",
             "ancora": "Jo 19,30", "confianca": "consenso",
             "lugares": [{"nome": "Gólgota", "nota": "Lugar da crucificação."}]},
            {"afirmacao": "O cuidado de rebanhos era imagem conhecida de liderança.",
             "ancora": "Jo 21,15", "confianca": "discutido"},
        ],
        "discordancia_das_ancoras": [],
        "limites": ["Não estabelece detalhes do processo romano além do texto."],
    },
    "analise_literaria": {
        "observacoes": [
            {"observacao": "A pergunta repetida a Pedro ecoa as três negações.",
             "ancora": "Jo 21,17", "confianca": "provavel",
             "ecos": [{"referencia_anterior": "Jo 18,17",
                       "referencia_atual": "Jo 21,17",
                       "detalhe": "Três negações e três perguntas.",
                       "significado": "Restauração espelha a queda."}]},
            {"observacao": "A declaração final de Jesus fecha a cena da cruz.",
             "ancora": "Jo 19,30", "confianca": "consenso"},
        ],
        "discordancia_das_ancoras": ["A estrutura das âncoras subestima o eco das negações."],
        "limites": ["Não estabelece intenção autoral além dos ecos textuais."],
    },
    "teologia": {
        "temas": [
            {"tema": "Testemunho",
             "analise": "O testemunho de Pedro é restaurado; Sl 41,9 ilumina a traição anterior.",
             "ancora": "Jo 21,15", "confianca": "provavel"},
            {"tema": "Graça e missão",
             "analise": "O perdão vem acompanhado de tarefa pastoral concreta.",
             "ancora": "Jo 21,17", "confianca": "consenso"},
        ],
        "discordancia_das_ancoras": [],
        "limites": ["Não sistematiza uma doutrina completa de restauração."],
    },
    "linguas_originais": {
        "termos": [
            {"termo": "ποίμαινε", "transliteracao": "poimaine",
             "sentido": "apascenta, cuida como pastor",
             "forma_gramatical": "presente do imperativo, 2ª pessoa do singular",
             "nota_traducao": "Traduzido por 'apascenta' ou 'cuida'.",
             "relevancia": "Liga restauração a cuidado contínuo do rebanho.",
             "ancora": "Jo 21,15", "confianca": "provavel"},
        ],
        "discordancia_das_ancoras": [],
        "limites": ["Não resolve a alternância dos verbos de amor."],
    },
    "tradicoes": {
        "divergencias": [
            {"ponto": "Distinção rígida entre os verbos de amor em Jo 21",
             "posicoes": [
                 {"posicao": "Há distinção teológica deliberada.",
                  "defensores": "parte dos comentaristas"},
                 {"posicao": "É variação estilística do evangelista.",
                  "defensores": "outros comentaristas"},
             ],
             "ancora": "Jo 21,17", "confianca": "discutido"},
        ],
        "discordancia_das_ancoras": [],
        "limites": ["Não atribui posições a obras específicas sem verificação."],
    },
    "aplicacao": {
        "aplicacoes": [
            {"aplicacao": "Quem caiu pode ser restaurado para servir, não apenas perdoado.",
             "base_no_texto": "Jo 21,15", "confianca": "provavel"},
            {"aplicacao": "Amor a Jesus se expressa em cuidado concreto com pessoas.",
             "base_no_texto": "Jo 21,17", "confianca": "consenso"},
        ],
        "discordancia_das_ancoras": [],
        "limites": ["Não promete restauração de cargos em toda situação."],
    },
}

SYNTHESIS = {
    "title": "Restaurado para apascentar",
    "subtitle": "Graça e missão em João 19–21",
    "visual_purpose": "Ilustrar restauração e cuidado, sem cena inventada.",
    "summary": (
        "O estudo percorre a consumação na cruz e a restauração de Pedro, "
        "mostrando como os blocos histórico, literário e teológico se costuram."
    ),
    "interpretive_context": {
        "literary_context": "Fecho narrativo do evangelho.",
        "book_context": "Epílogo após a ressurreição.",
        "speaker_and_audience": "Jesus ressuscitado fala a Pedro.",
        "historical_cultural_context": "Execução romana e imagem pastoril.",
        "geographical_context": "Cena à beira do mar, segundo o capítulo.",
        "biblical_canonical_context": "Eco da traição anunciada.",
        "theological_context": "Graça que recomissiona.",
        "original_meaning": "Restauração ligada a missão pastoral.",
        "interpretive_limits": "Não resolve a alternância dos verbos de amor.",
    },
    "development": [
        {"reference": "Jo 19,30", "observation": "Jesus declara a consumação.",
         "reasoning": "Fecha a missão narrada.", "interpretation": "Base da restauração posterior.",
         "limits": "Não detalha o processo romano."},
        {"reference": "Jo 21,15", "observation": "Pedro recebe a tarefa de apascentar.",
         "reasoning": "Perdão e missão aparecem juntos.",
         "interpretation": "Restauração é recomissionamento.",
         "limits": "Não promete restauração de cargos sempre."},
    ],
    "alternative_readings": [
        {"reading": "Jo 21 como apêndice sem função teológica",
         "arguments": "O capítulo viria após um fecho em Jo 20.",
         "assessment": "Registrada como leitura alternativa, sem consenso."},
    ],
}


class FakeChat:
    """chat_completion falso: despacha pelo marcador ETAPA do prompt."""

    def __init__(self, overrides=None):
        self.overrides = overrides or {}
        self.calls = []
        self.messages = {}

    def __call__(self, base_url, api_key, model, messages, timeout=120,
                 response_schema=None, max_completion_tokens=None):
        user = messages[-1]["content"] if messages[-1]["role"] == "user" else messages[1]["content"]
        # Na correção de JSON, a última mensagem é a instrução de correção;
        # o marcador ETAPA está na primeira mensagem do usuário.
        first_user = next(m["content"] for m in messages if m["role"] == "user")
        stage = re.search(r"ETAPA: (\S+)", first_user).group(1)
        self.calls.append(stage)
        self.messages.setdefault(stage, []).append(messages)

        if stage in self.overrides:
            value = self.overrides[stage]
            if isinstance(value, list):
                value = value.pop(0)
            if isinstance(value, Exception):
                raise value
            if callable(value):
                value = value(stage, messages)
            return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)

        if stage == "ancoras":
            return json.dumps(copy.deepcopy(ANCHORS), ensure_ascii=False)
        if stage.startswith("bloco:"):
            return json.dumps(
                copy.deepcopy(BLOCK_RESPONSES[stage.split(":", 1)[1]]),
                ensure_ascii=False,
            )
        if stage.startswith("verificacao:"):
            indices = [int(i) for i in re.findall(r'"indice": (\d+)', user)]
            verdicts = [
                {"indice": i, "veredito": "mantem", "motivo": "Sobrevive ao texto.",
                 "texto_qualificado": "", "nova_confianca": ""}
                for i in range(max(indices) + 1) if indices
            ]
            return json.dumps({"vereditos": verdicts}, ensure_ascii=False)
        if stage == "sintese":
            return json.dumps(copy.deepcopy(SYNTHESIS), ensure_ascii=False)
        raise AssertionError(f"etapa inesperada: {stage}")


@pytest.fixture(autouse=True)
def mock_validators(monkeypatch):
    monkeypatch.setattr(block_pipeline, "VERIFICATION_RETRY_DELAYS", (0.0, 0.0, 0.0))
    monkeypatch.setattr(block_pipeline, "BLOCK_RETRY_DELAYS", (0.0, 0.0))
    monkeypatch.setattr(block_pipeline, "SYNTHESIS_RETRY_DELAYS", (0.0, 0.0))
    monkeypatch.setattr(block_pipeline, "validate_text_references", lambda text: [])
    monkeypatch.setattr(block_pipeline, "completeness_gate", lambda study: [])


def run(fake, monkeypatch, progress_callback=None, audience="adult"):
    monkeypatch.setattr(block_pipeline, "chat_completion", fake)
    return generate_block_study(
        "https://example.invalid/v1", "chave-falsa-de-teste", "modelo-teste",
        "João 19–21", "NVI", PASSAGES, [], audience,
        progress_callback=progress_callback,
    )


def test_fluxo_completo_produz_estudo_no_formato_esperado(monkeypatch):
    fake = FakeChat()
    study = run(fake, monkeypatch)

    assert set(study) == {
        "title", "subtitle", "summary", "visual_purpose",
        "historical_interpretations", "interpretive_context",
        "exegetical_analysis", "traditions_and_evidence", "visual_scenes",
        "original_language_notes", "text_observations", "historical_context",
        "structure", "characters", "theological_topics", "cross_references",
        "pastoral_reflections", "limitations", "sources_to_verify",
        "geography", "near_context", "generation_metadata",
    }
    assert study["title"] == "Restaurado para apascentar"
    exegetical = study["exegetical_analysis"]
    assert set(exegetical) == {
        "central_question", "main_thesis", "development", "alternative_readings",
    }
    assert exegetical["central_question"] == ANCHORS["pergunta_central"]
    assert exegetical["main_thesis"] == ANCHORS["tese"]
    assert len(exegetical["development"]) == 2
    # Leituras alternativas: síntese + tradições.
    readings = [item["reading"] for item in exegetical["alternative_readings"]]
    assert "Jo 21 como apêndice sem função teológica" in readings
    assert "Distinção rígida entre os verbos de amor em Jo 21" in readings

    # Mapeamentos de blocos.
    assert [i["confidence"] for i in study["historical_context"]] == [
        "estabelecido", "discutido",
    ]
    assert study["text_observations"][0]["references"] == ["Jo 21,17"]
    assert {t["topic"] for t in study["theological_topics"]} == {
        "Testemunho", "Graça e missão",
    }
    note = study["original_language_notes"][0]
    assert note["language"] == "greek"
    assert note["confidence"] == "probable"
    assert note["references"] == ["Jo 21,15"]
    tradition = study["traditions_and_evidence"][0]
    assert tradition["confidence"] == "disputed"
    assert tradition["source_type"] == ""  # sem inventar classificação/fonte
    assert tradition["references"] == []  # sem inventar fonte
    assert tradition["evidence"] == "Jo 21,17"
    assert len(study["pastoral_reflections"]) == 2
    assert [c["name"] for c in study["characters"]] == ["Jesus", "Pedro"]
    assert study["structure"][0]["reference"] == "Jo 19,30"
    assert [r["reference"] for r in study["cross_references"]] == ["Sl 41,9"]

    # Campos estruturais preenchidos a partir dos blocos/âncoras.
    assert study["visual_purpose"] == SYNTHESIS["visual_purpose"]
    assert study["visual_scenes"] == []
    assert study["historical_interpretations"] == []
    assert [g["place_name"] for g in study["geography"]] == ["Gólgota"]
    assert study["near_context"]["narrative_echoes"][0]["earlier_reference"] == "Jo 18,17"
    assert [t["character"] for t in study["near_context"]["character_trajectories"]] == [
        "Jesus", "Pedro",
    ]
    assert note["grammatical_form"].startswith("presente do imperativo")
    assert "apascenta" in note["translation_note"]

    # Limites e discordância registrados.
    assert any(limite.startswith("Limite de contexto histórico")
               for limite in study["limitations"])
    assert any("Ponto de leitura em aberto" in limite for limite in study["limitations"])
    assert any("Conferir nas fontes a atribuição" in fonte
               for fonte in study["sources_to_verify"])
    # Texto do leitor sem linguagem interna de geração.
    reader_text = " ".join(study["limitations"] + study["sources_to_verify"]).casefold()
    for token in ("âncoras", "portão", "regeneração", "pipeline", "bloco"):
        assert token not in reader_text

    metadata = study["generation_metadata"]
    assert metadata["strategy"] == "anchors_blocks_verification_synthesis"
    assert metadata["model"] == "modelo-teste"
    assert metadata["incomplete_blocks"] == []
    assert metadata["anchors"]["pergunta_central"] == ANCHORS["pergunta_central"]
    assert all(b["estado"] == "verificado" for b in metadata["blocks"].values())
    assert metadata["blocks"]["analise_literaria"]["discordancias_das_ancoras"]
    assert metadata["verification_summary"]["removidos"] == 0
    assert metadata["stages"] and all("duration_s" in s for s in metadata["stages"])
    assert "chave-falsa-de-teste" not in json.dumps(study, ensure_ascii=False)

    # Cada etapa foi uma chamada separada. Âncoras/blocos/verificações levam
    # o texto integral; a síntese recebe entrada compacta, sem o texto.
    assert fake.calls[0] == "ancoras"
    assert fake.calls[-1] == "sintese"
    for stage, messages_list in fake.messages.items():
        first_user = next(
            m["content"] for m in messages_list[0] if m["role"] == "user"
        )
        if stage == "sintese":
            assert "Está consumado" not in first_user
            assert len(first_user) <= block_pipeline.SYNTHESIS_PROMPT_MAX_CHARS
        else:
            assert "Está consumado" in first_user, stage


def test_verificacao_remove_e_qualifica_itens(monkeypatch):
    fake = FakeChat(overrides={
        "verificacao:contexto_historico": {"vereditos": [
            {"indice": 0, "veredito": "remove",
             "motivo": "Referência não sustenta a afirmação.",
             "texto_qualificado": "", "nova_confianca": ""},
            {"indice": 1, "veredito": "qualifica",
             "motivo": "Imagem pastoril é plausível, não estabelecida.",
             "texto_qualificado": "A imagem de pastor era conhecida, sem provar liderança formal.",
             "nova_confianca": "provavel"},
        ]},
    })
    study = run(fake, monkeypatch)

    assert len(study["historical_context"]) == 1
    kept = study["historical_context"][0]
    assert "sem provar liderança formal" in kept["content"]
    assert kept["confidence"] == "provável"  # novo selo aplicado
    assert not any(
        "autoridade romana" in item["content"] for item in study["historical_context"]
    )
    assert any("Conferir nas fontes" in fonte for fonte in study["sources_to_verify"])
    assert any("ajustada após conferência" in limite for limite in study["limitations"])
    block = study["generation_metadata"]["blocks"]["contexto_historico"]
    assert block["itens_removidos_verificacao"] == 1
    assert block["itens_qualificados"] == 1
    events = [p["evento"] for p in study["generation_metadata"]["provenance"]]
    assert "removido_verificacao" in events
    assert "qualificado_verificacao" in events


def test_validador_remove_afirmacao_com_referencia_inexistente(monkeypatch):
    monkeypatch.setattr(
        block_pipeline, "validate_text_references",
        lambda text: ["referência inexistente: Jo 99,99"] if "Jo 99,99" in text else [],
    )
    block = copy.deepcopy(BLOCK_RESPONSES["contexto_historico"])
    block["afirmacoes"][0] = {
        "afirmacao": "Algo teria ocorrido conforme Jo 99,99.",
        "ancora": "Jo 99,99", "confianca": "consenso",
    }
    fake = FakeChat(overrides={"bloco:contexto_historico": block})
    study = run(fake, monkeypatch)

    assert len(study["historical_context"]) == 1
    assert not any("99,99" in item["content"] for item in study["historical_context"])
    metadata = study["generation_metadata"]
    assert metadata["blocks"]["contexto_historico"]["itens_removidos_validador"] == 1
    assert any(
        p["evento"] == "removido_validador_referencias"
        for p in metadata["provenance"]
    )


def test_falha_de_um_bloco_nao_derruba_estudo(monkeypatch):
    fake = FakeChat(overrides={"bloco:teologia": RuntimeError("rede caiu")})
    study = run(fake, monkeypatch)

    assert study["theological_topics"] == []
    assert study["historical_context"]  # demais blocos seguem
    assert study["title"]
    metadata = study["generation_metadata"]
    assert metadata["incomplete_blocks"] == ["teologia"]
    assert metadata["blocks"]["teologia"]["estado"] == "falhou"
    assert "rede caiu" in metadata["blocks"]["teologia"]["erro"]
    # Bastidor não vai para o leitor: nenhuma limitação anuncia a ausência.
    assert not any("teologia" in limite and "dimensão" in limite
                   for limite in study["limitations"])
    # Tentativa + correção, mais 2 rodadas extras de regeneração
    # (cada uma tentativa + correção), e a síntese ainda rodou.
    assert fake.calls.count("bloco:teologia") == 6
    assert fake.calls.count("sintese") == 1


def test_todos_os_blocos_falhando_levanta_erro_visivel(monkeypatch):
    fake = FakeChat(overrides={
        f"bloco:{name}": RuntimeError("rede caiu") for name in BLOCK_ORDER
    })
    with pytest.raises(RuntimeError, match="Todos os blocos"):
        run(fake, monkeypatch)
    assert "sintese" not in fake.calls


def test_ancoras_falhando_levanta_erro_visivel(monkeypatch):
    fake = FakeChat(overrides={"ancoras": RuntimeError("rede caiu")})
    with pytest.raises(RuntimeError, match="âncoras falhou"):
        run(fake, monkeypatch)
    assert fake.calls.count("ancoras") == 2  # tentativa + correção


def test_json_invalido_e_corrigido_uma_vez(monkeypatch):
    fake = FakeChat(overrides={"ancoras": ["isto não é json", copy.deepcopy(ANCHORS)]})
    study = run(fake, monkeypatch)
    assert study["exegetical_analysis"]["main_thesis"] == ANCHORS["tese"]
    assert fake.calls.count("ancoras") == 2


def test_portao_regenera_sintese_uma_vez_e_aprova(monkeypatch):
    gate_results = [["tese igual ao resumo"], []]
    monkeypatch.setattr(
        block_pipeline, "completeness_gate", lambda study: gate_results.pop(0),
    )
    second = copy.deepcopy(SYNTHESIS)
    second["title"] = "Título da síntese regenerada"
    fake = FakeChat(overrides={"sintese": [copy.deepcopy(SYNTHESIS), second]})
    study = run(fake, monkeypatch)

    assert study["title"] == "Título da síntese regenerada"
    assert fake.calls.count("sintese") == 2


def test_portao_reprovando_de_novo_acima_do_minimo_mantem_melhor(monkeypatch):
    # Novo comportamento: regeneração igual/pior não mata a geração se a
    # melhor candidata passa no mínimo estrutural; o problema fica registrado.
    gate_results = [["tese igual ao resumo"], ["tese igual ao resumo"]]
    monkeypatch.setattr(
        block_pipeline, "completeness_gate", lambda study: gate_results.pop(0),
    )
    fake = FakeChat()
    study = run(fake, monkeypatch)
    assert study["title"] == SYNTHESIS["title"]
    assert fake.calls.count("sintese") == 2  # regenerou uma vez
    events = [p["evento"] for p in study["generation_metadata"]["provenance"]]
    assert "portao_com_problemas_acima_do_minimo" in events
    assert any("merecem revisão editorial" in limite for limite in study["limitations"])
    assert not any("portão" in limite for limite in study["limitations"])


def test_portao_regenera_ancoras_com_pergunta_generica(monkeypatch):
    generic = copy.deepcopy(ANCHORS)
    generic["pergunta_central"] = "Qual é a mensagem central da passagem?"
    fake = FakeChat(overrides={"ancoras": [generic, copy.deepcopy(ANCHORS)]})
    study = run(fake, monkeypatch)
    assert study["exegetical_analysis"]["central_question"] == ANCHORS["pergunta_central"]
    assert fake.calls.count("ancoras") == 2


def test_progress_callback_recebe_etapas_em_ordem(monkeypatch):
    stages = []
    run(FakeChat(), monkeypatch,
        progress_callback=lambda stage, detail: stages.append(stage))
    expected = (
        ["ancoras", "verificacao:ancoras"]
        + [f"bloco:{name}" for name in BLOCK_ORDER]
        + [f"verificacao:{name}" for name in BLOCK_ORDER]
        + ["sintese", "concluido"]
    )
    assert stages == expected


def test_progress_callback_que_levanta_nao_derruba(monkeypatch):
    def boom(stage, detail):
        raise ValueError("callback quebrado")

    study = run(FakeChat(), monkeypatch, progress_callback=boom)
    assert study["title"]


def test_sem_validators_pipeline_roda_e_registra(monkeypatch):
    monkeypatch.setattr(block_pipeline, "validate_text_references", None)
    monkeypatch.setattr(block_pipeline, "completeness_gate", None)
    study = run(FakeChat(), monkeypatch)
    metadata = study["generation_metadata"]
    assert metadata["validator_available"] is False
    assert metadata["verification_summary"]["validator_available"] is False
    assert any("conferência editorial" in limite for limite in study["limitations"])
    assert not any("validators" in limite for limite in study["limitations"])


def test_publico_infantil_adapta_prompt(monkeypatch):
    fake = FakeChat()
    run(fake, monkeypatch, audience="child")
    system = fake.messages["ancoras"][0][0]["content"]
    assert "Público infantil" in system


def test_deteccao_de_alfabeto_hebraico_e_termo_sem_forma_original():
    assert block_pipeline._detect_language("שָׁלוֹם") == "hebrew"
    assert block_pipeline._detect_language("ποίμαινε") == "greek"
    assert block_pipeline._detect_language("poimaine") is None

    limitations, sources = [], []
    mapped = block_pipeline._map_blocks(
        {"linguas_originais": [
            {"termo": "שָׁלוֹם", "transliteracao": "shalom", "sentido": "paz",
             "relevancia": "Saudação e plenitude.", "ancora": "Sl 122,6",
             "confianca": "discutido"},
            {"termo": "poimaine", "transliteracao": "poimaine",
             "sentido": "apascenta", "relevancia": "Cuidado.",
             "ancora": "Jo 21,15", "confianca": "provavel"},
        ]},
        limitations, sources,
    )
    assert len(mapped["original_language_notes"]) == 1
    note = mapped["original_language_notes"][0]
    assert note["language"] == "hebrew"
    assert note["confidence"] == "disputed"
    assert any("omitido" in limite for limite in limitations)


def test_formato_campo_ausente_e_tipo_divergente_nao_derruba(monkeypatch):
    # Gemini em JSON mode: campo ausente, string onde espera lista, lista de
    # objetos onde espera lista de strings, objeto onde espera string.
    anchors = copy.deepcopy(ANCHORS)
    del anchors["pontos_discutidos"]
    anchors["decisoes_interpretativas"] = [
        {"texto": "Ler Jo 21 como restauração, não como punição."},
        "Decisão registrada como string simples.",
        None,
        {"sem_texto_aproveitavel": 123},
    ]
    block = copy.deepcopy(BLOCK_RESPONSES["contexto_historico"])
    block["limites"] = "Limite declarado como string única."
    block["discordancia_das_ancoras"] = []
    fake = FakeChat(overrides={
        "ancoras": {"ancoras": anchors},  # objeto embrulhado
        "bloco:contexto_historico": block,
    })
    study = run(fake, monkeypatch)

    assert study["exegetical_analysis"]["main_thesis"] == ANCHORS["tese"]
    assert study["generation_metadata"]["anchors"]["pontos_discutidos"] == []
    decisoes = study["generation_metadata"]["anchors"]["decisoes_interpretativas"]
    assert decisoes[0] == "Ler Jo 21 como restauração, não como punição."
    assert len(decisoes) == 2  # None e objeto sem texto descartados
    assert any("string única" in limite for limite in study["limitations"])
    adjustments = study["generation_metadata"]["format_adjustments"]
    assert adjustments, "ajustes de formato devem ficar na proveniência"
    flat = json.dumps(adjustments, ensure_ascii=False)
    assert "pontos_discutidos" in flat
    assert "descartado" in flat


def test_formato_item_malformado_de_bloco_e_descartado(monkeypatch):
    block = copy.deepcopy(BLOCK_RESPONSES["teologia"])
    block["temas"] = [
        "tema solto como string, sem estrutura",
        None,
        {"tema": "Graça e missão", "analise": {"texto": "Perdão com tarefa pastoral."},
         "ancora": "Jo 21,17", "confianca": "consenso"},
        {"tema": "", "analise": "", "ancora": "", "confianca": ""},
    ]
    fake = FakeChat(overrides={"bloco:teologia": block})
    study = run(fake, monkeypatch)

    topics = study["theological_topics"]
    assert [t["topic"] for t in topics] == ["Graça e missão"]
    assert "Perdão com tarefa pastoral" in topics[0]["interpretations"][0]["explanation"]
    assert study["generation_metadata"]["format_adjustments"]


def test_regeneracao_de_ancoras_invalida_mantem_candidata_anterior(monkeypatch):
    # Primeira candidata reprova no portão (pergunta genérica) mas passa no
    # mínimo; a regeneração vem inválida (JSON quebrado nas duas tentativas).
    generic = copy.deepcopy(ANCHORS)
    generic["pergunta_central"] = "Qual é a mensagem central da passagem?"
    fake = FakeChat(overrides={
        "ancoras": [generic, "isto não é json", "também não é json"],
    })
    study = run(fake, monkeypatch)

    assert study["title"]  # geração não morreu
    assert study["exegetical_analysis"]["main_thesis"] == ANCHORS["tese"]
    events = [p["evento"] for p in study["generation_metadata"]["provenance"]]
    assert "regeneracao_invalida_mantida_anterior" in events
    assert any("merecem revisão editorial" in limite
               for limite in study["limitations"])
    assert not any("regeneração" in limite for limite in study["limitations"])


def test_regeneracao_de_sintese_pior_mantem_candidata_anterior(monkeypatch):
    gate_results = [["tese igual ao resumo"], ["tese igual ao resumo",
                                               "development vazio na síntese"]]
    monkeypatch.setattr(
        block_pipeline, "completeness_gate", lambda study: gate_results.pop(0),
    )
    worse = copy.deepcopy(SYNTHESIS)
    worse["title"] = "Título pior"
    worse["development"] = []
    fake = FakeChat(overrides={"sintese": [copy.deepcopy(SYNTHESIS), worse]})
    study = run(fake, monkeypatch)

    assert study["title"] == SYNTHESIS["title"]  # manteve a melhor
    events = [p["evento"] for p in study["generation_metadata"]["provenance"]]
    assert "regeneracao_pior_mantida_anterior" in events


def test_nenhuma_candidata_no_minimo_usa_sintese_minima_das_ancoras(monkeypatch):
    # A síntese nunca derruba o estudo: sem candidata no mínimo, monta-se a
    # síntese mínima das âncoras e os blocos verificados são mantidos.
    empty = copy.deepcopy(SYNTHESIS)
    empty["title"] = ""
    empty["summary"] = ""
    empty["development"] = []
    fake = FakeChat(overrides={"sintese": [copy.deepcopy(empty), copy.deepcopy(empty)]})
    study = run(fake, monkeypatch)

    assert study["title"] == "Estudo de João 19–21"
    assert study["summary"] and study["summary"] != ANCHORS["tese"]
    development = study["exegetical_analysis"]["development"]
    assert [d["reference"] for d in development] == ["Jo 19,30", "Jo 21,15-17"]
    assert len(study["historical_context"]) == 2  # blocos preservados
    metadata = study["generation_metadata"]
    assert metadata["synthesis"]["fallback_minima"] is True
    events = [p["evento"] for p in metadata["provenance"]]
    assert "sintese_minima_a_partir_das_ancoras" in events
    assert any("apresentação inicial" in limite for limite in study["limitations"])
    assert not any("síntese" in limite.casefold() for limite in study["limitations"])


def test_sintese_falhando_apos_retries_mantem_blocos_verificados(monkeypatch):
    # Evidência real: HTTP 400 (HTML) na síntese após ~60 min perdia tudo.
    fake = FakeChat(overrides={
        "sintese": RuntimeError("O provedor de IA respondeu com HTTP 400: <html>"),
    })
    study = run(fake, monkeypatch)

    # 3 rodadas (inicial + 2 extras), cada uma com a correção interna.
    assert fake.calls.count("sintese") == 6
    assert study["title"] == "Estudo de João 19–21"
    assert len(study["historical_context"]) == 2
    assert len(study["theological_topics"]) == 2
    assert study["generation_metadata"]["synthesis"]["fallback_minima"] is True
    assert any("apresentação inicial" in limite for limite in study["limitations"])


def test_prompt_da_sintese_e_compacto_sem_texto_integral(monkeypatch):
    fake = FakeChat()
    study = run(fake, monkeypatch)

    prompt = fake.messages["sintese"][0][1]["content"]
    assert "Texto integral da passagem" not in prompt
    assert "Está consumado" not in prompt  # texto da passagem não vai
    assert "Material verificado" in prompt
    assert len(prompt) <= block_pipeline.SYNTHESIS_PROMPT_MAX_CHARS
    synthesis_meta = study["generation_metadata"]["synthesis"]
    assert synthesis_meta["prompt_chars"] == len(prompt)
    assert synthesis_meta["prompt_max_chars"] == (
        block_pipeline.SYNTHESIS_PROMPT_MAX_CHARS
    )
    assert synthesis_meta["fallback_minima"] is False


def test_prompt_da_sintese_respeita_teto_com_material_gigante():
    anchors = copy.deepcopy(ANCHORS)
    anchors["tese"] = "Tese longa. " * 400
    kept_blocks, block_state = {}, {}
    for name in BLOCK_ORDER:
        spec = block_pipeline.BLOCK_SPECS[name]
        kept_blocks[name] = [
            {spec["main_field"]: "Afirmação verificada muito longa. " * 80,
             spec["anchor_field"]: "Jo 19,30", "confianca": "provavel",
             "tema": "Tema", "ponto": "Ponto", "termo": "λόγος",
             "posicoes": [{"posicao": "Posição. " * 60,
                           "defensores": "corrente ampla"}]}
            for _ in range(12)
        ]
        block_state[name] = {
            "estado": "verificado",
            "discordancias": ["Discordância longa. " * 40],
            "limites": ["Limite longo. " * 40],
        }
    prompt = block_pipeline._compact_synthesis_prompt(
        anchors, kept_blocks, block_state, [], "Passagem: João 18–21 (versão NVI)",
    )
    assert len(prompt) <= block_pipeline.SYNTHESIS_PROMPT_MAX_CHARS
    assert prompt.rstrip().endswith(block_pipeline.SYNTHESIS_INSTRUCTION[-40:])


def test_verificacao_com_retry_recupera_de_falha_de_rede(monkeypatch):
    # _call_stage tenta 2x por chamada; a verificação repete a chamada
    # inteira com espera. Duas falhas de rede e depois sucesso.
    verdicts = {"vereditos": [
        {"indice": 0, "veredito": "mantem", "motivo": "Ok.",
         "texto_qualificado": "", "nova_confianca": ""},
        {"indice": 1, "veredito": "mantem", "motivo": "Ok.",
         "texto_qualificado": "", "nova_confianca": ""},
    ]}
    fake = FakeChat(overrides={
        "verificacao:contexto_historico": [
            RuntimeError("Remote end closed connection"),
            RuntimeError("Remote end closed connection"),
            verdicts,
        ],
    })
    study = run(fake, monkeypatch)
    assert len(study["historical_context"]) == 2
    block = study["generation_metadata"]["blocks"]["contexto_historico"]
    assert block["estado"] == "verificado"
    assert fake.calls.count("verificacao:contexto_historico") == 3


def test_verificacao_falhando_mantem_itens_nao_verificados(monkeypatch):
    fake = FakeChat(overrides={
        "verificacao:contexto_historico": RuntimeError("503 Service Unavailable"),
    })
    study = run(fake, monkeypatch)
    # Conteúdo bom NÃO é descartado por falha de rede.
    assert len(study["historical_context"]) == 2
    metadata = study["generation_metadata"]
    assert metadata["incomplete_blocks"] == []
    assert metadata["unverified_blocks"] == ["contexto_historico"]
    assert metadata["blocks"]["contexto_historico"]["estado"] == "nao_verificado"
    assert any("merecem conferência" in limite
               for limite in study["limitations"])
    events = [p["evento"] for p in metadata["provenance"]]
    assert "verificacao_falhou_itens_mantidos" in events
    # Retry aconteceu: 4 rodadas de verificação (cada uma com a correção
    # interna de _call_stage) = 8 chamadas ao provedor.
    assert fake.calls.count("verificacao:contexto_historico") == 8


def test_verificacao_de_ancoras_remove_e_qualifica(monkeypatch):
    anchors = copy.deepcopy(ANCHORS)
    anchors["entidades"] = [
        {"nome": "Tomé", "papel_no_texto": "Duvida até ver e tocar as marcas.",
         "nota": ""},
        {"nome": "Mãe de Jesus (Maria)",
         "papel_no_texto": "Presente junto à cruz.", "nota": ""},
        {"nome": "Personagem Inventado", "papel_no_texto": "Não aparece.", "nota": ""},
    ]
    # Índices: 0-2 entidades, 3-4 estrutura, 5 decisão, 6 ponto discutido.
    verdicts = {"vereditos": [
        {"indice": 0, "veredito": "qualifica",
         "motivo": "João não narra Tomé tocando (20,27-28).",
         "texto_qualificado": "Confessa ao ver o Ressuscitado; o texto não narra toque.",
         "nova_confianca": ""},
        {"indice": 1, "veredito": "qualifica",
         "motivo": "João não a nomeia; nome vem dos Sinóticos.",
         "texto_qualificado": "Presente junto à cruz; João não a nomeia (nome nos Sinóticos).",
         "nova_confianca": ""},
        {"indice": 2, "veredito": "remove", "motivo": "Não aparece no texto.",
         "texto_qualificado": "", "nova_confianca": ""},
    ] + [
        {"indice": i, "veredito": "mantem", "motivo": "Ok.",
         "texto_qualificado": "", "nova_confianca": ""}
        for i in (3, 4, 5, 6)
    ]}
    fake = FakeChat(overrides={
        "ancoras": anchors,
        "verificacao:ancoras": verdicts,
    })
    study = run(fake, monkeypatch)
    characters = {c["name"]: c for c in study["characters"]}
    assert "Personagem Inventado" not in characters
    assert "não narra toque" in characters["Tomé"]["role"]
    assert "não a nomeia" in characters["Mãe de Jesus (Maria)"]["role"]
    stats = study["generation_metadata"]["anchors_verification"]
    assert stats["estado"] == "verificado"
    assert stats["removidos"] == 1 and stats["qualificados"] == 2
    events = [p["evento"] for p in study["generation_metadata"]["provenance"]]
    assert "ancora_removida_verificacao" in events
    assert "ancora_qualificada_verificacao" in events


def test_verificacao_de_ancoras_falhando_mantem_ancoras(monkeypatch):
    fake = FakeChat(overrides={
        "verificacao:ancoras": RuntimeError("timeout"),
    })
    study = run(fake, monkeypatch)
    assert [c["name"] for c in study["characters"]] == ["Jesus", "Pedro"]
    stats = study["generation_metadata"]["anchors_verification"]
    assert stats["estado"] == "nao_verificado"
    assert any("personagens e a estrutura" in limite
               for limite in study["limitations"])


def test_sintese_nao_duplica_tradicoes_nem_referencias(monkeypatch):
    synthesis = copy.deepcopy(SYNTHESIS)
    synthesis["alternative_readings"] = [
        {"reading": "Distinção entre os verbos de amor de João 21",
         "arguments": "Há distinção teológica deliberada ou variação "
                      "estilística do evangelista nos verbos de amor.",
         "assessment": "Divergência registrada."},
        {"reading": "Leitura genuinamente nova da síntese",
         "arguments": "Argumento sem relação com as tradições registradas.",
         "assessment": "Registrada."},
    ]
    block = copy.deepcopy(BLOCK_RESPONSES["teologia"])
    block["temas"][0]["analise"] = (
        "O testemunho é restaurado; Sl 41,9 e Sl 41,9-10 iluminam a traição, "
        "e Jo 21,15 é a própria passagem."
    )
    fake = FakeChat(overrides={"sintese": synthesis, "bloco:teologia": block})
    study = run(fake, monkeypatch)
    readings = [i["reading"]
                for i in study["exegetical_analysis"]["alternative_readings"]]
    assert readings.count("Distinção rígida entre os verbos de amor em Jo 21") == 1
    assert "Distinção entre os verbos de amor de João 21" not in readings
    assert "Leitura genuinamente nova da síntese" in readings
    refs = study["cross_references"]
    assert [r["reference"] for r in refs] == ["Sl 41,9-10"]  # contenção + própria passagem fora
    assert all(r["relationship"] == "" for r in refs)


def test_portao_de_ancoras_nao_avalia_estudo_completo(monkeypatch):
    # completeness_gate reprovaria o "estudo" das âncoras com problemas
    # espúrios; o portão das âncoras não deve chamá-lo nem regenerar.
    calls = []
    def gate(study):
        calls.append(study)
        return ["18 de 21 campos vazios", "geography vazio"]
    monkeypatch.setattr(block_pipeline, "completeness_gate", gate)
    fake = FakeChat()
    study = run(fake, monkeypatch)
    assert fake.calls.count("ancoras") == 1  # sem regeneração espúria
    # Problemas espúrios só podem aparecer como ignorados da síntese
    # (metadados), nunca como limitação do leitor nem regeneração de âncoras.
    assert fake.calls.count("sintese") == 1
    assert not any("campos vazios" in limite for limite in study["limitations"])


def test_limitations_sem_linguagem_interna(monkeypatch):
    fake = FakeChat(overrides={
        "verificacao:teologia": RuntimeError("rede caiu"),
        "bloco:aplicacao": RuntimeError("rede caiu"),
    })
    study = run(fake, monkeypatch)
    reader_text = " ".join(
        study["limitations"] + study["sources_to_verify"]
    ).casefold()
    for token in ("âncoras", "portão", "regeneração", "pipeline", "bloco",
                  "validators", "verificação", "schema", "síntese",
                  "geração", "dimensão", "completá-la", "etapa"):
        assert token not in reader_text
    # Bastidor continua nos metadados.
    assert study["generation_metadata"]["unverified_blocks"] == ["teologia"]
    assert study["generation_metadata"]["incomplete_blocks"] == ["aplicacao"]


def test_campos_estruturais_preenchidos_dos_blocos(monkeypatch):
    monkeypatch.setattr(block_pipeline, "chat_completion", FakeChat())
    study = generate_block_study(
        "https://example.invalid/v1", "chave-falsa", "modelo-teste",
        "João 19–21", "NVI", PASSAGES,
        [{"position": "antes", "reference": "Jo 18,1-40",
          "text": "Prisão e negações de Pedro."},
         {"position": "depois", "reference": "At 1,8",
          "text": "Promessa do Espírito e missão."}],
        "adult",
    )
    near = study["near_context"]
    assert near["preceding_events"][0]["reference"] == "Jo 18,1-40"
    assert "negou Jesus três vezes" in near["preceding_events"][0]["event"]
    # Texto bruto de contexto não vira acontecimento/desdobramento do leitor.
    assert near["later_developments"] == []
    assert near["narrative_echoes"]
    assert study["geography"][0]["place_name"] == "Gólgota"
    note = study["original_language_notes"][0]
    assert note["grammatical_form"] and note["translation_note"]
    assert study["visual_purpose"]
    pedro = [c for c in study["characters"] if c["name"] == "Pedro"][0]
    assert "Negou Jesus" in pedro["notes"]


def test_bloco_falho_por_rede_e_regenerado_na_rodada_extra(monkeypatch):
    # _call_stage consome 2 chamadas na tentativa inicial; a rodada extra
    # de regeneração automática recupera o bloco antes da síntese.
    fake = FakeChat(overrides={
        "bloco:teologia": [
            RuntimeError("Remote end closed connection without response"),
            RuntimeError("Remote end closed connection without response"),
            copy.deepcopy(BLOCK_RESPONSES["teologia"]),
        ],
    })
    study = run(fake, monkeypatch)
    assert study["theological_topics"]
    metadata = study["generation_metadata"]
    assert metadata["incomplete_blocks"] == []
    assert metadata["blocks"]["teologia"]["estado"] == "verificado"
    events = [p["evento"] for p in metadata["provenance"]]
    assert "regeneracao_automatica_sucesso" in events
    assert fake.calls.count("bloco:teologia") == 3
    assert fake.calls.index("bloco:teologia", 2) < fake.calls.index("sintese")


def test_slim_child_study_strips_academic_layer_keeps_story():
    from app.services.ai.study_pipeline import slim_child_study

    study = slim_child_study({
        "summary": "História.", "structure": [{"title": "Etapa"}],
        "characters": [{"name": "Abrão"}],
        "pastoral_reflections": ["Confie em Deus."],
        "theological_topics": [{"topic": "x"}],
        "historical_interpretations": [{"author": "x"}],
        "original_language_notes": [{"original_text": "x"}],
        "traditions_and_evidence": [{"tradition_or_claim": "x"}],
        "text_observations": [{"title": "x"}],
        "cross_references": [{"reference": "Gn 1,1"}],
        "exegetical_analysis": {"central_question": "q", "main_thesis": "t",
                                "development": [{"observation": "o"}],
                                "alternative_readings": [{"reading": "r"}]},
        "near_context": {"preceding_events": [{"event": "antes"}],
                         "later_developments": [{"development": "depois"}],
                         "character_trajectories": [], "narrative_echoes": []},
        "historical_context": [{"title": str(i)} for i in range(4)],
        "interpretive_context": {"original_meaning": "sentido",
                                 "theological_context": "academia"},
    })
    assert study["summary"] and study["characters"] and study["pastoral_reflections"]
    for key in ("theological_topics", "historical_interpretations",
                "original_language_notes", "traditions_and_evidence",
                "text_observations", "cross_references"):
        assert study[key] == []
    assert study["exegetical_analysis"]["development"] == []
    assert study["near_context"]["preceding_events"]
    assert study["near_context"]["later_developments"] == []
    assert len(study["historical_context"]) == 2
    assert study["interpretive_context"]["theological_context"] == ""
