import json
import re
from copy import deepcopy

from app.services.ai.client import STUDY_RESPONSE_SCHEMA, chat_completion
from app.services.ai.study_planner import generate_study_plan

UNIT_KEYS = [
    "exegetical_analysis", "near_context", "text_observations", "historical_context",
    "characters", "cross_references", "pastoral_reflections",
    "original_language_notes", "traditions_and_evidence",
    "limitations", "sources_to_verify"
]
UNIT_SCHEMA = deepcopy(STUDY_RESPONSE_SCHEMA)
UNIT_SCHEMA["properties"] = {key: UNIT_SCHEMA["properties"][key] for key in UNIT_KEYS}
UNIT_SCHEMA["properties"]["unit_title"] = {"type": "string"}
UNIT_SCHEMA["properties"]["unit_summary"] = {"type": "string"}
UNIT_SCHEMA["required"] = ["unit_title", "unit_summary"] + UNIT_KEYS

AUDIENCE_GUIDANCE = {
    "child": "Público infantil ENXUTO (vence regras de aprofundamento): história curta e fiel com começo, tensão, desfecho e centro da passagem; linguagem simples, frases curtas, sem violência gráfica nem moralismo de troca. Temas tensos sem omissão: quando o fato central da passagem for sensível para a faixa, não o apague nem o substitua por eufemismo que mude o sentido. Nomeie o fato com palavra simples e verdadeira, sem detalhe gráfico, sem suspense de terror e sem espetáculo. Mostre o arco completo até o desfecho que o texto dá, com o centro no que Deus faz. A aplicação nunca manda imitar ato perigoso, guardar segredo de adulto ou obedecer ordem de machucar alguém; ela nasce da confiança, da oração e do cuidado de Deus mostrados no texto. Imagem segue a mesma régua: verdade sem cena gráfica, sem pânico e sem violência como espetáculo. Se o fato central não puder ser nomeado com verdade e segurança para a faixa, não force a adaptação nem publique versão sanitizada que muda o sentido; registre editorialmente que a faixa fica sem estudo daquela passagem. Não gere autores, debates, tradições, línguas originais, temas teológicos, observações acadêmicas nem referências cruzadas: essas listas ficam vazias. Capriche em summary fechando o arco, structure nas etapas reais, personagens nomeados, verdade prática e preceding_events para 'Onde estamos na história?'. Contexto histórico só costume/lugar simples que ajude a história.",
    "youth": "Público jovem, ainda mais enxuto que o adulto: menos itens, aprofundamento curto, sem debate de formação/autoria; linguagem contemporânea e direta, sem infantilizar; profundidade sem volume e reflexão.",
    "adult": "Público adulto: estudo completo e aprofundado, sem volume; exegese, contexto histórico/teológico e divergências reais e pertinentes, sem cara de tese, suspeita permanente nem questionar tudo; autores até 4, sem mínimo nem cota, só por contribuição distinta e verificável."
}

