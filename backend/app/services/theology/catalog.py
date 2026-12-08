from app.schemas.commentary import CommentaryEntry

# Exemplos editoriais didáticos. Não são citações nem resumos fiéis de obras específicas.
# A aplicação deve substituir estes exemplos por registros com fonte, edição e localização.
DEMO_ENTRIES = [
    CommentaryEntry(
        id="romans-9-reformed-demo",
        passage="Romanos 9",
        author="Perspectiva reformada (exemplo editorial)",
        work_title="Síntese temática demonstrativa",
        tradition="Protestante evangélica — reformada",
        content_type="editorial_summary",
        content="Nesta leitura, a ênfase recai na iniciativa soberana de Deus na misericórdia e na eleição. A passagem deve ser lida no fluxo de Romanos 9–11, incluindo a discussão sobre Israel e as nações.",
        source_reference="Sem obra-fonte associada — conteúdo demonstrativo",
        source_status="illustrative",
        interpretive_position="Ênfase na eleição e na soberania divina",
        editorial_note="Exemplo de apresentação de uma corrente; não atribuir a um autor específico."
    ),
    CommentaryEntry(
        id="romans-9-arminian-demo",
        passage="Romanos 9",
        author="Perspectiva arminiana (exemplo editorial)",
        work_title="Síntese temática demonstrativa",
        tradition="Protestante evangélica — arminiana",
        content_type="editorial_summary",
        content="Nesta leitura, a passagem é considerada no argumento amplo de Romanos e em conjunto com textos sobre o convite do evangelho e a responsabilidade humana.",
        source_reference="Sem obra-fonte associada — conteúdo demonstrativo",
        source_status="illustrative",
        interpretive_position="Ênfase na responsabilidade humana e na leitura contextual de Romanos 9–11",
        editorial_note="Exemplo de comparação; não representa todos os arminianos."
    ),
]


def get_commentaries(passage: str | None = None):
    if not passage:
        return DEMO_ENTRIES
    normalized = passage.casefold().strip()
    return [entry for entry in DEMO_ENTRIES if entry.passage.casefold() == normalized]
