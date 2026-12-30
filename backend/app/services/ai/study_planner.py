import json
import re

from app.services.ai.client import chat_completion


STUDY_PLAN_SCHEMA = {
    "type": "object",
    "properties": {
        "selection_scope": {"type": "string", "enum": ["verse_or_short_unit", "pericope", "chapter", "multi_chapter", "whole_book", "multiple_passages"]},
        "title": {"type": "string"},
        "subtitle": {"type": "string"},
        "summary": {"type": "string"},
        "main_thesis": {"type": "string"},
        "interpretive_context": {
            "type": "object",
            "properties": {
                "literary_context": {"type": "string"},
                "book_context": {"type": "string"},
                "speaker_and_audience": {"type": "string"},
                "historical_cultural_context": {"type": "string"},
                "geographical_context": {"type": "string"},
                "biblical_canonical_context": {"type": "string"},
                "theological_context": {"type": "string"},
                "original_meaning": {"type": "string"},
                "interpretive_limits": {"type": "string"}
            },
            "required": ["literary_context", "book_context", "speaker_and_audience", "historical_cultural_context", "geographical_context", "biblical_canonical_context", "theological_context", "original_meaning", "interpretive_limits"],
            "additionalProperties": False
        },
        "dominant_genres": {"type": "array", "items": {"type": "string"}},
        "primary_focus": {"type": "string"},
        "central_question": {"type": "string"},
        "units": {"type": "array", "items": {
            "type": "object",
            "properties": {
                "reference": {"type": "string"},
                "title": {"type": "string"},
                "role": {"type": "string", "enum": ["central", "secondary", "contextual"]}
            },
            "required": ["reference", "title", "role"],
            "additionalProperties": False
        }},
        "method_focus": {"type": "array", "items": {"type": "string"}},
        "deemphasize": {"type": "array", "items": {"type": "string"}}
    },
    "required": ["selection_scope", "title", "subtitle", "summary", "main_thesis", "interpretive_context", "dominant_genres", "primary_focus", "central_question", "units", "method_focus", "deemphasize"],
    "additionalProperties": False
}