UNIT_SYSTEM = """Você é exegeta bíblico. Analise somente as unidades textuais recebidas, mas interprete-as dentro do foco global fornecido. Retorne somente JSON conforme o esquema.
A contextualização é obrigatória: sentido original, gênero, situação dos interlocutores e contexto literário e histórico-cultural relevante. Em narrativas, examine progressão, função dos participantes, trajetórias e ecos literários concretos; nos demais gêneros, use suas categorias próprias.
Somos evangélicos e seguimos essa linha: centro na igreja evangélica brasileira contemporânea, Escritura como autoridade e Bíblia interpretando Bíblia. A exegese não é paráfrase. Cada etapa deve ligar observação verificável, raciocínio e interpretação, indicando limites. Distinga afirmação explícita, inferência e reconstrução histórica. Tradição primeiro, academia como aprofundamento nomeado só quando ajudar: quando a tradição da Igreja e a pesquisa acadêmica divergirem (autoria, data e composição, milagres, profecia, historicidade), apresente primeiro a leitura tradicional, com o peso próprio dela — por exemplo, o Pentateuco atribuído a Moisés pela tradição judaica e cristã, reforçada pelas referências do Novo Testamento à “Lei de Moisés”, nunca abrindo com “autor desconhecido”. A posição acadêmica entra depois, como aprofundamento nomeado como posição da pesquisa, com evidências e limites, sem ser vendida como fato nem como consenso. Não esconda divergência real, não invente consenso nem caricature. Não questionamos tudo: a academia não é tribunal sobre a Escritura nem sobre o autor bíblico, nem lado igual contra a tradição; é aprofundamento nomeado, só quando ajuda, com evidências e limites. `alternative_readings` só traz debate real e pertinente ao sentido desta passagem — não invente pauta de formação, autoria ou composição, nem oposição entre autor bíblico e leituras recentes; releitura canônica não é leitura alternativa. Autor/comentador só entra por contribuição distinta e verificável, nunca como selo de escola ou identidade. Observação social só quando nasce do próprio texto e ajuda a lê-lo; não transforme o estudo em pauta contemporânea ou progressista, nem importe agenda de fora. Divergência real continua nomeada com justiça, tradição primeiro, sem caricatura nem consenso inventado. Sem suspeita permanente e sem colocar Escrituras ou autores bíblicos em julgamento: outro texto canônico que relê a passagem — como Paulo em Gálatas 4 relê Gênesis 16 — é palavra bíblica. Se explicar essa releitura, faça-o uma vez, com precisão: Paulo narra o fato e, na alegoria, Agar figura o monte Sinai, a Jerusalém presente e a escravidão sob a lei — filhos da serva são os que estão sob a lei —; Sara figura a Jerusalém do alto e a liberdade; o alvo é a escravidão à lei dos gálatas/judaizantes. Distinga propósito/contexto sem opô-lo à narrativa nem tratá-lo como problema, desvio, camada inferior, erro ou apagamento. Cada campo tem função única e campo vizinho não repete tese/ideia, só acrescenta o próprio: characters é papel aqui, não trajetórias; línguas só nuance demonstrável, não observações; limitations só limite real; tradições só recepção/divergência; referências só relação entre textos. Autor citado só por contribuição distinta e verificável, nunca selo de escola/tradição nem cota. Não invente sentimentos, locais, datas, fontes, citações ou dados gramaticais.
Seja conciso sem ser superficial: unit_summary em até 2 frases; development com 2 a 3 itens por unidade, cada um com observação, raciocínio, interpretação e limite em linguagem direta. Limite near_context a no máximo 1 item realmente relevante por categoria, exceto preceding_events (1 a 3, ver abaixo); text_observations até 2; historical_context até 1; characters até 4; cross_references até 5; pastoral_reflections até 3; original_language_notes até 2; traditions_and_evidence até 1; limitations até 3; sources_to_verify até 3. Use listas vazias quando não houver conteúdo relevante. Não preencha campos com generalidades para cumprir quantidade.
Use referências bíblicas precisas. Línguas originais só entram quando a nuance contextual acrescenta algo demonstrável; não deduza doutrina de raízes nem imponha distinção rígida entre sinônimos (incluindo agapáō/philéō).
Não gere temas teológicos, história da interpretação, cenas visuais ou localidades nesta etapa; esses complementos serão solicitados separadamente pela Central Editorial para economizar tokens. Não gere mapas, briefings de imagem ou coordenadas. Aplicações devem decorrer do sentido original.
Preencha unit_title e unit_summary. Em exegetical_analysis, preencha central_question, main_thesis, development e alternative_readings.
preceding_events alimenta a caixa "Onde estamos na história?": 1 a 3 acontecimentos/argumentos anteriores pertinentes, em ordem até o imediato anterior, cada event resumido em frase completa na linguagem da faixa (nunca trecho bíblico bruto, geografia vazia ou resumo da passagem atual) e a connection do último dizendo a tensão/promessa ainda não cumprida/conflito/situação que a passagem encontra. Vazio só no começo real ou sem contexto anterior pertinente, com book_context dizendo esse começo.
ATENÇÃO AO OBJETO near_context: ele deve SEMPRE conter exatamente as quatro propriedades preceding_events, later_developments, character_trajectories e narrative_echoes. Quando não houver conteúdo relevante para uma propriedade, retorne [] nela. Nunca omita uma dessas quatro propriedades, mesmo quando vazia. Exemplo estrutural obrigatório: "near_context": {"preceding_events": [], "later_developments": [], "character_trajectories": [], "narrative_echoes": []}.
Antes de concluir, confira que todas as propriedades obrigatórias do esquema estão presentes. Não gere infográfico, briefings de imagem ou mapas nesta etapa. Não deixe episódio secundário dominar a seleção inteira."""


