import json
import re
from copy import deepcopy

from app.services.ai.client import STUDY_RESPONSE_SCHEMA, chat_completion
from app.services.ai.study_planner import generate_study_plan

UNIT_KEYS = [
    "exegetical_analysis", "near_context", "text_observations", "historical_context",
    "characters", "theological_topics", "cross_references", "pastoral_reflections",
    "original_language_notes", "traditions_and_evidence", "historical_interpretations",
    "geography", "limitations", "sources_to_verify"
]
UNIT_SCHEMA = deepcopy(STUDY_RESPONSE_SCHEMA)
UNIT_SCHEMA["properties"] = {key: UNIT_SCHEMA["properties"][key] for key in UNIT_KEYS}
UNIT_SCHEMA["properties"]["unit_title"] = {"type": "string"}
UNIT_SCHEMA["properties"]["unit_summary"] = {"type": "string"}
UNIT_SCHEMA["required"] = ["unit_title", "unit_summary"] + UNIT_KEYS

AUDIENCE_GUIDANCE = {
    "child": "Público infantil: linguagem simples, frases curtas, tom acolhedor e explicações concretas; preserve o sentido e trate temas difíceis com delicadeza.",
    "youth": "Público jovem: linguagem contemporânea e direta, sem infantilizar; mantenha profundidade e estimule reflexão.",
    "adult": "Público adulto: estudo aprofundado, com exegese, contexto histórico e teológico, divergências interpretativas e reflexão crítica."
}

UNIT_SYSTEM = """Você é exegeta bíblico. Analise somente as unidades textuais recebidas, mas interprete-as dentro do foco global fornecido. Retorne somente JSON conforme o esquema.
A contextualização é obrigatória: sentido original, gênero, situação dos interlocutores e contexto literário e histórico-cultural relevante. Em narrativas, examine progressão, função dos participantes, trajetórias e ecos literários concretos; nos demais gêneros, use suas categorias próprias.
A exegese não é paráfrase. Cada etapa deve ligar observação verificável, raciocínio e interpretação, indicando limites. Distinga afirmação explícita, inferência e reconstrução histórica. Não invente sentimentos, locais, datas, fontes, citações ou dados gramaticais.
Seja conciso sem ser superficial: unit_summary em até 2 frases; development com 2 a 3 itens por unidade, cada um com observação, raciocínio, interpretação e limite em linguagem direta. Limite near_context a no máximo 1 item realmente relevante por categoria; near_context: no máximo 1 item por lista; text_observations até 2; historical_context até 1; characters até 4; theological_topics até 3; cross_references até 5; pastoral_reflections até 3; original_language_notes até 2; traditions_and_evidence até 1; historical_interpretations até 1; geography até 3; limitations até 3; sources_to_verify até 3. Use listas vazias quando não houver conteúdo relevante. Não preencha campos com generalidades para cumprir quantidade.
Use referências bíblicas precisas. Línguas originais só entram quando a nuance contextual acrescenta algo demonstrável; não deduza doutrina de raízes nem imponha distinção rígida entre sinônimos (incluindo agapáō/philéō).
Inclua tradições e história da interpretação somente quando relevantes; referências de intérpretes devem ser marcadas needs_verification. Não invente obras ou localizadores. Geografia: apenas lugares relevantes, sem coordenadas nem rotas. Aplicações devem decorrer do sentido original.
Preencha unit_title e unit_summary. Em exegetical_analysis, preencha central_question, main_thesis, development e alternative_readings.
ATENÇÃO AO OBJETO near_context: ele deve SEMPRE conter exatamente as quatro propriedades preceding_events, later_developments, character_trajectories e narrative_echoes. Quando não houver conteúdo relevante para uma propriedade, retorne [] nela. Nunca omita uma dessas quatro propriedades, mesmo quando vazia. Exemplo estrutural obrigatório: "near_context": {"preceding_events": [], "later_developments": [], "character_trajectories": [], "narrative_echoes": []}.
Antes de concluir, confira que todas as propriedades obrigatórias do esquema estão presentes. Não gere infográfico, briefings de imagem ou mapas nesta etapa. Não deixe episódio secundário dominar a seleção inteira."""


def _parse(raw, label):
    cleaned = raw.strip()
    if cleaned.startswith(chr(96) * 3):
        cleaned = "\n".join(line for line in cleaned.splitlines() if not line.strip().startswith(chr(96) * 3))
    try:
        result = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"A etapa {label} não retornou JSON válido.") from exc
    if not isinstance(result, dict):
        raise RuntimeError(f"A etapa {label} retornou formato inválido.")
    return result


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
        raw = chat_completion(
            base_url, api_key, model,
            [{"role": "system", "content": UNIT_SYSTEM + "\n\n" + AUDIENCE_GUIDANCE.get(audience_age_group, AUDIENCE_GUIDANCE["adult"])}, {"role": "user", "content": json.dumps(data, ensure_ascii=False)}],
            timeout=150, response_schema=UNIT_SCHEMA, max_completion_tokens=4500
        )
        analysis = _parse(raw, ", ".join(item["reference"] for item in group))
        exegetical = analysis.get("exegetical_analysis") or {}
        if not exegetical.get("development"):
            raise RuntimeError("Uma das etapas veio sem desenvolvimento exegético.")
        analyses.append(analysis)
        summaries.append({
            "references": [item["reference"] for item in group],
            "summary": "; ".join(str(x.get("observation", "")) + " " + str(x.get("interpretation", "")) for x in exegetical.get("development", [])[:3])[:650]
        })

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
        "title": plan.get("title") or plan.get("primary_focus") or "Estudo bíblico",
        "subtitle": plan.get("subtitle") or "",
        "summary": plan.get("summary") or plan.get("primary_focus") or "",
        "visual_purpose": "",
        "historical_interpretations": _merge(analyses, "historical_interpretations", 4),
        "interpretive_context": plan.get("interpretive_context") or {},
        "exegetical_analysis": {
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
        "structure": structure,
        "characters": _merge(analyses, "characters", 25),
        "theological_topics": _merge(analyses, "theological_topics", 20),
        "cross_references": _merge(analyses, "cross_references", 30),
        "pastoral_reflections": _merge(analyses, "pastoral_reflections", 20),
        "limitations": _merge(analyses, "limitations", 30),
        "sources_to_verify": _merge(analyses, "sources_to_verify", 30),
        "geography": _merge(analyses, "geography", 8),
        "near_context": _merge_near(analyses),
        "study_plan": plan,
        "generation_metadata": {"strategy": "global_plan_then_segmented_exegesis", "unit_count": len(units), "visual_generation_deferred": True}
    }
    return study
