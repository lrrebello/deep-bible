import http.client
import json
import re
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


# Esquema canônico usado para normalização e validação local das respostas.
# No Groq e no Gemini, usamos JSON mode para que campos complementares ausentes não derrubem toda a geração.
STUDY_RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {
        "title": {"type": "string"},
        "subtitle": {"type": "string"},
        "summary": {"type": "string"},
        "visual_purpose": {"type": "string"},
        "historical_interpretations": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "author": {"type": "string"}, "period": {"type": "string"},
                    "tradition": {"type": "string"}, "work": {"type": "string"},
                    "locator": {"type": "string"}, "summary": {"type": "string"},
                    "connection_to_passage": {"type": "string"},
                    "verification_status": {"type": "string", "enum": ["needs_verification"]},
                    "research_note": {"type": "string"}
                },
                "required": ["author", "period", "tradition", "work", "locator", "summary", "connection_to_passage", "verification_status", "research_note"],
                "additionalProperties": False
            }
        },

        "interpretive_context": {
            "type": "object",
            "properties": {
                "literary_context": {"type": "string"}, "book_context": {"type": "string"},
                "speaker_and_audience": {"type": "string"}, "historical_cultural_context": {"type": "string"},
                "geographical_context": {"type": "string"}, "biblical_canonical_context": {"type": "string"},
                "theological_context": {"type": "string"}, "original_meaning": {"type": "string"},
                "interpretive_limits": {"type": "string"}
            },
            "required": ["literary_context", "book_context", "speaker_and_audience", "historical_cultural_context", "geographical_context", "biblical_canonical_context", "theological_context", "original_meaning", "interpretive_limits"],
            "additionalProperties": False
        },
        "exegetical_analysis": {
            "type": "object",
            "properties": {
                "central_question": {"type": "string"},
                "main_thesis": {"type": "string"},
                "development": {"type": "array", "items": {
                    "type": "object",
                    "properties": {
                        "reference": {"type": "string"}, "observation": {"type": "string"},
                        "reasoning": {"type": "string"}, "interpretation": {"type": "string"},
                        "limits": {"type": "string"}
                    },
                    "required": ["reference", "observation", "reasoning", "interpretation", "limits"],
                    "additionalProperties": False
                }},
                "alternative_readings": {"type": "array", "items": {
                    "type": "object",
                    "properties": {
                        "reading": {"type": "string"}, "arguments": {"type": "string"},
                        "assessment": {"type": "string"}
                    },
                    "required": ["reading", "arguments", "assessment"],
                    "additionalProperties": False
                }}
            },
            "required": ["central_question", "main_thesis", "development", "alternative_readings"],
            "additionalProperties": False
        },
        "traditions_and_evidence": {
            "type": "array", "items": {
                "type": "object", "properties": {
                    "tradition_or_claim": {"type": "string"}, "description": {"type": "string"},
                    "earliest_attestation": {"type": "string"},
                    "source_type": {"type": "string", "enum": ["biblical_text", "ancient_literary", "historical_record", "archaeological", "liturgical", "oral_or_local_tradition", "modern_scholarship"]},
                    "evidence": {"type": "string"}, "assessment": {"type": "string"},
                    "confidence": {"type": "string", "enum": ["well_attested", "plausible", "disputed", "unverified"]},
                    "references": {"type": "array", "items": {
                        "type": "object", "properties": {
                            "source": {"type": "string"}, "locator": {"type": "string"}, "url": {"type": "string"}
                        }, "required": ["source", "locator", "url"], "additionalProperties": False
                    }}
                },
                "required": ["tradition_or_claim", "description", "earliest_attestation", "source_type", "evidence", "assessment", "confidence", "references"],
                "additionalProperties": False
            }
        },
        "visual_scenes": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "caption": {"type": "string"},
                    "description": {"type": "string"},
                    "reference": {"type": "string"},
                    "kind": {"type": "string", "enum": ["narrative", "setting", "symbol", "character"]},
                    "image_brief": {"type": "string"},
                },
                "required": ["title", "caption", "description", "reference", "kind", "image_brief"],
                "additionalProperties": False,
            },
        },
        "original_language_notes": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "language": {"type": "string", "enum": ["greek", "hebrew", "aramaic"]},
                    "kind": {"type": "string", "enum": ["lexical", "grammatical", "literary", "textual_variant"]},
                    "original_text": {"type": "string"},
                    "transliteration": {"type": "string"},
                    "grammatical_form": {"type": "string"},
                    "contextual_meaning": {"type": "string"},
                    "translation_note": {"type": "string"},
                    "interpretive_significance": {"type": "string"},
                    "references": {"type": "array", "items": {"type": "string"}},
                    "confidence": {"type": "string", "enum": ["clear", "probable", "disputed"]}
                },
                "required": ["language", "kind", "original_text", "transliteration", "grammatical_form", "contextual_meaning", "translation_note", "interpretive_significance", "references", "confidence"],
                "additionalProperties": False
            }
        },
        "text_observations": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "content": {"type": "string"},
                    "references": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["title", "content", "references"],
                "additionalProperties": False,
            },
        },
        "historical_context": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "content": {"type": "string"},
                    "confidence": {"type": "string", "enum": ["estabelecido", "provável", "discutido"]},
                },
                "required": ["title", "content", "confidence"],
                "additionalProperties": False,
            },
        },
        "structure": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "reference": {"type": "string"},
                    "explanation": {"type": "string"},
                },
                "required": ["title", "reference", "explanation"],
                "additionalProperties": False,
            },
        },
        "characters": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "role": {"type": "string"},
                    "notes": {"type": "string"},
                },
                "required": ["name", "role", "notes"],
                "additionalProperties": False,
            },
        },
        "theological_topics": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "topic": {"type": "string"},
                    "interpretations": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "position": {"type": "string"},
                                "explanation": {"type": "string"},
                            },
                            "required": ["position", "explanation"],
                            "additionalProperties": False,
                        },
                    },
                },
                "required": ["topic", "interpretations"],
                "additionalProperties": False,
            },
        },
        "cross_references": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "reference": {"type": "string"},
                    "relationship": {"type": "string"},
                },
                "required": ["reference", "relationship"],
                "additionalProperties": False,
            },
        },
        "pastoral_reflections": {"type": "array", "items": {"type": "string"}},
        "limitations": {"type": "array", "items": {"type": "string"}},
        "sources_to_verify": {"type": "array", "items": {"type": "string"}},
        "near_context": {
            "type": "object",
            "properties": {
                "preceding_events": {"type": "array", "items": {"type": "object", "properties": {
                    "reference": {"type": "string"}, "event": {"type": "string"}, "connection": {"type": "string"},
                    "evidence_level": {"type": "string", "enum": ["explicit", "strong_narrative_link", "inference", "uncertain"]}
                }, "required": ["reference", "event", "connection", "evidence_level"], "additionalProperties": False}},
                "later_developments": {"type": "array", "items": {"type": "object", "properties": {
                    "reference": {"type": "string"}, "development": {"type": "string"}, "connection": {"type": "string"},
                    "evidence_level": {"type": "string", "enum": ["explicit", "strong_narrative_link", "inference", "uncertain"]}
                }, "required": ["reference", "development", "connection", "evidence_level"], "additionalProperties": False}},
                "character_trajectories": {"type": "array", "items": {"type": "object", "properties": {
                    "character": {"type": "string"}, "prior_history": {"type": "string"}, "relation_to_passage": {"type": "string"},
                    "textual_emotional_evidence": {"type": "string"}, "cautious_inference": {"type": "string"}
                }, "required": ["character", "prior_history", "relation_to_passage", "textual_emotional_evidence", "cautious_inference"], "additionalProperties": False}},
                "narrative_echoes": {"type": "array", "items": {"type": "object", "properties": {
                    "earlier_reference": {"type": "string"}, "current_reference": {"type": "string"}, "shared_detail": {"type": "string"},
                    "interpretive_significance": {"type": "string"},
                    "evidence_level": {"type": "string", "enum": ["explicit", "strong_narrative_link", "inference", "uncertain"]}
                }, "required": ["earlier_reference", "current_reference", "shared_detail", "interpretive_significance", "evidence_level"], "additionalProperties": False}}
            },
            "required": ["preceding_events", "later_developments", "character_trajectories", "narrative_echoes"],
            "additionalProperties": False
        },
        "geography": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "place_name": {"type": "string"},
                    "modern_equivalent": {"type": "string"},
                    "modern_region": {"type": "string"},
                    "reference": {"type": "string"},
                    "note": {"type": "string"},
                    "confidence": {"type": "string", "enum": ["high", "approximate", "disputed", "symbolic"]},
                    "identification_basis": {"type": "string", "enum": ["biblical_text", "ancient_historical_source", "archaeological_identification", "religious_tradition", "local_tradition", "academic_consensus", "scholarly_hypothesis", "regional_marker", "not_assessed"]},
                    "geographic_role": {"type":"string","enum":["narrative_setting","journey_stop","origin","destination","political_region","historical_reference","symbolic_reference"]}
                },
                "required": ["place_name", "modern_equivalent", "modern_region", "reference", "note", "confidence", "identification_basis", "geographic_role"],
                "additionalProperties": False,
            },
        },
    },
    "required": [
        "title", "subtitle", "summary", "visual_purpose", "historical_interpretations", "interpretive_context", "traditions_and_evidence", "visual_scenes",
        "original_language_notes", "exegetical_analysis", "near_context", "text_observations", "historical_context", "structure", "characters",
        "theological_topics", "cross_references", "pastoral_reflections",
        "limitations", "sources_to_verify", "geography",
    ],
    "additionalProperties": False,
}