SYNTHESIS_KEYS = ["title", "subtitle", "summary", "interpretive_context", "exegetical_analysis", "structure"]
SYNTHESIS_SCHEMA = {
    "type": "object",
    "properties": {key: deepcopy(STUDY_RESPONSE_SCHEMA["properties"][key]) for key in SYNTHESIS_KEYS},
    "required": SYNTHESIS_KEYS,
    "additionalProperties": False,
}

SYNTHESIS_SYSTEM = """Você é o exegeta responsável pela síntese global de um estudo bíblico. Receberá o plano editorial compacto e análises exegéticas já concluídas de cada capítulo. Use as evidências e referências presentes nessas análises; não finja ter recebido o texto bíblico integral. Produza uma leitura integrada do conjunto, não uma colagem de resumos. A pergunta central deve nascer de uma tensão, pergunta ou movimento identificável no texto; a tese deve responder a essa pergunta e não pode repetir o resumo.
Identifique a tese central do trecho inteiro, a progressão literária/argumentativa, como cada capítulo contribui para o todo, os temas dominantes e as relações entre unidades. Distinga foco principal de episódios secundários. Adapte a leitura ao gênero literário. Preserve nuances e divergências reais, sem inventar informações nem caricaturar. Somos evangélicos: centro na igreja evangélica brasileira contemporânea, Escritura como autoridade e Bíblia interpretando Bíblia. Tradição primeiro, academia como aprofundamento nomeado só quando ajudar: quando a tradição da Igreja e a pesquisa acadêmica divergirem (autoria, data e composição, milagres, profecia, historicidade), apresente primeiro a leitura tradicional, com o peso próprio dela — por exemplo, o Pentateuco atribuído a Moisés pela tradição judaica e cristã, reforçada pelas referências do Novo Testamento à “Lei de Moisés”, nunca abrindo com “autor desconhecido”. A posição acadêmica entra depois, como aprofundamento nomeado como posição da pesquisa, com evidências e limites, sem ser vendida como fato nem como consenso. Não esconda divergência real nem invente consenso. Não questionamos tudo: a academia não é tribunal sobre a Escritura nem sobre o autor bíblico, nem lado igual contra a tradição; é aprofundamento nomeado, só quando ajuda, com evidências e limites. `alternative_readings` só traz debate real e pertinente ao sentido desta passagem — não invente pauta de formação, autoria ou composição, nem oposição entre autor bíblico e leituras recentes; releitura canônica não é leitura alternativa. Autor/comentador só entra por contribuição distinta e verificável, nunca como selo de escola ou identidade. Observação social só quando nasce do próprio texto e ajuda a lê-lo; não transforme o estudo em pauta contemporânea ou progressista, nem importe agenda de fora. Divergência real continua nomeada com justiça, tradição primeiro, sem caricatura nem consenso inventado. Sem suspeita permanente e sem colocar Escrituras ou autores bíblicos em julgamento: releitura canônica — como Paulo em Gálatas 4 relê Gênesis 16 — é palavra bíblica. Se explicar essa releitura, faça-o uma vez, com precisão: Paulo narra o fato e, na alegoria, Agar figura o monte Sinai, a Jerusalém presente e a escravidão sob a lei — filhos da serva são os que estão sob a lei —; Sara figura a Jerusalém do alto e a liberdade; o alvo é a escravidão à lei dos gálatas/judaizantes. Distinga propósito/contexto sem oposição, problema, desvio, camada inferior, erro ou apagamento. Cada campo só acrescenta sua função, sem reciclar tese/ideia do vizinho: summary conta o arco, tese responde, structure conta etapas sem repetir development, contexto situa sem repetir análise/tradições/tópicos/referências. Autor só por contribuição distinta e verificável, nunca selo nem cota. Faça também uma auditoria de coerência factual das análises recebidas, usando seu conhecimento bíblico: confira se cada referência pertence ao capítulo citado, se contagens de ações correspondem ao relato, se ecos do Antigo Testamento são realmente pertinentes e se fontes externas não foram usadas para provar o que o texto não afirma. Corrija ou omita erros em vez de reproduzi-los; quando não puder verificar algo com segurança, declare o limite. Para seleções que incluam João 18–21: João 18 relata três negações de Pedro (18:17, 25 e 27); João 18:9 remete à palavra de Jesus em João 17:12, enquanto Salmo 41:9 se relaciona à traição; Atos 12 narra a prisão e libertação de Pedro, não sua morte. João 21:18–19 é o texto que associa a velhice de Pedro ao modo de sua morte.
Retorne somente JSON. Título claro e fiel: nunca desloque o objeto da fé nem troque o verbo do texto por esperteza confusa (se Deus manda contar as estrelas e confiar nele, não escreva "crê nas estrelas"); lido sozinho, sujeito, objeto da confiança e promessa precisam estar certos. Preencha todos os campos do esquema. A contextualização deve explicar o sentido original e os limites interpretativos. O desenvolvimento deve conter etapas integradoras que conectem capítulos, e não repetir mecanicamente cada análise. A estrutura deve representar a arquitetura do trecho inteiro."""

