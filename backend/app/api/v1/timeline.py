from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import PlainTextResponse

from app.core.security import get_reader_user

from app.services.timeline_data import EVENTS, TIMELINE_SPANS, get_global_timeline
from app.services.timeline_event_details import EVENT_DETAILS, render_event_detail_markdown
from app.services.timeline_people import PEOPLE_DETAILS, render_person_detail_markdown

router = APIRouter(prefix="/timeline", tags=["Linha do tempo histórica"])

@router.get("")
def global_timeline(passage_label: str | None = None):
    """Retorna a cronologia compartilhada e destaca eventos relacionados à passagem."""
    return get_global_timeline(passage_label)

@router.get("/events/{event_id}/download.md")
def download_event_detail(event_id: str, user=Depends(get_reader_user)):
    """Baixa o conteúdo completo do evento em Markdown, com fontes.

    Gerado da mesma estrutura que a tela mostra (uma fonte só), para o
    arquivo nunca divergir do que o leitor viu no próprio evento.
    """
    event = next((item for item in EVENTS if item["id"] == event_id), None)
    if event is None or event_id not in EVENT_DETAILS:
        raise HTTPException(status_code=404, detail="Este evento ainda não tem conteúdo completo para baixar.")
    return PlainTextResponse(
        render_event_detail_markdown(event),
        media_type="text/markdown; charset=utf-8",
        headers={
            "Content-Disposition": f'attachment; filename="{event_id}-conteudo-completo.md"'
        },
    )


@router.get("/people/{person_id}/download.md")
def download_person_detail(person_id: str, user=Depends(get_reader_user)):
    """Baixa a ficha completa da pessoa em Markdown, com fontes.

    Gerado da mesma estrutura que a tela mostra (uma fonte só), para o
    arquivo nunca divergir do que o leitor viu no próprio registro.
    """
    span = next((item for item in TIMELINE_SPANS if item["id"] == person_id), None)
    if span is None or person_id not in PEOPLE_DETAILS:
        raise HTTPException(status_code=404, detail="Esta pessoa ainda não tem ficha completa para baixar.")
    return PlainTextResponse(
        render_person_detail_markdown(span),
        media_type="text/markdown; charset=utf-8",
        headers={
            "Content-Disposition": f'attachment; filename="{person_id}-ficha-completa.md"'
        },
    )