def _response_format_for(base_url: str, model: str, schema: dict | None = None):
    host = base_url.lower()
    model_id = model.strip().lower()
    if "generativelanguage.googleapis.com" in host:
        return {"type": "json_object"}
    if "api.groq.com" in host and model_id == "openai/gpt-oss-120b":
        # JSON mode evita que uma omissão ou enum divergente invalide a resposta
        # inteira no servidor do provedor. A validação tolerante e os campos
        # essenciais são tratados localmente pelo pipeline.
        return {"type": "json_object"}
    return None

def chat_completion(base_url: str, api_key: str, model: str, messages: list[dict], timeout: int = 120, response_schema: dict | None = None, max_completion_tokens: int | None = None) -> str:
    url = base_url.rstrip("/")
    if not url.endswith("/chat/completions"):
        url += "/chat/completions"

    payload_data = {
        "model": model,
        "messages": messages,
        "temperature": 0.3,
    }
    # GPT-OSS 120B supports up to 65,536 completion tokens on Groq.
    # The previous default was too small for the full structured Bible study.
    if "api.groq.com" in base_url.lower() and model.strip().lower() == "openai/gpt-oss-120b":
        payload_data["max_completion_tokens"] = max_completion_tokens or 65536
        # Reduce reasoning-token consumption so more of the budget remains
        # available for the requested JSON document.
        payload_data["reasoning_effort"] = "low"
    elif "generativelanguage.googleapis.com" in base_url.lower():
        # O endpoint de compatibilidade do Gemini aceita max_completion_tokens
        # e reasoning_effort; "low" preserva orçamento para o JSON do estudo.
        if max_completion_tokens:
            payload_data["max_completion_tokens"] = max_completion_tokens
        payload_data["reasoning_effort"] = "low"
    elif max_completion_tokens:
        payload_data["max_tokens"] = max_completion_tokens

    response_format = _response_format_for(base_url, model, response_schema)
    if response_format:
        payload_data["response_format"] = response_format

    payload = json.dumps(payload_data, ensure_ascii=False).encode("utf-8")
    request = Request(url, data=payload, headers={
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "Biblia-em-Profundidade/1.0",
    }, method="POST")
    data = None
    for attempt in range(4):
        try:
            with urlopen(request, timeout=timeout) as response:
                data = json.loads(response.read().decode("utf-8"))
            break
        except HTTPError as exc:
            raw_detail = exc.read().decode("utf-8", errors="replace")[:8000]
            detail = raw_detail[:1200]
            try:
                parsed_error = json.loads(raw_detail)
            except json.JSONDecodeError:
                parsed_error = None
            # Erro JSON legítimo da API: objeto (ou lista com objeto) com
            # "error"/"message"/"code". Página HTML de erro (proxy/CDN do
            # provedor, ex.: Gemini devolvendo 400 com HTML em payload
            # grande) NÃO é erro JSON da API: é transitória.
            error_data = {}
            candidates = parsed_error if isinstance(parsed_error, list) else [parsed_error]
            for candidate in candidates:
                if isinstance(candidate, dict) and isinstance(
                    candidate.get("error"), dict
                ):
                    error_data = candidate["error"]
                    break
            is_api_json_error = bool(error_data) or (
                isinstance(parsed_error, dict)
                and any(key in parsed_error for key in ("message", "code", "status"))
            )
            looks_like_html = raw_detail.lstrip().lower().startswith(
                ("<!doctype", "<html", "<head", "<body")
            )
            message = str(error_data.get("message") or detail)
            is_tpm_limit = error_data.get("code") == "rate_limit_exceeded" and "tokens per minute" in message.lower()
            requested = re.search(r"Requested\s+(\d+)", message)
            limit = re.search(r"Limit\s+(\d+)", message)
            request_fits = bool(requested and limit and int(requested.group(1)) <= int(limit.group(1)))
            retry_match = re.search(r"try again in\s+([0-9.]+)s", message, re.IGNORECASE)
            if is_tpm_limit and not request_fits and attempt < 3:
                # A soma de entrada + saída reservada excedeu o TPM. Reduzimos
                # automaticamente o teto de saída e refazemos a requisição.
                current_budget = int(payload_data.get("max_completion_tokens") or 0)
                if current_budget > 512 and requested and limit:
                    excess = int(requested.group(1)) - int(limit.group(1))
                    reduced_budget = max(512, current_budget - excess - 200)
                    if reduced_budget < current_budget:
                        payload_data["max_completion_tokens"] = reduced_budget
                        payload = json.dumps(payload_data, ensure_ascii=False).encode("utf-8")
                        request = Request(url, data=payload, headers={
                            "Authorization": f"Bearer {api_key}",
                            "Content-Type": "application/json",
                            "Accept": "application/json",
                            "User-Agent": "Biblia-em-Profundidade/1.0",
                        }, method="POST")
                        continue
            if exc.code == 429 and not is_tpm_limit and attempt < 3:
                delay_match = re.search(r'"retryDelay"\s*:\s*"([0-9.]+)s"', detail)
                wait_seconds = float(delay_match.group(1)) if delay_match else 10.0
                # Cota diária esgotada (retry em horas): repetir só queima
                # tempo e tentativas; devolve o erro na hora para o chamador
                # decidir (avisar o usuário / provedor reserva que caiba).
                if wait_seconds > 120 or "per day" in message.lower() or "quota" in message.lower():
                    raise RuntimeError(f"O provedor de IA respondeu com HTTP {exc.code}: {detail}") from exc
                time.sleep(min(max(wait_seconds + 1.0, 2.0), 60.0))
                continue
            if is_tpm_limit and request_fits and attempt < 3:
                wait_seconds = float(retry_match.group(1)) if retry_match else 5.0
                time.sleep(min(max(wait_seconds + 1.0, 2.0), 30.0))
                continue
            if exc.code in (500, 502, 503, 504) and attempt < 3:
                # Indisponibilidade temporária do provedor (ex.: pico de
                # demanda no Gemini): espera crescente e tenta de novo.
                time.sleep(min(10.0 * (attempt + 1), 45.0))
                continue
            if (
                exc.code == 400 and looks_like_html and not is_api_json_error
                and attempt < 3
            ):
                # 400 com página HTML (não é o JSON de erro da API): falha
                # transitória de proxy/CDN do provedor — já derrubou uma
                # síntese após ~60 min de geração. Retry com espera; 400
                # JSON legítimo continua sendo erro imediato, abaixo.
                time.sleep(min(10.0 * (attempt + 1), 45.0))
                continue
            raise RuntimeError(f"O provedor de IA respondeu com HTTP {exc.code}: {detail}") from exc
        except (URLError, TimeoutError, ConnectionResetError,
                BrokenPipeError, http.client.RemoteDisconnected) as exc:
            # Falhas de rede transitórias: timeout de leitura em modelos que
            # "pensam" antes de responder, desconexão remota ("Remote end
            # closed connection without response", recorrente no Gemini),
            # conexão resetada/quebrada. Retry com espera crescente até
            # esgotar as 4 tentativas, igual ao tratamento de 5xx.
            if attempt < 3:
                time.sleep(min(5.0 * (attempt + 1), 30.0))
                continue
            raise RuntimeError(f"Não foi possível conectar ao provedor de IA: {exc}") from exc
    if data is None:
        raise RuntimeError("O provedor de IA não concluiu a solicitação após as tentativas de espera.")

    try:
        choice = data["choices"][0]
        message = choice["message"]
        content = message.get("content")
        if isinstance(content, list):
            # Some OpenAI-compatible endpoints return content as typed text blocks.
            content = "".join(
                item.get("text", "") for item in content
                if isinstance(item, dict) and item.get("type") in ("text", "output_text")
            )
        if not isinstance(content, str) or not content.strip():
            finish_reason = choice.get("finish_reason", "desconhecido")
            raise RuntimeError(
                f"O provedor não retornou conteúdo de texto (finish_reason={finish_reason})."
            )
        return content.strip()
    except (KeyError, IndexError, TypeError, AttributeError) as exc:
        raise RuntimeError("O provedor retornou uma resposta em formato inesperado.") from exc