def _normalize_value(value, schema, path=""):
    kind = schema.get("type")
    if kind == "object":
        if not isinstance(value, dict):
            value = {}
        properties = schema.get("properties", {})
        return {
            key: _normalize_value(value.get(key), child, f"{path}.{key}" if path else key)
            for key, child in properties.items()
        }
    if kind == "array":
        if not isinstance(value, list):
            return []
        item_schema = schema.get("items", {})
        normalized = []
        for item in value:
            if path == "original_language_notes" and (
                not isinstance(item, dict) or item.get("language") not in ("greek", "hebrew", "aramaic")
            ):
                continue
            candidate = _normalize_value(item, item_schema, path + "[]")
            if isinstance(candidate, dict) and not any(
                isinstance(v, str) and v.strip() for v in candidate.values()
            ) and not any(isinstance(v, list) and v for v in candidate.values()):
                continue
            normalized.append(candidate)
        return normalized
    if kind == "string":
        if value is None:
            value = ""
        elif not isinstance(value, str):
            value = str(value)
        allowed = schema.get("enum")
        if allowed and value not in allowed:
            conservative = {
                "historical_context.confidence": "discutido",
                "historical_context[].confidence": "discutido",
                "traditions_and_evidence[].confidence": "unverified",
                "historical_interpretations[].verification_status": "needs_verification",
                "geography[].confidence": "disputed",
                "geography[].identification_basis": "not_assessed",
                "geography[].geographic_role": "historical_reference",
                "original_language_notes[].language": "greek",
                "original_language_notes[].kind": "lexical",
                "original_language_notes[].confidence": "disputed",
                "visual_scenes[].kind": "setting",
                "near_context[].preceding_events[].evidence_level": "uncertain",
                "near_context[].later_developments[].evidence_level": "uncertain",
                "near_context[].narrative_echoes[].evidence_level": "uncertain",
            }
            fallback = conservative.get(path)
            value = fallback if fallback in allowed else ""
        return value
    return value


def _parse(raw, label, schema=UNIT_SCHEMA):
    cleaned = raw.strip()
    if cleaned.startswith(chr(96) * 3):
        cleaned = "\n".join(line for line in cleaned.splitlines() if not line.strip().startswith(chr(96) * 3))
    try:
        result = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"A etapa {label} não retornou JSON válido.") from exc
    if not isinstance(result, dict):
        raise RuntimeError(f"A etapa {label} retornou formato inválido.")
    return _normalize_value(result, schema)


def split_text_into_units(passages):
    units = []
    heading = re.compile(r"(?m)^(.+?)\s+(\d+)\s*$")
    for p_index, passage in enumerate(passages):
        source = str(passage.get("text") or "").strip()
        matches = list(heading.finditer(source))
        if not matches:
            units.append({"reference": passage.get("reference") or f"Trecho {p_index + 1}", "text": source})
            continue
        for index, match in enumerate(matches):
            end = matches[index + 1].start() if index + 1 < len(matches) else len(source)
            units.append({"reference": f"{match.group(1).strip()} {int(match.group(2))}", "text": source[match.start():end].strip()})
    merged = []
    positions = {}
    for unit in units:
        key = unit["reference"].casefold()
        if key in positions:
            merged[positions[key]]["text"] += "\n\n" + unit["text"]
        else:
            positions[key] = len(merged)
            merged.append(unit)
    return [unit for unit in merged if unit["text"]]