def build_study_plan_messages(passage_label: str, passages: list[dict], bible_text: str) -> list[dict]:
    compact_passages = [
        {key: item.get(key) for key in ("reference", "book_id", "chapter_start", "verse_start", "chapter_end", "verse_end")}
        for item in passages
    ]
    if len(bible_text) > 2200:
        excerpt = bible_text[:900] + "\n[...trecho intermediário omitido para economizar tokens...]\n" + bible_text[len(bible_text) // 2 - 350:len(bible_text) // 2 + 350] + "\n[...trecho final...]\n" + bible_text[-600:]
    else:
        excerpt = bible_text
    user_data = {
        "selection": passage_label,
        "passage_ranges": compact_passages,
        "biblical_text_excerpt": excerpt,
        "text_truncated_for_planning": len(bible_text) > 2200,
    }
    system = """Você é um planejador editorial de estudos bíblicos. NÃO escreva o estudo. Analise a extensão selecionada, os gêneros literários, as unidades internas e a hierarquia temática. Retorne somente JSON conforme o esquema.
Defina título, subtítulo, resumo, tese global e contexto interpretativo para a seleção inteira. Título claro e fiel: nunca desloque o objeto da fé nem troque o verbo do texto por esperteza confusa (se Deus manda contar as estrelas e confiar nele, não escreva "crê nas estrelas"); lido sozinho, sujeito, objeto da confiança e promessa precisam estar certos. Preencha os nove campos de interpretive_context com síntese concisa e cuidadosa. Defina uma unidade central que represente o foco da seleção inteira. Classifique unidades menores como secundárias ou contextuais quando não forem o assunto principal. Exemplo: em João 18–21, prisão, julgamento, crucificação e ressurreição formam o eixo central; a restauração de Pedro em João 21 é importante, mas secundária em relação ao conjunto. Não deixe um episódio breve dominar o estudo de uma seleção extensa.
Adapte o método ao gênero: narrativas (cenas, personagens, conflitos e progressão); poesia/sabedoria (paralelismo, imagens, voz e forma); profecia (oráculos, destinatários, contexto histórico, imagens e movimentos de juízo/esperança); cartas (argumento, conectivos, destinatários e situação); apocalíptica (visões, símbolos, estrutura e contexto, sem literalismo automático). Obras e seleções mistas podem exigir mais de um método.
Se a seleção cobrir um livro inteiro, priorize a arquitetura global e seus blocos; não trate cada detalhe como se fosse uma passagem isolada. Se o texto enviado estiver truncado, sinalize isso em method_focus/deemphasize e não invente estrutura ausente. Calibragem tradição/academia: quando a tradição da Igreja e a pesquisa acadêmica divergirem (autoria, data e composição, milagres, profecia, historicidade), apresente primeiro a leitura tradicional, com o peso próprio dela — por exemplo, o Pentateuco atribuído a Moisés pela tradição judaica e cristã, reforçada pelas referências do Novo Testamento à “Lei de Moisés”, nunca abrindo com “autor desconhecido”. A posição acadêmica entra depois, como aprofundamento nomeado como posição da pesquisa, com evidências e limites, sem ser vendida como fato nem como consenso. Não esconda a divergência, não invente consenso, não apague a academia e não transforme o estudo em defesa denominacional: muda a ordem e o centro de gravidade, não a régua de precisão. Seja conciso: plano curto e operacional, sem comentários genéricos."""
    return [
        {"role": "system", "content": system},
        {"role": "user", "content": json.dumps(user_data, ensure_ascii=False)},
    ]


def _normalize_plan_value(value, schema):
    kind = schema.get("type")
    if kind == "object":
        source = value if isinstance(value, dict) else {}
        return {key: _normalize_plan_value(source.get(key), child) for key, child in schema.get("properties", {}).items()}
    if kind == "array":
        if not isinstance(value, list):
            return []
        return [_normalize_plan_value(item, schema.get("items", {})) for item in value]
    if kind == "string":
        result = "" if value is None else str(value)
        allowed = schema.get("enum")
        return result if not allowed or result in allowed else allowed[0]
    return value


def parse_study_plan(raw: str) -> dict:
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.IGNORECASE)
    try:
        plan = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise RuntimeError("O planejador estrutural não retornou JSON válido.") from exc
    if not isinstance(plan, dict):
        raise RuntimeError("O planejador estrutural não retornou um objeto.")
    plan = _normalize_plan_value(plan, STUDY_PLAN_SCHEMA)
    if not plan["title"].strip():
        plan["title"] = plan["primary_focus"] or "Estudo bíblico"
    if not plan["summary"].strip():
        plan["summary"] = plan["main_thesis"] or plan["primary_focus"] or "Síntese do trecho selecionado."
    if not plan["primary_focus"].strip():
        plan["primary_focus"] = plan["title"]
    if not plan["central_question"].strip():
        plan["central_question"] = "Qual é a mensagem central do trecho em seu contexto?"
    if not plan["main_thesis"].strip():
        plan["main_thesis"] = plan["summary"]
    if not plan["title"].strip() or not plan["summary"].strip() or not plan["primary_focus"].strip() or not plan["central_question"].strip() or not plan.get("main_thesis", "").strip() or not isinstance(plan["units"], list):
        raise RuntimeError("O plano estrutural não identificou foco e unidades literárias.")
    return plan


def generate_study_plan(base_url: str, api_key: str, model: str, passage_label: str, passages: list[dict], bible_text: str) -> dict:
    messages = build_study_plan_messages(passage_label, passages, bible_text)
    raw = chat_completion(base_url, api_key, model, messages, timeout=60, response_schema=STUDY_PLAN_SCHEMA, max_completion_tokens=1800)
    plan = parse_study_plan(raw)
    if not plan["units"]:
        plan["units"] = [
            {"reference": item.get("reference") or passage_label, "title": item.get("reference") or passage_label, "role": "central"}
            for item in passages
        ]
    return plan