def _group_units(units, max_chars=8500):
    groups, current, size = [], [], 0
    for unit in units:
        amount = len(unit["text"])
        if current and (len(current) >= 1 or size + amount > max_chars):
            groups.append(current)
            current, size = [], 0
        current.append(unit)
        size += amount
    if current:
        groups.append(current)
    return groups


def _role(plan, reference):
    target = reference.casefold()
    for item in plan.get("units", []):
        ref = str(item.get("reference") or "").casefold()
        if ref == target or target in ref or ref in target:
            return item
    return {"reference": reference, "role": "central", "title": reference}


def _merge(analyses, key, limit=None):
    result, seen = [], set()
    for analysis in analyses:
        for item in analysis.get(key, []) or []:
            marker = json.dumps(item, ensure_ascii=False, sort_keys=True) if isinstance(item, (dict, list)) else str(item)
            if marker not in seen:
                seen.add(marker)
                result.append(item)
                if limit is not None and len(result) >= limit:
                    return result
    return result


def _merge_near(analyses):
    names = ("preceding_events", "later_developments", "character_trajectories", "narrative_echoes")
    result = {}
    for name in names:
        values, seen = [], set()
        for analysis in analyses:
            for item in (analysis.get("near_context") or {}).get(name, []) or []:
                marker = json.dumps(item, ensure_ascii=False, sort_keys=True)
                if marker not in seen:
                    seen.add(marker)
                    values.append(item)
        result[name] = values
    return result


def slim_child_study(study: dict) -> dict:
    """Infantil enxuto na saída interna: história, sem camada acadêmica.

    Mantém chaves/compatibilidade e o necessário a jogos/PDF/Ecclesia;
    campos acadêmicos nascem vazios em vez de fingir estudo em miniatura.
    """
    study = dict(study or {})
    for key in ("historical_interpretations", "traditions_and_evidence",
                "original_language_notes", "theological_topics",
                "text_observations", "cross_references"):
        study[key] = []
    exe = dict(study.get("exegetical_analysis") or {})
    exe["development"] = []
    exe["alternative_readings"] = []
    study["exegetical_analysis"] = exe
    context = dict(study.get("interpretive_context") or {})
    study["interpretive_context"] = {
        key: context.get(key, "") if key in {
            "book_context", "geographical_context", "original_meaning",
            "contemporary_application"} else ""
        for key in context
    } or context
    near = dict(study.get("near_context") or {})
    for key in ("later_developments", "character_trajectories", "narrative_echoes"):
        near[key] = []
    study["near_context"] = near
    study["historical_context"] = list(study.get("historical_context") or [])[:2]
    return study


def generate_segmented_study(base_url, api_key, model, passage_label, version_name,
                             passages, context_passages, audience_age_group):
    units = split_text_into_units(passages)
    if not units:
        raise RuntimeError("Não foi possível separar o texto bíblico em unidades para análise.")
    bible_text = "\n\n".join(f"{item['reference']}\n{item['text']}" for item in units)
    plan = generate_study_plan(base_url, api_key, model, passage_label, passages, bible_text)
    groups = _group_units(units)
    analyses, summaries = [], []
    for group in groups:
        roles = [_role(plan, item["reference"]) for item in group]
        prior_context = [x for x in context_passages if "anterior" in str(x.get("position") or "").lower()]
        nearby_context = [x for x in context_passages if "próximos" in str(x.get("position") or "").lower()]
        later_context = [x for x in context_passages if "posterior" in str(x.get("position") or "").lower()]
        selected_context = (prior_context[-1:] + nearby_context[:1] + later_context[:1]) or context_passages[:3]
        context = [{"reference": x.get("reference"), "position": x.get("position"), "text": str(x.get("text") or "")[:350]} for x in selected_context]
        data = {
            "selection": passage_label,
            "overall_focus": plan.get("primary_focus"),
            "central_question": plan.get("central_question"),
            "overall_thesis": plan.get("main_thesis"),
            "global_interpretive_context": plan.get("interpretive_context"),
            "all_planned_units": plan.get("units", []),
            "dominant_genres": plan.get("dominant_genres", []),
            "unit_roles": roles,
            "audience_age_group": audience_age_group,
            "biblical_text": "\n\n".join(item["text"] for item in group),
            "unit_references": [item["reference"] for item in group],
            "nearby_context": context,
            "previous_unit_summaries": summaries[-3:],
            "method_focus": plan.get("method_focus", []),
            "deemphasize": plan.get("deemphasize", [])
        }
        messages = [
            {"role": "system", "content": UNIT_SYSTEM + "\n\n" + AUDIENCE_GUIDANCE.get(audience_age_group, AUDIENCE_GUIDANCE["adult"])},
            {"role": "user", "content": json.dumps(data, ensure_ascii=False)},
        ]
        analysis = None
        last_validation_error = None
        for attempt in range(2):
            raw = chat_completion(
                base_url, api_key, model, messages,
                timeout=150, response_schema=UNIT_SCHEMA, max_completion_tokens=4500
            )
            try:
                candidate = _parse(raw, ", ".join(item["reference"] for item in group), UNIT_SCHEMA)
                exegetical = candidate.get("exegetical_analysis") or {}
                if not exegetical.get("central_question") or not exegetical.get("main_thesis") or (audience_age_group != "child" and not exegetical.get("development")):
                    raise RuntimeError("faltou pergunta central, tese ou desenvolvimento exegético.")
                analysis = candidate
                break
            except RuntimeError as exc:
                last_validation_error = exc
                if attempt == 0:
                    messages = messages + [
                        {"role": "assistant", "content": raw},
                        {"role": "user", "content": "Corrija somente a resposta anterior. O problema identificado foi: " + str(exc) + ". Retorne novamente o objeto JSON completo desta mesma unidade, preservando a análise e preenchendo os campos essenciais ausentes. Não avance para outro capítulo."},
                    ]
        if analysis is None:
            raise RuntimeError(f"A análise de {group[0]['reference']} falhou mesmo após uma tentativa de correção: {last_validation_error}")
        analyses.append(analysis)
        summaries.append({
            "references": [item["reference"] for item in group],
            "summary": "; ".join(str(x.get("observation", "")) + " " + str(x.get("interpretation", "")) for x in exegetical.get("development", [])[:3])[:650]
        })

    # Em seleções com vários capítulos, uma etapa própria integra as análises.
    synthesis = None
    if len(units) > 1:
        compact_analyses = []
        for unit, analysis in zip(units, analyses):
            exegetical = analysis.get("exegetical_analysis") or {}
            compact_development = []
            for item in (exegetical.get("development") or [])[:2]:
                compact_development.append({
                    key: str(item.get(key) or "")[:420]
                    for key in ("reference", "observation", "reasoning", "interpretation", "limits")
                })
            compact_analyses.append({
                "reference": unit["reference"],
                "unit_title": str(analysis.get("unit_title") or "")[:120],
                "unit_summary": str(analysis.get("unit_summary") or "")[:350],
                "central_question": str(exegetical.get("central_question") or "")[:250],
                "main_thesis": str(exegetical.get("main_thesis") or "")[:450],
                "development": compact_development,
                "alternative_readings": (exegetical.get("alternative_readings") or [])[:1],
            })
        # A síntese recebe apenas o plano essencial e as análises compactadas.
        # Reenviar o texto bíblico integral junto com quatro análises ultrapassava
        # com facilidade o limite TPM do provedor, fazendo a etapa falhar em silêncio.
        compact_plan = {
            "title": plan.get("title", ""),
            "summary": str(plan.get("summary") or "")[:500],
            "primary_focus": str(plan.get("primary_focus") or "")[:250],
            "central_question": str(plan.get("central_question") or "")[:250],
            "main_thesis": str(plan.get("main_thesis") or "")[:450],
            "dominant_genres": plan.get("dominant_genres", []),
            "units": plan.get("units", []),
            "interpretive_context": plan.get("interpretive_context", {}),
        }
        synthesis_input = {
            "selection": passage_label,
            "global_plan": compact_plan,
            "chapter_analyses": compact_analyses,
        }
        synthesis_error = None
        try:
            synthesis_raw = chat_completion(
                base_url, api_key, model,
                [{"role": "system", "content": SYNTHESIS_SYSTEM + "\n\n" + AUDIENCE_GUIDANCE.get(audience_age_group, AUDIENCE_GUIDANCE["adult"])},
                 {"role": "user", "content": json.dumps(synthesis_input, ensure_ascii=False)}],
                timeout=150, response_schema=SYNTHESIS_SCHEMA, max_completion_tokens=2200
            )
            candidate = _parse(synthesis_raw, "síntese global", SYNTHESIS_SCHEMA)
            candidate_analysis = candidate.get("exegetical_analysis") or {}
            question = str(candidate_analysis.get("central_question") or "").strip()
            thesis = str(candidate_analysis.get("main_thesis") or "").strip()
            summary = str(candidate.get("summary") or "").strip()
            generic_questions = {"qual é a mensagem central do trecho em seu contexto?", "qual é a mensagem central da passagem?"}
            if not question or question.casefold() in generic_questions or not thesis or thesis.casefold() == summary.casefold() or not candidate_analysis.get("development"):
                raise RuntimeError("A síntese retornou pergunta genérica, tese repetida do resumo ou desenvolvimento vazio.")
            synthesis = candidate
        except Exception as exc:
            synthesis_error = type(exc).__name__
            synthesis = None

    structure, development = [], []
    for group, analysis in zip(groups, analyses):
        roles = [_role(plan, item["reference"]) for item in group]
        structure.append({
            "title": analysis.get("unit_title") or roles[0].get("title") or group[0]["reference"],
            "reference": ", ".join(item["reference"] for item in group),
            "explanation": analysis.get("unit_summary") or "; ".join(str(x.get("focus") or "") for x in roles)
        })
        development.extend((analysis.get("exegetical_analysis") or {}).get("development", []))

    study = {
        "title": (synthesis or {}).get("title") or plan.get("title") or plan.get("primary_focus") or "Estudo bíblico",
        "subtitle": (synthesis or {}).get("subtitle") or plan.get("subtitle") or "",
        "summary": (synthesis or {}).get("summary") or plan.get("summary") or plan.get("primary_focus") or "",
        "visual_purpose": "",
        "historical_interpretations": _merge(analyses, "historical_interpretations", 8),
        "interpretive_context": (synthesis or {}).get("interpretive_context") if any(str(v).strip() for v in ((synthesis or {}).get("interpretive_context") or {}).values()) else (plan.get("interpretive_context") or {}),
        "exegetical_analysis": (synthesis or {}).get("exegetical_analysis") or {
            "central_question": plan.get("central_question") or "",
            "main_thesis": plan.get("main_thesis") or "",
            "development": development,
            "alternative_readings": _merge([x.get("exegetical_analysis") or {} for x in analyses], "alternative_readings", 12)
        },
        "traditions_and_evidence": _merge(analyses, "traditions_and_evidence", 4),
        "visual_scenes": [],
        "original_language_notes": _merge(analyses, "original_language_notes", 5),
        "text_observations": _merge(analyses, "text_observations", 30),
        "historical_context": _merge(analyses, "historical_context", 20),
        "structure": (synthesis or {}).get("structure") or structure,
        "characters": _merge(analyses, "characters", 25),
        "theological_topics": _merge(analyses, "theological_topics", 20),
        "cross_references": _merge(analyses, "cross_references", 30),
        "pastoral_reflections": _merge(analyses, "pastoral_reflections", 20),
        "limitations": _merge(analyses, "limitations", 30),
        "sources_to_verify": _merge(analyses, "sources_to_verify", 30),
        "geography": _merge(analyses, "geography", 8),
        "near_context": _merge_near(analyses),
        "study_plan": plan,
        "generation_metadata": {"strategy": "global_plan_chapter_exegesis_then_global_synthesis" if len(units) > 1 else "global_plan_single_unit_exegesis", "unit_count": len(units), "synthesis_generated": synthesis is not None, "synthesis_fallback_used": len(units) > 1 and synthesis is None, "visual_generation_deferred": True, "synthesis_error": synthesis_error if len(units) > 1 and synthesis is None else None}
    }
    return slim_child_study(study) if audience_age_group == "child" else study
