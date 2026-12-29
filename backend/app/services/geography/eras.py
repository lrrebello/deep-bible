"""Atlas por épocas: camada geográfica editorial complementar à linha do tempo.

Regras editoriais (ver ``MAPAS.md`` na base de contexto do projeto):

- **Fronteiras são esquemáticas.** Os polígonos de ``territories`` são
  aproximações conceituais da região de influência/ocupação de cada povo,
  reino ou província — não são fronteiras levantadas, não seguem rios nem
  limites administrativos reais e variaram dentro de cada época. Cada
  território carrega ``confidence`` (``high`` | ``approximate`` |
  ``disputed``) e uma ``note`` dizendo o que o contorno representa e o que
  ele não afirma. Honestidade acima de precisão falsa.
- **Cidades nunca ganham coordenada inventada.** ``cities`` referencia
  lugares do catálogo editorial (``geography/catalog.py``) pelo ``place_id``;
  latitude/longitude, confiança e base de identificação vêm do catálogo na
  resolução. Lugar relevante sem entrada no catálogo entra como
  ``{"name": ..., "status": "unresolved"}``, sem coordenada.
- **Rotas são narrativa, não estrada.** ``routes[].points`` liga apenas
  lugares do catálogo, na ordem do relato; o traçado entre eles é
  esquemático e rotulado pela ``note``/``confidence`` da rota.
- **Rótulos são tipografia de atlas, não pontos.** ``labels`` traz os nomes
  geográficos da época (ex.: "Mar Grande", "Canaã", "Judéia", "Yehud") para
  o frontend desenhar a base estilizada de atlas com a nomenclatura do
  período, em vez de nomes modernos. ``latitude``/``longitude`` de um rótulo
  são só a posição aproximada onde o nome é impresso na região — não
  afirmam localização de cidade nem limite de território.
- Cada época aponta para a era correspondente da linha do tempo
  (``timeline_era_id``, ids de ``app.services.timeline_data.ERAS``), para o
  frontend sincronizar atlas e timeline. Épocas geográficas mais finas que
  as da timeline (ex.: monarquia unida dentro de ``juizes``) compartilham o
  mesmo ``timeline_era_id``.

Os dados são versionados (``ATLAS_ERAS_VERSION``): mudança editorial de
conteúdo sobe a versão; o contrato de campos só muda com versionamento
explícito. Polígonos são listas de ``[latitude, longitude]`` **sem** repetir
o primeiro vértice no fim (o cliente fecha o anel).
"""
from __future__ import annotations

import copy
from functools import lru_cache

from app.services.geography.catalog import list_known_points

ATLAS_ERAS_VERSION = "2.0"

# Fontes gerais de referência cartográfica. São a base de orientação dos
# contornos esquemáticos e das identificações — não atestam cada vértice.
_PLEIADES = {"label": "Pleiades — gazetteer acadêmico de lugares antigos",
             "url": "https://pleiades.stoa.org/"}
_OPENBIBLE = {"label": "OpenBible.info — Bible Geocoding (identificações e coordenadas)",
              "url": "https://www.openbible.info/geo/"}
_BIBLE_MAP_ATLAS = {"label": "Bible Map Atlas — mapas e cidades por livro bíblico",
                    "url": "https://biblemapatlas.org/"}
_GETTY_TGN = {"label": "Getty Thesaurus of Geographic Names (TGN)",
              "url": "https://www.getty.edu/research/tools/vocabularies/tgn/"}
_ATLAS_ACADEMICOS = {"label": "Atlas bíblicos acadêmicos de referência (ex.: Carta Bible Atlas; ESV Bible Atlas) — contornos adaptados como esquemas, não copiados como fronteiras"}

# ---------------------------------------------------------------------------
# Polígonos esquemáticos reutilizáveis ([lat, lng], anel aberto).
# São "retângulos arredondados conceituais" da região: servem para o leitor
# situar povos/reinos uns em relação aos outros, não para medir território.
# ---------------------------------------------------------------------------
_POLY_CANAA = [[33.35, 35.55], [33.10, 36.05], [32.40, 35.95], [31.60, 35.75],
               [31.05, 35.35], [30.95, 34.95], [31.25, 34.35], [31.75, 34.25],
               [32.55, 34.90], [33.05, 35.10]]
_POLY_EGITO = [[31.60, 29.80], [31.50, 32.30], [30.60, 32.60], [29.90, 32.20],
               [28.80, 32.60], [27.50, 32.90], [26.00, 32.90], [25.80, 31.90],
               [27.50, 31.20], [29.50, 30.60], [30.90, 29.90]]
_POLY_SINAI = [[31.20, 32.60], [31.00, 34.30], [30.00, 34.90], [28.60, 34.60],
               [27.80, 33.80], [28.40, 32.90], [29.80, 32.50]]
_POLY_MESOPOTAMIA_SUL = [[31.80, 45.20], [32.20, 46.80], [31.30, 47.60],
                         [30.30, 47.80], [29.80, 46.90], [30.20, 45.60], [31.00, 45.00]]
_POLY_HARAN = [[37.60, 38.20], [37.70, 40.20], [36.90, 40.60], [36.20, 39.80],
               [36.00, 38.40], [36.70, 38.00]]
_POLY_TRANSJORDANIA = [[32.60, 35.60], [32.50, 36.30], [31.50, 36.40], [30.20, 36.10],
                       [29.40, 35.50], [29.60, 34.95], [30.80, 35.45], [31.70, 35.55]]
_POLY_FILISTEIA = [[32.10, 34.70], [31.90, 34.85], [31.45, 34.85], [31.20, 34.35],
                   [31.45, 34.20], [31.95, 34.55]]
_POLY_FENICIA = [[34.60, 35.70], [34.30, 36.00], [33.50, 35.75], [32.95, 35.35],
                 [33.05, 35.10], [33.80, 35.45], [34.40, 35.55]]
_POLY_ARAM_DAMASCO = [[34.20, 36.00], [34.30, 37.20], [33.60, 37.60], [32.90, 36.90],
                      [32.75, 36.00], [33.40, 35.80]]
_POLY_ISRAEL_NORTE = [[33.30, 35.55], [33.15, 35.95], [32.55, 35.85], [32.15, 35.70],
                      [31.95, 35.45], [31.95, 35.05], [32.35, 34.90], [32.95, 35.05]]
_POLY_JUDA = [[31.95, 35.45], [31.95, 35.05], [31.60, 34.90], [31.15, 34.85],
              [30.95, 35.15], [31.10, 35.55], [31.60, 35.65]]
_POLY_ASSIRIA = [[37.30, 42.00], [37.20, 44.00], [36.60, 44.80], [35.60, 44.20],
                 [35.20, 42.80], [35.90, 41.90], [36.80, 41.70]]
_POLY_BABILONIA = [[33.60, 43.60], [33.80, 45.20], [32.80, 46.20], [31.60, 46.40],
                   [30.80, 45.60], [31.20, 44.20], [32.40, 43.40]]
_POLY_PERSIA = [[35.60, 47.20], [35.80, 49.60], [34.20, 50.20], [32.20, 49.80],
                [30.90, 48.60], [31.40, 47.20], [33.20, 46.70]]
_POLY_YEHUD = [[32.05, 35.45], [32.00, 35.05], [31.55, 34.95], [31.25, 35.10],
               [31.35, 35.60], [31.80, 35.62]]
_POLY_SAMARIA = [[32.55, 35.60], [32.50, 35.15], [32.20, 34.95], [32.00, 35.15],
                 [32.05, 35.55], [32.35, 35.70]]
_POLY_SIRIA = [[37.20, 35.80], [37.40, 38.50], [36.40, 39.50], [35.00, 38.50],
               [34.00, 36.80], [33.30, 36.20], [33.80, 35.60], [35.50, 35.75],
               [36.70, 35.95]]
_POLY_GALILEIA = [[33.30, 35.55], [33.15, 35.90], [32.70, 35.75], [32.55, 35.35],
                  [32.75, 35.15], [33.05, 35.15]]
_POLY_DECAPOLE = [[32.90, 35.75], [32.85, 36.40], [32.10, 36.35], [31.85, 35.75],
                  [32.30, 35.60]]
_POLY_ASIA_MENOR = [[40.30, 26.20], [40.10, 28.50], [39.30, 30.00], [38.20, 30.20],
                    [37.20, 28.60], [36.80, 27.40], [37.60, 26.90], [39.00, 26.20]]
_POLY_MACEDONIA_GRECIA = [[41.40, 22.30], [41.20, 24.80], [40.60, 25.00], [39.50, 23.60],
                          [38.30, 23.90], [37.60, 22.60], [38.20, 21.70], [39.80, 21.90],
                          [40.90, 22.00]]
_POLY_ITALIA = [[42.60, 11.80], [42.30, 13.80], [41.30, 14.60], [40.60, 14.40],
                [40.90, 13.00], [41.70, 12.20]]
_POLY_CHIPRE = [[35.70, 32.30], [35.65, 33.90], [35.00, 34.00], [34.60, 33.20],
                [34.70, 32.30], [35.25, 32.15]]

_POLY_OCIDENTE_TARDIO = [[48.80,0.50],[48.20,6.50],[47.50,10.50],[45.80,13.50],
                         [43.50,12.50],[41.00,14.50],[39.50,16.50],[40.50,12.00],
                         [43.50,7.50],[43.20,3.00],[45.50,-1.50],[47.80,-2.00]]
_POLY_ORIENTE_TARDIO = [[42.50,26.00],[42.20,30.00],[41.50,35.00],[39.50,40.00],
                        [37.50,42.50],[35.00,42.00],[33.00,39.50],[31.00,36.50],
                        [31.30,32.50],[33.50,30.00],[36.50,28.00],[39.00,26.50],
                        [40.50,25.50]]
_POLY_AFRICA_NORTE = [[37.20,10.50],[36.80,6.00],[35.50,2.00],[34.50,0.00],
                      [32.00,2.00],[30.80,6.00],[30.80,12.00],[32.50,15.00],
                      [33.50,11.00]]
_POLY_ASIA_MENOR_TARDIA = [[42.20,26.50],[41.80,32.00],[40.50,36.50],[38.50,39.50],
                           [36.80,36.50],[36.50,30.50],[37.00,27.50],[39.50,26.20]]
_POLY_EGITO_TARDIO = [[31.60,29.80],[31.50,32.30],[30.60,32.60],[29.90,32.20],
                      [28.80,32.60],[26.00,32.90],[24.00,32.90],[24.50,31.50],
                      [27.50,30.80],[30.90,29.90]]
_POLY_GALIA = [[48.80,1.50],[48.20,6.00],[47.50,7.50],[45.50,6.80],[43.50,7.00],
               [43.20,3.00],[45.50,-1.00],[47.80,-1.50]]

_POLY_EUROPA_LATINA_MED = [[54.80,-3.00],[53.50,5.00],[54.50,14.00],[50.00,20.00],[46.50,16.00],[43.50,12.50],[40.00,16.00],[38.00,10.00],[43.50,3.00],[43.50,-2.00],[48.80,-2.00],[50.80,1.50]]
_POLY_BIZANCIO_MED = [[42.50,22.00],[42.20,28.00],[41.50,33.00],[39.50,38.00],[37.00,36.50],[36.50,30.00],[38.00,26.50],[39.50,23.00],[41.00,21.50]]
_POLY_ISLAMICO_MED = [[37.00,-6.00],[36.80,3.00],[33.50,10.00],[31.50,20.00],[31.50,32.50],[29.00,36.00],[24.00,39.50],[21.00,40.50],[24.00,44.00],[30.00,48.00],[35.00,44.00],[36.50,36.50],[34.00,36.00],[32.00,35.50],[31.00,30.00],[34.00,15.00],[36.50,2.00],[37.50,-3.00]]
_POLY_RUS_ESLAVO_MED = [[54.80,24.00],[55.00,32.00],[52.00,36.00],[49.50,33.00],[48.50,28.00],[49.00,22.00],[51.50,21.00]]
_POLY_IBERIA_MED = [[43.80,-9.00],[43.50,-2.00],[42.50,3.20],[39.50,0.30],[37.00,-2.00],[36.00,-5.50],[37.00,-9.00],[39.50,-9.50]]


_POLY_EUROPA_CATOLICA_REF = [[48.80,-2.00],[50.80,1.50],[51.50,5.00],[50.00,9.00],[48.00,14.00],[45.50,14.00],[43.50,12.50],[40.00,16.00],[38.00,10.00],[43.50,3.00],[43.50,-2.00],[37.00,-6.00],[37.00,-9.00],[43.80,-9.00],[46.50,-2.00]]
_POLY_EUROPA_LUTERANA_REF = [[54.80,8.00],[55.50,12.00],[54.50,18.00],[52.50,20.00],[50.50,15.00],[49.50,10.00],[50.50,7.00],[52.50,6.00]]
_POLY_EUROPA_REFORMADA_REF = [[47.80,5.50],[47.60,9.50],[46.20,10.50],[45.80,7.00],[46.40,5.80]]
_POLY_INGLATERRA_REF = [[55.80,-3.50],[54.80,-1.50],[51.30,1.40],[50.70,-1.80],[50.20,-4.50],[53.30,-4.60],[55.00,-5.50]]
_POLY_ORIENTE_ORTODOXO_REF = [[55.00,24.00],[56.00,32.00],[52.00,37.00],[48.50,35.00],[46.50,30.00],[47.50,24.00],[50.00,22.00]]
_POLY_AMERICAS_COLONIAIS = [[48.00,-68.00],[38.00,-75.00],[25.00,-80.00],[10.00,-72.00],[-5.00,-35.00],[-20.00,-40.00],[-34.00,-54.00],[-25.00,-66.00],[-5.00,-78.00],[12.00,-86.00],[28.00,-98.00],[42.00,-92.00]]
_POLY_AFRICA_CENTRO_OCIDENTAL = [[6.00,6.00],[2.00,12.00],[-4.00,14.00],[-12.00,14.00],[-17.00,12.00],[-10.00,8.00],[0.00,5.00]]
_POLY_ASIA_MISSOES = [[36.00,68.00],[30.00,82.00],[22.00,92.00],[12.00,80.00],[8.00,73.00],[20.00,65.00]]
_POLY_OTOMANO_REF = [[42.50,20.00],[42.20,28.00],[41.50,35.00],[37.00,36.50],[36.50,30.00],[38.00,26.50],[39.50,23.00],[41.00,20.50]]

_POLY_EUROPA_CONT = [[60.00,-5.00],[58.00,10.00],[59.00,24.00],[55.00,30.00],[48.00,28.00],[44.00,20.00],[40.00,18.00],[38.00,10.00],[43.00,3.00],[43.00,-2.00],[37.00,-6.00],[37.00,-9.00],[44.00,-9.00],[50.00,-2.00]]
_POLY_RUSSIA_CONT = [[60.00,30.00],[60.00,60.00],[58.00,90.00],[58.00,120.00],[50.00,140.00],[46.00,110.00],[48.00,70.00],[50.00,40.00],[56.00,32.00]]
_POLY_AMERICA_NORTE_CONT = [[52.00,-100.00],[48.00,-70.00],[40.00,-72.00],[30.00,-82.00],[26.00,-97.00],[33.00,-114.00],[42.00,-124.00],[49.00,-123.00]]
_POLY_AMERICA_LATINA_CONT = [[16.00,-92.00],[10.00,-75.00],[0.00,-50.00],[-10.00,-37.00],[-24.00,-44.00],[-35.00,-56.00],[-28.00,-68.00],[-8.00,-79.00],[8.00,-80.00]]
_POLY_AFRICA_CONT = [[33.00,10.00],[31.00,32.00],[16.00,38.00],[6.00,43.00],[-6.00,40.00],[-22.00,36.00],[-35.00,20.00],[-26.00,14.00],[-8.00,13.00],[5.00,5.00],[14.00,-17.00],[26.00,-14.00]]
_POLY_ASIA_CONT = [[45.00,55.00],[48.00,90.00],[42.00,122.00],[34.00,128.00],[24.00,116.00],[12.00,102.00],[8.00,78.00],[22.00,64.00],[32.00,52.00]]
_POLY_ORIENTE_MEDIO_CONT = [[39.00,26.00],[39.00,44.00],[32.00,48.00],[26.00,52.00],[16.00,44.00],[14.00,36.00],[28.00,34.00],[34.00,27.00]]

_POLY_EUROPA_MOD = [[55.00,-5.00],[54.00,8.00],[55.00,18.00],[52.00,24.00],[47.00,20.00],[44.00,14.00],[40.00,16.00],[38.00,10.00],[43.00,3.00],[43.00,-2.00],[37.00,-6.00],[37.00,-9.00],[44.00,-9.00],[48.00,-2.00]]
_POLY_AMERICA_NORTE_MOD = [[49.00,-95.00],[45.00,-75.00],[38.00,-76.00],[30.00,-82.00],[26.00,-97.00],[32.00,-110.00],[40.00,-122.00],[48.00,-123.00]]
_POLY_AMERICA_LATINA_MOD = [[12.00,-72.00],[0.00,-50.00],[-10.00,-37.00],[-23.00,-42.00],[-34.00,-54.00],[-25.00,-66.00],[-5.00,-78.00],[8.00,-77.00]]
_POLY_AFRICA_MOD = [[32.00,10.00],[30.00,32.00],[15.00,38.00],[5.00,42.00],[-5.00,39.00],[-20.00,35.00],[-34.00,20.00],[-25.00,15.00],[-10.00,13.00],[5.00,6.00],[15.00,-17.00],[25.00,-15.00]]
_POLY_ASIA_MOD = [[42.00,60.00],[45.00,90.00],[40.00,120.00],[32.00,122.00],[22.00,108.00],[10.00,100.00],[8.00,78.00],[20.00,66.00],[30.00,58.00]]


def _territory(name, kind, color, polygon, confidence, note):
    return {"name": name, "kind": kind, "color": color, "polygon": polygon,
            "confidence": confidence, "note": note}


def _city(place_id, role, note):
    return {"place_id": place_id, "role": role, "note": note}


def _unresolved(name, role, note):
    return {"name": name, "status": "unresolved", "role": role, "note": note}


def _route(name, place_ids, note, confidence="approximate", *, route_id=None,
           short_label=None, timeline_event_id=None, timeline_event_ids=None,
           stop_references=None):
    """Rota narrativa. ``timeline_event_ids`` liga a rota aos eventos que já
    existem na linha do tempo (``timeline_data.EVENTS``) — título, data,
    descrição e referências vêm de lá, sem duplicar conteúdo aqui. Uma rota
    pode servir a mais de um evento (ex.: o evento específico e o
    guarda-chuva do período) e um evento pode reunir várias rotas (ex.:
    conquista de Canaã = campanhas centro/norte/sul), que o frontend abre
    como conjunto de abas, sem esconder nenhuma. ``stop_references`` é só a
    ligação parada -> referência, na mesma ordem de ``place_ids``; o texto
    do que acontece em cada lugar continua sendo a nota da cidade nesta
    época."""
    event_ids = list(timeline_event_ids or [])
    if timeline_event_id and timeline_event_id not in event_ids:
        event_ids.insert(0, timeline_event_id)
    return {"name": name, "place_ids": place_ids, "note": note,
            "confidence": confidence, "id": route_id,
            "short_label": short_label,
            "timeline_event_ids": event_ids,
            "stop_references": stop_references or []}


_SCHEMATIC = "Contorno esquemático e aproximado da região; não é fronteira levantada nem limite administrativo."

# ---------------------------------------------------------------------------
# Dados editoriais. ``cities``/``routes`` referenciam o catálogo por id;
# coordenadas só aparecem na resolução (ver ``get_atlas_era``).
# ---------------------------------------------------------------------------
_ERAS = [
    {
        "id": "patriarcas",
        "timeline_era_id": "patriarcas",
        "title": "Patriarcas",
        "period_label": "Gênesis 12–50; cronologia absoluta discutida",
        "summary": "O cenário das narrativas de Abraão, Isaque, Jacó e José: da Mesopotâmia e de Harã "
                   "à serra central de Canaã, ao Neguebe e ao delta do Egito. Não há um Estado "
                   "israelita neste mapa — há cidades-estado cananeias, povos vizinhos e a família "
                   "patriarcal em deslocamento.",
        "uncertainty_note": "A datação absoluta do período patriarcal é debatida e várias "
                            "identificações de lugares são propostas acadêmicas, não consensos. "
                            "Os contornos indicam regiões de referência, não territórios de um povo único.",
        "sources": [_ATLAS_ACADEMICOS, _PLEIADES, _OPENBIBLE],
        "territories": [
            _territory("Canaã (cidades-estado)", "regiao", "#b08968", _POLY_CANAA, "disputed",
                       _SCHEMATIC + " Canaã não era um reino unificado: o contorno reúne a região das "
                       "cidades-estado cananeias citadas em Gênesis."),
            _territory("Egito (delta e vale do Nilo)", "reino", "#588157", _POLY_EGITO, "approximate",
                       _SCHEMATIC + " Representa a área nuclear do Egito faraônico, destino de Abraão "
                       "e depois da família de Jacó."),
            _territory("Mesopotâmia meridional", "regiao", "#7f5539", _POLY_MESOPOTAMIA_SUL, "approximate",
                       _SCHEMATIC + " Região de Ur dos caldeus, ponto de partida da narrativa de Abraão."),
            _territory("Região de Harã (Arã do norte)", "regiao", "#9c6644", _POLY_HARAN, "approximate",
                       _SCHEMATIC + " Região de Harã, escala da família de Terá e destino de Jacó."),
        ],
        "cities": [
            _city("ur-of-chaldeans", "origem", "Ponto de partida da família de Abraão (Gn 11:31)."),
            _city("haran", "escala", "Escala da migração e terra da família de Rebeca e Raquel."),
            _city("shechem", "acampamento", "Primeiro acampamento de Abraão em Canaã (Gn 12:6–7)."),
            _city("bethel", "acampamento", "Altar de Abraão e sonho de Jacó (Gn 12:8; 28). Identificação debatida."),
            _city("hebron", "residência", "Residência de Abraão e sepultura dos patriarcas (Gn 23)."),
            _city("beersheba", "residência", "Poços de Abraão e Isaque no Neguebe (Gn 21; 26)."),
            _city("gerar", "residência", "Terra de Abimeleque, ligada a Abraão e Isaque. Identificação proposta."),
            _city("dothan", "episódio", "Onde José é vendido pelos irmãos (Gn 37)."),
            _city("mahanaim", "episódio", "Retorno de Jacó e encontro com Esaú (Gn 32). Identificação debatida."),
            _city("egypt-delta", "destino", "Destino da família de Jacó (Gn 46); marcador regional, sem cidade exata."),
            _city("penuel", "episódio", "Luta de Jacó junto ao Jaboque (Gn 32). Identificação debatida."),
            _city("negev", "região", "Região do sul percorrida por Abraão e Isaque (Gn 12–13; 20). Marcador regional."),
            _unresolved("Mamre / carvalhos de Mamre", "residência",
                        "Associado a Hebrom, mas sem entrada própria verificada no catálogo; sem pino inventado."),
        ],
        "routes": [
            _route("Jornada de Abraão (ordem do relato)",
                   ["ur-of-chaldeans", "haran", "shechem", "bethel", "hebron", "beersheba"],
                   "Linha esquemática na ordem de Gênesis 11–22; não reconstrói estradas nem o "
                   "traçado real da migração.", "disputed"),
            _route("Jacó: de Berseba a Harã e de volta (esquemático)",
                   ["beersheba", "bethel", "shechem", "dothan", "mahanaim"],
                   "Sequência narrativa simplificada de Gênesis 28–33; paradas intermediárias omitidas.",
                   "disputed"),
            _route("Abraão desce ao Egito (ordem do relato, esquemático)",
                   ["shechem", "negev", "egypt-delta"],
                   "Gênesis 12:6–20: de Siquém pelo Neguebe ao Egito; o destino é marcador regional, "
                   "sem cidade exata.", "disputed"),
            _route("José e a família de Jacó rumo ao Egito (esquemático)",
                   ["hebron", "dothan", "egypt-delta"],
                   "Gênesis 37 e 46: José vendido em Dotã e, depois, a descida da família de Jacó. "
                   "Não reconstrói o caminho das caravanas.", "disputed"),
        ],
    },
    {
        "id": "exodo-conquista",
        "timeline_era_id": "exodo",
        "title": "Êxodo, deserto e conquista",
        "period_label": "Da permanência no Egito à entrada em Canaã; data absoluta debatida",
        "summary": "A saída do Egito, a jornada pelo deserto e a entrada em Canaã segundo Êxodo–Josué. "
                   "O mapa mostra as grandes regiões do relato — Egito, Sinai/deserto, Transjordânia "
                   "e Canaã — sem fixar o traçado da jornada.",
        "uncertainty_note": "A correlação com a cronologia egípcia (século XV ou XIII a.C.), a "
                            "localização do Sinai e das estações do deserto e a extensão histórica da "
                            "conquista são debatidas. Rotas aqui são ordem narrativa, não itinerário levantado.",
        "sources": [_ATLAS_ACADEMICOS, _PLEIADES, _OPENBIBLE],
        "territories": [
            _territory("Egito faraônico", "reino", "#588157", _POLY_EGITO, "approximate",
                       _SCHEMATIC + " Área nuclear do Egito; a região de Gósen ficava no delta oriental."),
            _territory("Sinai e deserto do sul", "regiao", "#dda15e", _POLY_SINAI, "disputed",
                       _SCHEMATIC + " Região ampla do deserto da jornada; a localização do monte Sinai "
                       "não é consensual e não ganha pino neste atlas."),
            _territory("Canaã", "regiao", "#b08968", _POLY_CANAA, "approximate",
                       _SCHEMATIC + " Terra da entrada narrada em Josué, ainda com cidades cananeias."),
            _territory("Transjordânia (Amom, Moabe, Edom)", "povo", "#bc6c25", _POLY_TRANSJORDANIA, "approximate",
                       _SCHEMATIC + " Povos a leste do Jordão contornados ou enfrentados na jornada (Nm 20–21)."),
        ],
        "cities": [
            _city("pi-ramesses", "partida", "Cidade-armazém e ponto de partida do êxodo (Êx 1:11; 12:37)."),
            _city("kadesh-barnea", "acampamento", "Base no deserto e episódio dos espias (Nm 13–14). Identificação proposta."),
            _city("plains-of-moab", "acampamento", "Acampamento final antes da travessia (Nm 33:48–50). Marcador regional."),
            _city("mount-nebo", "episódio", "Monte de onde Moisés vê a terra (Dt 34). Tradição local antiga."),
            _city("jordan-jericho", "travessia", "Trecho do Jordão diante de Jericó (Js 3–4). Marcador regional."),
            _city("jericho", "conquista", "Primeira cidade da narrativa da conquista (Js 6)."),
            _city("gibeon", "aliança", "Cidade que faz aliança com Josué (Js 9–10)."),
            _city("hazor", "conquista", "Grande centro cananeu do norte (Js 11)."),
            _city("lachish", "conquista", "Cidade da Sefelá na campanha do sul (Js 10)."),
            _city("debir", "conquista", "Quiriate-Sefer, na região montanhosa do sul (Js 10; 15). Identificação debatida."),
            _city("ezion-geber", "estação", "Estação citada em Nm 33:35–36 e Dt 2:8, junto ao golfo de Aqaba. Identificação debatida."),
            _city("shittim-region", "acampamento", "Sitim, último acampamento antes da travessia (Nm 25; Js 3:1). Região das propostas, sem sítio confirmado."),
            _city("shechem", "conquista", "Cerimônia entre Ebal e Gerizim e assembleia de Josué 24."),
            _city("bethel", "conquista", "Cidade da campanha central (Js 8:17; 12:16). Identificação debatida."),
            _city("hebron", "conquista", "Cidade da campanha do sul e herança de Calebe (Js 10; 14)."),
            _city("megiddo", "conquista", "Rei derrotado na lista de Josué 12, no vale de Jezreel."),
            _city("taanach", "conquista", "Cidade do vale de Jezreel na lista de Josué 12:21."),
            _city("gezer", "conquista", "Cidade da Sefelá citada em Josué 10:33 e 12:12."),
            _city("azekah", "conquista", "Referência da perseguição de Josué 10:10–11."),
            _city("keilah", "conquista", "Cidade da Sefelá na lista de Josué 15:44."),
            _city("dan", "conquista", "Laís/Dã, limite norte nas listas de Josué 19 e Juízes 18."),
            _unresolved("Ai", "conquista",
                        "Cidade de Josué 7–8 sem identificação consensual (et-Tell e outras propostas); sem pino inventado."),
            _unresolved("Sucote, Etã e Pi-Hairote / Baal-Zefom", "estações",
                        "Primeiras estações da saída (Êx 12:37; 13:20; 14:2; Nm 33) sem identificação consensual; aparecem sem coordenada."),
            _unresolved("Mara, Elim e Refidim", "estações",
                        "Estações do deserto (Êx 15–17) sem localização consensual; sem pino inventado."),
            _unresolved("Monte Sinai / Horebe", "aliança",
                        "Sem identificação consensual; por isso aparece sem coordenada, não como pino."),
            _unresolved("Gósen (região)", "residência",
                        "Região do delta oriental sem limites verificados no catálogo; sem contorno inventado."),
        ],
        "routes": [
            _route("Do Egito a Jericó (ordem do relato, esquemático)",
                   ["pi-ramesses", "kadesh-barnea", "plains-of-moab", "jordan-jericho", "jericho"],
                   "Liga apenas marcos nomeados do relato; o traçado real, as estações de Números 33 "
                   "e a localização do Sinai permanecem debatidos.", "disputed"),
            _route("Hipótese discutida: rota do norte (caminho dos filisteus), evitada",
                   ["pi-ramesses", "gaza", "gezer"],
                   "Hipótese, não traçado afirmado: Êxodo 13:17 diz que o caminho costeiro pela terra "
                   "dos filisteus (a Via Maris) foi evitado. A linha mostra o eixo que o relato diz "
                   "não ter sido tomado.", "disputed"),
            _route("Hipótese discutida: rota central pelo Sinai",
                   ["pi-ramesses", "kadesh-barnea", "plains-of-moab"],
                   "Hipótese acadêmica entre outras: travessia pelo interior do Sinai em direção a "
                   "Cades-Barneia. As estações intermediárias e o monte Sinai não têm localização "
                   "consensual e não ganham pino.", "disputed"),
            _route("Hipótese discutida: rota do sul (golfo de Aqaba)",
                   ["pi-ramesses", "ezion-geber", "kadesh-barnea", "plains-of-moab"],
                   "Hipótese acadêmica entre outras: descida pelo sul da península até a região de "
                   "Eziom-Geber (Nm 33:35) e subida a Cades. A identificação de Eziom-Geber é "
                   "debatida e o Sinai não é fixado nesta rota.", "disputed"),
            _route("Campanha de Josué no centro (esquemático)",
                   ["jericho", "gibeon", "bethel", "shechem"],
                   "Ordem simplificada de Josué 6–9 e 24; Ai, entre Jericó e Betel no relato, fica "
                   "sem pino por falta de identificação consensual.", "approximate"),
            _route("Campanha de Josué no norte (esquemático)",
                   ["shechem", "taanach", "megiddo", "hazor", "dan"],
                   "Marcos da campanha do norte e das listas de Josué 11–12 e 19; não é reconstrução "
                   "de marcha militar.", "approximate"),
            _route("Campanhas de Josué no sul (esquemático)",
                   ["jericho", "gibeon", "azekah", "lachish", "debir", "hebron"],
                   "Ordem simplificada de Josué 9–10 e 15; não é reconstrução de marcha militar.", "approximate"),
        ],
    },
    {
        "id": "juizes",
        "timeline_era_id": "juizes",
        "title": "Juízes e tribos",
        "period_label": "c. 1200–1050 a.C.; datas aproximadas e ciclos sobrepostos",
        "summary": "Israel como conjunto de tribos sem rei, cercado por filisteus na costa, cananeus "
                   "no norte e povos da Transjordânia. Os ciclos dos juízes são regionais: Débora no "
                   "norte, Gideão em Jezreel e Gileade, Sansão na fronteira filisteia, Samuel no centro.",
        "uncertainty_note": "Os períodos dos juízes podem se sobrepor e as fronteiras tribais de "
                            "Josué 13–19 são descrições ideais/reivindicadas, não limites administrados. "
                            "Por isso o atlas mostra regiões de atuação, não um mapa tribal fechado.",
        "sources": [_ATLAS_ACADEMICOS, _PLEIADES, _OPENBIBLE],
        "territories": [
            _territory("Território tribal israelita (região de atuação)", "povo", "#606c38", _POLY_CANAA, "disputed",
                       _SCHEMATIC + " Área geral das tribos segundo Juízes; enclaves cananeus e "
                       "filisteus persistiam dentro dela."),
            _territory("Filisteia (costa)", "povo", "#9d0208", _POLY_FILISTEIA, "approximate",
                       _SCHEMATIC + " Planície costeira das cidades filisteias; só Gaza e Gate estão no catálogo."),
            _territory("Gileade e Transjordânia", "regiao", "#bc6c25", _POLY_TRANSJORDANIA, "approximate",
                       _SCHEMATIC + " Região de Jefté e das tribos a leste do Jordão; limites variaram."),
        ],
        "cities": [
            _city("shiloh", "santuário", "Centro cultual do período (Js 18; 1Sm 1–4)."),
            _city("mizpah-benjamin", "assembleia", "Assembleias tribais (Jz 20–21; 1Sm 7). Identificação debatida."),
            _city("gibeah-saul", "episódio", "Cidade do episódio de Juízes 19–20. Identificação debatida."),
            _city("zorah", "origem", "Cidade de Sansão (Jz 13)."),
            _city("eshtaol", "episódio", "Ligada a Sansão e à migração danita (Jz 13; 18). Identificação debatida."),
            _city("beth-shemesh", "fronteira", "Cidade da fronteira com a Filisteia (1Sm 6)."),
            _city("mount-tabor", "batalha", "Reunião das forças de Débora e Baraque (Jz 4)."),
            _city("megiddo", "batalha", "Referência regional da batalha de Juízes 4–5."),
            _city("jezreel", "batalha", "Vale e cidade ligados a Gideão (Jz 6–7)."),
            _city("harod-spring", "acampamento", "Fonte de Harode, seleção dos trezentos (Jz 7). Identificação debatida."),
            _city("gilead-region", "região", "Região de Jefté (Jz 11). Marcador regional simbólico."),
            _city("jabesh-gilead", "episódio", "Cidade de Gileade em Juízes 21 e 1 Samuel 11. Identificação debatida."),
            _city("dan", "migração", "Destino da migração danita, antiga Laís (Jz 18)."),
            _city("taanach", "batalha", "Junto às águas de Megido no cântico de Débora (Jz 5:19)."),
            _city("ramah-benjamin", "residência", "Casa de Samuel e circuito de julgamento (1Sm 7:16–17)."),
            _city("penuel", "episódio", "Cidade transjordânica da campanha de Gideão (Jz 8). Identificação debatida."),
            _city("gaza", "cidade filisteia", "Cidade filisteia do fim da história de Sansão (Jz 16)."),
            _city("gath", "cidade filisteia", "Uma das cidades da pentápole filisteia (1Sm 5–6)."),
            _unresolved("Gilgal", "acampamento",
                        "Acampamento e centro cultual (Js 4–5; 1Sm 7; 10–11) sem sítio consensual no catálogo; sem pino inventado."),
            _unresolved("Mispa de Gileade", "episódio",
                        "Cidade de Jefté sem localização consensual; não confundir com Mispa de Benjamim."),
        ],
        "routes": [
            _route("Sansão na fronteira filisteia (esquemático)",
                   ["zorah", "eshtaol", "beth-shemesh", "gaza"],
                   "Ordem simplificada de Juízes 13–16 na região de Zorá/Estaol.", "approximate"),
            _route("Débora, Baraque e Gideão no norte (esquemático)",
                   ["mount-tabor", "jezreel", "harod-spring"],
                   "Marcos regionais de Juízes 4–7; não é um único itinerário histórico.", "approximate"),
            _route("Gideão na Transjordânia (esquemático)",
                   ["harod-spring", "penuel", "mahanaim"],
                   "Perseguição aos midianitas em Juízes 7–8; identificações transjordânicas debatidas.",
                   "disputed"),
            _route("Migração da tribo de Dã (esquemático)",
                   ["zorah", "eshtaol", "dan"],
                   "De Zorá/Estaol à conquista de Laís, renomeada Dã (Jz 18).", "approximate"),
            _route("Circuito de Samuel (esquemático)",
                   ["ramah-benjamin", "bethel", "mizpah-benjamin", "ramah-benjamin"],
                   "Circuito anual de julgamento de 1 Samuel 7:16–17; Gilgal, citado no circuito, "
                   "fica sem pino por falta de sítio consensual.", "approximate"),
        ],
    },
    {
        "id": "monarquia-unida",
        "timeline_era_id": "juizes",
        "title": "Monarquia unida (Saul, Davi e Salomão)",
        "period_label": "c. 1050–931 a.C.; cronologia aproximada e extensão debatida",
        "summary": "A transição das tribos para a monarquia: Saul em Gibeá, Davi de Hebrom a "
                   "Jerusalém e o reino de Salomão. O contorno maior indica a esfera descrita nos "
                   "textos (de Dã a Berseba, com tributários), não administração direta comprovada.",
        "uncertainty_note": "A extensão territorial e a centralização da monarquia unida são temas "
                            "debatidos na arqueologia. O polígono do reino é deliberadamente marcado "
                            "como disputado e representa a descrição bíblica, não um fato cartográfico fechado.",
        "sources": [_ATLAS_ACADEMICOS, _PLEIADES, _OPENBIBLE],
        "territories": [
            _territory("Reino unido (esfera descrita nos textos)", "reino", "#606c38", _POLY_CANAA, "disputed",
                       _SCHEMATIC + " Esfera de Dã a Berseba segundo 1–2 Samuel e 1 Reis; a extensão "
                       "real e o grau de controle são debatidos."),
            _territory("Filisteia", "povo", "#9d0208", _POLY_FILISTEIA, "approximate",
                       _SCHEMATIC + " Adversário costeiro de Saul e Davi."),
            _territory("Aram-Damasco", "reino", "#7f5539", _POLY_ARAM_DAMASCO, "approximate",
                       _SCHEMATIC + " Reino arameu ao norte, em conflito e tributo nos relatos de Davi."),
            _territory("Amom, Moabe e Edom", "povo", "#bc6c25", _POLY_TRANSJORDANIA, "approximate",
                       _SCHEMATIC + " Povos da Transjordânia em guerra/tributo nos relatos da monarquia."),
        ],
        "cities": [
            _city("gibeah-saul", "capital", "Base de Saul (1Sm 10–15). Identificação debatida."),
            _city("bethlehem", "origem", "Cidade de Davi (1Sm 16)."),
            _city("hebron", "capital", "Primeira capital de Davi sobre Judá (2Sm 2; 5)."),
            _city("jerusalem", "capital", "Capital de Davi e Salomão e sede do templo (2Sm 5; 1Rs 6)."),
            _city("en-gedi", "refúgio", "Refúgio de Davi diante de Saul (1Sm 24)."),
            _city("azekah", "batalha", "Cenário regional do confronto com Golias (1Sm 17)."),
            _city("socoh-shefelah", "batalha", "Outra referência do vale de Elá (1Sm 17). Identificação debatida."),
            _city("gath", "cidade filisteia", "Cidade de Golias e refúgio de Davi (1Sm 17; 27)."),
            _city("rabbah", "capital estrangeira", "Capital amonita tomada por Davi (2Sm 12)."),
            _city("damascus", "capital estrangeira", "Centro arameu das campanhas de Davi (2Sm 8)."),
            _city("hamath", "fronteira norte", "Reino do norte em relação diplomática (2Sm 8; 1Rs 8)."),
            _city("ezion-geber", "porto", "Porto das expedições de Salomão (1Rs 9). Identificação debatida."),
            _city("gaza", "limite", "Referência ao limite ocidental da esfera salomônica (1Rs 4:24)."),
            _city("tiphsah", "limite", "Limite setentrional/oriental descrito em 1 Reis 4:24. Identificação debatida."),
            _city("gezer", "fortificação", "Cidade fortificada nas obras de Salomão (1Rs 9:15–17)."),
            _city("megiddo", "fortificação", "Cidade fortificada nas obras de Salomão (1Rs 9:15)."),
            _city("hazor", "fortificação", "Cidade fortificada nas obras de Salomão (1Rs 9:15)."),
            _city("dan", "limite norte", "Limite norte da expressão 'de Dã a Berseba'."),
            _city("beersheba", "limite sul", "Limite sul da expressão 'de Dã a Berseba'."),
            _city("joppa", "porto", "Porto de chegada da madeira do Líbano (2Cr 2:16)."),
            _city("tyre", "aliado comercial", "Reino de Hirão, parceiro de Davi e Salomão (2Sm 5; 1Rs 5)."),
            _unresolved("Ziclague", "refúgio",
                        "Cidade dada a Davi pelos filisteus (1Sm 27), sem identificação consensual no catálogo."),
        ],
        "routes": [
            _route("De Dã a Berseba (eixo do reino, esquemático)",
                   ["dan", "megiddo", "gezer", "jerusalem", "hebron", "beersheba"],
                   "Eixo norte–sul da expressão bíblica; não é uma estrada reconstruída.", "approximate"),
            _route("Campanhas de Davi ao norte (esquemático)",
                   ["jerusalem", "rabbah", "damascus", "hamath"],
                   "Marcos de 2 Samuel 8–12 em ordem narrativa simplificada.", "disputed"),
            _route("Obras de Salomão: cidades fortificadas (esquemático)",
                   ["jerusalem", "gezer", "megiddo", "hazor"],
                   "Cidades de 1 Reis 9:15; a datação das construções escavadas é debatida e a linha "
                   "não é estrada reconstruída.", "approximate"),
            _route("Expedições marítimas de Salomão (origem–porto, esquemático)",
                   ["jerusalem", "beersheba", "ezion-geber"],
                   "1 Reis 9:26–28 situa a frota em Eziom-Geber, junto a Elate; a identificação do "
                   "porto é debatida e o caminho pelo deserto não é reconstruído.", "disputed"),
        ],
    },
    {
        "id": "reinos-divididos",
        "timeline_era_id": "reinos",
        "title": "Reinos divididos: Israel e Judá",
        "period_label": "c. 931–722 a.C. (queda de Samaria); Judá segue até 586 a.C.",
        "summary": "Após a morte de Salomão, o reino se divide: Israel ao norte, com capital final em "
                   "Samaria, e Judá ao sul, com Jerusalém. Aram-Damasco pressiona o norte e a Assíria "
                   "cresce como potência que porá fim ao reino do Norte.",
        "uncertainty_note": "Fronteiras entre os dois reinos oscilaram com guerras e alianças; os "
                            "contornos mostram a situação geral do período, não um ano específico. "
                            "Datas de reinados têm variações de um a dois anos entre cronologias.",
        "sources": [_ATLAS_ACADEMICOS, _PLEIADES, _OPENBIBLE],
        "territories": [
            _territory("Reino de Israel (Norte)", "reino", "#386641", _POLY_ISRAEL_NORTE, "approximate",
                       _SCHEMATIC + " Território geral do reino do Norte até a queda de Samaria (722 a.C.)."),
            _territory("Reino de Judá (Sul)", "reino", "#6a994e", _POLY_JUDA, "approximate",
                       _SCHEMATIC + " Território geral de Judá; a Sefelá e o Neguebe mudaram de mãos."),
            _territory("Aram-Damasco", "reino", "#7f5539", _POLY_ARAM_DAMASCO, "approximate",
                       _SCHEMATIC + " Principal rival regional de Israel no século IX a.C."),
            _territory("Império assírio (núcleo)", "reino", "#9d0208", _POLY_ASSIRIA, "approximate",
                       _SCHEMATIC + " Núcleo assírio em torno de Nínive; a expansão para o Levante foi gradual."),
            _territory("Fenícia", "povo", "#457b9d", _POLY_FENICIA, "approximate",
                       _SCHEMATIC + " Cidades costeiras fenícias (Tiro, Sidom), ligadas à casa de Acabe."),
        ],
        "cities": [
            _city("shechem", "capital inicial", "Primeira capital de Jeroboão (1Rs 12)."),
            _city("tirzah", "capital", "Capital do Norte antes de Samaria (1Rs 14–16). Identificação aproximada."),
            _city("samaria", "capital", "Capital fundada por Onri (1Rs 16)."),
            _city("dan", "santuário", "Santuário do norte de Jeroboão (1Rs 12)."),
            _city("bethel", "santuário", "Santuário do sul do reino do Norte (1Rs 12). Identificação debatida."),
            _city("jezreel", "residência real", "Residência de Acabe e Jezabel (1Rs 21)."),
            _city("mount-carmel", "episódio", "Confronto de Elias com os profetas de Baal (1Rs 18). Marcador regional."),
            _city("zarephath", "episódio", "Viúva de Sarepta, na Fenícia (1Rs 17)."),
            _city("jerusalem", "capital", "Capital de Judá e sede do templo."),
            _city("lachish", "fortaleza", "Cidade fortificada de Judá na Sefelá."),
            _city("beersheba", "limite sul", "Limite meridional tradicional de Judá."),
            _city("damascus", "capital estrangeira", "Capital de Aram-Damasco."),
            _city("nineveh", "capital estrangeira", "Capital assíria; cenário do livro de Jonas."),
            _city("gezer", "fronteira", "Cidade da Sefelá entre Judá e a costa."),
            _city("megiddo", "cidade do Norte", "Centro do vale de Jezreel, no reino do Norte."),
            _city("taanach", "cidade do Norte", "Cidade do vale de Jezreel (cf. 1Rs 4:12)."),
            _city("tyre", "capital fenícia", "Terra de Jezabel e parceira comercial (1Rs 16:31)."),
            _city("sidon", "capital fenícia", "Cidade fenícia ligada à casa de Acabe."),
            _city("gaza", "cidade filisteia", "Costa filisteia sob pressão dos dois reinos."),
            _city("gath", "cidade filisteia", "Cidade filisteia das guerras de Judá (2Cr 26)."),
            _city("rabbah", "capital estrangeira", "Capital amonita, a leste do Jordão."),
            _city("hamath", "fronteira norte", "Reino do norte nas campanhas de Jeroboão II (2Rs 14:25)."),
            _city("hebron", "cidade de Judá", "Cidade antiga da serra de Judá."),
        ],
        "routes": [
            _route("Eixo do reino do Norte (esquemático)",
                   ["dan", "hazor", "megiddo", "samaria", "bethel"],
                   "Linha norte–sul pelos centros do reino de Israel; não é estrada reconstruída.",
                   "approximate"),
            _route("Judá: de Jerusalém ao sul (esquemático)",
                   ["jerusalem", "lachish", "beersheba"],
                   "Marcos do reino de Judá em direção ao Neguebe.", "approximate"),
            _route("Elias: do Carmelo ao deserto (esquemático)",
                   ["mount-carmel", "jezreel", "beersheba"],
                   "1 Reis 18–19: do confronto no Carmelo à fuga para Berseba; o Horebe, destino "
                   "final do relato, não tem localização consensual e fica sem pino.", "approximate"),
            _route("Expansão assíria até Samaria (origem–destino, esquemático)",
                   ["nineveh", "damascus", "samaria"],
                   "Eixo da conquista assíria que encerra o reino do Norte (2Rs 17); não reconstrói "
                   "campanhas nem o caminho dos deportados.", "approximate"),
        ],
    },
    {
        "id": "exilio",
        "timeline_era_id": "reinos",
        "title": "Queda de Judá e exílio babilônico",
        "period_label": "586–539 a.C. (do cerco de Jerusalém à queda da Babilônia)",
        "summary": "Judá cai diante da Babilônia: Jerusalém e o templo são destruídos, parte da "
                   "população é deportada e outra parte foge para o Egito. O mapa liga a terra "
                   "devastada aos dois destinos do exílio narrados em 2 Reis e Jeremias.",
        "uncertainty_note": "O tamanho das deportações e a situação de quem permaneceu em Judá são "
                            "debatidos; o traçado das marchas de deportados não é conhecido. As rotas "
                            "ligam origem e destino como esquema narrativo.",
        "sources": [_ATLAS_ACADEMICOS, _PLEIADES, _OPENBIBLE],
        "territories": [
            _territory("Império neobabilônico (núcleo)", "reino", "#9d0208", _POLY_BABILONIA, "approximate",
                       _SCHEMATIC + " Núcleo do império em torno da Babilônia; o domínio ia muito além."),
            _territory("Judá sob domínio babilônico", "provincia", "#6a994e", _POLY_JUDA, "approximate",
                       _SCHEMATIC + " Judá após 586 a.C., governado a partir de Mispa por um tempo (Jr 40)."),
            _territory("Egito (refúgio)", "reino", "#588157", _POLY_EGITO, "approximate",
                       _SCHEMATIC + " Destino dos que fugiram após o assassinato de Gedalias (Jr 41–43)."),
        ],
        "cities": [
            _city("jerusalem", "destruição", "Cidade e templo destruídos em 586 a.C. (2Rs 25)."),
            _city("lachish", "cerco", "Uma das últimas fortalezas de Judá (Jr 34:7)."),
            _city("mizpah-benjamin", "sede do governador", "Sede de Gedalias após a queda (Jr 40). Identificação debatida."),
            _city("babylon", "exílio", "Capital do império e destino dos deportados (2Rs 25; Ez 1)."),
            _city("nineveh", "contexto", "Antiga capital assíria, já caída; contexto da transição de impérios."),
            _city("egypt-delta", "refúgio", "Região de destino dos fugitivos (Jr 43). Marcador regional."),
            _city("tyre", "cerco", "Tiro sitiada por Nabucodonosor (Ez 26–28)."),
            _city("sidon", "contexto", "Cidade fenícia sob pressão babilônica (Jr 27)."),
            _city("azekah", "cerco", "Com Laquis, uma das últimas cidades fortificadas de Judá (Jr 34:7)."),
            _city("gaza", "contexto", "Cidade costeira nas profecias contra as nações (Jr 47)."),
            _city("rabbah", "contexto", "Capital amonita nas profecias de Jeremias 49."),
            _city("damascus", "contexto", "Cidade arameia sob domínio babilônico (Jr 49:23–27)."),
            _city("hamath", "contexto", "Região de Ribla, quartel de Nabucodonosor (2Rs 25:6, 20–21); Ribla em si fica sem pino."),
            _city("bethlehem", "fuga", "Arredores de onde parte a fuga para o Egito (Jr 41:17)."),
            _unresolved("Ribla", "quartel babilônico",
                        "Quartel de Nabucodonosor e local do julgamento de Zedequias (2Rs 25), sem entrada verificada no catálogo."),
            _unresolved("Tel-Abib, junto ao rio Quebar", "exílio",
                        "Assentamento dos deportados onde Ezequiel profetiza (Ez 1; 3:15), sem localização verificada no catálogo."),
            _unresolved("Tafnes (Egito)", "refúgio",
                        "Cidade do delta onde Jeremias é levado (Jr 43), sem entrada verificada no catálogo."),
        ],
        "routes": [
            _route("Deportação para a Babilônia (origem–destino, esquemático)",
                   ["jerusalem", "babylon"],
                   "Liga origem e destino dos deportados; o caminho real das marchas é desconhecido.",
                   "disputed"),
            _route("Fuga para o Egito (esquemático)",
                   ["mizpah-benjamin", "bethlehem", "egypt-delta"],
                   "Sequência simplificada de Jeremias 41–43; Tafnes, destino nomeado no delta, "
                   "fica sem pino.", "approximate"),
            _route("Campanhas babilônicas no Levante (esquemático)",
                   ["babylon", "damascus", "tyre"],
                   "Eixo das campanhas de Nabucodonosor contra Judá e Tiro (2Rs 24–25; Ez 26); "
                   "não reconstrói marchas nem cercos.", "approximate"),
        ],
    },
    {
        "id": "persa",
        "timeline_era_id": "persa",
        "title": "Período persa e retorno",
        "period_label": "539–332 a.C.",
        "summary": "Com a queda da Babilônia, Judá vira a província persa de Yehud e grupos de "
                   "exilados retornam para reconstruir o templo e Jerusalém (Esdras–Neemias). "
                   "Susã e Ecbatana mostram a escala do império que autorizava — e limitava — esse retorno.",
        "uncertainty_note": "O tamanho dos retornos, a extensão exata de Yehud e a cronologia de "
                            "Esdras e Neemias são debatidos. Yehud era bem menor que o antigo reino de Judá.",
        "sources": [_ATLAS_ACADEMICOS, _PLEIADES, _GETTY_TGN],
        "territories": [
            _territory("Império persa (núcleo iraniano)", "reino", "#7f5539", _POLY_PERSIA, "approximate",
                       _SCHEMATIC + " Núcleo do império aquemênida; suas satrapias iam do Egito ao Indo."),
            _territory("Província de Yehud", "provincia", "#6a994e", _POLY_YEHUD, "approximate",
                       _SCHEMATIC + " Pequena província em torno de Jerusalém no período persa."),
            _territory("Samaria (província vizinha)", "provincia", "#386641", _POLY_SAMARIA, "approximate",
                       _SCHEMATIC + " Província ao norte, em tensão com Yehud (Ed 4; Ne 4)."),
            _territory("Babilônia (satrapia e diáspora)", "provincia", "#9d0208", _POLY_BABILONIA, "approximate",
                       _SCHEMATIC + " Comunidades judaicas que permaneceram na Babilônia após o retorno."),
            _territory("Egito persa (satrapia)", "provincia", "#588157", _POLY_EGITO, "approximate",
                       _SCHEMATIC + " Egito sob domínio persa a partir de 525 a.C., com a colônia judaica de Elefantina."),
        ],
        "cities": [
            _city("jerusalem", "reconstrução", "Templo e muros reconstruídos (Ed 3–6; Ne 3)."),
            _city("mount-gerizim", "santuário samaritano", "Monte do santuário samaritano posterior (cf. Jo 4)."),
            _city("samaria", "capital provincial", "Capital da província vizinha de Samaria."),
            _city("babylon", "diáspora", "Origem dos grupos que retornam (Ed 1–2)."),
            _city("susa", "corte persa", "Corte de inverno dos reis persas; cenário de Ester e Neemias 1."),
            _city("ecbatana", "corte persa", "Capital de verão; onde o decreto de Ciro foi arquivado (Ed 6)."),
            _city("joppa", "porto", "Porto de chegada da madeira do Líbano para o templo (Ed 3:7)."),
            _city("tyre", "fornecedor", "Madeira de cedro negociada com tírios e sidônios (Ed 3:7)."),
            _city("sidon", "fornecedor", "Madeira de cedro negociada com tírios e sidônios (Ed 3:7)."),
            _city("hebron", "cidade de Yehud", "Cidade da serra de Judá no período do retorno."),
            _city("beersheba", "cidade de Yehud", "Limite sul povoado no retorno (Ne 11:27)."),
            _city("lachish", "cidade de Yehud", "Cidade da Sefelá povoada no retorno (Ne 11:30)."),
            _city("shechem", "cidade samaritana", "Centro da região de Samaria, vizinha de Yehud."),
            _city("bethel", "cidade de Yehud", "Cidade dos retornados (Ed 2:28). Identificação debatida."),
            _city("mizpah-benjamin", "cidade de Yehud", "Construtores do muro vindos de Mispa (Ne 3:7, 15). Identificação debatida."),
            _city("gibeon", "cidade de Yehud", "Construtores do muro vindos de Gibeão (Ne 3:7)."),
            _city("jericho", "cidade de Yehud", "Construtores do muro vindos de Jericó (Ne 3:2)."),
            _city("lydda", "cidade de Yehud", "Lode, cidade dos retornados (Ed 2:33; Ne 7:37)."),
            _city("elephantine", "colônia judaica", "Colônia judaica documentada pelos papiros aramaicos do século V a.C."),
            _city("sardis", "centro persa", "Capital da satrapia da Lídia, no oeste do império."),
            _city("damascus", "centro regional", "Cidade da satrapia de Além do Rio (Eber-Nari)."),
        ],
        "routes": [
            _route("Retorno da Babilônia a Jerusalém (origem–destino, esquemático)",
                   ["babylon", "jerusalem"],
                   "Esdras registra os deslocamentos sem paradas suficientes para reconstruir o caminho.",
                   "approximate"),
            _route("Neemias: de Susã a Jerusalém (origem–destino, esquemático)",
                   ["susa", "jerusalem"],
                   "Neemias 1–2 registra a viagem com cartas do rei, sem paradas suficientes para "
                   "reconstruir o caminho.", "approximate"),
            _route("Madeira do Líbano para o templo (esquemático)",
                   ["tyre", "sidon", "joppa", "jerusalem"],
                   "Esdras 3:7: cedros negociados com tírios e sidônios e trazidos por mar até Jope.",
                   "approximate"),
            _route("Entre as cortes persas (esquemático)",
                   ["susa", "ecbatana"],
                   "Liga as duas capitais citadas nos livros do período.", "approximate"),
        ],
    },
    {
        "id": "helenistico",
        "timeline_era_id": "helenistico",
        "title": "Período helenístico e hasmoneus",
        "period_label": "332–63 a.C.",
        "summary": "Depois de Alexandre, a terra de Israel fica entre o Egito ptolemaico e a Síria "
                   "selêucida. A crise sob Antíoco IV e a revolta dos Macabeus levam ao reino "
                   "hasmoneu, que expande o território judeu antes da chegada de Roma.",
        "uncertainty_note": "A fronteira ptolemaico–selêucida mudou de mãos várias vezes e a "
                            "expansão hasmoneia foi gradual; os contornos resumem o período, não um ano fixo.",
        "sources": [_ATLAS_ACADEMICOS, _PLEIADES, _BIBLE_MAP_ATLAS],
        "territories": [
            _territory("Egito ptolemaico", "reino", "#588157", _POLY_EGITO, "approximate",
                       _SCHEMATIC + " Reino dos Ptolomeus, com capital em Alexandria."),
            _territory("Síria selêucida", "reino", "#7f5539", _POLY_SIRIA, "approximate",
                       _SCHEMATIC + " Reino selêucida do Levante, com capital em Antioquia."),
            _territory("Judeia hasmoneia (expansão)", "reino", "#606c38", _POLY_CANAA, "approximate",
                       _SCHEMATIC + " Extensão máxima aproximada sob os hasmoneus; cresceu por etapas."),
            _territory("Fenícia costeira", "regiao", "#457b9d", _POLY_FENICIA, "approximate",
                       _SCHEMATIC + " Cidades costeiras disputadas por ptolomeus, selêucidas e hasmoneus."),
        ],
        "cities": [
            _city("alexandria-egypt", "capital ptolemaica", "Capital ptolemaica e centro da diáspora judaica (Septuaginta)."),
            _city("antioch-syria", "capital selêucida", "Capital selêucida fundada por Seleuco I."),
            _city("seleucia", "porto", "Porto de Antioquia (Selêucia Pieria)."),
            _city("ptolemais-acre", "porto", "Porto estratégico da costa, disputado no período."),
            _city("jerusalem", "capital hasmoneia", "Templo profanado e depois purificado (1–2 Macabeus)."),
            _city("mount-gerizim", "santuário samaritano", "Santuário samaritano destruído por João Hircano."),
            _city("qumran", "comunidade", "Assentamento ligado aos Manuscritos do Mar Morto; relação com os essênios é debatida."),
            _city("masada", "fortaleza", "Fortaleza do deserto de Judá, reforçada no período hasmoneu/herodiano."),
            _city("tyre", "cerco", "Cidade sitiada e tomada por Alexandre em 332 a.C."),
            _city("sidon", "cidade fenícia", "Cidade costeira disputada no período."),
            _city("gaza", "cerco", "Cidade sitiada por Alexandre após Tiro (332 a.C.)."),
            _city("joppa", "porto hasmoneu", "Porto conquistado e fortificado pelos hasmoneus (1Mac 13–14)."),
            _city("samaria", "cidade disputada", "Cidade destruída por João Hircano (fim do século II a.C.)."),
            _city("shechem", "cidade samaritana", "Centro samaritano ao pé do Gerizim."),
            _city("hebron", "cidade idumeia/judaica", "Cidade da Idumeia incorporada pelos hasmoneus."),
            _city("maresha", "cidade idumeia", "Marisa helenizada, queimada na campanha de Judas Macabeu (1Mac 5:66)."),
            _city("azotus", "cidade costeira", "Azoto, alvo da campanha de Judas Macabeu (1Mac 5:68)."),
            _city("damascus", "cidade selêucida", "Cidade do interior selêucida, alvo de campanhas hasmoneias."),
            _city("gadara", "cidade helenística", "Cidade helenística da Decápole, disputada por hasmoneus e nabateus."),
            _city("gerasa", "cidade helenística", "Gerasa da Decápole no período helenístico."),
            _unresolved("Modim (Modi'im)", "origem da revolta",
                        "Cidade da família de Matatias (1Mac 2), sem identificação consensual no catálogo."),
            _unresolved("Bete-Zur", "fortaleza",
                        "Fortaleza da guerra macabeia (1Mac 4; 6), sem entrada verificada no catálogo."),
        ],
        "routes": [
            _route("Do Egito ptolemaico a Jerusalém (esquemático)",
                   ["alexandria-egypt", "ptolemais-acre", "jerusalem"],
                   "Eixo costeiro de campanhas e comércio; não é itinerário reconstruído.", "approximate"),
            _route("Da Síria selêucida a Jerusalém (esquemático)",
                   ["antioch-syria", "damascus", "jerusalem"],
                   "Eixo das campanhas selêucidas narradas em 1–2 Macabeus.", "approximate"),
            _route("Alexandre pela costa até o Egito (esquemático)",
                   ["tyre", "gaza", "egypt-delta", "alexandria-egypt"],
                   "Campanha de 332 a.C. após os cercos de Tiro e Gaza; Alexandria é fundada na "
                   "sequência. Traçado costeiro esquemático.", "approximate"),
            _route("Campanhas macabeias e expansão hasmoneia (esquemático)",
                   ["jerusalem", "hebron", "maresha", "azotus", "joppa"],
                   "Marcos das campanhas de 1 Macabeus 5 e da conquista do porto de Jope; Modim e "
                   "Bete-Zur ficam sem pino.", "approximate"),
        ],
    },
    {
        "id": "romano-nt",
        "timeline_era_id": "romano",
        "title": "Judeia romana e Novo Testamento",
        "period_label": "63 a.C.–c. 100 d.C.",
        "summary": "Sob domínio romano, a terra se divide em Judeia (província), Galileia, Samaria e "
                   "Decápole, com Cesareia Marítima como sede do governador. É o cenário dos "
                   "Evangelhos: Nazaré e Cafarnaum na Galileia, Jerusalém e Betânia na Judeia.",
        "uncertainty_note": "Os arranjos políticos mudaram várias vezes (Herodes, tetrarcas, "
                            "procuradores) e alguns lugares dos Evangelhos têm identificação debatida, "
                            "como Caná. Os contornos resumem o século I d.C., não um ano específico.",
        "sources": [_ATLAS_ACADEMICOS, _PLEIADES, _BIBLE_MAP_ATLAS],
        "territories": [
            _territory("Judeia (província romana)", "provincia", "#6a994e", _POLY_JUDA, "approximate",
                       _SCHEMATIC + " Província governada de Cesareia Marítima no século I d.C."),
            _territory("Galileia", "regiao", "#386641", _POLY_GALILEIA, "approximate",
                       _SCHEMATIC + " Tetrarquia de Herodes Antipas; cenário principal do ministério de Jesus."),
            _territory("Decápole", "regiao", "#bc6c25", _POLY_DECAPOLE, "approximate",
                       _SCHEMATIC + " Liga de cidades helenizadas a leste do Jordão (Mc 5; 7)."),
            _territory("Síria romana", "provincia", "#7f5539", _POLY_SIRIA, "approximate",
                       _SCHEMATIC + " Província romana ao norte, com capital em Antioquia."),
        ],
        "cities": [
            _city("jerusalem", "capital religiosa", "Templo e centro dos acontecimentos da paixão."),
            _city("bethlehem", "nascimento", "Cidade do nascimento de Jesus (Mt 2; Lc 2)."),
            _city("nazareth", "infância", "Cidade da infância e criação de Jesus."),
            _city("canah-galilee", "ministério", "Primeiro sinal em João 2. Identificação tradicional debatida."),
            _city("capernaum", "ministério", "Base do ministério na Galileia (Mt 4:13)."),
            _city("bethany", "ministério", "Casa de Marta, Maria e Lázaro (Jo 11–12)."),
            _city("jericho", "ministério", "Zaqueu e a subida para Jerusalém (Lc 19)."),
            _city("caesarea-maritima", "sede do governador", "Capital administrativa romana e porto de Herodes."),
            _city("joppa", "porto", "Porto ligado a Pedro e à visão de Atos 10."),
            _city("herodium", "fortaleza herodiana", "Palácio-fortaleza de Herodes ao sul de Jerusalém."),
            _city("machaerus", "fortaleza", "Fortaleza associada por Josefo à prisão de João Batista."),
            _city("masada", "fortaleza", "Último reduto da revolta judaica (66–73 d.C.)."),
            _city("tyre", "ministério", "Região de Tiro visitada por Jesus (Mt 15)."),
            _city("sidon", "ministério", "Região de Sidom nos Evangelhos (Mc 7)."),
            _city("caesarea-philippi", "ministério", "Confissão de Pedro na região de Cesareia de Filipe (Mt 16; Mc 8)."),
            _city("magdala", "ministério", "Cidade de Maria Madalena, à margem do lago (Lc 8:2)."),
            _city("tiberias", "capital da Galileia", "Capital fundada por Herodes Antipas (Jo 6; 21)."),
            _city("sepphoris", "contexto", "Capital anterior da Galileia, perto de Nazaré; não nomeada nos Evangelhos."),
            _city("gadara", "Decápole", "Cidade da Decápole; a 'região dos gadarenos' de Mt 8:28 é variante textual."),
            _city("gerasa", "Decápole", "Cidade da Decápole; a 'região dos gerasenos' de Mc 5:1 é variante textual."),
            _city("shechem", "Samaria", "Região de Siquém, junto ao poço de Jacó (Jo 4)."),
            _city("mount-gerizim", "Samaria", "Monte sagrado dos samaritanos (Jo 4:20–21)."),
            _city("samaria", "cidade", "Sebaste herodiana sobre a antiga Samaria."),
            _city("lydda", "ministério apostólico", "Lida, onde Pedro cura Eneias (At 9:32–35)."),
            _city("azotus", "ministério apostólico", "Azoto, por onde Filipe passa pregando (At 8:40)."),
            _city("egypt-delta", "refúgio", "Destino da fuga da família de Jesus (Mt 2). Marcador regional, sem cidade exata."),
            _unresolved("Betsaida", "ministério",
                        "Cidade de Pedro, André e Filipe (Jo 1:44), com identificação debatida (et-Tell / el-Araj); sem pino inventado."),
            _unresolved("Emaús", "ressurreição",
                        "Aldeia de Lucas 24 sem identificação consensual; sem pino inventado."),
            _unresolved("Betânia além do Jordão", "batismo",
                        "Local do batismo segundo João 1:28 e 10:40, com identificação debatida; sem pino inventado."),
            _unresolved("Sicar (Samaria)", "ministério",
                        "Cidade do encontro com a samaritana (Jo 4), sem entrada verificada no catálogo."),
        ],
        "routes": [
            _route("Ministério na Galileia (marcos, esquemático)",
                   ["nazareth", "sepphoris", "canah-galilee", "tiberias", "magdala", "capernaum"],
                   "Marcos do ministério galileu; os Evangelhos não dão um itinerário único.", "approximate"),
            _route("Subida a Jerusalém (esquemático)",
                   ["jericho", "bethany", "jerusalem"],
                   "Eixo da subida final narrada nos Evangelhos sinóticos.", "approximate"),
            _route("Fuga para o Egito e retorno (ordem de Mateus 2, esquemático)",
                   ["bethlehem", "egypt-delta", "nazareth"],
                   "Mateus 2:13–23 não nomeia a cidade de refúgio no Egito; o destino é marcador "
                   "regional e o traçado não é reconstruído.", "disputed"),
            _route("Batismo e início do ministério (esquemático)",
                   ["nazareth", "jordan-jericho", "canah-galilee", "capernaum"],
                   "Marcos 1 e João 1–2: do Jordão à Galileia. O ponto exato do batismo é debatido "
                   "(Betânia além do Jordão fica sem pino); o marcador do rio é regional.", "approximate"),
            _route("Retirada ao norte: Tiro, Sidom e Cesareia de Filipe (esquemático)",
                   ["capernaum", "tyre", "sidon", "caesarea-philippi"],
                   "Mateus 15–16 e Marcos 7–8: região de Tiro e Sidom e depois Cesareia de Filipe; "
                   "ordem narrativa, sem itinerário único entre os evangelistas.", "approximate"),
            _route("Além do Jordão (Peréia) e Decápole (esquemático)",
                   ["capernaum", "gadara", "gerasa", "jericho", "bethany", "jerusalem"],
                   "Marcos 5; 7:31; 10:1 e João 10:40 situam episódios a leste do Jordão e na "
                   "Decápole antes da subida final; as variantes gadarenos/gerasenos são declaradas "
                   "nas cidades e o traçado é esquemático.", "approximate"),
            _route("Subida a Jerusalém passando por Samaria (Lucas, esquemático)",
                   ["nazareth", "shechem", "jerusalem"],
                   "Lucas 9:51–19:28 apresenta a subida com passagem por aldeias samaritanas; a "
                   "relação com o caminho pela Peréia dos outros sinóticos é debatida e os dois "
                   "eixos aparecem neste atlas sem harmonização forçada.", "disputed"),
        ],
    },
    {
        "id": "igreja-primitiva",
        "timeline_era_id": "igreja_antiga",
        "title": "Igreja primitiva e expansão apostólica",
        "period_label": "c. 30–100 d.C. (Atos e cartas do Novo Testamento)",
        "summary": "De Jerusalém e Antioquia, as comunidades cristãs se espalham por Chipre, Ásia "
                   "Menor, Macedônia e Grécia até Roma. O mapa reúne as cidades das viagens de Paulo "
                   "e as sete igrejas do Apocalipse dentro do mundo romano.",
        "uncertainty_note": "Datas das viagens e da fundação de cada comunidade são aproximadas e "
                            "debatidas; as rotas seguem a ordem do relato de Atos, sem reconstruir "
                            "estradas ou navegação reais.",
        "sources": [_ATLAS_ACADEMICOS, _PLEIADES, _BIBLE_MAP_ATLAS],
        "territories": [
            _territory("Ásia Menor ocidental (província da Ásia e vizinhas)", "provincia", "#457b9d",
                       _POLY_ASIA_MENOR, "approximate",
                       _SCHEMATIC + " Região de Éfeso e das sete igrejas do Apocalipse."),
            _territory("Macedônia e Grécia (Acaia)", "provincia", "#606c38", _POLY_MACEDONIA_GRECIA, "approximate",
                       _SCHEMATIC + " Províncias romanas das comunidades de Filipos, Tessalônica, Atenas e Corinto."),
            _territory("Chipre", "provincia", "#bc6c25", _POLY_CHIPRE, "approximate",
                       _SCHEMATIC + " Ilha da primeira viagem missionária (At 13)."),
            _territory("Itália (Roma)", "provincia", "#9d0208", _POLY_ITALIA, "approximate",
                       _SCHEMATIC + " Centro do império e destino final de Paulo em Atos."),
            _territory("Síria romana", "provincia", "#7f5539", _POLY_SIRIA, "approximate",
                       _SCHEMATIC + " Província de Antioquia, base das viagens missionárias."),
        ],
        "cities": [
            _city("jerusalem", "origem", "Comunidade inicial e concílio de Atos 15."),
            _city("antioch-syria", "base missionária", "Base das viagens de Paulo (At 13)."),
            _city("seleucia", "porto", "Porto de partida para Chipre (At 13:4)."),
            _city("salamis", "missão", "Primeira cidade pregada em Chipre (At 13:5)."),
            _city("paphos", "missão", "Encontro com o procônsul Sérgio Paulo (At 13)."),
            _city("perga", "missão", "Escala na Panfília (At 13:13)."),
            _city("pisidian-antioch", "missão", "Pregação na sinagoga (At 13). Identificação aproximada."),
            _city("iconium", "missão", "Comunidade fundada na primeira viagem (At 14)."),
            _city("lystra", "missão", "Cidade de Timóteo (At 14; 16). Identificação aproximada."),
            _city("derbe", "missão", "Ponto mais oriental da primeira viagem (At 14). Identificação aproximada."),
            _city("philippi", "comunidade", "Primeira comunidade europeia de Paulo (At 16)."),
            _city("thessalonica", "comunidade", "Comunidade das cartas aos tessalonicenses."),
            _city("athens", "missão", "Discurso no Areópago (At 17)."),
            _city("corinth", "comunidade", "Comunidade das cartas aos coríntios."),
            _city("ephesus", "comunidade", "Centro do ministério prolongado de Paulo (At 19)."),
            _city("alexandria-egypt", "comunidade", "Grande centro judaico e cristão do Egito."),
            _city("rome", "comunidade", "Comunidade destinatária da carta aos Romanos."),
            _city("patmos", "exílio", "Ilha do exílio de João (Ap 1:9)."),
            _city("smyrna", "sete igrejas", "Igreja de Esmirna (Ap 2)."),
            _city("pergamon", "sete igrejas", "Igreja de Pérgamo (Ap 2)."),
            _city("thyatira", "sete igrejas", "Igreja de Tiatira (Ap 2)."),
            _city("sardis", "sete igrejas", "Igreja de Sardes (Ap 3)."),
            _city("philadelphia-asia", "sete igrejas", "Igreja de Filadélfia da Ásia (Ap 3)."),
            _city("laodicea", "sete igrejas", "Igreja de Laodiceia (Ap 3)."),
            _city("tarsus", "origem de Paulo", "Cidade natal de Paulo e refúgio após Damasco (At 9:30; 11:25)."),
            _city("damascus", "conversão", "Cidade da conversão de Paulo (At 9)."),
            _city("samaria", "missão", "Pregação de Filipe em Samaria (At 8)."),
            _city("gaza", "missão", "Estrada de Gaza, encontro com o eunuco etíope (At 8:26–39)."),
            _city("azotus", "missão", "Azoto, por onde Filipe passa pregando (At 8:40)."),
            _city("lydda", "missão", "Lida, onde Pedro cura Eneias (At 9:32–35)."),
            _city("joppa", "missão", "Jope de Pedro, Tabita e a visão de Atos 10."),
            _city("caesarea-maritima", "missão/prisão", "Casa de Cornélio e prisão de Paulo (At 10; 23–26)."),
            _city("alexandria-troas", "viagem", "Trôade: visão do macedônio e escala da 3ª viagem (At 16; 20)."),
            _city("samothrace", "escala", "Escala marítima rumo à Macedônia (At 16:11)."),
            _city("neapolis-macedonia", "porto", "Porto de Filipos na chegada à Europa (At 16:11)."),
            _city("amphipolis", "viagem", "Passagem pela Via Egnácia (At 17:1)."),
            _city("apollonia-macedonia", "viagem", "Passagem pela Via Egnácia (At 17:1)."),
            _city("berea", "comunidade", "Bereanos que examinavam as Escrituras (At 17:10–12)."),
            _city("cenchreae", "porto", "Porto de Corinto e voto de Paulo (At 18:18; Rm 16:1)."),
            _city("assos", "viagem", "Escala da 3ª viagem (At 20:13–14)."),
            _city("mitylene", "escala", "Escala em Lesbos na 3ª viagem (At 20:14)."),
            _city("chios", "escala", "Escala junto a Quios (At 20:15)."),
            _city("samos", "escala", "Escala em Samos (At 20:15)."),
            _city("miletus", "viagem", "Despedida dos presbíteros de Éfeso (At 20:17–38)."),
            _city("cos", "escala", "Escala em Cós no retorno da 3ª viagem (At 21:1)."),
            _city("rhodes", "escala", "Escala em Rodes (At 21:1)."),
            _city("patara", "porto", "Porto de embarque para a Fenícia (At 21:1–2)."),
            _city("tyre", "viagem", "Semana com os discípulos de Tiro (At 21:3–6)."),
            _city("ptolemais-acre", "viagem", "Escala em Ptolemaida (At 21:7)."),
            _city("sidon", "viagem a Roma", "Primeira escala da viagem a Roma (At 27:3)."),
            _city("myra", "viagem a Roma", "Troca para o navio alexandrino (At 27:5–6)."),
            _city("cnidus", "viagem a Roma", "Passagem ao largo de Cnido (At 27:7)."),
            _city("salmone", "viagem a Roma", "Cabo oriental de Creta contornado (At 27:7). Identificação regional."),
            _city("fair-havens", "viagem a Roma", "Bons Portos, onde Paulo adverte sobre a navegação (At 27:8–12)."),
            _city("cauda", "viagem a Roma", "Ilha ao sul de Creta na tempestade (At 27:16). Identificação proposta."),
            _city("malta", "naufrágio", "Ilha do naufrágio e do inverno (At 27:39–28:11). Marcador regional."),
            _city("syracuse", "viagem a Roma", "Três dias em Siracusa (At 28:12)."),
            _city("rhegium", "viagem a Roma", "Régio, escala antes de Putéoli (At 28:13)."),
            _city("puteoli", "viagem a Roma", "Desembarque na Itália e encontro com irmãos (At 28:13–14)."),
            _city("appii-forum", "viagem a Roma", "Fórum de Ápio, encontro na Via Ápia (At 28:15). Identificação aproximada."),
            _city("three-taverns", "viagem a Roma", "Três Vendas, encontro na Via Ápia (At 28:15). Identificação aproximada."),
        ],
        "routes": [
            _route("Primeira viagem missionária de Paulo (ordem de Atos 13–14)",
                   ["antioch-syria", "seleucia", "salamis", "paphos", "perga",
                    "pisidian-antioch", "iconium", "lystra", "derbe"],
                   "Ordem do relato; o retorno pelas mesmas cidades não é repetido e o traçado "
                   "entre pontos é esquemático.", "approximate",
                   route_id="paulo-1", short_label="1ª viagem",
                   timeline_event_id="paul-first-journey",
                   stop_references=["Atos 13:1–3", "Atos 13:4", "Atos 13:5",
                                    "Atos 13:6–12", "Atos 13:13", "Atos 13:14–52",
                                    "Atos 14:1–7", "Atos 14:8–20", "Atos 14:20–21"]),
            _route("Sete igrejas do Apocalipse (ordem de Ap 2–3)",
                   ["ephesus", "smyrna", "pergamon", "thyatira", "sardis",
                    "philadelphia-asia", "laodicea"],
                   "Ordem das cartas no Apocalipse, que segue um circuito plausível da província da Ásia.",
                   "approximate"),
            _route("Filipe e Pedro: Samaria, Gaza e a costa (ordem de Atos 8–10)",
                   ["jerusalem", "samaria", "gaza", "azotus", "lydda", "joppa", "caesarea-maritima"],
                   "Sequência narrativa de Atos 8–10; a estrada de Gaza é o cenário do encontro com "
                   "o eunuco, sem ponto exato afirmado.", "approximate"),
            _route("Paulo: Damasco, Tarso e Antioquia (ordem de Atos 9–11)",
                   ["jerusalem", "damascus", "tarsus", "antioch-syria"],
                   "Da conversão em Damasco ao chamado de Barnabé em Tarso (At 9; 11:25–26); "
                   "deslocamentos intermediários não são detalhados.", "approximate"),
            _route("Segunda viagem missionária de Paulo (ordem de Atos 15–18)",
                   ["antioch-syria", "tarsus", "derbe", "lystra", "iconium", "pisidian-antioch",
                    "alexandria-troas", "samothrace", "neapolis-macedonia", "philippi", "amphipolis",
                    "apollonia-macedonia", "thessalonica", "berea", "athens", "corinth", "cenchreae",
                    "ephesus", "caesarea-maritima", "antioch-syria"],
                   "Ordem do relato de Atos 15:40–18:22. As passagens pela Galácia e Frígia e a "
                   "tentativa de entrar na Bitínia não nomeiam cidades e não ganham pino; a escala "
                   "em Éfeso é breve (At 18:19–21).", "approximate",
                   route_id="paulo-2", short_label="2ª viagem",
                   timeline_event_id="paul-second-journey",
                   stop_references=["Atos 15:36–40",
                                    "Atos 15:41 (Síria e Cilícia; Tarso não é nomeada nesta passagem)",
                                    "Atos 16:1", "Atos 16:1–5", "Atos 16:4–6",
                                    "Atos 16:6 (Galácia e Frígia, sem cidades nomeadas; ponto representativo)",
                                    "Atos 16:8–10", "Atos 16:11", "Atos 16:11",
                                    "Atos 16:12–40", "Atos 17:1", "Atos 17:1",
                                    "Atos 17:1–9", "Atos 17:10–15", "Atos 17:16–34",
                                    "Atos 18:1–17", "Atos 18:18", "Atos 18:19–21",
                                    "Atos 18:22", "Atos 18:22"]),
            _route("Terceira viagem missionária de Paulo (ordem de Atos 18–21)",
                   ["antioch-syria", "iconium", "ephesus", "philippi", "alexandria-troas", "assos",
                    "mitylene", "chios", "samos", "miletus", "cos", "rhodes", "patara", "tyre",
                    "ptolemais-acre", "caesarea-maritima", "jerusalem"],
                   "Ordem do relato de Atos 18:23–21:17. O trecho pela Macedônia e Grécia é "
                   "resumido por Atos sem lista de cidades; Filipos representa a passagem (cf. "
                   "At 20:1–6) e Corinto, onde Paulo passa três meses, não é repetida como ponto "
                   "para não inventar ordem fina.", "approximate",
                   route_id="paulo-3", short_label="3ª viagem",
                   timeline_event_id="paul-third-journey",
                   stop_references=["Atos 18:23",
                                    "Atos 18:23 (Galácia e Frígia, sem cidades nomeadas; ponto representativo)",
                                    "Atos 19:1–41", "Atos 20:1–6", "Atos 20:6–12",
                                    "Atos 20:13–14", "Atos 20:14", "Atos 20:15",
                                    "Atos 20:15", "Atos 20:15–38", "Atos 21:1",
                                    "Atos 21:1", "Atos 21:1–2", "Atos 21:3–6",
                                    "Atos 21:7", "Atos 21:8–14", "Atos 21:15–17"]),
            _route("Viagem de Paulo a Roma (ordem de Atos 27–28)",
                   ["caesarea-maritima", "sidon", "myra", "cnidus", "salmone", "fair-havens",
                    "cauda", "malta", "syracuse", "rhegium", "puteoli", "appii-forum",
                    "three-taverns", "rome"],
                   "Ordem do relato de Atos 27–28, incluindo o naufrágio em Malta. O traçado "
                   "marítimo entre escalas é esquemático e Fênix, porto de Creta citado em "
                   "Atos 27:12, fica sem pino.", "approximate",
                   route_id="paulo-roma", short_label="Viagem a Roma",
                   timeline_event_id="paul-voyage-malta",
                   stop_references=["Atos 27:1–2", "Atos 27:3", "Atos 27:5–6",
                                    "Atos 27:7", "Atos 27:7", "Atos 27:8–12",
                                    "Atos 27:16", "Atos 27:39–28:11", "Atos 28:12",
                                    "Atos 28:13", "Atos 28:13–14", "Atos 28:15",
                                    "Atos 28:15", "Atos 28:16–31"]),
        ],
    },
    {
        "id": "igreja-patristica",
        "timeline_era_id": "igreja_antiga",
        "title": "Igreja antiga e patrística",
        "period_label": "c. 100–590 d.C. (Padres, perseguições e concílios)",
        "summary": "Das comunidades do século II às grandes sedes episcopais e aos concílios: "
                   "Roma, Alexandria, Antioquia, Cartago, Lião, Milão, Niceia, Constantinopla, "
                   "Éfeso e Calcedônia dentro do império romano tardio, que se divide entre "
                   "Ocidente e Oriente ao longo do período.",
        "uncertainty_note": "Os contornos são esquemáticos e o império mudou muito entre 100 e 590 "
                            "(tetrarquia, divisão Ocidente/Oriente, queda do Ocidente em 476). "
                            "Perseguições imperiais aparecem por exemplos nomeados, sem pino único "
                            "fingindo o alcance inteiro; origens debatidas (Didaquê, Fragmento "
                            "Muratoriano) ficam como alternativas nomeadas, sem leitura principal.",
        "sources": [_PLEIADES, _GETTY_TGN, _ATLAS_ACADEMICOS],
        "territories": [
            _territory("Ocidente romano tardio (Gália e Itália)", "provincia", "#9d0208",
                       _POLY_OCIDENTE_TARDIO, "approximate",
                       _SCHEMATIC + " Parte ocidental do império; após 476, reinos germânicos "
                       "ocupam boa parte dela, sem que o contorno acompanhe cada mudança."),
            _territory("Oriente romano tardio", "provincia", "#457b9d",
                       _POLY_ORIENTE_TARDIO, "approximate",
                       _SCHEMATIC + " Parte oriental, com Constantinopla como capital a partir "
                       "de 330 e as sedes de Antioquia, Éfeso e Cesareia."),
            _territory("Norte da África romano", "provincia", "#bc6c25",
                       _POLY_AFRICA_NORTE, "approximate",
                       _SCHEMATIC + " África proconsular e Numídia: Cartago e Hipona, terra de "
                       "Tertuliano, Cipriano e Agostinho."),
            _territory("Ásia Menor", "provincia", "#606c38",
                       _POLY_ASIA_MENOR_TARDIA, "approximate",
                       _SCHEMATIC + " Bitínia, Capadócia e província da Ásia: Niceia, Nicomédia, "
                       "Calcedônia, Éfeso, Esmirna e os capadócios."),
            _territory("Egito romano", "provincia", "#588157",
                       _POLY_EGITO_TARDIO, "approximate",
                       _SCHEMATIC + " Alexandria e o vale do Nilo, do monaquismo pacomiano."),
            _territory("Gália", "provincia", "#7f5539",
                       _POLY_GALIA, "approximate",
                       _SCHEMATIC + " Gália romana de Lião e Vienne, comunidades dos mártires de 177."),
        ],
        "cities": [
            _city("rome", "sede", "Comunidade antiga, martírios de Justino e Pedro/Paulo na tradição, sede de Leão Magno."),
            _city("alexandria-egypt", "sede", "Escola e sede de Clemente, Orígenes, Atanásio e Cirilo."),
            _city("antioch-syria", "sede", "Sede de Inácio e centro da escola antioquena; Crisóstomo pregou ali."),
            _city("constantinople", "capital/sede", "Capital do Oriente desde 330; concílios de 381 e 553 e Santa Sofia."),
            _city("nicaea", "concílio", "Concílio de 325, convocado sob Constantino."),
            _city("chalcedon", "concílio", "Concílio de 451, em frente a Constantinopla."),
            _city("ephesus", "concílio", "Concílio de 431 e antiga comunidade joanina."),
            _city("carthage", "sede", "Sede de Cipriano, terra de Tertuliano e do concílio de 397."),
            _city("hippo-regius", "sede", "Hipona de Agostinho, no Norte da África."),
            _city("milan", "sede/capital", "Edito de 313 e sede de Ambrósio."),
            _city("lyon", "comunidade", "Mártires de 177 e sede de Irineu."),
            _city("vienne-gaul", "comunidade", "Comunidade vizinha de Lião na perseguição de 177."),
            _city("nicomedia", "capital", "Capital de Diocleciano e afixação dos editos de 303."),
            _city("caesarea-cappadocia", "sede", "Cesareia da Capadócia, sede de Basílio."),
            _city("cappadocia-region", "região", "Região dos capadócios; marcador regional, sem pino exato de Nazianzo/Nissa."),
            _city("edessa", "comunidade", "Centro siríaco de Efrém."),
            _city("smyrna", "comunidade", "Esmirna de Policarpo."),
            _city("corinth", "comunidade", "Destinatária da carta de Clemente de Roma."),
            _city("caesarea-maritima", "sede", "Cesareia de Orígenes (segunda fase) e de Eusébio."),
            _city("bethlehem", "residência", "Belém de Jerônimo e da Vulgata."),
            _city("jerusalem", "sede", "Jerusalém, sede patriarcal no período."),
            _city("thessalonica", "cidade imperial", "Edito de Tessalônica, em 380."),
            _city("sinope", "origem", "Origem de Marcião segundo a tradição antiga."),
            _city("bithynia-region", "região", "Província de Plínio, o Jovem; marcador regional."),
            _city("upper-egypt-region", "região", "Alto Egito do monaquismo pacomiano; marcador regional."),
            _unresolved("Didaquê (origem)", "texto",
                        "Origem debatida (Síria ou Egito são propostas frequentes); sem pino principal inventado."),
            _unresolved("Fragmento Muratoriano (origem)", "texto",
                        "Origem e data discutidas; sem pino principal inventado."),
        ],
        "routes": [
            _route("Inácio de Antioquia a Roma (ordem das cartas, esquemático)",
                   ["antioch-syria", "smyrna", "alexandria-troas", "philippi", "rome"],
                   "Deslocamento do prisioneiro segundo as cartas de Inácio e a tradição do "
                   "martírio em Roma; paradas intermediárias e traçado são esquemáticos e a "
                   "datação é debatida.", "disputed",
                   route_id="inacio-roma", short_label="Inácio a Roma",
                   timeline_event_id="ignatius-letters-martyrdom",
                   stop_references=["Antioquia: sede de Inácio",
                                    "Cartas escritas de Esmirna",
                                    "Cartas escritas da Trôade",
                                    "Passagem pela Macedônia (tradição da viagem)",
                                    "Martírio em Roma (tradição antiga)"]),
            _route("Carta de Clemente: Roma a Corinto (esquemático)",
                   ["rome", "corinth"],
                   "A carta da comunidade de Roma aos coríntios; a linha indica origem e "
                   "destino do texto, não o traçado de quem a levou.", "approximate",
                   route_id="clemente-corinto", short_label="Clemente a Corinto",
                   timeline_event_id="clement-corinth-letter",
                   stop_references=["Comunidade de Roma, remetente",
                                    "Comunidade de Corinto, destinatária"]),
            _route("Jerônimo: de Roma a Belém (esquemático)",
                   ["rome", "antioch-syria", "jerusalem", "bethlehem"],
                   "Trajetória de Jerônimo até se estabelecer em Belém, onde trabalha na "
                   "tradução latina; etapas intermediárias simplificadas.", "approximate",
                   route_id="jeronimo-belem", short_label="Jerônimo a Belém",
                   timeline_event_id="jerome-vulgate",
                   stop_references=["Roma: trabalho junto a Dâmaso",
                                    "Passagem pelo Oriente (Antioquia)",
                                    "Jerusalém e os lugares santos",
                                    "Belém: mosteiro e tradução da Vulgata"]),
        ],
    },
    {
        "id": "cristianismo-medieval",
        "timeline_era_id": "medieval",
        "title": "Cristianismo medieval",
        "period_label": "c. 590–1516 d.C. (Gregório Magno à véspera da Reforma)",
        "summary": "Europa latina, Bizâncio, mundo islâmico e Rus eslava em relação constante: "
                   "missões, ícones e Filioque, cisma Oriente-Ocidente, reforma gregoriana, cruzadas, "
                   "universidades, mendicantes, Avignon, Constança, imprensa e humanismo bíblico.",
        "uncertainty_note": "Os contornos são esquemáticos e nenhuma fronteira medieval ficou parada "
                            "por nove séculos: impérios, califados, reinos e obediências eclesiásticas "
                            "mudaram repetidamente. Expansões aparecem por exemplos nomeados; batalha de "
                            "Tours/Poitiers e Grande Morávia são marcadores regionais.",
        "sources": [_GETTY_TGN, _PLEIADES, _ATLAS_ACADEMICOS],
        "territories": [
            _territory("Europa latina medieval (esquemático)", "regiao", "#9d0208",
                       _POLY_EUROPA_LATINA_MED, "approximate",
                       _SCHEMATIC + " Não é um Estado nem uma jurisdição eclesiástica única."),
            _territory("Império bizantino (esquemático)", "reino", "#457b9d",
                       _POLY_BIZANCIO_MED, "approximate",
                       _SCHEMATIC + " Extensão variou drasticamente entre 590 e 1453."),
            _territory("Mundo islâmico medieval (exemplos de extensão)", "regiao", "#588157",
                       _POLY_ISLAMICO_MED, "approximate",
                       _SCHEMATIC + " Reúne regiões sob governos islâmicos em momentos diferentes; não afirma domínio simultâneo de tudo."),
            _territory("Rus e Europa eslava (esquemático)", "regiao", "#bc6c25",
                       _POLY_RUS_ESLAVO_MED, "approximate",
                       _SCHEMATIC + " Cristianização gradual, com tradições bizantina e latina em contato e conflito."),
            _territory("Península Ibérica medieval", "regiao", "#606c38",
                       _POLY_IBERIA_MED, "approximate",
                       _SCHEMATIC + " Reinos cristãos e governos islâmicos dividiram a península de modos variáveis."),
        ],
        "cities": [
            _city("rome", "sede", "Roma de Gregório Magno, Carlos Magno, reforma gregoriana e papado ocidental."),
            _city("canterbury", "missão/sede", "Missão de Agostinho e sede de Anselmo."),
            _city("mecca", "origem", "Meca do surgimento do Islã."),
            _city("medina", "comunidade", "Medina da Hégira e da comunidade muçulmana inicial."),
            _city("constantinople", "capital/sede", "Capital bizantina: concílios, ícones, cisma, cruzadas e queda de 1453."),
            _city("jerusalem", "cidade santa", "Jerusalém sob governos islâmicos, cruzados e aiúbidas/mamelucos no período."),
            _city("damascus", "capital", "Damasco omíada e centro do Oriente islâmico."),
            _city("alexandria-egypt", "sede", "Alexandria cristã sob governos islâmicos."),
            _city("cordoba", "capital", "Córdoba de al-Andalus."),
            _city("whitby", "sínodo", "Whitby e a decisão sobre a Páscoa."),
            _city("poitiers", "batalha/região", "Região de Tours/Poitiers, batalha de 732."),
            _city("nicaea", "concílio", "Niceia II, restauração dos ícones em 787."),
            _city("aachen", "corte", "Aachen carolíngia."),
            _city("great-moravia-region", "missão/região", "Grande Morávia de Cirilo e Metódio; marcador regional."),
            _city("kiev", "capital", "Kiev da Rus cristianizada."),
            _city("cluny", "abadia", "Cluny e a reforma monástica."),
            _city("canossa", "episódio", "Canossa, penitência de Henrique IV."),
            _city("worms", "concordata", "Worms, concordata de 1122."),
            _city("bologna", "universidade", "Bolonha e o estudo do direito."),
            _city("paris", "universidade", "Paris escolástica e mendicante."),
            _city("oxford", "universidade", "Oxford e Wycliffe."),
            _city("clermont", "concílio", "Clermont, convocação da Primeira Cruzada."),
            _city("antioch-syria", "principado/sede", "Antioquia cruzada e sede oriental."),
            _city("venice", "república marítima", "Veneza e a Quarta Cruzada."),
            _city("toulouse", "dissidência/repressão", "Toulouse, cátaros/valdenses e cruzada albigense."),
            _city("assisi", "ordem mendicante", "Assis de Francisco."),
            _city("lyon", "concílio", "Lião II e a tentativa de união de 1274."),
            _city("avignon", "residência papal", "Avignon papal e obediência rival."),
            _city("constance", "concílio", "Constança, fim do cisma e condenação de Hus."),
            _city("prague", "universidade/movimento", "Praga de Hus e dos hussitas."),
            _city("mainz", "imprensa", "Mainz de Gutenberg."),
            _city("granada", "reino/conquista", "Granada conquistada em 1492."),
            _city("seville", "inquisição", "Sevilha, centro inicial da Inquisição espanhola."),
            _city("basel", "imprensa/humanismo", "Basileia de Erasmo e do Novo Testamento grego."),
            _city("wearmouth-jarrow", "mosteiro", "Beda em Wearmouth-Jarrow."),
            _city("bingen", "mosteiro", "Hildegarda no Reno."),
            _city("siena", "mística", "Catarina de Sena."),
        ],
        "routes": [
            _route("Missão romana a Kent (esquemático)", ["rome", "canterbury"],
                   "Origem e destino da missão enviada por Gregório Magno; não reconstrói o trajeto dos monges.",
                   "approximate", route_id="medieval-missao-canterbury", short_label="Roma a Cantuária",
                   timeline_event_id="augustine-canterbury-mission",
                   stop_references=["Roma: envio por Gregório Magno", "Cantuária: estabelecimento em Kent"]),
            _route("Cirilo e Metódio: Constantinopla à Grande Morávia (esquemático)",
                   ["constantinople", "great-moravia-region"],
                   "Origem bizantina e destino regional da missão eslava; trajeto exato não afirmado.",
                   "approximate", route_id="medieval-cirilo-metodio", short_label="Missão eslava",
                   timeline_event_id="cyril-methodius-mission",
                   stop_references=["Constantinopla: envio imperial/patriarcal", "Grande Morávia: missão e tradução"]),
            _route("Primeira Cruzada: Clermont a Jerusalém (marcos, esquemático)",
                   ["clermont", "constantinople", "antioch-syria", "jerusalem"],
                   "Marcos principais de exércitos diferentes; não é uma única coluna nem estrada reconstruída.",
                   "approximate", route_id="medieval-primeira-cruzada", short_label="Primeira Cruzada",
                   timeline_event_ids=["clermont-first-crusade", "jerusalem-crusader-kingdom"],
                   stop_references=["Clermont: convocação de Urbano II", "Constantinopla: passagem e tensão com Bizâncio", "Antioquia: cerco e principado latino", "Jerusalém: conquista de 1099"]),
            _route("Quarta Cruzada: Veneza a Constantinopla (esquemático)", ["venice", "constantinople"],
                   "Origem veneziana e destino constantinopolitano; desvios e escalas omitidos.",
                   "approximate", route_id="medieval-quarta-cruzada", short_label="Quarta Cruzada",
                   timeline_event_id="fourth-crusade-1204",
                   stop_references=["Veneza: transporte e financiamento", "Constantinopla: conquista e saque de 1204"]),
        ],
    },
    {
        "id": "reforma-contrarreforma",
        "timeline_era_id": "reforma",
        "title": "Reforma e Contrarreforma",
        "period_label": "1517–1648 d.C. (das 95 teses à Paz de Vestfália)",
        "summary": "Europa dividida em confissões e cristianismo tornando-se global: "
                   "Wittenberg e Zurique, Genebra e Trento, Londres e Edimburgo, "
                   "missões jesuítas da Ásia ao Brasil, guerras de religião e Vestfália.",
        "uncertainty_note": "Os contornos são esquemáticos e nenhuma fronteira confessional "
                            "ficou parada entre 1517 e 1648: territórios mudaram de religião "
                            "com governantes, guerras e migrações, e minorias viveram sob "
                            "todas as bandeiras. Missões globais aparecem por exemplos nomeados, "
                            "sem afirmar cristianização dos povos alcançados.",
        "sources": [_GETTY_TGN, _ATLAS_ACADEMICOS],
        "territories": [
            _territory("Europa predominantemente católica (esquemático)", "regiao", "#9d0208",
                       _POLY_EUROPA_CATOLICA_REF, "approximate",
                       _SCHEMATIC + " Reúne regiões majoritariamente católicas em momentos diferentes; não afirma ausência de protestantes."),
            _territory("Europa luterana (esquemático)", "regiao", "#457b9d",
                       _POLY_EUROPA_LUTERANA_REF, "approximate",
                       _SCHEMATIC + " Norte e centro alemães e Escandinávia em formação confessional variável."),
            _territory("Centros reformados (esquemático)", "regiao", "#2a9d8f",
                       _POLY_EUROPA_REFORMADA_REF, "approximate",
                       _SCHEMATIC + " Suíça reformada como núcleo; comunidades reformadas existiram muito além do contorno."),
            _territory("Inglaterra anglicana (esquemático)", "reino", "#bc6c25",
                       _POLY_INGLATERRA_REF, "approximate",
                       _SCHEMATIC + " Igreja estabelecida sob a coroa, disputada por católicos e puritanos."),
            _territory("Europa ortodoxa oriental (esquemático)", "regiao", "#6a4c93",
                       _POLY_ORIENTE_ORTODOXO_REF, "approximate",
                       _SCHEMATIC + " Terras ortodoxas sob príncipes russos e polaco-lituanos, em fronteiras móveis."),
            _territory("Império Otomano (esquemático)", "reino", "#588157",
                       _POLY_OTOMANO_REF, "approximate",
                       _SCHEMATIC + " Cristãos ortodoxos, católicos e outros viveram sob governo otomano com estatutos variados."),
        ],
        "cities": [
            _city("wittenberg","origem","95 teses e universidade de Lutero."),
            _city("leipzig","debate","Debate de Leipzig, 1519."),
            _city("worms","dieta","Dieta de Worms, 1521."),
            _city("wartburg-eisenach","tradução","Wartburg, tradução do Novo Testamento."),
            _city("zurich","reforma suíça","Zuínglio, Bullinger e batismos de 1525."),
            _city("marburg","colóquio","Marburgo, 1529."),
            _city("augsburg","confissão/paz","Confissão de 1530 e Paz de 1555."),
            _city("munster","cidade radical/paz","Münster anabatista e Vestfália."),
            _city("london","capital","Reforma inglesa, King James e Westminster."),
            _city("canterbury","sede","Cranmer e sede arquiepiscopal."),
            _city("oxford","universidade","Tyndale e tradutores ingleses."),
            _city("geneva","cidade reformada","Calvino, Ordenanças e Serveto."),
            _city("strasbourg","ponte reformada","Bucer e exílio de Calvino."),
            _city("basel","imprensa/refúgio","Erasmo, Calvino e impressão reformada."),
            _city("trent","concílio","Concílio de Trento."),
            _city("regensburg","colóquio","Ratisbona, 1541."),
            _city("rome","sede papal","Roma papal, jesuítas e Inquisição romana."),
            _city("lisbon","missões","Partida das missões portuguesas."),
            _city("goa","missões","Base jesuíta na Índia."),
            _city("kagoshima","missões","Xavier no Japão."),
            _city("salvador-bahia","missões","Jesuítas no Brasil."),
            _city("mexico-city","missões/colonização","Nova Espanha e Las Casas."),
            _city("edinburgh","reforma escocesa","Knox e Confissão Escocesa."),
            _city("avila","reforma católica","Teresa e Carmelo descalço."),
            _city("heidelberg","catecismo","Catecismo de Heidelberg."),
            _city("antwerp","iconoclasmo","Países Baixos espanhóis."),
            _city("amsterdam","refúgio/batistas","Batistas e dissidentes."),
            _city("paris","capital/massacre","São Bartolomeu e guerras de religião."),
            _city("nantes","édito","Édito de Nantes."),
            _city("dordrecht","sínodo","Sínodo de Dort."),
            _city("leiden","exílio","Peregrinos e Armínio."),
            _city("plymouth-massachusetts","colônia","Plymouth dos peregrinos."),
            _city("prague","guerra","Início da Guerra dos Trinta Anos."),
            _city("osnabruck","paz","Vestfália."),
            _city("constantinople","patriarcado","Cirilo Lucaris sob governo otomano."),
            _city("seville","inquisição","Inquisição espanhola."),
        ],
        "routes": [
            _route("Lutero: Wittenberg, Worms e Wartburg (esquemático)",
                   ["wittenberg", "worms", "wartburg-eisenach"],
                   "Marcos da ruptura e da tradução; não reconstrói o trajeto nem o sequestro encenado.",
                   "approximate", route_id="reforma-lutero-worms-wartburg", short_label="Lutero a Worms",
                   timeline_event_ids=["worms", "luther-german-new-testament"],
                   stop_references=["Wittenberg: 95 teses e universidade", "Worms: Dieta de 1521", "Wartburg: tradução do Novo Testamento"]),
            _route("Calvino: Paris, Basileia, Genebra e Estrasburgo (esquemático)",
                   ["paris", "basel", "geneva", "strasbourg"],
                   "Fuga, Institutas, Genebra e exílio; marcos, não estrada reconstruída.",
                   "approximate", route_id="reforma-calvino-genebra", short_label="Calvino a Genebra",
                   timeline_event_ids=["calvin-institutes", "geneva-ordinances"],
                   stop_references=["Paris: formação e fuga", "Basileia: Institutas de 1536", "Genebra: Ordenanças de 1541", "Estrasburgo: exílio e Bucer"]),
            _route("Missões jesuítas: Lisboa, Goa e Japão (exemplos, esquemático)",
                   ["lisbon", "goa", "kagoshima"],
                   "Exemplos nomeados de uma rede global; não é uma única viagem nem mapa de cristianização.",
                   "approximate", route_id="reforma-missoes-jesuitas", short_label="Missões jesuítas",
                   timeline_event_id="global-catholic-missions",
                   stop_references=["Lisboa: partida sob padroado português", "Goa: base na Índia", "Kagoshima: Xavier no Japão, 1549"]),
            _route("Peregrinos: Leiden a Plymouth (esquemático)",
                   ["leiden", "plymouth-massachusetts"],
                   "Origem do exílio e destino colonial; travessia atlântica simplificada.",
                   "approximate", route_id="reforma-peregrinos-mayflower", short_label="Mayflower",
                   timeline_event_id="mayflower-pilgrims",
                   stop_references=["Leiden: exílio dos separados ingleses", "Plymouth: fundação em terra wampanoag"]),
        ],
    },
    {
        "id": "ortodoxia-pietismo-avivamentos",
        "timeline_era_id": "pos_reforma",
        "title": "Ortodoxia, pietismo e avivamentos",
        "period_label": "1648–1800 d.C. (de Vestfália ao fim do século XVIII)",
        "summary": "Europa confessional e cristianismo atlântico e global: "
                   "Londres e Amsterdã, Halle e Herrnhut, Recife e Palmares, "
                   "Congo e Tranquebar, Lisboa e Paris, avivamentos, tolerância "
                   "limitada, escravidão e abolicionismo nascente.",
        "uncertainty_note": "Os contornos são esquemáticos e nenhuma fronteira "
                            "confessional ficou parada entre 1648 e 1800: "
                            "minorias viveram sob todas as bandeiras, a "
                            "tolerância foi desigual e revogável, e missões e "
                            "avivamentos aparecem por exemplos nomeados, sem "
                            "afirmar cristianização dos povos alcançados. "
                            "Nas Américas e na África, colonização e escravidão "
                            "fazem parte do mapa, não são pano de fundo neutro.",
        "sources": [_GETTY_TGN, _ATLAS_ACADEMICOS],
        "territories": [
            _territory("Europa predominantemente católica (esquemático)", "regiao", "#9d0208",
                       _POLY_EUROPA_CATOLICA_REF, "approximate",
                       _SCHEMATIC + " França, Ibéria, Itália e terras habsburgas; protestantes e jansenistas viveram sob essa bandeira."),
            _territory("Europa luterana e pietista (esquemático)", "regiao", "#457b9d",
                       _POLY_EUROPA_LUTERANA_REF, "approximate",
                       _SCHEMATIC + " Norte e centro alemães e Escandinávia, com Halle e Herrnhut como centros pietistas e morávios."),
            _territory("Centros reformados e de refúgio (esquemático)", "regiao", "#2a9d8f",
                       _POLY_EUROPA_REFORMADA_REF, "approximate",
                       _SCHEMATIC + " Suíça reformada e, além do contorno, Holanda e Genebra como refúgio de dissidentes."),
            _territory("Ilhas Britânicas anglicanas e dissidentes (esquemático)", "reino", "#bc6c25",
                       _POLY_INGLATERRA_REF, "approximate",
                       _SCHEMATIC + " Igreja estabelecida disputada por puritanos, batistas, quakers e metodistas."),
            _territory("Europa ortodoxa oriental (esquemático)", "regiao", "#6a4c93",
                       _POLY_ORIENTE_ORTODOXO_REF, "approximate",
                       _SCHEMATIC + " Rússia do Santo Sínodo e terras ortodoxas sob príncipes e sob o Império Otomano."),
            _territory("Império Otomano (esquemático)", "reino", "#588157",
                       _POLY_OTOMANO_REF, "approximate",
                       _SCHEMATIC + " Ortodoxos, católicos e outros cristãos viveram sob governo otomano com estatutos variados."),
            _territory("Américas coloniais e cristianismo atlântico (esquemático)", "regiao", "#e76f51",
                       _POLY_AMERICAS_COLONIAIS, "approximate",
                       _SCHEMATIC + " Colônias europeias, povos indígenas, africanos escravizados e igrejas crioulas; não afirma cristianização do continente."),
            _territory("África centro-ocidental cristã e do tráfico (esquemático)", "regiao", "#606c38",
                       _POLY_AFRICA_CENTRO_OCIDENTAL, "approximate",
                       _SCHEMATIC + " Reino do Congo cristão desde 1491 e portos do tráfico atlântico de escravos."),
            _territory("Ásia das missões e das igrejas locais (esquemático)", "regiao", "#264653",
                       _POLY_ASIA_MISSOES, "approximate",
                       _SCHEMATIC + " Exemplos nomeados na Índia; China e Coreia aparecem pelas cidades, sem contorno de cristianização."),
        ],
        "cities": [
            _city("london","capital/dissidência","Commonwealth, dissidentes, Whitefield e abolicionismo."),
            _city("oxford","universidade","Wesley e o Clube Santo."),
            _city("bristol","pregação ao ar livre","Whitefield e Wesley entre os mineiros."),
            _city("bedford","prisão de Bunyan","Bunyan preso e O Peregrino."),
            _city("gloucester","escolas dominicais","Robert Raikes."),
            _city("kettering","missões batistas","Fundação da Sociedade Missionária Batista, 1792."),
            _city("liverpool","tráfico de escravos","Porto do tráfico britânico."),
            _city("edinburgh","Escócia presbiteriana","Igreja da Escócia e dissidências."),
            _city("amsterdam","refúgio/imprensa","Spinoza, batistas e refugiados."),
            _city("leiden","universidade/refúgio","Peregrinos e universidade."),
            _city("the-hague","Spinoza","Últimos anos de Spinoza."),
            _city("paris","capital católica","Jansenismo, huguenotes e Revolução."),
            _city("port-royal-des-champs","jansenismo","Port-Royal de Pascal."),
            _city("nantes","édito revogado","Édito de Nantes e sua revogação."),
            _city("berlin","refúgio huguenote","Huguenotes na Prússia; Schleiermacher."),
            _city("frankfurt-main","pietismo","Conventículos de Spener."),
            _city("halle","instituições pietistas","Francke, orfanato e Bíblia barata."),
            _city("herrnhut","morávios","Comunidade de Zinzendorf."),
            _city("wittenberg","ortodoxia luterana","Universidade luterana de referência."),
            _city("geneva","cidade reformada","Refúgio reformado e ortodoxia de Turretin."),
            _city("zurich","cidade reformada","Igreja reformada suíça."),
            _city("rome","sede papal","Romas de Cum occasione, Unigenitus e da supressão jesuíta."),
            _city("vienna","capital habsburga","Monarquia católica dos Habsburgos."),
            _city("madrid","capital católica","Monarquia católica espanhola."),
            _city("lisbon","terremoto/Pombal","Terremoto de 1755 e expulsão dos jesuítas."),
            _city("constantinople","patriarcado","Ortodoxos sob governo otomano."),
            _city("jerusalem","sínodo de 1672","Confissão de Dositeu."),
            _city("moscow","patriarcado abolido","Fim do patriarcado russo."),
            _city("st-petersburg","capital de Pedro","Santo Sínodo e Estado russo."),
            _city("recife","Brasil holandês","Recife de Nassau e sinagoga Kahal Zur Israel."),
            _city("palmares-region","quilombo","Região do quilombo de Palmares."),
            _city("salvador-bahia","Brasil colonial","Capital colonial e igrejas do Brasil português."),
            _city("rio-de-janeiro","Brasil colonial","Jesuítas e Brasil pombalino."),
            _city("mbanza-kongo","reino do Congo","Capital do Congo cristão de Kimpa Vita."),
            _city("luanda","tráfico atlântico","Porto do tráfico para o Brasil."),
            _city("cape-town","refúgio huguenote","Huguenotes no Cabo a partir de 1688."),
            _city("philadelphia","Pensilvânia","Penn, quakers e independência."),
            _city("boston","Nova Inglaterra","Despertamento e Whitefield."),
            _city("northampton-massachusetts","Edwards","Pastorado de Jonathan Edwards."),
            _city("salem-massachusetts","Salém 1692","Julgamentos de bruxaria."),
            _city("savannah","Geórgia","Wesley e Whitefield na Geórgia."),
            _city("new-york","Nova Amsterdã","Judeus do Recife e liberdade religiosa."),
            _city("stockbridge-massachusetts","missão indígena","Brainerd e Edwards entre indígenas."),
            _city("tranquebar","missão na Índia","Ziegenbalg e o tâmil."),
            _city("serampore","missão de Carey","Imprensa de Serampore."),
            _city("copenhagen","patrocínio dinamarquês","Missão de Tranquebar."),
            _city("beijing","China imperial","Ritos chineses e batismo de Yi Seung-hun."),
            _city("seoul","Coreia Joseon","Igreja leiga coreana nascente."),
            _city("pendle-hill","Fox 1652","Visão de George Fox."),
            _city("southampton-watts","Watts","Cidade natal de Isaac Watts."),
        ],
        "routes": [
            _route("Êxodo huguenote: Nantes, Amsterdã e Berlim (exemplos, esquemático)",
                   ["nantes", "amsterdam", "berlin"],
                   "Exemplos nomeados de refúgio após 1685; não é uma única viagem nem o mapa inteiro da diáspora.",
                   "approximate", route_id="pos-reforma-exodo-huguenote", short_label="Êxodo huguenote",
                   timeline_event_id="revocation-edict-nantes",
                   stop_references=["Nantes: édito de 1598 revogado em 1685", "Amsterdã: refúgio e imprensa", "Berlim: acolhida prussiana aos huguenotes"]),
            _route("Morávios: Herrnhut, Londres e Savannah (esquemático)",
                   ["herrnhut", "london", "savannah"],
                   "Marcos da rede morávia e do encontro com Wesley; não reconstrói travessias.",
                   "approximate", route_id="pos-reforma-moravios", short_label="Morávios",
                   timeline_event_ids=["herrnhut-moravian-renewal", "wesley"],
                   stop_references=["Herrnhut: comunidade renovada", "Londres: sociedade morávia e Aldersgate", "Savannah: missão na Geórgia"]),
            _route("Whitefield atlântico: Londres, Boston e Savannah (esquemático)",
                   ["london", "boston", "savannah"],
                   "Eixo das viagens de pregação de Whitefield; travessias simplificadas.",
                   "approximate", route_id="pos-reforma-whitefield-atlantico", short_label="Whitefield atlântico",
                   timeline_event_ids=["whitefield-open-air", "first-great-awakening"],
                   stop_references=["Londres: pregação ao ar livre", "Boston: Despertamento", "Savannah: orfanato Bethesda"]),
            _route("Carey: Kettering, Londres e Serampore (esquemático)",
                   ["kettering", "london", "serampore"],
                   "Fundação da sociedade, embarque e base na Índia; não é a rota marítima reconstruída.",
                   "approximate", route_id="pos-reforma-carey-india", short_label="Carey à Índia",
                   timeline_event_id="carey-modern-missions",
                   stop_references=["Kettering: sociedade missionária, 1792", "Londres: embarque", "Serampore: tradução e imprensa"]),
        ],
    },
    {
        "id": "missoes-abolicao-novos-movimentos",
        "timeline_era_id": "moderna",
        "title": "Missões, abolição e novos movimentos",
        "period_label": "1800–1914 d.C. (de Cane Ridge a Edimburgo)",
        "summary": "Cristianismo global sob impérios e avivamentos: sociedades "
                   "bíblicas e missões, abolição e igrejas negras, Brasil "
                   "protestante nascente, novos movimentos, crítica histórica, "
                   "Darwin, dogmas, evangelho social, fundamentalismo e "
                   "pentecostalismo nascente.",
        "uncertainty_note": "Os contornos são esquemáticos e os impérios "
                            "coloniais mudaram o mapa várias vezes entre 1800 "
                            "e 1914. Missões aparecem por exemplos nomeados, "
                            "sem afirmar cristianização dos povos alcançados; "
                            "colonização, escravidão e racismo fazem parte "
                            "do mapa, não são pano de fundo neutro, e igrejas "
                            "locais africanas, asiáticas e latino-americanas "
                            "são agentes, não só receptoras.",
        "sources": [_GETTY_TGN, _ATLAS_ACADEMICOS],
        "territories": [
            _territory("Europa das igrejas históricas e novos movimentos (esquemático)", "regiao", "#9d0208",
                       _POLY_EUROPA_MOD, "approximate",
                       _SCHEMATIC + " Católicos, ortodoxos, protestantes históricos, avivamentos e teologia liberal disputando o mesmo continente."),
            _territory("América do Norte revivalista e escravocrata (esquemático)", "regiao", "#bc6c25",
                       _POLY_AMERICA_NORTE_MOD, "approximate",
                       _SCHEMATIC + " Avivamentos, escravidão e emancipação, igrejas negras e novos movimentos."),
            _territory("América Latina católica e protestantismo nascente (esquemático)", "regiao", "#2a9d8f",
                       _POLY_AMERICA_LATINA_MOD, "approximate",
                       _SCHEMATIC + " Catolicismo oficial ou majoritário, escravidão até 1888 no Brasil e missões protestantes pequenas."),
            _territory("África sob partilha colonial e igrejas africanas (esquemático)", "regiao", "#606c38",
                       _POLY_AFRICA_MOD, "approximate",
                       _SCHEMATIC + " Partilha de Berlim, missões sob impérios e liderança cristã africana nomeada."),
            _territory("Ásia das missões e das igrejas locais (esquemático)", "regiao", "#264653",
                       _POLY_ASIA_MOD, "approximate",
                       _SCHEMATIC + " Exemplos nomeados na Birmânia, China, Coreia e Índia; sem contorno de cristianização."),
            _territory("Império Otomano (esquemático)", "reino", "#588157",
                       _POLY_OTOMANO_REF, "approximate",
                       _SCHEMATIC + " Cristãos ortodoxos, católicos e protestantes sob governo otomano em declínio."),
        ],
        "cities": [
            _city("cane-ridge-kentucky","acampamento","Cane Ridge, 1801."),
            _city("london","missões/império","Sociedades bíblicas, abolição e Exército de Salvação."),
            _city("liverpool","tráfico","Porto do tráfico britânico."),
            _city("rio-de-janeiro","Brasil","Corte, presbiterianos e abolição."),
            _city("salvador-bahia","Brasil","Brasil católico e escravocrata."),
            _city("recife","Brasil","Nordeste e abolicionismo."),
            _city("yangon","Birmânia","Missão de Judson."),
            _city("philadelphia","igreja negra","Richard Allen e a AME."),
            _city("new-york","EUA","Milleritas, Moody e Mott."),
            _city("palmyra-new-york","mórmons","Origens SUD."),
            _city("salt-lake-city","mórmons","Utah dos santos dos últimos dias."),
            _city("oxford","universidade","Movimento de Oxford e Darwin."),
            _city("tuebingen","universidade","Strauss."),
            _city("boston","EUA","Missões americanas e adventismo."),
            _city("hamburg","diaconia","Wichern."),
            _city("nanjing","Taiping","Capital taiping."),
            _city("rome","sede papal","Pio IX e Vaticano I."),
            _city("paris","França","Catolicismo francês."),
            _city("cape-town","África austral","Livingstone."),
            _city("luanda","tráfico","Angola e tráfico atlântico."),
            _city("quelimane","Moçambique","Travessia de Livingstone."),
            _city("downe-kent","Darwin","Casa de Darwin."),
            _city("lagos","Níger","Crowther."),
            _city("freetown","libertos","Serra Leoa."),
            _city("shanghai","China","Porto de tratado e missões."),
            _city("beijing","China","Boxer e corte Qing."),
            _city("washington-dc","EUA","Emancipação."),
            _city("atlanta","igrejas negras","Escolas e igrejas negras."),
            _city("keswick","santidade","Convenções de Keswick."),
            _city("brussels","Congo","Leopoldo II."),
            _city("mbanza-kongo","Congo","Cristianismo congolês antigo."),
            _city("northfield-massachusetts","estudantes","Mount Hermon, 1886."),
            _city("pune","Índia","Ramabai."),
            _city("berlin","Berlim","Conferência de 1885 e Harnack."),
            _city("swansea","Gales","Avivamento de 1904."),
            _city("los-angeles","pentecostalismo","Rua Azusa."),
            _city("chicago","fundamentalismo","Moody e editoras."),
            _city("pyongyang","Coreia","Avivamento de 1907."),
            _city("seoul","Coreia","Igreja coreana."),
            _city("rochester-new-york","evangelho social","Rauschenbusch."),
            _city("edinburgh","missões","Conferência de 1910."),
            _city("oberlin-ohio","Finney","Oberlin College."),
            _city("montego-bay","Jamaica","Sam Sharpe."),
            _city("georgetown-demerara","Demerara","Rebelião de 1823."),
            _city("serampore","Índia","Imprensa missionária."),
            _city("lisbon","Portugal","Corte que partiu para o Rio."),
        ],
        "routes": [
            _route("Judson: Boston, Serampore e Rangoon (esquemático)",
                   ["boston", "serampore", "yangon"],
                   "Envio americano, contato com a Índia missionária e base na Birmânia; não reconstrói a viagem.",
                   "approximate", route_id="moderna-judson-birmania", short_label="Judson à Birmânia",
                   timeline_event_id="judson-burma-missions",
                   stop_references=["Boston: envio missionário americano", "Serampore: imprensa e tradução", "Rangoon: missão na Birmânia"]),
            _route("Livingstone: Cabo, Luanda e Quelimane (esquemático)",
                   ["cape-town", "luanda", "quelimane"],
                   "Marcos da travessia africana de Livingstone; traçado simplificado, não é o itinerário.",
                   "approximate", route_id="moderna-livingstone-africa", short_label="Livingstone na África",
                   timeline_event_id="livingstone-missionary-travels",
                   stop_references=["Cidade do Cabo: base inicial", "Luanda: costa atlântica e tráfico", "Quelimane: fim da travessia"]),
            _route("Hudson Taylor: Londres, Xangai e Pequim (esquemático)",
                   ["london", "shanghai", "beijing"],
                   "Envio, porto de tratado e interior chinês como exemplos; não é uma única viagem.",
                   "approximate", route_id="moderna-taylor-china", short_label="Taylor à China",
                   timeline_event_id="hudson-taylor-china-inland-mission",
                   stop_references=["Londres: fundação da missão", "Xangai: porto de chegada", "Pequim: interior e corte Qing"]),
            _route("Azusa e a expansão pentecostal (exemplos, esquemático)",
                   ["los-angeles", "chicago", "new-york"],
                   "Exemplos nomeados da difusão pentecostal nos EUA; o movimento também nasceu em outros focos.",
                   "approximate", route_id="moderna-azusa-expansao", short_label="Expansão de Azusa",
                   timeline_event_id="azusa",
                   stop_references=["Los Angeles: Rua Azusa, 1906", "Chicago: difusão e editoras", "Nova York: difusão urbana"]),
        ],
    },
    {
        "id": "guerras-pentecostalismo-sul-global",
        "timeline_era_id": "contemporanea",
        "title": "Guerras, pentecostalismo e Sul global",
        "period_label": "1914–hoje (da Grande Guerra à fé digital)",
        "summary": "Cristianismo global em um século de guerras e avivamentos: "
                   "perseguições e mártires, ecumenismo e Vaticano II, direitos "
                   "civis, libertação e missão integral, pentecostalismo "
                   "brasileiro e do Sul global, mídia, abusos, pandemia e IA.",
        "uncertainty_note": "Os contornos são esquemáticos e as fronteiras "
                            "mudaram várias vezes no século XX. O centro de "
                            "gravidade cristão se deslocou para África, Ásia e "
                            "América Latina, mas nenhum contorno afirma "
                            "cristianização de um povo; perseguição, guerra e "
                            "secularização fazem parte do mapa, e números de "
                            "mortos e fiéis são estimativas debatidas.",
        "sources": [_GETTY_TGN, _ATLAS_ACADEMICOS],
        "territories": [
            _territory("Europa secularizada e de memória cristã (esquemático)", "regiao", "#9d0208",
                       _POLY_EUROPA_CONT, "approximate",
                       _SCHEMATIC + " Guerras mundiais, Shoah, ecumenismo, secularização e acolhimento de refugiados."),
            _territory("Rússia e espaço pós-soviético (esquemático)", "regiao", "#6a040f",
                       _POLY_RUSSIA_CONT, "approximate",
                       _SCHEMATIC + " Perseguição soviética, renascimento pós-1991 e guerra na Ucrânia."),
            _territory("América do Norte evangelical e plural (esquemático)", "regiao", "#bc6c25",
                       _POLY_AMERICA_NORTE_CONT, "approximate",
                       _SCHEMATIC + " Fundamentalismo e neoevangelicalismo, direitos civis, televangelismo e megaigrejas."),
            _territory("América Latina pentecostal e católica (esquemático)", "regiao", "#2a9d8f",
                       _POLY_AMERICA_LATINA_CONT, "approximate",
                       _SCHEMATIC + " Pentecostalismo brasileiro em três ondas, libertação e catolicismo popular."),
            _territory("África cristã majoritária em crescimento (esquemático)", "regiao", "#606c38",
                       _POLY_AFRICA_CONT, "approximate",
                       _SCHEMATIC + " Igrejas independentes africanas, pentecostalismo e genocídio em Ruanda."),
            _territory("Ásia das igrejas sob pressão e crescimento (esquemático)", "regiao", "#264653",
                       _POLY_ASIA_CONT, "approximate",
                       _SCHEMATIC + " China perseguida e crescente, Coreia missionária; exemplos nomeados, sem contorno de cristianização."),
            _territory("Oriente Médio de comunidades antigas sob ameaça (esquemático)", "regiao", "#588157",
                       _POLY_ORIENTE_MEDIO_CONT, "approximate",
                       _SCHEMATIC + " Cristãos históricos do Iraque e da Síria sob o ISIS e êxodos recentes."),
        ],
        "cities": [
            _city("belem-para","pentecostalismo","Assembleia de Deus, 1911."),
            _city("sao-paulo","Brasil","Congregação Cristã e megaigrejas."),
            _city("rio-de-janeiro","Brasil","Igreja Universal e política."),
            _city("brasilia","Brasil","Capital e bancada evangélica."),
            _city("sarajevo","1914","Atentado que deflagrou a Grande Guerra."),
            _city("berlin","Alemanha","Guerras, Barmen e Muro."),
            _city("paris","França","Grande Guerra e refugiados."),
            _city("london","Inglaterra","Guerras e Stott."),
            _city("petrograd","Rússia","Revolução de 1917."),
            _city("moscow","Rússia","Perseguição e patriarcado."),
            _city("basel","Suíça","Karl Barth."),
            _city("nkamba","Congo","Kimbangu."),
            _city("kinshasa","Congo","Igrejas congolesas."),
            _city("lagos","Nigéria","Igrejas africanas."),
            _city("dayton-tennessee","EUA","Julgamento Scopes."),
            _city("mexico-city","México","Guerra Cristera."),
            _city("wuppertal-barmen","Alemanha","Barmen, 1934."),
            _city("oswiecim-auschwitz","Shoah","Auschwitz-Birkenau."),
            _city("amsterdam","Holanda","CMI, 1948."),
            _city("geneva","Suíça","Ecumenismo."),
            _city("beijing","China","Três Autonomias e Revolução Cultural."),
            _city("shanghai","China","Igrejas chinesas."),
            _city("fuzhou","China","Watchman Nee."),
            _city("tulsa","EUA","Televangelismo."),
            _city("los-angeles","EUA","Graham, Aimee e megaigrejas."),
            _city("van-nuys","EUA","Renovação carismática."),
            _city("rome","Vaticano","Vaticano II, papas e abusos."),
            _city("birmingham-alabama","EUA","King, 1963."),
            _city("atlanta","EUA","Igrejas negras."),
            _city("washington-dc","EUA","Direitos civis e 11 de setembro."),
            _city("medellin","Colômbia","Medellín, 1968."),
            _city("san-salvador","El Salvador","Romero."),
            _city("lausanne","Suíça","Lausanne, 1974."),
            _city("south-barrington","EUA","Willow Creek."),
            _city("chicago","EUA","Neoevangelicalismo e megaigrejas."),
            _city("philadelphia-ordination","EUA","Ordenações de 1974."),
            _city("new-york","EUA","11 de setembro e mídia."),
            _city("krakow","Polônia","João Paulo II."),
            _city("leipzig","Alemanha","Orações de 1989."),
            _city("kigali","Ruanda","Genocídio de 1994."),
            _city("boston","EUA","Spotlight, 2002."),
            _city("cape-town","África do Sul","Tutu e Lausanne III."),
            _city("seoul","Coreia","Igreja coreana e fé digital."),
            _city("buenos-aires","Argentina","Papa Francisco."),
            _city("mosul","Iraque","Perseguição do ISIS."),
            _city("damascus","Síria","Cristãos sírios."),
            _city("athens","Grécia","Refugiados, 2015."),
            _city("kyiv","Ucrânia","Guerra desde 2022."),
            _city("pune","Índia","Madre Teresa e Ramabai."),
        ],
        "routes": [
            _route("Pentecostalismo ao Brasil: Chicago, Belém e São Paulo (esquemático)",
                   ["chicago", "belem-para", "sao-paulo"],
                   "Raízes americanas e fundações brasileiras como exemplos; não reconstrói viagens.",
                   "approximate", route_id="contemp-pentecostalismo-brasil", short_label="Pentecostalismo ao Brasil",
                   timeline_event_id="brazil-pentecostal-roots",
                   stop_references=["Chicago: avivamento pentecostal americano", "Belém: Assembleia de Deus, 1911", "São Paulo: Congregação Cristã, 1910"]),
            _route("Perseguição e resistência: Petrogrado, Moscou e Kyiv (esquemático)",
                   ["petrograd", "moscow", "kyiv"],
                   "Revolução, perseguição soviética e guerra atual como marcos nomeados.",
                   "approximate", route_id="contemp-russia-ucrania", short_label="Rússia e Ucrânia",
                   timeline_event_id="ukraine-war-churches-2022",
                   stop_references=["Petrogrado: Revolução de 1917", "Moscou: perseguição e patriarcado", "Kyiv: guerra desde 2022"]),
            _route("Missão integral: Medellín, Lausanne e Cidade do Cabo (esquemático)",
                   ["medellin", "lausanne", "cape-town"],
                   "Libertação, Pacto de Lausanne e Sul global como marcos de um mesmo debate missionário.",
                   "approximate", route_id="contemp-missao-integral", short_label="Missão integral",
                   timeline_event_id="cape-town-global-south-2010",
                   stop_references=["Medellín: opção pelos pobres, 1968", "Lausanne: Pacto de 1974", "Cidade do Cabo: Lausanne III, 2010"]),
            _route("Êxodo do Oriente Médio: Mosul, Damasco e Atenas (esquemático)",
                   ["mosul", "damascus", "athens"],
                   "Perseguição do ISIS e rotas de refugiados como exemplos nomeados; não é uma única rota.",
                   "approximate", route_id="contemp-exodo-oriente-medio", short_label="Êxodo do Oriente Médio",
                   timeline_event_id="isis-persecution-2014",
                   stop_references=["Mosul: expulsão de 2014", "Damasco: cristãos sírios", "Atenas: chegada de refugiados, 2015"]),
        ],
    },
]

# ---------------------------------------------------------------------------
# Ligação rota -> eventos da linha do tempo (decisão editorial, 2026-12-24).
# As 49 rotas narrativas já existiam curadas, com paradas e ordem; só as 4
# de Paulo estavam ligadas a evento. Esta tabela liga as outras 45 sem dado
# novo nem ponto inventado: selecionar o evento mostra só os locais da rota.
# Evento guarda-chuva reúne várias rotas (abas no frontend); rota que cobre
# mais de um evento aparece em todos eles. Chave = nome exato da rota; o
# teste test_todas_as_rotas_ligadas_a_eventos garante cobertura total.
# ---------------------------------------------------------------------------
_ROUTE_EVENT_LINKS = {
    # Patriarcas — "patriarchs" é guarda-chuva (Gn 12-25): abre as 2 rotas
    # de Abraão em abas, sem forçar uma só.
    "Jornada de Abraão (ordem do relato)":
        ("abraao-jornada", "Jornada de Abraão", ["patriarchs"]),
    "Jacó: de Berseba a Harã e de volta (esquemático)":
        ("jaco-hara", "Jacó a Harã", ["jacob"]),
    "Abraão desce ao Egito (ordem do relato, esquemático)":
        ("abraao-egito", "Abraão ao Egito", ["patriarchs"]),
    "José e a família de Jacó rumo ao Egito (esquemático)":
        ("jose-egito", "José ao Egito", ["joseph-egypt"]),
    # Êxodo/conquista — as 3 hipóteses de rota são alternativas discutidas:
    # abrem juntas, rotuladas como hipótese, nenhuma vira "a" rota.
    "Do Egito a Jericó (ordem do relato, esquemático)":
        ("egito-jerico", "Do Egito a Jericó", ["exodus", "sinai-wilderness"]),
    "Hipótese discutida: rota do norte (caminho dos filisteus), evitada":
        ("exodo-hipotese-norte", "Hipótese: norte",
         ["exodus", "red-sea-crossing"]),
    "Hipótese discutida: rota central pelo Sinai":
        ("exodo-hipotese-central", "Hipótese: central",
         ["exodus", "red-sea-crossing"]),
    "Hipótese discutida: rota do sul (golfo de Aqaba)":
        ("exodo-hipotese-sul", "Hipótese: sul",
         ["exodus", "red-sea-crossing"]),
    # "conquest-canaan" é guarda-chuva: abre centro/norte/sul em abas.
    "Campanha de Josué no centro (esquemático)":
        ("josue-centro", "Josué: centro", ["jericho-fall", "conquest-canaan"]),
    "Campanha de Josué no norte (esquemático)":
        ("josue-norte", "Josué: norte",
         ["joshua-northern-campaign", "conquest-canaan"]),
    "Campanhas de Josué no sul (esquemático)":
        ("josue-sul", "Josué: sul",
         ["joshua-southern-campaign", "conquest-canaan"]),
    # Juízes e monarquia unida
    "Sansão na fronteira filisteia (esquemático)":
        ("sansao", "Sansão", ["samson-philistines"]),
    "Débora, Baraque e Gideão no norte (esquemático)":
        ("debora-gideao-norte", "Débora e Gideão",
         ["deborah-barak", "gideon-abimelech"]),
    "Gideão na Transjordânia (esquemático)":
        ("gideao-transjordania", "Gideão na Transjordânia",
         ["gideon-abimelech"]),
    "Migração da tribo de Dã (esquemático)":
        ("migracao-da", "Migração de Dã", ["judges-epilogue-dan"]),
    "Circuito de Samuel (esquemático)":
        ("circuito-samuel", "Circuito de Samuel", ["eli-samuel-transition"]),
    "De Dã a Berseba (eixo do reino, esquemático)":
        ("da-berseba", "De Dã a Berseba", ["david-kingdom-united", "david"]),
    "Campanhas de Davi ao norte (esquemático)":
        ("campanhas-davi", "Campanhas de Davi", ["david"]),
    "Obras de Salomão: cidades fortificadas (esquemático)":
        ("obras-salomao", "Obras de Salomão",
         ["solomon-later-reign", "solomon"]),
    "Expedições marítimas de Salomão (origem–porto, esquemático)":
        ("expedicoes-salomao", "Expedições de Salomão",
         ["solomon-later-reign", "solomon"]),
    # Reinos divididos — "kingdom-split" abre os dois eixos (Norte e Judá).
    "Eixo do reino do Norte (esquemático)":
        ("eixo-norte", "Eixo do Norte", ["kingdom-split", "omri-samaria"]),
    "Judá: de Jerusalém ao sul (esquemático)":
        ("juda-sul", "Judá ao sul", ["kingdom-split"]),
    "Elias: do Carmelo ao deserto (esquemático)":
        ("elias-carmelo", "Elias", ["elijah-carmel", "omri-ahab-elijah"]),
    "Expansão assíria até Samaria (origem–destino, esquemático)":
        ("expansao-assiria", "Expansão assíria",
         ["samaria", "tiglath-pileser-annexations", "hosea-northern-kingdom"]),
    # Exílio
    "Deportação para a Babilônia (origem–destino, esquemático)":
        ("deportacao-babilonia", "Deportação",
         ["jerusalem-586", "jerusalem-597"]),
    "Fuga para o Egito (esquemático)":
        ("fuga-egito-exilio", "Fuga ao Egito", ["gedaliah-assassination"]),
    "Campanhas babilônicas no Levante (esquemático)":
        ("campanhas-babilonicas", "Campanhas babilônicas",
         ["carchemish-605", "judah-first-babylonian-subjugation",
          "jerusalem-586"]),
    # Persa
    "Retorno da Babilônia a Jerusalém (origem–destino, esquemático)":
        ("retorno-babilonia", "Retorno", ["return"]),
    "Neemias: de Susã a Jerusalém (origem–destino, esquemático)":
        ("neemias-susa", "Neemias", ["nehemiah-wall"]),
    "Madeira do Líbano para o templo (esquemático)":
        ("madeira-libano", "Madeira do Líbano",
         ["return", "second-temple-completed"]),
    "Entre as cortes persas (esquemático)":
        ("cortes-persas", "Cortes persas",
         ["esther-persian-court", "purim-established"]),
    # Helenístico
    "Do Egito ptolemaico a Jerusalém (esquemático)":
        ("egito-ptolemaico", "Egito ptolemaico", ["ptolemaic-control"]),
    "Da Síria selêucida a Jerusalém (esquemático)":
        ("siria-seleucida", "Síria selêucida", ["seleucid-control-judea"]),
    "Alexandre pela costa até o Egito (esquemático)":
        ("alexandre-costa", "Alexandre", ["alexander", "alexander-levant"]),
    "Campanhas macabeias e expansão hasmoneia (esquemático)":
        ("macabeus", "Macabeus",
         ["maccabees", "hasmonean-independence", "john-hyrcanus"]),
    # Romano/NT — "jesus" é guarda-chuva: abre as rotas do ministério em
    # abas; eventos específicos (nascimento, batismo, cruz) abrem a sua.
    "Ministério na Galileia (marcos, esquemático)":
        ("ministerio-galileia", "Galileia", ["jesus"]),
    "Subida a Jerusalém (esquemático)":
        ("subida-jerusalem", "Subida a Jerusalém",
         ["jesus-crucifixion-resurrection", "jesus"]),
    "Fuga para o Egito e retorno (ordem de Mateus 2, esquemático)":
        ("fuga-egito-jesus", "Fuga ao Egito", ["jesus-birth"]),
    "Batismo e início do ministério (esquemático)":
        ("batismo-jesus", "Batismo", ["jesus-baptism"]),
    "Retirada ao norte: Tiro, Sidom e Cesareia de Filipe (esquemático)":
        ("retirada-norte", "Retirada ao norte", ["jesus"]),
    "Além do Jordão (Peréia) e Decápole (esquemático)":
        ("alem-jordao", "Além do Jordão", ["jesus"]),
    "Subida a Jerusalém passando por Samaria (Lucas, esquemático)":
        ("subida-samaria", "Por Samaria", ["jesus"]),
    # Igreja primitiva (as 4 de Paulo já nascem ligadas na definição)
    "Sete igrejas do Apocalipse (ordem de Ap 2–3)":
        ("sete-igrejas", "Sete igrejas", ["nt-revelation"]),
    "Filipe e Pedro: Samaria, Gaza e a costa (ordem de Atos 8–10)":
        ("filipe-pedro", "Filipe e Pedro", ["pentecost"]),
    "Paulo: Damasco, Tarso e Antioquia (ordem de Atos 9–11)":
        ("paulo-damasco", "Paulo: Damasco–Antioquia", ["paul-conversion"]),
}

for _era in _ERAS:
    for _route_entry in _era["routes"]:
        _link = _ROUTE_EVENT_LINKS.get(_route_entry["name"])
        if _link and not _route_entry["id"]:
            (_route_entry["id"], _route_entry["short_label"],
             _route_entry["timeline_event_ids"]) = _link[0], _link[1], list(_link[2])
# A prisão domiciliar em Roma é o desfecho da viagem a Roma (mesma rota).
for _era in _ERAS:
    for _route_entry in _era["routes"]:
        if _route_entry["id"] == "paulo-roma":
            _route_entry["timeline_event_ids"].append("paul-rome-house-arrest")
        if _route_entry["id"] in ("paulo-1", "paulo-2", "paulo-3", "paulo-roma"):
            # Guarda-chuva "Viagens missionárias de Paulo" abre as 4 em abas.
            _route_entry["timeline_event_ids"].append("paul")
del _era, _route_entry, _link

# ---------------------------------------------------------------------------
# Composição de livros: lugar principal x debate (régua do Lucas,
# 2026-12-24). Inventário: 28 eventos nt-* de composição/panorama.
# Ligados aqui: 16 ligações cobrindo 18 eventos, só onde referência ou
# tradição da maioria sustenta um lugar principal. O mapa abre nesse lugar
# principal; alternativas acadêmicas entram nomeadas como aprofundamento
# debatido, sem esconder a divergência nem vender consenso. Sem maioria/
# lugar seguro (Gálatas, 2 Coríntios, Mateus, Lucas, Atos, Hebreus, Judas,
# 1 Timóteo, Tito e o panorama) o evento continua no mapa geral da época.
# Lugar de composição NÃO é rota: nenhum traçado liga principal a
# alternativa, e ponto só vem do catálogo (Patmos já existia nele).
# ---------------------------------------------------------------------------
_PRINCIPAL_TRADICAO = "Leitura principal — tradição da maioria"
_PRINCIPAL_REFERENCIA = "Leitura principal — referência do texto"
_ALTERNATIVA_DEBATIDA = "Alternativa debatida — aprofundamento"


def _prison_places(book_note):
    return [
        ("rome", "principal", _PRINCIPAL_TRADICAO,
         "Atos 28:16–31; cartas da prisão",
         "Roma é o lugar principal na leitura tradicional da maioria: a "
         "prisão domiciliar de Atos 28 é o cenário clássico das cartas da "
         "prisão. " + book_note),
        ("ephesus", "alternativa_debatida", _ALTERNATIVA_DEBATIDA,
         "Debate acadêmico sobre o local da prisão",
         "Éfeso é proposta acadêmica alternativa para uma prisão de Paulo "
         "não narrada em Atos; muda a datação. Não é a leitura principal "
         "do mapa."),
        ("caesarea-maritima", "alternativa_debatida", _ALTERNATIVA_DEBATIDA,
         "Atos 23–26; debate acadêmico",
         "Cesareia Marítima, onde Paulo ficou preso sob Félix e Festo, "
         "também é proposta alternativa; a datação muda conforme o local."),
    ]


_EVENT_PLACE_LINKS = [
    {"id": "composicao-tiago", "short_label": "Tiago: Jerusalém",
     "title": "Composição de Tiago — Jerusalém (tradição principal)",
     "timeline_event_ids": ["nt-james"],
     "note": "Jerusalém é a leitura principal da tradição, ligada a Tiago, "
             "irmão do Senhor, na comunidade de Jerusalém. Autoria e data "
             "são debatidas; sem essa identificação, o lugar fica aberto.",
     "places": [("jerusalem", "principal", _PRINCIPAL_TRADICAO,
                 "Atos 15; Gálatas 2:9",
                 "Centro da comunidade onde Tiago exercia liderança.")]},
    {"id": "composicao-1tessalonicenses", "short_label": "1 Tessalonicenses: Corinto",
     "title": "Composição de 1 Tessalonicenses — Corinto",
     "timeline_event_ids": ["nt-1thess"],
     "note": "Corinto é o lugar principal: Paulo escreve aos "
             "tessalonicenses durante a permanência coríntia narrada em "
             "Atos 18, depois da passagem por Tessalônica e Bereia.",
     "places": [("corinth", "principal", _PRINCIPAL_REFERENCIA,
                 "Atos 17–18; 1 Tessalonicenses 3:6",
                 "Base de Paulo ao receber as notícias trazidas por Timóteo.")]},
    {"id": "composicao-2tessalonicenses", "short_label": "2 Tessalonicenses: Corinto",
     "title": "Composição de 2 Tessalonicenses — Corinto (tradição principal)",
     "timeline_event_ids": ["nt-2thess"],
     "note": "Na leitura tradicional, pouco depois de 1 Tessalonicenses e "
             "ainda de Corinto. Aprofundamento debatido: parte da pesquisa "
             "considera a carta posterior e pseudônima; nesse caso o lugar "
             "de composição é desconhecido e nenhum outro pino é afirmado.",
     "places": [("corinth", "principal", _PRINCIPAL_TRADICAO,
                 "Atos 18; 2 Tessalonicenses",
                 "Lugar principal se a carta segue de perto a primeira.")]},
    {"id": "composicao-1corintios", "short_label": "1 Coríntios: Éfeso",
     "title": "Composição de 1 Coríntios — Éfeso",
     "timeline_event_ids": ["nt-1cor"],
     "note": "Éfeso é explícito no próprio texto: Paulo diz que ficará "
             "em Éfeso até o Pentecostes. Corinto é a cidade destinatária, "
             "não o lugar de escrita desta carta.",
     "places": [("ephesus", "principal", _PRINCIPAL_REFERENCIA,
                 "1 Coríntios 16:8–9",
                 "Centro do ministério prolongado de Paulo na Ásia.")]},
    {"id": "composicao-romanos", "short_label": "Romanos: Corinto",
     "title": "Composição de Romanos — Corinto",
     "timeline_event_ids": ["nt-romans"],
     "note": "Corinto é a leitura principal, sustentada pelas saudações "
             "e pessoas ligadas a Corinto e Cencreia e pela permanência "
             "de Paulo na Acaia antes de subir a Jerusalém. Roma é a "
             "destinatária, ainda não visitada por ele.",
     "places": [("corinth", "principal", _PRINCIPAL_REFERENCIA,
                 "Romanos 15:25–26; 16:1–2, 23; Atos 20:2–3",
                 "Base coríntia no fim da terceira viagem.")]},
    {"id": "composicao-filipenses", "short_label": "Filipenses: prisão",
     "title": "Composição de Filipenses — prisão (Roma principal)",
     "timeline_event_ids": ["nt-philippians"],
     "note": "A carta é da prisão, sem nomear a cidade. Roma é a leitura "
             "principal da tradição da maioria; Éfeso e Cesareia são "
             "alternativas acadêmicas nomeadas no mapa como debate, sem "
             "vender consenso.",
     "places": _prison_places(
         "Filipenses menciona a guarda pretoriana e a casa de César, "
         "detalhes lidos tradicionalmente em Roma e relidos nas propostas "
         "alternativas.")},
    {"id": "composicao-filemom", "short_label": "Filemom: prisão",
     "title": "Composição de Filemom — prisão (Roma principal)",
     "timeline_event_ids": ["nt-philemon"],
     "note": "Bilhete da prisão ligado a Onésimo e, em muitas "
             "reconstruções, a Colossenses. Roma é a leitura principal da "
             "tradição; Éfeso e Cesareia ficam como debate nomeado.",
     "places": _prison_places(
         "A distância e o retorno de Onésimo são parte do debate sobre "
         "qual prisão é a mais plausível.")},
    {"id": "composicao-colossenses", "short_label": "Colossenses: prisão",
     "title": "Composição de Colossenses — prisão (Roma principal)",
     "timeline_event_ids": ["nt-colossians"],
     "note": "Na leitura tradicional, carta da prisão de Paulo, com Roma "
             "como lugar principal. Aprofundamento debatido: Éfeso e "
             "Cesareia como alternativas e, em parte da pesquisa, autoria "
             "de discípulo paulino posterior — nesse caso, lugar aberto.",
     "places": _prison_places(
         "Colossos é a cidade destinatária; não é o lugar de escrita "
         "afirmado aqui.")},
    {"id": "composicao-efesios", "short_label": "Efésios: prisão",
     "title": "Composição de Efésios — prisão (Roma principal)",
     "timeline_event_ids": ["nt-ephesians"],
     "note": "Agrupada tradicionalmente às cartas da prisão, com Roma "
             "como leitura principal. Aprofundamento debatido: autoria e "
             "data são discutidas e uma composição posterior por discípulo "
             "paulino deixaria o lugar em aberto. Éfeso, no título, é a "
             "destinatária tradicional, não prova do lugar de escrita.",
     "places": _prison_places(
         "A alternativa Éfeso aqui é hipótese de prisão, não o endereço "
         "da carta virando origem.")},
    {"id": "composicao-marcos", "short_label": "Marcos: Roma",
     "title": "Composição de Marcos — Roma (tradição principal)",
     "timeline_event_ids": ["nt-mark"],
     "note": "Roma é a leitura principal da tradição antiga que liga "
             "Marcos a Pedro. Aprofundamento debatido: a pesquisa discute "
             "data e ambiente exatos; outras propostas de lugar existem e "
             "não viram pino sem maioria que as sustente.",
     "places": [("rome", "principal", _PRINCIPAL_TRADICAO,
                 "Tradição de Papias/Eusébio; 1 Pedro 5:13",
                 "Centro romano da tradição sobre Marcos e Pedro.")]},
    {"id": "composicao-1pedro", "short_label": "1 Pedro: Roma",
     "title": "Composição de 1 Pedro — Roma, “Babilônia” (tradição principal)",
     "timeline_event_ids": ["nt-1peter"],
     "note": "A carta fecha com saudações da “Babilônia”, lida pela "
             "tradição da maioria como nome simbólico de Roma. "
             "Aprofundamento debatido: autoria, secretário e data; uma "
             "Babilônia literal é proposta minoritária, sem pino principal.",
     "places": [("rome", "principal", _PRINCIPAL_TRADICAO,
                 "1 Pedro 5:13",
                 "Roma como “Babilônia” da saudação final.")]},
    {"id": "composicao-joao", "short_label": "João: Éfeso",
     "title": "Composição de João — Éfeso (tradição principal)",
     "timeline_event_ids": ["nt-john"],
     "note": "Éfeso é a leitura principal da tradição antiga sobre João "
             "na Ásia. Aprofundamento debatido: a pesquisa fala com mais "
             "cautela de comunidades joaninas da Ásia Menor e de etapas de "
             "composição; a cidade exata é menos certa que a região.",
     "places": [("ephesus", "principal", _PRINCIPAL_TRADICAO,
                 "Tradição de Irineu/Eusébio sobre João na Ásia",
                 "Centro tradicional do círculo joanino.")]},
    {"id": "composicao-cartas-joaninas", "short_label": "Cartas de João: Éfeso",
     "title": "Composição das cartas de João — Éfeso/Ásia (tradição principal)",
     "timeline_event_ids": ["nt-1john", "nt-2john", "nt-3john"],
     "note": "As três cartas são ligadas ao mesmo ambiente joanino da "
             "Ásia, com Éfeso como leitura principal da tradição. "
             "Aprofundamento debatido: ordem, autoria exata e cidade de "
             "cada carta não são consenso.",
     "places": [("ephesus", "principal", _PRINCIPAL_TRADICAO,
                 "Tradição joanina da Ásia",
                 "Ponto principal do ambiente das cartas; não afirma o "
                 "endereço exato de cada uma.")]},
    {"id": "composicao-apocalipse-patmos", "short_label": "Apocalipse: Patmos",
     "title": "Composição de Apocalipse — Patmos",
     "timeline_event_ids": ["nt-revelation"],
     "note": "Patmos é explícito no texto: João diz estar na ilha por "
             "causa da palavra de Deus e do testemunho de Jesus. As sete "
             "igrejas são as destinatárias e ficam na outra aba deste "
             "evento; Patmos não é uma parada de rota entre elas.",
     "places": [("patmos", "principal", _PRINCIPAL_REFERENCIA,
                 "Apocalipse 1:9",
                 "Ilha onde João afirma estar ao receber a visão.")]},
    {"id": "composicao-2timoteo", "short_label": "2 Timóteo: Roma",
     "title": "Composição de 2 Timóteo — prisão em Roma (tradição principal)",
     "timeline_event_ids": ["nt-2timothy"],
     "note": "Na leitura tradicional, é a carta final de Paulo preso em "
             "Roma, perto do fim da vida. Aprofundamento debatido: parte "
             "da pesquisa a lê como composição posterior na tradição "
             "paulina; nesse caso o lugar exato fica aberto.",
     "places": [("rome", "principal", _PRINCIPAL_TRADICAO,
                 "2 Timóteo 1:8, 16–17; 4:6–8",
                 "Prisão romana da leitura tradicional.")]},
    {"id": "composicao-2pedro", "short_label": "2 Pedro: Roma",
     "title": "Composição de 2 Pedro — Roma (tradição principal)",
     "timeline_event_ids": ["nt-2peter"],
     "note": "Roma é a leitura principal da tradição que liga Pedro ao "
             "martírio romano e lê a carta como seu testemunho final. "
             "Aprofundamento debatido: autoria e data são muito discutidas "
             "e uma composição posterior deixaria o lugar em aberto.",
     "places": [("rome", "principal", _PRINCIPAL_TRADICAO,
                 "2 Pedro 1:13–15; tradição do martírio de Pedro",
                 "Centro romano da tradição petrina.")]},
]

# Destino dos apóstolos (2026-12-25): só lugares sustentados ganham pino,
# cada um rotulado pela camada de evidência. Tradições sem lugar seguro ou
# fora do catálogo (Índia de Tomé, Armênia de Bartolomeu, Etiópia de Mateus)
# ficam no conteúdo do evento, sem pino inventado. Sem linha ligando os
# pontos: não é rota, é o fim da geração apostólica em lugares diferentes.
_EVENT_PLACE_LINKS.append({
    "id": "destino-apostolos", "short_label": "Destino dos apóstolos",
    "title": "Destino dos apóstolos — lugares por camada de evidência",
    "timeline_event_ids": ["apostles-destiny"],
    "note": "Jerusalém concentra o que o Novo Testamento e Josefo atestam "
            "(Tiago, filho de Zebedeu; Tiago, irmão do Senhor). Roma e "
            "Éfeso são a tradição antiga sobre Pedro, Paulo e João. "
            "Hierápolis, Patras e Edessa vêm de tradições posteriores e "
            "estão marcadas como debate. Índia, Armênia, Pérsia e Etiópia, "
            "das tradições de Tomé, Bartolomeu, Simão/Tadeu e Mateus, não "
            "ganham pino: lugar exato não é seguro.",
    "places": [
        ("jerusalem", "principal", _PRINCIPAL_REFERENCIA,
         "Atos 12:1–2; Josefo, Antiguidades Judaicas 20.200",
         "Morte de Tiago, filho de Zebedeu (Atos) e de Tiago, irmão do "
         "Senhor (Josefo), atestadas nas fontes mais antigas."),
        ("rome", "principal", _PRINCIPAL_TRADICAO,
         "1 Clemente 5; tradição antiga do martírio de Pedro e Paulo",
         "Roma é a leitura principal da tradição da maioria para o fim "
         "de Pedro e de Paulo, sob Nero."),
        ("ephesus", "principal", _PRINCIPAL_TRADICAO,
         "Tradição de Irineu/Eusébio sobre João na Ásia; Apocalipse 1:9",
         "Éfeso/Ásia é a tradição antiga sobre os últimos anos de João; "
         "Patmos é explícito no Apocalipse."),
        ("patmos", "principal", _PRINCIPAL_REFERENCIA,
         "Apocalipse 1:9",
         "Ilha onde João afirma estar ao receber a visão."),
        ("hierapolis-phrygia", "alternativa_debatida", _ALTERNATIVA_DEBATIDA,
         "Papias e Polícrates citados por Eusébio, História Eclesiástica 3.31, 39",
         "Hierápolis é associada a Filipe pela tradição antiga; se é o "
         "apóstolo ou o evangelista de Atos 6 e 21 é debatido."),
        ("patras", "alternativa_debatida", _ALTERNATIVA_DEBATIDA,
         "Atos de André (tradição posterior)",
         "Patras é o lugar do martírio de André na tradição posterior; "
         "fonte antiga preservada não confirma."),
        ("edessa", "alternativa_debatida", _ALTERNATIVA_DEBATIDA,
         "Doutrina de Adai / Eusébio, História Eclesiástica 1.13 (tradição)",
         "Edessa é ligada a Tadeu/Addai pela tradição siríaca; a carta "
         "de Abgar é considerada lendária pela historiografia."),
    ]})

# ---------------------------------------------------------------------------
# Igreja antiga/patrística (2026-12-25): os 29 eventos c. 100–590 ganham
# mapa filtrado na época "igreja-patristica". Concílio/cidade única abre no
# lugar; perseguição imperial abre por exemplos nomeados (alcance regional,
# sem pino único falso); origem debatida fica só com alternativas nomeadas,
# sem leitura principal. As 21 vidas de autores (registros de duração)
# abrem na(s) sede(s) conhecida(s). Título/data/descrição vêm do evento ou
# da vida já existentes na linha do tempo — sem duplicar conteúdo.
# ---------------------------------------------------------------------------
_EXEMPLO_REGIONAL = "Exemplo nomeado — alcance regional, não o mapa inteiro da medida"
_SEDE_AUTOR = "Sede/atividade conhecida do autor"
_LUGAR_EVENTO = "Lugar do evento"

def _plink(link_id, label, title, event_ids, note, places):
    return {"id": link_id, "short_label": label, "title": title,
            "timeline_event_ids": event_ids, "note": note, "places": places,
            "era_id": "igreja-patristica"}

_PATRISTIC_PLACE_LINKS = [
    _plink("patristica-niceia", "Niceia 325", "Concílio de Niceia — Niceia",
           ["nicaea"], "Cidade única do concílio convocado sob Constantino.",
           [("nicaea", "principal", _LUGAR_EVENTO, "Concílio de 325",
             "Niceia da Bitínia, hoje İznik.")]),
    _plink("patristica-milao", "Milão 313", "Edito de Milão — Milão",
           ["edict-milan"],
           "O acordo de Constantino e Licínio é associado a Milão; o texto foi "
           "depois afixado por Licínio no Oriente, em Nicomédia.",
           [("milan", "principal", _LUGAR_EVENTO, "Acordo de 313",
             "Milão, capital imperial do Ocidente."),
            ("nicomedia", "exemplo", _EXEMPLO_REGIONAL, "Afixação no Oriente",
             "Nicomédia, onde Licínio publicou a medida.")]),
    _plink("patristica-constantinopla-381", "Constantinopla 381",
           "Concílio de Constantinopla — Constantinopla", ["constantinople"],
           "Cidade única do concílio de 381.",
           [("constantinople", "principal", _LUGAR_EVENTO, "Concílio de 381",
             "Nova capital do Oriente.")]),
    _plink("patristica-efeso-431", "Éfeso 431", "Concílio de Éfeso — Éfeso",
           ["ephesus"], "Cidade única do concílio de 431.",
           [("ephesus", "principal", _LUGAR_EVENTO, "Concílio de 431",
             "Éfeso da Ásia, antiga comunidade joanina.")]),
    _plink("patristica-calcedonia", "Calcedônia 451",
           "Concílio de Calcedônia — Calcedônia", ["chalcedon"],
           "Cidade única do concílio de 451, em frente a Constantinopla.",
           [("chalcedon", "principal", _LUGAR_EVENTO, "Concílio de 451",
             "Calcedônia, hoje Kadıköy.")]),
    _plink("patristica-constantinopla-553", "Constantinopla II 553",
           "Segundo Concílio de Constantinopla — Constantinopla",
           ["constantinople-ii"], "Cidade única do concílio de 553.",
           [("constantinople", "principal", _LUGAR_EVENTO, "Concílio de 553",
             "Capital do império oriental.")]),
    _plink("patristica-cartago-397", "Cartago 397",
           "Concílio de Cartago — Cartago", ["carthage-canon"],
           "Concílio regional do Norte da África e sua lista de livros.",
           [("carthage", "principal", _LUGAR_EVENTO, "Concílio de 397",
             "Cartago, grande sede do Ocidente latino.")]),
    _plink("patristica-plinio", "Plínio: Bitínia",
           "Plínio consulta Trajano — Bitínia-Ponto (região)",
           ["pliny-trajan-christians"],
           "Plínio governava a Bitínia-Ponto; o marcador é regional e não "
           "afirma a cidade exata da consulta.",
           [("bithynia-region", "principal", "Região do evento — sem cidade exata afirmada",
             "Cartas de Plínio a Trajano", "Província da Bitínia-Ponto.")]),
    _plink("patristica-policarpo", "Policarpo: Esmirna",
           "Martírio de Policarpo — Esmirna", ["polycarp-martyrdom"],
           "Esmirna é a cidade do bispo e do martírio narrado.",
           [("smyrna", "principal", _LUGAR_EVENTO, "Martírio de Policarpo",
             "Esmirna da Ásia, hoje İzmir.")]),
    _plink("patristica-justino", "Justino: Roma",
           "Martírio de Justino — Roma", ["justin-martyrdom"],
           "Justino ensinava em Roma e ali foi executado.",
           [("rome", "principal", _LUGAR_EVENTO, "Martírio de Justino",
             "Roma, capital do império.")]),
    _plink("patristica-liao-vienne", "Lião e Vienne 177",
           "Perseguição de Lião e Vienne — as duas comunidades",
           ["lyons-vienne-persecution"],
           "As duas comunidades do vale do Ródano atingidas em 177.",
           [("lyon", "principal", _LUGAR_EVENTO, "Mártires de Lião, 177",
             "Lião (Lugduno), capital das Gálias."),
            ("vienne-gaul", "principal", _LUGAR_EVENTO, "Comunidade de Vienne, 177",
             "Vienne do Ródano, ao sul de Lião.")]),
    _plink("patristica-severo", "Severo: alcance regional",
           "Medidas sob Septímio Severo — exemplos nomeados",
           ["severan-persecution"],
           "Alcance e aplicação são debatidos; o mapa mostra exemplos "
           "nomeados, sem pino único fingindo a medida inteira.",
           [("alexandria-egypt", "exemplo", _EXEMPLO_REGIONAL,
             "Alexandria: escola de Orígenes atingida no período",
             "Comunidade e escola alexandrinas."),
            ("carthage", "exemplo", _EXEMPLO_REGIONAL,
             "Cartago: mártires Perpétua e Felicidade (203)",
             "Comunidade de Cartago.")]),
    _plink("patristica-decio", "Décio: alcance regional",
           "Perseguição de Décio — exemplos nomeados", ["decian-persecution"],
           "Medida imperial de sacrifício com certificados; exemplos de "
           "cidades onde o efeito é bem documentado.",
           [("rome", "exemplo", _EXEMPLO_REGIONAL, "Roma: martírio do bispo Fabiano",
             "Comunidade de Roma."),
            ("carthage", "exemplo", _EXEMPLO_REGIONAL, "Cartago: Cipriano e os caídos",
             "Sede de Cipriano."),
            ("alexandria-egypt", "exemplo", _EXEMPLO_REGIONAL,
             "Alexandria: relatos de Dionísio", "Comunidade alexandrina."),
            ("smyrna", "exemplo", _EXEMPLO_REGIONAL, "Esmirna: martírio de Piônio",
             "Comunidade de Esmirna.")]),
    _plink("patristica-valeriano", "Valeriano: alcance regional",
           "Perseguição sob Valeriano — exemplos nomeados",
           ["valerian-persecution"],
           "Editos contra clero e assembleias; exemplos nomeados do alcance.",
           [("carthage", "exemplo", _EXEMPLO_REGIONAL,
             "Cartago: execução de Cipriano (258)", "Sede de Cipriano."),
            ("rome", "exemplo", _EXEMPLO_REGIONAL,
             "Roma: Sisto II e Lourenço (258)", "Comunidade de Roma."),
            ("alexandria-egypt", "exemplo", _EXEMPLO_REGIONAL,
             "Alexandria: exílio de Dionísio", "Comunidade alexandrina.")]),
    _plink("patristica-grande-perseguicao", "Grande Perseguição",
           "Grande Perseguição — Nicomédia e exemplos regionais",
           ["great-persecution"],
           "Os editos partem da corte de Diocleciano em Nicomédia e a "
           "continuidade foi desigual conforme a região, mais branda no "
           "Ocidente; exemplos nomeados, sem alcance fingido.",
           [("nicomedia", "principal", "Lugar de emissão dos editos (303)",
             "Editos afixados em Nicomédia", "Capital oriental de Diocleciano."),
            ("caesarea-maritima", "exemplo", _EXEMPLO_REGIONAL,
             "Cesareia: mártires narrados por Eusébio", "Palestina romana."),
            ("alexandria-egypt", "exemplo", _EXEMPLO_REGIONAL,
             "Alexandria e Egito: perseguição prolongada", "Egito romano.")]),
    _plink("patristica-galerio", "Galério 311",
           "Edito de tolerância de Galério — Oriente (Nicomédia)",
           ["galerius-toleration"],
           "O edito de 311 encerra a perseguição no Oriente de Galério e é "
           "publicado em Nicomédia; a emissão é associada a Sérdica, sem "
           "pino próprio neste catálogo.",
           [("nicomedia", "principal", _LUGAR_EVENTO, "Publicação do edito, 311",
             "Nicomédia da Bitínia.")]),
    _plink("patristica-ponte-milvia", "Ponte Mílvia 312",
           "Batalha da Ponte Mílvia — Roma", ["milvian-bridge"],
           "A batalha acontece junto a Roma, na Ponte Mílvia sobre o Tibre; "
           "o marcador é a cidade, não a ponte exata.",
           [("rome", "principal", _LUGAR_EVENTO, "Batalha de 312",
             "Roma e a Ponte Mílvia.")]),
    _plink("patristica-pacomio", "Pacômio: Alto Egito",
           "Monaquismo comunitário — Alto Egito (região)",
           ["pachomian-monasticism"],
           "Processo gradual no vale do Nilo; marcador regional, sem "
           "mosteiro exato afirmado.",
           [("upper-egypt-region", "principal",
             "Região do evento — sem cidade exata afirmada",
             "Comunidades pacomianas", "Alto Egito (Tebaida).")]),
    _plink("patristica-tessalonica", "Tessalônica 380",
           "Edito de Tessalônica — Tessalônica", ["edict-thessalonica"],
           "Edito de Teodósio I associado a Tessalônica.",
           [("thessalonica", "principal", _LUGAR_EVENTO, "Edito de 380",
             "Tessalônica da Macedônia.")]),
    _plink("patristica-saque-roma", "Saque de Roma 410",
           "Saque de Roma — Roma", ["sack-of-rome-410"],
           "Cidade única do saque visigodo de 410.",
           [("rome", "principal", _LUGAR_EVENTO, "Saque de 410", "Roma.")]),
    _plink("patristica-santa-sofia", "Santa Sofia 537",
           "Reconstrução de Santa Sofia — Constantinopla", ["hagia-sophia-rebuilt"],
           "A basílica de Justiniano fica em Constantinopla.",
           [("constantinople", "principal", _LUGAR_EVENTO, "Reconstrução de 537",
             "Constantinopla, capital do Oriente.")]),
    _plink("patristica-didaque", "Didaquê: origem debatida",
           "Didaquê — origem debatida, sem lugar principal", ["didache"],
           "Data e origem são debatidas; Síria e Egito são propostas "
           "frequentes. Nenhuma vira leitura principal nem pino seguro.",
           [("antioch-syria", "alternativa_debatida", _ALTERNATIVA_DEBATIDA,
             "Proposta: Síria (Antioquia como referência regional)",
             "Ponto representativo da proposta síria, não endereço afirmado."),
            ("alexandria-egypt", "alternativa_debatida", _ALTERNATIVA_DEBATIDA,
             "Proposta: Egito (Alexandria como referência regional)",
             "Ponto representativo da proposta egípcia, não endereço afirmado.")]),
    _plink("patristica-marciao", "Marcião: Roma",
           "Controvérsia de Marcião — Roma", ["marcion-controversy"],
           "Marcião atua e é expulso em Roma; Sinope é a origem segundo a "
           "tradição antiga.",
           [("rome", "principal", _LUGAR_EVENTO, "Atividade e ruptura em Roma",
             "Comunidade de Roma."),
            ("sinope", "exemplo", "Origem segundo a tradição antiga",
             "Sinope do Ponto", "Cidade de origem de Marcião.")]),
    _plink("patristica-muratoriano", "Muratoriano: origem debatida",
           "Fragmento Muratoriano — origem debatida, sem lugar principal",
           ["muratorian-fragment"],
           "Data e origem são discutidas; Roma é a proposta ocidental "
           "clássica e há propostas orientais. Nenhuma vira leitura principal.",
           [("rome", "alternativa_debatida", _ALTERNATIVA_DEBATIDA,
             "Proposta ocidental: Roma", "Ponto da proposta romana."),
            ("antioch-syria", "alternativa_debatida", _ALTERNATIVA_DEBATIDA,
             "Propostas orientais (Antioquia como referência regional)",
             "Ponto representativo, não endereço afirmado.")]),
    _plink("patristica-origenes", "Orígenes: Alexandria e Cesareia",
           "Orígenes — Alexandria e Cesareia", ["origen-caesarea"],
           "Duas fases da atividade de Orígenes, sem linha de rota entre elas.",
           [("alexandria-egypt", "principal", _LUGAR_EVENTO,
             "Primeira fase: Alexandria", "Escola alexandrina."),
            ("caesarea-maritima", "principal", _LUGAR_EVENTO,
             "Segunda fase: Cesareia Marítima", "Escola e biblioteca de Cesareia.")]),
    _plink("patristica-atanasio-367", "Atanásio 367: Alexandria",
           "Carta festal de Atanásio — Alexandria", ["nicaea-canon-27-context"],
           "A carta festal de 367 sai da sede de Atanásio em Alexandria.",
           [("alexandria-egypt", "principal", _LUGAR_EVENTO, "Carta festal de 367",
             "Sede alexandrina.")]),
    # Vidas de autores (registros de duração): sede conhecida abre o mapa.
    _plink("autor-inacio", "Inácio: Antioquia e Roma",
           "Inácio de Antioquia — Antioquia e Roma", ["ignatius"],
           "Sede em Antioquia e martírio em Roma segundo a tradição antiga.",
           [("antioch-syria", "principal", _SEDE_AUTOR, "Bispo de Antioquia", "Sede de Inácio."),
            ("rome", "exemplo", "Martírio segundo a tradição antiga", "Roma", "Destino final da viagem.")]),
    _plink("autor-policarpo", "Policarpo: Esmirna", "Policarpo — Esmirna",
           ["polycarp"], "Bispo de Esmirna.",
           [("smyrna", "principal", _SEDE_AUTOR, "Bispo de Esmirna", "Sede de Policarpo.")]),
    _plink("autor-justino", "Justino: Roma", "Justino Mártir — Roma",
           ["justin"], "Ensino e martírio em Roma.",
           [("rome", "principal", _SEDE_AUTOR, "Escola e martírio em Roma", "Roma.")]),
    _plink("autor-origenes", "Orígenes: Alexandria e Cesareia",
           "Orígenes — Alexandria e Cesareia", ["origen"],
           "Duas fases de atividade, sem rota afirmada entre elas.",
           [("alexandria-egypt", "principal", _SEDE_AUTOR, "Alexandria", "Primeira fase."),
            ("caesarea-maritima", "principal", _SEDE_AUTOR, "Cesareia", "Segunda fase.")]),
    _plink("autor-atanasio", "Atanásio: Alexandria", "Atanásio — Alexandria",
           ["athanasius"], "Bispo de Alexandria, com exílios ao longo da vida.",
           [("alexandria-egypt", "principal", _SEDE_AUTOR, "Bispo de Alexandria", "Sede de Atanásio.")]),
    _plink("autor-agostinho", "Agostinho: Hipona e Milão",
           "Agostinho — Hipona (e Milão)", ["augustine"],
           "Bispo de Hipona; Milão marca a conversão e o batismo por Ambrósio.",
           [("hippo-regius", "principal", _SEDE_AUTOR, "Bispo de Hipona", "Sede de Agostinho."),
            ("milan", "exemplo", "Conversão e batismo", "Milão de Ambrósio", "Fase anterior à ordenação.")]),
    _plink("autor-irineu", "Irineu: Lião", "Irineu — Lião", ["irenaeus-lyons"],
           "Bispo de Lião, na Gália.",
           [("lyon", "principal", _SEDE_AUTOR, "Bispo de Lião", "Sede de Irineu.")]),
    _plink("autor-clemente-alexandria", "Clemente: Alexandria",
           "Clemente de Alexandria — Alexandria", ["clement-alexandria"],
           "Mestre associado a Alexandria.",
           [("alexandria-egypt", "principal", _SEDE_AUTOR, "Alexandria", "Escola alexandrina.")]),
    _plink("autor-tertuliano", "Tertuliano: Cartago", "Tertuliano — Cartago",
           ["tertullian"], "Autor latino de Cartago.",
           [("carthage", "principal", _SEDE_AUTOR, "Cartago", "Cidade de Tertuliano.")]),
    _plink("autor-cipriano", "Cipriano: Cartago", "Cipriano — Cartago",
           ["cyprian-carthage"], "Bispo de Cartago, executado em 258.",
           [("carthage", "principal", _SEDE_AUTOR, "Bispo de Cartago", "Sede de Cipriano.")]),
    _plink("autor-efrem", "Efrém: Edessa", "Efrém, o Sírio — Edessa",
           ["ephrem-syrian"],
           "Após deixar Nísibis, Efrém atua em Edessa, centro siríaco.",
           [("edessa", "principal", _SEDE_AUTOR, "Edessa", "Segunda fase de Efrém.")]),
    _plink("autor-eusebio", "Eusébio: Cesareia", "Eusébio — Cesareia Marítima",
           ["eusebius-caesarea"], "Bispo e historiador em Cesareia.",
           [("caesarea-maritima", "principal", _SEDE_AUTOR, "Bispo de Cesareia", "Sede de Eusébio.")]),
    _plink("autor-macrina", "Macrina: Capadócia", "Macrina — Capadócia (região)",
           ["macrina-younger"],
           "Vida e comunidade na Capadócia; marcador regional, sem cidade exata.",
           [("cappadocia-region", "principal", "Região conhecida — sem cidade exata afirmada",
             "Capadócia", "Região da família de Basílio e Gregório de Nissa.")]),
    _plink("autor-basilio", "Basílio: Cesareia da Capadócia",
           "Basílio — Cesareia da Capadócia", ["basil-caesarea"],
           "Bispo de Cesareia da Capadócia.",
           [("caesarea-cappadocia", "principal", _SEDE_AUTOR,
             "Bispo de Cesareia da Capadócia", "Sede de Basílio.")]),
    _plink("autor-gregorio-nazianzo", "Gregório de Nazianzo: Capadócia",
           "Gregório de Nazianzo — Capadócia (região)", ["gregory-nazianzus"],
           "Nazianzo fica na Capadócia; a cidade exata é menos segura e o "
           "marcador é regional. Também presidiu em Constantinopla em 381.",
           [("cappadocia-region", "principal", "Região conhecida — sem cidade exata afirmada",
             "Capadócia", "Terra de Gregório de Nazianzo."),
            ("constantinople", "exemplo", "Atuação no concílio de 381",
             "Constantinopla", "Presidência breve do concílio.")]),
    _plink("autor-gregorio-nissa", "Gregório de Nissa: Capadócia",
           "Gregório de Nissa — Capadócia (região)", ["gregory-nyssa"],
           "Nissa fica na Capadócia; marcador regional, sem pino exato.",
           [("cappadocia-region", "principal", "Região conhecida — sem cidade exata afirmada",
             "Capadócia", "Terra de Gregório de Nissa.")]),
    _plink("autor-ambrosio", "Ambrósio: Milão", "Ambrósio — Milão",
           ["ambrose-milan"], "Bispo de Milão.",
           [("milan", "principal", _SEDE_AUTOR, "Bispo de Milão", "Sede de Ambrósio.")]),
    _plink("autor-jeronimo", "Jerônimo: Belém e Roma",
           "Jerônimo — Belém (e Roma)", ["jerome"],
           "Mosteiro e tradução em Belém; antes, trabalho em Roma.",
           [("bethlehem", "principal", _SEDE_AUTOR, "Belém", "Residência e tradução."),
            ("rome", "exemplo", "Fase romana anterior", "Roma", "Trabalho junto a Dâmaso.")]),
    _plink("autor-crisostomo", "Crisóstomo: Constantinopla e Antioquia",
           "João Crisóstomo — Constantinopla e Antioquia", ["john-chrysostom"],
           "Pregador em Antioquia e depois bispo de Constantinopla.",
           [("constantinople", "principal", _SEDE_AUTOR, "Bispo de Constantinopla",
             "Sede final de Crisóstomo."),
            ("antioch-syria", "exemplo", "Pregação anterior", "Antioquia",
             "Fase de presbítero e pregador.")]),
    _plink("autor-cirilo", "Cirilo: Alexandria", "Cirilo — Alexandria",
           ["cyril-alexandria"], "Bispo de Alexandria no contexto de Éfeso (431).",
           [("alexandria-egypt", "principal", _SEDE_AUTOR, "Bispo de Alexandria",
             "Sede de Cirilo.")]),
    _plink("autor-leao", "Leão Magno: Roma", "Leão Magno — Roma",
           ["leo-great"], "Bispo de Roma no contexto de Calcedônia (451).",
           [("rome", "principal", _SEDE_AUTOR, "Bispo de Roma", "Sede de Leão.")]),
]
_EVENT_PLACE_LINKS.extend(_PATRISTIC_PLACE_LINKS)

# Cristianismo medieval (2026-12-27): cada evento/pessoa abre só nos lugares envolvidos.
def _mlink(link_id,label,title,event_ids,note,places):
    return {"id":link_id,"short_label":label,"title":title,"timeline_event_ids":event_ids,"note":note,"places":places,"era_id":"cristianismo-medieval"}

_MEDIEVAL_PLACE_LINKS=[
    _mlink("medieval-gregory-great", "Gregório: Roma", "Pontificado de Gregório Magno — Roma", ["gregory-great"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("rome", "principal", _LUGAR_EVENTO, "Pontificado de Gregório Magno — Roma", "Roma de Gregório I e do envio da missão a Kent.")]),
    _mlink("medieval-islam-emergence", "Islã: Meca e Medina", "Surgimento do Islã — Meca, Medina e expansão por exemplos", ["islam-emergence"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("mecca", "principal", _LUGAR_EVENTO, "Surgimento do Islã — Meca, Medina e expansão por exemplos", "Meca do início da pregação de Maomé."), ("medina", "principal", _LUGAR_EVENTO, "Surgimento do Islã — Meca, Medina e expansão por exemplos", "Medina da Hégira e da comunidade inicial."), ("damascus", "principal", _LUGAR_EVENTO, "Surgimento do Islã — Meca, Medina e expansão por exemplos", "Exemplo de capital omíada após a expansão."), ("jerusalem", "principal", _LUGAR_EVENTO, "Surgimento do Islã — Meca, Medina e expansão por exemplos", "Exemplo de cidade santa sob governo islâmico inicial."), ("alexandria-egypt", "principal", _LUGAR_EVENTO, "Surgimento do Islã — Meca, Medina e expansão por exemplos", "Exemplo de grande sede cristã sob novo governo.")]),
    _mlink("medieval-whitby-synod", "Whitby 664", "Sínodo de Whitby — Whitby", ["whitby-synod"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("whitby", "principal", _LUGAR_EVENTO, "Sínodo de Whitby — Whitby", "Mosteiro de Hilda e decisão pascal.")]),
    _mlink("medieval-constantinople-iii", "Constantinopla III", "Terceiro Concílio de Constantinopla — Constantinopla", ["constantinople-iii"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("constantinople", "principal", _LUGAR_EVENTO, "Terceiro Concílio de Constantinopla — Constantinopla", "Cidade do concílio de 680-681."), ("rome", "principal", _LUGAR_EVENTO, "Terceiro Concílio de Constantinopla — Constantinopla", "Cartas de Honório I e legados romanos no debate.")]),
    _mlink("medieval-islam-iberia-tours", "Ibéria e Tours", "Expansão islâmica na Ibéria e Tours/Poitiers", ["islam-iberia-tours"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("cordoba", "principal", _LUGAR_EVENTO, "Expansão islâmica na Ibéria e Tours/Poitiers", "Córdoba, centro de al-Andalus."), ("poitiers", "principal", _LUGAR_EVENTO, "Expansão islâmica na Ibéria e Tours/Poitiers", "Região de Tours/Poitiers; local exato da batalha debatido.")]),
    _mlink("medieval-iconoclasm-nicaea-ii", "Ícones e Niceia II", "Crise iconoclasta e Niceia II", ["iconoclasm-nicaea-ii"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("constantinople", "principal", _LUGAR_EVENTO, "Crise iconoclasta e Niceia II", "Capital imperial e patriarcal da controvérsia."), ("nicaea", "principal", _LUGAR_EVENTO, "Crise iconoclasta e Niceia II", "Niceia II, 787."), ("damascus", "principal", _LUGAR_EVENTO, "Crise iconoclasta e Niceia II", "João Damasceno escreveu sob governo omíada, fora do alcance imperial.")]),
    _mlink("medieval-pepin-donation", "Pepino e Roma", "Doação de Pepino — Roma e Itália central", ["pepin-donation"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("rome", "principal", _LUGAR_EVENTO, "Doação de Pepino — Roma e Itália central", "Territórios entregues ao papa e aliança franco-papal.")]),
    _mlink("medieval-charlemagne-coronation", "Carlos Magno: Roma/Aachen", "Coroação de Carlos Magno — Roma e Aachen", ["charlemagne-coronation"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("rome", "principal", _LUGAR_EVENTO, "Coroação de Carlos Magno — Roma e Aachen", "Coroação por Leão III em 800."), ("aachen", "principal", _LUGAR_EVENTO, "Coroação de Carlos Magno — Roma e Aachen", "Corte e centro do império carolíngio.")]),
    _mlink("medieval-triumph-orthodoxy", "Triunfo da Ortodoxia", "Restauração dos ícones — Constantinopla", ["triumph-orthodoxy"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("constantinople", "principal", _LUGAR_EVENTO, "Restauração dos ícones — Constantinopla", "Restauração pública dos ícones em 843.")]),
    _mlink("medieval-photian-schism-filioque", "Fócio e Filioque", "Cisma fociano e Filioque — Constantinopla e Roma", ["photian-schism-filioque"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("constantinople", "principal", _LUGAR_EVENTO, "Cisma fociano e Filioque — Constantinopla e Roma", "Fócio e os concílios de 867-880."), ("rome", "principal", _LUGAR_EVENTO, "Cisma fociano e Filioque — Constantinopla e Roma", "Nicolau I, legados e a tradição latina do Filioque.")]),
    _mlink("medieval-cluny-reform", "Cluny 910", "Reforma de Cluny — Cluny", ["cluny-reform"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("cluny", "principal", _LUGAR_EVENTO, "Reforma de Cluny — Cluny", "Abadia fundada em 910.")]),
    _mlink("medieval-rus-baptism", "Kiev 988", "Batismo da Rus — Kiev e Constantinopla", ["rus-baptism"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("kiev", "principal", _LUGAR_EVENTO, "Batismo da Rus — Kiev e Constantinopla", "Kiev de Vladimir."), ("constantinople", "principal", _LUGAR_EVENTO, "Batismo da Rus — Kiev e Constantinopla", "Fonte bizantina de clero, liturgia e aliança.")]),
    _mlink("medieval-schism", "Cisma 1054", "Cisma Oriente-Ocidente — Constantinopla e Roma", ["schism"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("constantinople", "principal", _LUGAR_EVENTO, "Cisma Oriente-Ocidente — Constantinopla e Roma", "Excomunhões de 1054 e patriarca Cerulário."), ("rome", "principal", _LUGAR_EVENTO, "Cisma Oriente-Ocidente — Constantinopla e Roma", "Leão IX e seus legados.")]),
    _mlink("medieval-canossa-investiture", "Canossa e Worms", "Querela das Investiduras — Canossa, Roma e Worms", ["canossa-investiture"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("canossa", "principal", _LUGAR_EVENTO, "Querela das Investiduras — Canossa, Roma e Worms", "Penitência de Henrique IV em 1077."), ("rome", "principal", _LUGAR_EVENTO, "Querela das Investiduras — Canossa, Roma e Worms", "Gregório VII e a reforma papal."), ("worms", "principal", _LUGAR_EVENTO, "Querela das Investiduras — Canossa, Roma e Worms", "Concordata de 1122.")]),
    _mlink("medieval-universities-scholastic-beginnings", "Universidades", "Universidades e escolástica — Bolonha, Paris e Oxford", ["universities-scholastic-beginnings"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("bologna", "principal", _LUGAR_EVENTO, "Universidades e escolástica — Bolonha, Paris e Oxford", "Direito e corporação universitária."), ("paris", "principal", _LUGAR_EVENTO, "Universidades e escolástica — Bolonha, Paris e Oxford", "Teologia escolástica."), ("oxford", "principal", _LUGAR_EVENTO, "Universidades e escolástica — Bolonha, Paris e Oxford", "Universidade inglesa.")]),
    _mlink("medieval-anselm-cur-deus-homo", "Anselmo: Cantuária", "Anselmo — Cantuária", ["anselm-cur-deus-homo"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("canterbury", "principal", _LUGAR_EVENTO, "Anselmo — Cantuária", "Sede arquiepiscopal de Anselmo.")]),
    _mlink("medieval-cathars-waldensians-repression", "Cátaros e valdenses", "Dissidência e repressão — Toulouse e Lião", ["cathars-waldensians-repression"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("toulouse", "principal", _LUGAR_EVENTO, "Dissidência e repressão — Toulouse e Lião", "Sul francês, cruzada albigense e inquisição."), ("lyon", "principal", _LUGAR_EVENTO, "Dissidência e repressão — Toulouse e Lião", "Lião de Pedro Valdo e dos valdenses.")]),
    _mlink("medieval-mendicant-orders", "Mendicantes", "Ordens mendicantes — Assis, Toulouse e Paris", ["mendicant-orders"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("assisi", "principal", _LUGAR_EVENTO, "Ordens mendicantes — Assis, Toulouse e Paris", "Francisco de Assis."), ("toulouse", "principal", _LUGAR_EVENTO, "Ordens mendicantes — Assis, Toulouse e Paris", "Domingos e os pregadores no sul francês."), ("paris", "principal", _LUGAR_EVENTO, "Ordens mendicantes — Assis, Toulouse e Paris", "Mendicantes nas universidades.")]),
    _mlink("medieval-lateran", "Latrão IV 1215", "Quarto Concílio de Latrão — Roma", ["lateran"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("rome", "principal", _LUGAR_EVENTO, "Quarto Concílio de Latrão — Roma", "Concílio convocado por Inocêncio III.")]),
    _mlink("medieval-aquinas-summa", "Aquino: Paris", "Tomás de Aquino — Paris e Itália", ["aquinas-summa"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("paris", "principal", _LUGAR_EVENTO, "Tomás de Aquino — Paris e Itália", "Ensino universitário parisiense."), ("rome", "principal", _LUGAR_EVENTO, "Tomás de Aquino — Paris e Itália", "Itália de Tomás e da corte papal em momentos de sua carreira.")]),
    _mlink("medieval-lyons-ii-union", "Lião II 1274", "Segundo Concílio de Lião — Lião e Constantinopla", ["lyons-ii-union"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("lyon", "principal", _LUGAR_EVENTO, "Segundo Concílio de Lião — Lião e Constantinopla", "Concílio de 1274."), ("constantinople", "principal", _LUGAR_EVENTO, "Segundo Concílio de Lião — Lião e Constantinopla", "Miguel VIII e a recepção bizantina rejeitada.")]),
    _mlink("medieval-avignon-papacy", "Avignon", "Papado de Avignon — Avignon e Roma", ["avignon-papacy"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("avignon", "principal", _LUGAR_EVENTO, "Papado de Avignon — Avignon e Roma", "Residência papal no século XIV."), ("rome", "principal", _LUGAR_EVENTO, "Papado de Avignon — Avignon e Roma", "Cidade abandonada como residência e destino do retorno.")]),
    _mlink("medieval-western-schism", "Cisma ocidental", "Cisma do Ocidente — Roma, Avignon e Pisa/Constança", ["western-schism"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("rome", "principal", _LUGAR_EVENTO, "Cisma do Ocidente — Roma, Avignon e Pisa/Constança", "Obediência romana."), ("avignon", "principal", _LUGAR_EVENTO, "Cisma do Ocidente — Roma, Avignon e Pisa/Constança", "Obediência avignonense."), ("constance", "principal", _LUGAR_EVENTO, "Cisma do Ocidente — Roma, Avignon e Pisa/Constança", "Constança encerra o cisma.")]),
    _mlink("medieval-constance-hus", "Constança e Hus", "Constança, Wycliffe e Hus — Constança, Praga e Oxford", ["constance-hus"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("constance", "principal", _LUGAR_EVENTO, "Constança, Wycliffe e Hus — Constança, Praga e Oxford", "Concílio e execução de Hus."), ("prague", "principal", _LUGAR_EVENTO, "Constança, Wycliffe e Hus — Constança, Praga e Oxford", "Praga de Hus e dos hussitas."), ("oxford", "principal", _LUGAR_EVENTO, "Constança, Wycliffe e Hus — Constança, Praga e Oxford", "Oxford de Wycliffe.")]),
    _mlink("medieval-constantinople-fall", "Queda de Constantinopla", "Queda de Constantinopla — Constantinopla", ["constantinople-fall"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("constantinople", "principal", _LUGAR_EVENTO, "Queda de Constantinopla — Constantinopla", "Conquista otomana de 1453.")]),
    _mlink("medieval-printing-gutenberg-bible", "Gutenberg: Mainz", "Imprensa e Bíblia de Gutenberg — Mainz", ["printing-gutenberg-bible"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("mainz", "principal", _LUGAR_EVENTO, "Imprensa e Bíblia de Gutenberg — Mainz", "Oficinas de tipos móveis.")]),
    _mlink("medieval-spanish-inquisition-expulsion", "Inquisição e expulsão", "Inquisição espanhola e expulsão — Sevilha e Granada", ["spanish-inquisition-expulsion"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("seville", "principal", _LUGAR_EVENTO, "Inquisição espanhola e expulsão — Sevilha e Granada", "Centro inicial inquisitorial."), ("granada", "principal", _LUGAR_EVENTO, "Inquisição espanhola e expulsão — Sevilha e Granada", "Conquista de 1492 e édito de expulsão no mesmo ano.")]),
    _mlink("medieval-erasmus-new-testament", "Erasmo: Basileia", "Erasmo e o Novo Testamento grego — Basileia", ["erasmus-new-testament"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("basel", "principal", _LUGAR_EVENTO, "Erasmo e o Novo Testamento grego — Basileia", "Publicação do Novum Instrumentum em 1516.")]),
    _mlink("medieval-gregory", "Gregório Magno", "Gregório Magno — Roma", ["gregory"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("rome", "principal", _LUGAR_EVENTO, "Gregório Magno — Roma", "Bispo de Roma.")]),
    _mlink("medieval-bede", "Beda", "Beda — Wearmouth-Jarrow", ["bede"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("wearmouth-jarrow", "principal", _LUGAR_EVENTO, "Beda — Wearmouth-Jarrow", "Mosteiro de Beda.")]),
    _mlink("medieval-john-damascus", "João Damasceno", "João Damasceno — Damasco", ["john-damascus"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("damascus", "principal", _LUGAR_EVENTO, "João Damasceno — Damasco", "Teólogo sob governo omíada.")]),
    _mlink("medieval-photius", "Fócio", "Fócio — Constantinopla", ["photius"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("constantinople", "principal", _LUGAR_EVENTO, "Fócio — Constantinopla", "Patriarca e erudito bizantino.")]),
    _mlink("medieval-anselm", "Anselmo", "Anselmo — Cantuária", ["anselm"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("canterbury", "principal", _LUGAR_EVENTO, "Anselmo — Cantuária", "Arcebispo de Cantuária.")]),
    _mlink("medieval-hildegard-bingen", "Hildegarda", "Hildegarda — Bingen", ["hildegard-bingen"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("bingen", "principal", _LUGAR_EVENTO, "Hildegarda — Bingen", "Mosteiros de Hildegarda no Reno.")]),
    _mlink("medieval-francis-assisi", "Francisco", "Francisco — Assis", ["francis-assisi"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("assisi", "principal", _LUGAR_EVENTO, "Francisco — Assis", "Cidade de Francisco.")]),
    _mlink("medieval-dominic-guzman", "Domingos", "Domingos — Toulouse", ["dominic-guzman"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("toulouse", "principal", _LUGAR_EVENTO, "Domingos — Toulouse", "Pregação dominicana inicial no sul francês.")]),
    _mlink("medieval-thomas-aquinas", "Tomás de Aquino", "Tomás de Aquino — Paris", ["thomas-aquinas"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("paris", "principal", _LUGAR_EVENTO, "Tomás de Aquino — Paris", "Ensino universitário de Tomás.")]),
    _mlink("medieval-catherine-siena", "Catarina de Sena", "Catarina — Sena e Avignon", ["catherine-siena"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("siena", "principal", _LUGAR_EVENTO, "Catarina — Sena e Avignon", "Cidade de Catarina."), ("avignon", "principal", _LUGAR_EVENTO, "Catarina — Sena e Avignon", "Pressão pelo retorno papal a Roma.")]),
    _mlink("medieval-john-wycliffe", "Wycliffe", "Wycliffe — Oxford", ["john-wycliffe"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("oxford", "principal", _LUGAR_EVENTO, "Wycliffe — Oxford", "Universidade de Oxford.")]),
    _mlink("medieval-jan-hus", "Jan Hus", "Jan Hus — Praga e Constança", ["jan-hus"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("prague", "principal", _LUGAR_EVENTO, "Jan Hus — Praga e Constança", "Pregação e universidade em Praga."), ("constance", "principal", _LUGAR_EVENTO, "Jan Hus — Praga e Constança", "Julgamento e execução.")]),
    _mlink("medieval-erasmus", "Erasmo", "Erasmo — Basileia", ["erasmus"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados na nota de cada lugar.", [("basel", "principal", _LUGAR_EVENTO, "Erasmo — Basileia", "Edição do Novo Testamento grego.")]),
]
_EVENT_PLACE_LINKS.extend(_MEDIEVAL_PLACE_LINKS)


# Reforma e Contrarreforma (2026-12-27): cada evento/pessoa abre só nos
# lugares envolvidos; missões globais por exemplos nomeados.
def _rlink(link_id,label,title,event_ids,note,places):
    return {"id":link_id,"short_label":label,"title":title,"timeline_event_ids":event_ids,"note":note,"places":places,"era_id":"reforma-contrarreforma"}

_REFORMATION_PLACE_LINKS=[
    _rlink("reforma-reformation", "95 teses", "95 teses — lugares envolvidos", ["reformation"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("wittenberg", "principal", _LUGAR_EVENTO, "95 teses", "Lugar envolvido em 95 teses."), ("rome", "principal", _LUGAR_EVENTO, "95 teses", "Lugar envolvido em 95 teses.")]),
    _rlink("reforma-leipzig-debate", "Leipzig 1519", "Leipzig 1519 — lugares envolvidos", ["leipzig-debate"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("leipzig", "principal", _LUGAR_EVENTO, "Leipzig 1519", "Lugar envolvido em Leipzig 1519."), ("wittenberg", "principal", _LUGAR_EVENTO, "Leipzig 1519", "Lugar envolvido em Leipzig 1519.")]),
    _rlink("reforma-worms", "Worms 1521", "Worms 1521 — lugares envolvidos", ["worms"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("worms", "principal", _LUGAR_EVENTO, "Worms 1521", "Lugar envolvido em Worms 1521."), ("wittenberg", "principal", _LUGAR_EVENTO, "Worms 1521", "Lugar envolvido em Worms 1521.")]),
    _rlink("reforma-luther-german-new-testament", "NT alemão", "NT alemão — lugares envolvidos", ["luther-german-new-testament"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("wartburg-eisenach", "principal", _LUGAR_EVENTO, "NT alemão", "Lugar envolvido em NT alemão."), ("wittenberg", "principal", _LUGAR_EVENTO, "NT alemão", "Lugar envolvido em NT alemão.")]),
    _rlink("reforma-zurich-disputations", "Zurique 1523", "Zurique 1523 — lugares envolvidos", ["zurich-disputations"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("zurich", "principal", _LUGAR_EVENTO, "Zurique 1523", "Lugar envolvido em Zurique 1523.")]),
    _rlink("reforma-peasants-war", "Camponeses", "Camponeses — lugares envolvidos", ["peasants-war"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("wittenberg", "principal", _LUGAR_EVENTO, "Camponeses", "Lugar envolvido em Camponeses."), ("munster", "principal", _LUGAR_EVENTO, "Camponeses", "Lugar envolvido em Camponeses.")]),
    _rlink("reforma-anabaptist-beginnings", "Batismos 1525", "Batismos 1525 — lugares envolvidos", ["anabaptist-beginnings"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("zurich", "principal", _LUGAR_EVENTO, "Batismos 1525", "Lugar envolvido em Batismos 1525.")]),
    _rlink("reforma-marburg-colloquy", "Marburgo 1529", "Marburgo 1529 — lugares envolvidos", ["marburg-colloquy"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("marburg", "principal", _LUGAR_EVENTO, "Marburgo 1529", "Lugar envolvido em Marburgo 1529."), ("wittenberg", "principal", _LUGAR_EVENTO, "Marburgo 1529", "Lugar envolvido em Marburgo 1529."), ("zurich", "principal", _LUGAR_EVENTO, "Marburgo 1529", "Lugar envolvido em Marburgo 1529.")]),
    _rlink("reforma-augsburg-confession", "Augsburgo 1530", "Augsburgo 1530 — lugares envolvidos", ["augsburg-confession"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("augsburg", "principal", _LUGAR_EVENTO, "Augsburgo 1530", "Lugar envolvido em Augsburgo 1530."), ("wittenberg", "principal", _LUGAR_EVENTO, "Augsburgo 1530", "Lugar envolvido em Augsburgo 1530.")]),
    _rlink("reforma-munster-anabaptists", "Münster 1534", "Münster 1534 — lugares envolvidos", ["munster-anabaptists"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("munster", "principal", _LUGAR_EVENTO, "Münster 1534", "Lugar envolvido em Münster 1534.")]),
    _rlink("reforma-english-reformation", "Inglaterra 1534", "Inglaterra 1534 — lugares envolvidos", ["english-reformation"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("london", "principal", _LUGAR_EVENTO, "Inglaterra 1534", "Lugar envolvido em Inglaterra 1534."), ("canterbury", "principal", _LUGAR_EVENTO, "Inglaterra 1534", "Lugar envolvido em Inglaterra 1534.")]),
    _rlink("reforma-calvin-institutes", "Institutas 1536", "Institutas 1536 — lugares envolvidos", ["calvin-institutes"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("basel", "principal", _LUGAR_EVENTO, "Institutas 1536", "Lugar envolvido em Institutas 1536."), ("paris", "principal", _LUGAR_EVENTO, "Institutas 1536", "Lugar envolvido em Institutas 1536.")]),
    _rlink("reforma-jesuits-founded", "Jesuítas 1540", "Jesuítas 1540 — lugares envolvidos", ["jesuits-founded"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("rome", "principal", _LUGAR_EVENTO, "Jesuítas 1540", "Lugar envolvido em Jesuítas 1540."), ("lisbon", "principal", _LUGAR_EVENTO, "Jesuítas 1540", "Lugar envolvido em Jesuítas 1540.")]),
    _rlink("reforma-regensburg-colloquy", "Ratisbona 1541", "Ratisbona 1541 — lugares envolvidos", ["regensburg-colloquy"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("regensburg", "principal", _LUGAR_EVENTO, "Ratisbona 1541", "Lugar envolvido em Ratisbona 1541."), ("rome", "principal", _LUGAR_EVENTO, "Ratisbona 1541", "Lugar envolvido em Ratisbona 1541."), ("wittenberg", "principal", _LUGAR_EVENTO, "Ratisbona 1541", "Lugar envolvido em Ratisbona 1541.")]),
    _rlink("reforma-geneva-ordinances", "Genebra 1541", "Genebra 1541 — lugares envolvidos", ["geneva-ordinances"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("geneva", "principal", _LUGAR_EVENTO, "Genebra 1541", "Lugar envolvido em Genebra 1541."), ("strasbourg", "principal", _LUGAR_EVENTO, "Genebra 1541", "Lugar envolvido em Genebra 1541.")]),
    _rlink("reforma-roman-inquisition", "Inquisição romana", "Inquisição romana — lugares envolvidos", ["roman-inquisition"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("rome", "principal", _LUGAR_EVENTO, "Inquisição romana", "Lugar envolvido em Inquisição romana."), ("seville", "principal", _LUGAR_EVENTO, "Inquisição romana", "Lugar envolvido em Inquisição romana.")]),
    _rlink("reforma-trent", "Trento", "Trento — lugares envolvidos", ["trent"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("trent", "principal", _LUGAR_EVENTO, "Trento", "Lugar envolvido em Trento."), ("rome", "principal", _LUGAR_EVENTO, "Trento", "Lugar envolvido em Trento.")]),
    _rlink("reforma-global-catholic-missions", "Missões globais", "Missões globais — lugares envolvidos", ["global-catholic-missions"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("lisbon", "principal", _LUGAR_EVENTO, "Missões globais", "Lugar envolvido em Missões globais."), ("goa", "principal", _LUGAR_EVENTO, "Missões globais", "Lugar envolvido em Missões globais."), ("kagoshima", "principal", _LUGAR_EVENTO, "Missões globais", "Lugar envolvido em Missões globais."), ("salvador-bahia", "principal", _LUGAR_EVENTO, "Missões globais", "Lugar envolvido em Missões globais."), ("mexico-city", "principal", _LUGAR_EVENTO, "Missões globais", "Lugar envolvido em Missões globais.")]),
    _rlink("reforma-servetus-execution", "Serveto 1553", "Serveto 1553 — lugares envolvidos", ["servetus-execution"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("geneva", "principal", _LUGAR_EVENTO, "Serveto 1553", "Lugar envolvido em Serveto 1553.")]),
    _rlink("reforma-augsburg-peace", "Paz de Augsburgo", "Paz de Augsburgo — lugares envolvidos", ["augsburg-peace"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("augsburg", "principal", _LUGAR_EVENTO, "Paz de Augsburgo", "Lugar envolvido em Paz de Augsburgo.")]),
    _rlink("reforma-elizabethan-settlement", "Inglaterra isabelina", "Inglaterra isabelina — lugares envolvidos", ["elizabethan-settlement"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("london", "principal", _LUGAR_EVENTO, "Inglaterra isabelina", "Lugar envolvido em Inglaterra isabelina."), ("canterbury", "principal", _LUGAR_EVENTO, "Inglaterra isabelina", "Lugar envolvido em Inglaterra isabelina.")]),
    _rlink("reforma-scottish-reformation", "Escócia 1560", "Escócia 1560 — lugares envolvidos", ["scottish-reformation"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("edinburgh", "principal", _LUGAR_EVENTO, "Escócia 1560", "Lugar envolvido em Escócia 1560."), ("geneva", "principal", _LUGAR_EVENTO, "Escócia 1560", "Lugar envolvido em Escócia 1560.")]),
    _rlink("reforma-teresa-avila-reform", "Teresa de Ávila", "Teresa de Ávila — lugares envolvidos", ["teresa-avila-reform"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("avila", "principal", _LUGAR_EVENTO, "Teresa de Ávila", "Lugar envolvido em Teresa de Ávila.")]),
    _rlink("reforma-heidelberg-catechism", "Heidelberg 1563", "Heidelberg 1563 — lugares envolvidos", ["heidelberg-catechism"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("heidelberg", "principal", _LUGAR_EVENTO, "Heidelberg 1563", "Lugar envolvido em Heidelberg 1563."), ("geneva", "principal", _LUGAR_EVENTO, "Heidelberg 1563", "Lugar envolvido em Heidelberg 1563.")]),
    _rlink("reforma-dutch-iconoclasm-revolt", "Países Baixos", "Países Baixos — lugares envolvidos", ["dutch-iconoclasm-revolt"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("antwerp", "principal", _LUGAR_EVENTO, "Países Baixos", "Lugar envolvido em Países Baixos."), ("amsterdam", "principal", _LUGAR_EVENTO, "Países Baixos", "Lugar envolvido em Países Baixos.")]),
    _rlink("reforma-saint-bartholomew", "São Bartolomeu", "São Bartolomeu — lugares envolvidos", ["saint-bartholomew"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("paris", "principal", _LUGAR_EVENTO, "São Bartolomeu", "Lugar envolvido em São Bartolomeu.")]),
    _rlink("reforma-formula-of-concord", "Concórdia luterana", "Concórdia luterana — lugares envolvidos", ["formula-of-concord"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("wittenberg", "principal", _LUGAR_EVENTO, "Concórdia luterana", "Lugar envolvido em Concórdia luterana."), ("augsburg", "principal", _LUGAR_EVENTO, "Concórdia luterana", "Lugar envolvido em Concórdia luterana.")]),
    _rlink("reforma-edict-of-nantes", "Nantes 1598", "Nantes 1598 — lugares envolvidos", ["edict-of-nantes"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("nantes", "principal", _LUGAR_EVENTO, "Nantes 1598", "Lugar envolvido em Nantes 1598."), ("paris", "principal", _LUGAR_EVENTO, "Nantes 1598", "Lugar envolvido em Nantes 1598.")]),
    _rlink("reforma-baptist-beginnings-amsterdam", "Batistas 1609", "Batistas 1609 — lugares envolvidos", ["baptist-beginnings-amsterdam"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("amsterdam", "principal", _LUGAR_EVENTO, "Batistas 1609", "Lugar envolvido em Batistas 1609."), ("london", "principal", _LUGAR_EVENTO, "Batistas 1609", "Lugar envolvido em Batistas 1609.")]),
    _rlink("reforma-king-james-bible", "King James 1611", "King James 1611 — lugares envolvidos", ["king-james-bible"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("london", "principal", _LUGAR_EVENTO, "King James 1611", "Lugar envolvido em King James 1611."), ("oxford", "principal", _LUGAR_EVENTO, "King James 1611", "Lugar envolvido em King James 1611.")]),
    _rlink("reforma-thirty-years-war", "Guerra dos Trinta Anos", "Guerra dos Trinta Anos — lugares envolvidos", ["thirty-years-war"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("prague", "principal", _LUGAR_EVENTO, "Guerra dos Trinta Anos", "Lugar envolvido em Guerra dos Trinta Anos."), ("munster", "principal", _LUGAR_EVENTO, "Guerra dos Trinta Anos", "Lugar envolvido em Guerra dos Trinta Anos."), ("osnabruck", "principal", _LUGAR_EVENTO, "Guerra dos Trinta Anos", "Lugar envolvido em Guerra dos Trinta Anos.")]),
    _rlink("reforma-synod-dort", "Dort 1618", "Dort 1618 — lugares envolvidos", ["synod-dort"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("dordrecht", "principal", _LUGAR_EVENTO, "Dort 1618", "Lugar envolvido em Dort 1618."), ("leiden", "principal", _LUGAR_EVENTO, "Dort 1618", "Lugar envolvido em Dort 1618.")]),
    _rlink("reforma-mayflower-pilgrims", "Mayflower", "Mayflower — lugares envolvidos", ["mayflower-pilgrims"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("leiden", "principal", _LUGAR_EVENTO, "Mayflower", "Lugar envolvido em Mayflower."), ("plymouth-massachusetts", "principal", _LUGAR_EVENTO, "Mayflower", "Lugar envolvido em Mayflower.")]),
    _rlink("reforma-cyril-lucaris-confession", "Lucaris 1629", "Lucaris 1629 — lugares envolvidos", ["cyril-lucaris-confession"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("constantinople", "principal", _LUGAR_EVENTO, "Lucaris 1629", "Lugar envolvido em Lucaris 1629."), ("geneva", "principal", _LUGAR_EVENTO, "Lucaris 1629", "Lugar envolvido em Lucaris 1629.")]),
    _rlink("reforma-westminster-assembly", "Westminster", "Westminster — lugares envolvidos", ["westminster-assembly"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("london", "principal", _LUGAR_EVENTO, "Westminster", "Lugar envolvido em Westminster."), ("edinburgh", "principal", _LUGAR_EVENTO, "Westminster", "Lugar envolvido em Westminster.")]),
    _rlink("reforma-westphalia", "Vestfália 1648", "Vestfália 1648 — lugares envolvidos", ["westphalia"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("munster", "principal", _LUGAR_EVENTO, "Vestfália 1648", "Lugar envolvido em Vestfália 1648."), ("osnabruck", "principal", _LUGAR_EVENTO, "Vestfália 1648", "Lugar envolvido em Vestfália 1648.")]),
    _rlink("reforma-luther", "Lutero", "Lutero — lugares envolvidos", ["luther"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("wittenberg", "principal", _LUGAR_EVENTO, "Lutero", "Lugar envolvido em Lutero."), ("worms", "principal", _LUGAR_EVENTO, "Lutero", "Lugar envolvido em Lutero.")]),
    _rlink("reforma-zwingli", "Zuínglio", "Zuínglio — lugares envolvidos", ["zwingli"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("zurich", "principal", _LUGAR_EVENTO, "Zuínglio", "Lugar envolvido em Zuínglio.")]),
    _rlink("reforma-calvin", "Calvino", "Calvino — lugares envolvidos", ["calvin"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("geneva", "principal", _LUGAR_EVENTO, "Calvino", "Lugar envolvido em Calvino."), ("basel", "principal", _LUGAR_EVENTO, "Calvino", "Lugar envolvido em Calvino."), ("strasbourg", "principal", _LUGAR_EVENTO, "Calvino", "Lugar envolvido em Calvino.")]),
    _rlink("reforma-menno", "Menno Simons", "Menno Simons — lugares envolvidos", ["menno"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("amsterdam", "principal", _LUGAR_EVENTO, "Menno Simons", "Lugar envolvido em Menno Simons."), ("munster", "principal", _LUGAR_EVENTO, "Menno Simons", "Lugar envolvido em Menno Simons.")]),
    _rlink("reforma-william-tyndale", "Tyndale", "Tyndale — lugares envolvidos", ["william-tyndale"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("oxford", "principal", _LUGAR_EVENTO, "Tyndale", "Lugar envolvido em Tyndale."), ("antwerp", "principal", _LUGAR_EVENTO, "Tyndale", "Lugar envolvido em Tyndale."), ("london", "principal", _LUGAR_EVENTO, "Tyndale", "Lugar envolvido em Tyndale.")]),
    _rlink("reforma-philip-melanchthon", "Melanchthon", "Melanchthon — lugares envolvidos", ["philip-melanchthon"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("wittenberg", "principal", _LUGAR_EVENTO, "Melanchthon", "Lugar envolvido em Melanchthon."), ("augsburg", "principal", _LUGAR_EVENTO, "Melanchthon", "Lugar envolvido em Melanchthon.")]),
    _rlink("reforma-martin-bucer", "Bucer", "Bucer — lugares envolvidos", ["martin-bucer"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("strasbourg", "principal", _LUGAR_EVENTO, "Bucer", "Lugar envolvido em Bucer."), ("london", "principal", _LUGAR_EVENTO, "Bucer", "Lugar envolvido em Bucer.")]),
    _rlink("reforma-heinrich-bullinger", "Bullinger", "Bullinger — lugares envolvidos", ["heinrich-bullinger"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("zurich", "principal", _LUGAR_EVENTO, "Bullinger", "Lugar envolvido em Bullinger.")]),
    _rlink("reforma-thomas-cranmer", "Cranmer", "Cranmer — lugares envolvidos", ["thomas-cranmer"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("canterbury", "principal", _LUGAR_EVENTO, "Cranmer", "Lugar envolvido em Cranmer."), ("london", "principal", _LUGAR_EVENTO, "Cranmer", "Lugar envolvido em Cranmer."), ("oxford", "principal", _LUGAR_EVENTO, "Cranmer", "Lugar envolvido em Cranmer.")]),
    _rlink("reforma-john-knox", "Knox", "Knox — lugares envolvidos", ["john-knox"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("edinburgh", "principal", _LUGAR_EVENTO, "Knox", "Lugar envolvido em Knox."), ("geneva", "principal", _LUGAR_EVENTO, "Knox", "Lugar envolvido em Knox.")]),
    _rlink("reforma-ignatius-loyola", "Inácio de Loyola", "Inácio de Loyola — lugares envolvidos", ["ignatius-loyola"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("rome", "principal", _LUGAR_EVENTO, "Inácio de Loyola", "Lugar envolvido em Inácio de Loyola."), ("paris", "principal", _LUGAR_EVENTO, "Inácio de Loyola", "Lugar envolvido em Inácio de Loyola.")]),
    _rlink("reforma-francis-xavier", "Xavier", "Xavier — lugares envolvidos", ["francis-xavier"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("lisbon", "principal", _LUGAR_EVENTO, "Xavier", "Lugar envolvido em Xavier."), ("goa", "principal", _LUGAR_EVENTO, "Xavier", "Lugar envolvido em Xavier."), ("kagoshima", "principal", _LUGAR_EVENTO, "Xavier", "Lugar envolvido em Xavier.")]),
    _rlink("reforma-bartolome-de-las-casas", "Las Casas", "Las Casas — lugares envolvidos", ["bartolome-de-las-casas"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("seville", "principal", _LUGAR_EVENTO, "Las Casas", "Lugar envolvido em Las Casas."), ("mexico-city", "principal", _LUGAR_EVENTO, "Las Casas", "Lugar envolvido em Las Casas.")]),
    _rlink("reforma-teresa-avila", "Teresa de Ávila", "Teresa de Ávila — lugares envolvidos", ["teresa-avila"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("avila", "principal", _LUGAR_EVENTO, "Teresa de Ávila", "Lugar envolvido em Teresa de Ávila.")]),
    _rlink("reforma-balthasar-hubmaier", "Hubmaier", "Hubmaier — lugares envolvidos", ["balthasar-hubmaier"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("zurich", "principal", _LUGAR_EVENTO, "Hubmaier", "Lugar envolvido em Hubmaier.")]),
    _rlink("reforma-thomas-muntzer", "Müntzer", "Müntzer — lugares envolvidos", ["thomas-muntzer"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("leipzig", "principal", _LUGAR_EVENTO, "Müntzer", "Lugar envolvido em Müntzer."), ("wittenberg", "principal", _LUGAR_EVENTO, "Müntzer", "Lugar envolvido em Müntzer.")]),
    _rlink("reforma-jacob-arminius", "Armínio", "Armínio — lugares envolvidos", ["jacob-arminius"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("leiden", "principal", _LUGAR_EVENTO, "Armínio", "Lugar envolvido em Armínio."), ("amsterdam", "principal", _LUGAR_EVENTO, "Armínio", "Lugar envolvido em Armínio.")]),
    _rlink("reforma-wesley", "Wesley", "Wesley — lugares envolvidos", ["wesley"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("london", "principal", _LUGAR_EVENTO, "Wesley", "Lugar envolvido em Wesley."), ("oxford", "principal", _LUGAR_EVENTO, "Wesley", "Lugar envolvido em Wesley.")]),
    _rlink("reforma-marie-dentiere", "Marie Dentière", "Marie Dentière — lugares envolvidos", ["marie-dentiere"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("geneva", "principal", _LUGAR_EVENTO, "Marie Dentière", "Lugar envolvido em Marie Dentière.")]),
]
_EVENT_PLACE_LINKS.extend(_REFORMATION_PLACE_LINKS)

# Ortodoxia, pietismo e avivamentos (2026-12-29): cada evento/pessoa abre
# só nos lugares envolvidos, na época "ortodoxia-pietismo-avivamentos".
def _elink(link_id,label,title,event_ids,note,places):
    return {"id":link_id,"short_label":label,"title":title,"timeline_event_ids":event_ids,"note":note,"places":places,"era_id":"ortodoxia-pietismo-avivamentos"}

_EARLY_MODERN_PLACE_LINKS=[
    _elink("pos-reforma-charles-i-execution", "Carlos I 1649", "Carlos I 1649 — lugares envolvidos", ["charles-i-execution"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("london", "principal", _LUGAR_EVENTO, "Carlos I 1649", "Lugar envolvido em Carlos I 1649."), ("edinburgh", "principal", _LUGAR_EVENTO, "Carlos I 1649", "Lugar envolvido em Carlos I 1649.")]),
    _elink("pos-reforma-quakers-fox-pendle", "Quakers 1652", "Quakers 1652 — lugares envolvidos", ["quakers-fox-pendle"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("pendle-hill", "principal", _LUGAR_EVENTO, "Quakers 1652", "Lugar envolvido em Quakers 1652."), ("london", "principal", _LUGAR_EVENTO, "Quakers 1652", "Lugar envolvido em Quakers 1652.")]),
    _elink("pos-reforma-dutch-brazil-end", "Brasil holandês 1654", "Brasil holandês 1654 — lugares envolvidos", ["dutch-brazil-end"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("recife", "principal", _LUGAR_EVENTO, "Brasil holandês 1654", "Lugar envolvido em Brasil holandês 1654."), ("salvador-bahia", "principal", _LUGAR_EVENTO, "Brasil holandês 1654", "Lugar envolvido em Brasil holandês 1654."), ("amsterdam", "principal", _LUGAR_EVENTO, "Brasil holandês 1654", "Lugar envolvido em Brasil holandês 1654."), ("new-york", "principal", _LUGAR_EVENTO, "Brasil holandês 1654", "Lugar envolvido em Brasil holandês 1654.")]),
    _elink("pos-reforma-pascal-provincial-letters", "Pascal 1656", "Pascal 1656 — lugares envolvidos", ["pascal-provincial-letters"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("paris", "principal", _LUGAR_EVENTO, "Pascal 1656", "Lugar envolvido em Pascal 1656."), ("port-royal-des-champs", "principal", _LUGAR_EVENTO, "Pascal 1656", "Lugar envolvido em Pascal 1656."), ("rome", "principal", _LUGAR_EVENTO, "Pascal 1656", "Lugar envolvido em Pascal 1656.")]),
    _elink("pos-reforma-great-ejection-1662", "Grande Ejeção 1662", "Grande Ejeção 1662 — lugares envolvidos", ["great-ejection-1662"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("london", "principal", _LUGAR_EVENTO, "Grande Ejeção 1662", "Lugar envolvido em Grande Ejeção 1662."), ("bedford", "principal", _LUGAR_EVENTO, "Grande Ejeção 1662", "Lugar envolvido em Grande Ejeção 1662.")]),
    _elink("pos-reforma-spinoza-tractatus", "Spinoza 1670", "Spinoza 1670 — lugares envolvidos", ["spinoza-tractatus"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("amsterdam", "principal", _LUGAR_EVENTO, "Spinoza 1670", "Lugar envolvido em Spinoza 1670."), ("the-hague", "principal", _LUGAR_EVENTO, "Spinoza 1670", "Lugar envolvido em Spinoza 1670.")]),
    _elink("pos-reforma-jerusalem-synod-dositheus", "Dositeu 1672", "Dositeu 1672 — lugares envolvidos", ["jerusalem-synod-dositheus"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("jerusalem", "principal", _LUGAR_EVENTO, "Dositeu 1672", "Lugar envolvido em Dositeu 1672."), ("constantinople", "principal", _LUGAR_EVENTO, "Dositeu 1672", "Lugar envolvido em Dositeu 1672.")]),
    _elink("pos-reforma-spener-pia-desideria", "Spener 1675", "Spener 1675 — lugares envolvidos", ["spener-pia-desideria"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("frankfurt-main", "principal", _LUGAR_EVENTO, "Spener 1675", "Lugar envolvido em Spener 1675."), ("halle", "principal", _LUGAR_EVENTO, "Spener 1675", "Lugar envolvido em Spener 1675.")]),
    _elink("pos-reforma-bunyan-pilgrims-progress", "O Peregrino 1678", "O Peregrino 1678 — lugares envolvidos", ["bunyan-pilgrims-progress"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("bedford", "principal", _LUGAR_EVENTO, "O Peregrino 1678", "Lugar envolvido em O Peregrino 1678."), ("london", "principal", _LUGAR_EVENTO, "O Peregrino 1678", "Lugar envolvido em O Peregrino 1678.")]),
    _elink("pos-reforma-pennsylvania-holy-experiment", "Pensilvânia 1681", "Pensilvânia 1681 — lugares envolvidos", ["pennsylvania-holy-experiment"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("philadelphia", "principal", _LUGAR_EVENTO, "Pensilvânia 1681", "Lugar envolvido em Pensilvânia 1681."), ("london", "principal", _LUGAR_EVENTO, "Pensilvânia 1681", "Lugar envolvido em Pensilvânia 1681.")]),
    _elink("pos-reforma-revocation-edict-nantes", "Revogação de Nantes 1685", "Revogação de Nantes 1685 — lugares envolvidos", ["revocation-edict-nantes"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("nantes", "principal", _LUGAR_EVENTO, "Revogação de Nantes 1685", "Lugar envolvido em Revogação de Nantes 1685."), ("paris", "principal", _LUGAR_EVENTO, "Revogação de Nantes 1685", "Lugar envolvido em Revogação de Nantes 1685."), ("amsterdam", "principal", _LUGAR_EVENTO, "Revogação de Nantes 1685", "Lugar envolvido em Revogação de Nantes 1685."), ("berlin", "principal", _LUGAR_EVENTO, "Revogação de Nantes 1685", "Lugar envolvido em Revogação de Nantes 1685."), ("cape-town", "principal", _LUGAR_EVENTO, "Revogação de Nantes 1685", "Lugar envolvido em Revogação de Nantes 1685.")]),
    _elink("pos-reforma-toleration-act-locke", "Tolerância 1689", "Tolerância 1689 — lugares envolvidos", ["toleration-act-locke"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("london", "principal", _LUGAR_EVENTO, "Tolerância 1689", "Lugar envolvido em Tolerância 1689."), ("amsterdam", "principal", _LUGAR_EVENTO, "Tolerância 1689", "Lugar envolvido em Tolerância 1689.")]),
    _elink("pos-reforma-london-baptist-confession", "Confissão Batista 1689", "Confissão Batista 1689 — lugares envolvidos", ["london-baptist-confession"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("london", "principal", _LUGAR_EVENTO, "Confissão Batista 1689", "Lugar envolvido em Confissão Batista 1689."), ("bedford", "principal", _LUGAR_EVENTO, "Confissão Batista 1689", "Lugar envolvido em Confissão Batista 1689.")]),
    _elink("pos-reforma-salem-witch-trials", "Salém 1692", "Salém 1692 — lugares envolvidos", ["salem-witch-trials"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("salem-massachusetts", "principal", _LUGAR_EVENTO, "Salém 1692", "Lugar envolvido em Salém 1692."), ("boston", "principal", _LUGAR_EVENTO, "Salém 1692", "Lugar envolvido em Salém 1692.")]),
    _elink("pos-reforma-palmares-zumbi", "Palmares 1695", "Palmares 1695 — lugares envolvidos", ["palmares-zumbi"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("palmares-region", "principal", _LUGAR_EVENTO, "Palmares 1695", "Lugar envolvido em Palmares 1695."), ("recife", "principal", _LUGAR_EVENTO, "Palmares 1695", "Lugar envolvido em Palmares 1695."), ("luanda", "principal", _LUGAR_EVENTO, "Palmares 1695", "Lugar envolvido em Palmares 1695.")]),
    _elink("pos-reforma-francke-halle", "Halle 1698", "Halle 1698 — lugares envolvidos", ["francke-halle"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("halle", "principal", _LUGAR_EVENTO, "Halle 1698", "Lugar envolvido em Halle 1698."), ("berlin", "principal", _LUGAR_EVENTO, "Halle 1698", "Lugar envolvido em Halle 1698.")]),
    _elink("pos-reforma-kimpa-vita-congo", "Kimpa Vita 1704", "Kimpa Vita 1704 — lugares envolvidos", ["kimpa-vita-congo"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("mbanza-kongo", "principal", _LUGAR_EVENTO, "Kimpa Vita 1704", "Lugar envolvido em Kimpa Vita 1704."), ("luanda", "principal", _LUGAR_EVENTO, "Kimpa Vita 1704", "Lugar envolvido em Kimpa Vita 1704."), ("rome", "principal", _LUGAR_EVENTO, "Kimpa Vita 1704", "Lugar envolvido em Kimpa Vita 1704.")]),
    _elink("pos-reforma-tranquebar-mission", "Tranquebar 1706", "Tranquebar 1706 — lugares envolvidos", ["tranquebar-mission"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("tranquebar", "principal", _LUGAR_EVENTO, "Tranquebar 1706", "Lugar envolvido em Tranquebar 1706."), ("copenhagen", "principal", _LUGAR_EVENTO, "Tranquebar 1706", "Lugar envolvido em Tranquebar 1706."), ("halle", "principal", _LUGAR_EVENTO, "Tranquebar 1706", "Lugar envolvido em Tranquebar 1706.")]),
    _elink("pos-reforma-watts-hymns", "Watts 1707", "Watts 1707 — lugares envolvidos", ["watts-hymns"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("southampton-watts", "principal", _LUGAR_EVENTO, "Watts 1707", "Lugar envolvido em Watts 1707."), ("london", "principal", _LUGAR_EVENTO, "Watts 1707", "Lugar envolvido em Watts 1707.")]),
    _elink("pos-reforma-peter-great-holy-synod", "Santo Sínodo 1721", "Santo Sínodo 1721 — lugares envolvidos", ["peter-great-holy-synod"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("st-petersburg", "principal", _LUGAR_EVENTO, "Santo Sínodo 1721", "Lugar envolvido em Santo Sínodo 1721."), ("moscow", "principal", _LUGAR_EVENTO, "Santo Sínodo 1721", "Lugar envolvido em Santo Sínodo 1721.")]),
    _elink("pos-reforma-herrnhut-moravian-renewal", "Herrnhut 1727", "Herrnhut 1727 — lugares envolvidos", ["herrnhut-moravian-renewal"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("herrnhut", "principal", _LUGAR_EVENTO, "Herrnhut 1727", "Lugar envolvido em Herrnhut 1727."), ("london", "principal", _LUGAR_EVENTO, "Herrnhut 1727", "Lugar envolvido em Herrnhut 1727."), ("savannah", "principal", _LUGAR_EVENTO, "Herrnhut 1727", "Lugar envolvido em Herrnhut 1727.")]),
    _elink("pos-reforma-first-great-awakening", "Despertamento 1734", "Despertamento 1734 — lugares envolvidos", ["first-great-awakening"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("northampton-massachusetts", "principal", _LUGAR_EVENTO, "Despertamento 1734", "Lugar envolvido em Despertamento 1734."), ("boston", "principal", _LUGAR_EVENTO, "Despertamento 1734", "Lugar envolvido em Despertamento 1734."), ("london", "principal", _LUGAR_EVENTO, "Despertamento 1734", "Lugar envolvido em Despertamento 1734.")]),
    _elink("pos-reforma-wesley", "Wesley 1738", "Wesley 1738 — lugares envolvidos", ["wesley"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("london", "principal", _LUGAR_EVENTO, "Wesley 1738", "Lugar envolvido em Wesley 1738."), ("oxford", "principal", _LUGAR_EVENTO, "Wesley 1738", "Lugar envolvido em Wesley 1738."), ("herrnhut", "principal", _LUGAR_EVENTO, "Wesley 1738", "Lugar envolvido em Wesley 1738."), ("savannah", "principal", _LUGAR_EVENTO, "Wesley 1738", "Lugar envolvido em Wesley 1738.")]),
    _elink("pos-reforma-whitefield-open-air", "Whitefield 1739", "Whitefield 1739 — lugares envolvidos", ["whitefield-open-air"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("bristol", "principal", _LUGAR_EVENTO, "Whitefield 1739", "Lugar envolvido em Whitefield 1739."), ("london", "principal", _LUGAR_EVENTO, "Whitefield 1739", "Lugar envolvido em Whitefield 1739."), ("boston", "principal", _LUGAR_EVENTO, "Whitefield 1739", "Lugar envolvido em Whitefield 1739."), ("savannah", "principal", _LUGAR_EVENTO, "Whitefield 1739", "Lugar envolvido em Whitefield 1739.")]),
    _elink("pos-reforma-chinese-rites-controversy", "Ritos chineses 1742", "Ritos chineses 1742 — lugares envolvidos", ["chinese-rites-controversy"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("beijing", "principal", _LUGAR_EVENTO, "Ritos chineses 1742", "Lugar envolvido em Ritos chineses 1742."), ("rome", "principal", _LUGAR_EVENTO, "Ritos chineses 1742", "Lugar envolvido em Ritos chineses 1742.")]),
    _elink("pos-reforma-brainerd-native-mission", "Brainerd 1747", "Brainerd 1747 — lugares envolvidos", ["brainerd-native-mission"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("stockbridge-massachusetts", "principal", _LUGAR_EVENTO, "Brainerd 1747", "Lugar envolvido em Brainerd 1747."), ("northampton-massachusetts", "principal", _LUGAR_EVENTO, "Brainerd 1747", "Lugar envolvido em Brainerd 1747.")]),
    _elink("pos-reforma-lisbon-earthquake", "Lisboa 1755", "Lisboa 1755 — lugares envolvidos", ["lisbon-earthquake"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("lisbon", "principal", _LUGAR_EVENTO, "Lisboa 1755", "Lugar envolvido em Lisboa 1755."), ("paris", "principal", _LUGAR_EVENTO, "Lisboa 1755", "Lugar envolvido em Lisboa 1755.")]),
    _elink("pos-reforma-pombal-expels-jesuits", "Pombal 1759", "Pombal 1759 — lugares envolvidos", ["pombal-expels-jesuits"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("lisbon", "principal", _LUGAR_EVENTO, "Pombal 1759", "Lugar envolvido em Pombal 1759."), ("salvador-bahia", "principal", _LUGAR_EVENTO, "Pombal 1759", "Lugar envolvido em Pombal 1759."), ("rio-de-janeiro", "principal", _LUGAR_EVENTO, "Pombal 1759", "Lugar envolvido em Pombal 1759."), ("rome", "principal", _LUGAR_EVENTO, "Pombal 1759", "Lugar envolvido em Pombal 1759.")]),
    _elink("pos-reforma-american-independence-religious-liberty", "Liberdade religiosa 1776", "Liberdade religiosa 1776 — lugares envolvidos", ["american-independence-religious-liberty"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("philadelphia", "principal", _LUGAR_EVENTO, "Liberdade religiosa 1776", "Lugar envolvido em Liberdade religiosa 1776."), ("boston", "principal", _LUGAR_EVENTO, "Liberdade religiosa 1776", "Lugar envolvido em Liberdade religiosa 1776."), ("london", "principal", _LUGAR_EVENTO, "Liberdade religiosa 1776", "Lugar envolvido em Liberdade religiosa 1776.")]),
    _elink("pos-reforma-raikes-sunday-schools", "Escolas dominicais 1780", "Escolas dominicais 1780 — lugares envolvidos", ["raikes-sunday-schools"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("gloucester", "principal", _LUGAR_EVENTO, "Escolas dominicais 1780", "Lugar envolvido em Escolas dominicais 1780."), ("london", "principal", _LUGAR_EVENTO, "Escolas dominicais 1780", "Lugar envolvido em Escolas dominicais 1780.")]),
    _elink("pos-reforma-korean-catholic-beginnings", "Coreia 1784", "Coreia 1784 — lugares envolvidos", ["korean-catholic-beginnings"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("seoul", "principal", _LUGAR_EVENTO, "Coreia 1784", "Lugar envolvido em Coreia 1784."), ("beijing", "principal", _LUGAR_EVENTO, "Coreia 1784", "Lugar envolvido em Coreia 1784.")]),
    _elink("pos-reforma-abolition-society-1787", "Abolicionismo 1787", "Abolicionismo 1787 — lugares envolvidos", ["abolition-society-1787"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("london", "principal", _LUGAR_EVENTO, "Abolicionismo 1787", "Lugar envolvido em Abolicionismo 1787."), ("liverpool", "principal", _LUGAR_EVENTO, "Abolicionismo 1787", "Lugar envolvido em Abolicionismo 1787.")]),
    _elink("pos-reforma-french-revolution-church", "Revolução Francesa 1789", "Revolução Francesa 1789 — lugares envolvidos", ["french-revolution-church"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("paris", "principal", _LUGAR_EVENTO, "Revolução Francesa 1789", "Lugar envolvido em Revolução Francesa 1789."), ("rome", "principal", _LUGAR_EVENTO, "Revolução Francesa 1789", "Lugar envolvido em Revolução Francesa 1789.")]),
    _elink("pos-reforma-carey-modern-missions", "Carey 1792", "Carey 1792 — lugares envolvidos", ["carey-modern-missions"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("kettering", "principal", _LUGAR_EVENTO, "Carey 1792", "Lugar envolvido em Carey 1792."), ("london", "principal", _LUGAR_EVENTO, "Carey 1792", "Lugar envolvido em Carey 1792."), ("serampore", "principal", _LUGAR_EVENTO, "Carey 1792", "Lugar envolvido em Carey 1792.")]),
    _elink("pos-reforma-paine-age-of-reason", "Paine 1794", "Paine 1794 — lugares envolvidos", ["paine-age-of-reason"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("paris", "principal", _LUGAR_EVENTO, "Paine 1794", "Lugar envolvido em Paine 1794."), ("london", "principal", _LUGAR_EVENTO, "Paine 1794", "Lugar envolvido em Paine 1794."), ("philadelphia", "principal", _LUGAR_EVENTO, "Paine 1794", "Lugar envolvido em Paine 1794.")]),
    _elink("pos-reforma-schleiermacher-on-religion", "Schleiermacher 1799", "Schleiermacher 1799 — lugares envolvidos", ["schleiermacher-on-religion"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("berlin", "principal", _LUGAR_EVENTO, "Schleiermacher 1799", "Lugar envolvido em Schleiermacher 1799."), ("halle", "principal", _LUGAR_EVENTO, "Schleiermacher 1799", "Lugar envolvido em Schleiermacher 1799.")]),
    _elink("pos-reforma-pessoa-margaret-fell", "Margaret Fell", "Margaret Fell — lugares envolvidos", ["margaret-fell"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("london", "principal", _LUGAR_EVENTO, "Margaret Fell", "Lugar envolvido em Margaret Fell."), ("pendle-hill", "principal", _LUGAR_EVENTO, "Margaret Fell", "Lugar envolvido em Margaret Fell.")]),
    _elink("pos-reforma-pessoa-george-fox", "George Fox", "George Fox — lugares envolvidos", ["george-fox"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("pendle-hill", "principal", _LUGAR_EVENTO, "George Fox", "Lugar envolvido em George Fox."), ("london", "principal", _LUGAR_EVENTO, "George Fox", "Lugar envolvido em George Fox.")]),
    _elink("pos-reforma-pessoa-blaise-pascal", "Pascal", "Pascal — lugares envolvidos", ["blaise-pascal"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("paris", "principal", _LUGAR_EVENTO, "Pascal", "Lugar envolvido em Pascal."), ("port-royal-des-champs", "principal", _LUGAR_EVENTO, "Pascal", "Lugar envolvido em Pascal.")]),
    _elink("pos-reforma-pessoa-john-bunyan", "Bunyan", "Bunyan — lugares envolvidos", ["john-bunyan"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("bedford", "principal", _LUGAR_EVENTO, "Bunyan", "Lugar envolvido em Bunyan."), ("london", "principal", _LUGAR_EVENTO, "Bunyan", "Lugar envolvido em Bunyan.")]),
    _elink("pos-reforma-pessoa-philip-jakob-spener", "Spener", "Spener — lugares envolvidos", ["philip-jakob-spener"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("frankfurt-main", "principal", _LUGAR_EVENTO, "Spener", "Lugar envolvido em Spener."), ("halle", "principal", _LUGAR_EVENTO, "Spener", "Lugar envolvido em Spener.")]),
    _elink("pos-reforma-pessoa-dositheus-jerusalem", "Dositeu", "Dositeu — lugares envolvidos", ["dositheus-jerusalem"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("jerusalem", "principal", _LUGAR_EVENTO, "Dositeu", "Lugar envolvido em Dositeu."), ("constantinople", "principal", _LUGAR_EVENTO, "Dositeu", "Lugar envolvido em Dositeu.")]),
    _elink("pos-reforma-pessoa-william-penn", "William Penn", "William Penn — lugares envolvidos", ["william-penn"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("philadelphia", "principal", _LUGAR_EVENTO, "William Penn", "Lugar envolvido em William Penn."), ("london", "principal", _LUGAR_EVENTO, "William Penn", "Lugar envolvido em William Penn.")]),
    _elink("pos-reforma-pessoa-august-hermann-francke", "Francke", "Francke — lugares envolvidos", ["august-hermann-francke"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("halle", "principal", _LUGAR_EVENTO, "Francke", "Lugar envolvido em Francke.")]),
    _elink("pos-reforma-pessoa-zumbi-dos-palmares", "Zumbi", "Zumbi — lugares envolvidos", ["zumbi-dos-palmares"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("palmares-region", "principal", _LUGAR_EVENTO, "Zumbi", "Lugar envolvido em Zumbi.")]),
    _elink("pos-reforma-pessoa-kimpa-vita", "Kimpa Vita", "Kimpa Vita — lugares envolvidos", ["kimpa-vita"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("mbanza-kongo", "principal", _LUGAR_EVENTO, "Kimpa Vita", "Lugar envolvido em Kimpa Vita.")]),
    _elink("pos-reforma-pessoa-bartholomaeus-ziegenbalg", "Ziegenbalg", "Ziegenbalg — lugares envolvidos", ["bartholomaeus-ziegenbalg"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("tranquebar", "principal", _LUGAR_EVENTO, "Ziegenbalg", "Lugar envolvido em Ziegenbalg."), ("halle", "principal", _LUGAR_EVENTO, "Ziegenbalg", "Lugar envolvido em Ziegenbalg.")]),
    _elink("pos-reforma-pessoa-isaac-watts", "Isaac Watts", "Isaac Watts — lugares envolvidos", ["isaac-watts"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("southampton-watts", "principal", _LUGAR_EVENTO, "Isaac Watts", "Lugar envolvido em Isaac Watts."), ("london", "principal", _LUGAR_EVENTO, "Isaac Watts", "Lugar envolvido em Isaac Watts.")]),
    _elink("pos-reforma-pessoa-nikolaus-zinzendorf", "Zinzendorf", "Zinzendorf — lugares envolvidos", ["nikolaus-zinzendorf"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("herrnhut", "principal", _LUGAR_EVENTO, "Zinzendorf", "Lugar envolvido em Zinzendorf."), ("london", "principal", _LUGAR_EVENTO, "Zinzendorf", "Lugar envolvido em Zinzendorf.")]),
    _elink("pos-reforma-pessoa-jonathan-edwards", "Jonathan Edwards", "Jonathan Edwards — lugares envolvidos", ["jonathan-edwards"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("northampton-massachusetts", "principal", _LUGAR_EVENTO, "Jonathan Edwards", "Lugar envolvido em Jonathan Edwards."), ("stockbridge-massachusetts", "principal", _LUGAR_EVENTO, "Jonathan Edwards", "Lugar envolvido em Jonathan Edwards.")]),
    _elink("pos-reforma-pessoa-susanna-wesley", "Susanna Wesley", "Susanna Wesley — lugares envolvidos", ["susanna-wesley"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("london", "principal", _LUGAR_EVENTO, "Susanna Wesley", "Lugar envolvido em Susanna Wesley."), ("oxford", "principal", _LUGAR_EVENTO, "Susanna Wesley", "Lugar envolvido em Susanna Wesley.")]),
    _elink("pos-reforma-pessoa-george-whitefield", "Whitefield", "Whitefield — lugares envolvidos", ["george-whitefield"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("bristol", "principal", _LUGAR_EVENTO, "Whitefield", "Lugar envolvido em Whitefield."), ("london", "principal", _LUGAR_EVENTO, "Whitefield", "Lugar envolvido em Whitefield."), ("savannah", "principal", _LUGAR_EVENTO, "Whitefield", "Lugar envolvido em Whitefield.")]),
    _elink("pos-reforma-pessoa-david-brainerd", "Brainerd", "Brainerd — lugares envolvidos", ["david-brainerd"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("stockbridge-massachusetts", "principal", _LUGAR_EVENTO, "Brainerd", "Lugar envolvido em Brainerd.")]),
    _elink("pos-reforma-pessoa-olaudah-equiano", "Equiano", "Equiano — lugares envolvidos", ["olaudah-equiano"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("london", "principal", _LUGAR_EVENTO, "Equiano", "Lugar envolvido em Equiano."), ("luanda", "principal", _LUGAR_EVENTO, "Equiano", "Lugar envolvido em Equiano.")]),
    _elink("pos-reforma-pessoa-william-wilberforce", "Wilberforce", "Wilberforce — lugares envolvidos", ["william-wilberforce"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("london", "principal", _LUGAR_EVENTO, "Wilberforce", "Lugar envolvido em Wilberforce.")]),
    _elink("pos-reforma-pessoa-yi-seung-hun", "Yi Seung-hun", "Yi Seung-hun — lugares envolvidos", ["yi-seung-hun"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("seoul", "principal", _LUGAR_EVENTO, "Yi Seung-hun", "Lugar envolvido em Yi Seung-hun."), ("beijing", "principal", _LUGAR_EVENTO, "Yi Seung-hun", "Lugar envolvido em Yi Seung-hun.")]),
    _elink("pos-reforma-pessoa-friedrich-schleiermacher", "Schleiermacher", "Schleiermacher — lugares envolvidos", ["friedrich-schleiermacher"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("berlin", "principal", _LUGAR_EVENTO, "Schleiermacher", "Lugar envolvido em Schleiermacher."), ("halle", "principal", _LUGAR_EVENTO, "Schleiermacher", "Lugar envolvido em Schleiermacher.")]),
    _elink("pos-reforma-pessoa-wesley", "John Wesley", "John Wesley — lugares envolvidos", ["wesley"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("london", "principal", _LUGAR_EVENTO, "John Wesley", "Lugar envolvido em John Wesley."), ("oxford", "principal", _LUGAR_EVENTO, "John Wesley", "Lugar envolvido em John Wesley."), ("savannah", "principal", _LUGAR_EVENTO, "John Wesley", "Lugar envolvido em John Wesley.")]),
    _elink("pos-reforma-pessoa-carey", "William Carey", "William Carey — lugares envolvidos", ["carey"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("kettering", "principal", _LUGAR_EVENTO, "William Carey", "Lugar envolvido em William Carey."), ("serampore", "principal", _LUGAR_EVENTO, "William Carey", "Lugar envolvido em William Carey.")]),
]
_EVENT_PLACE_LINKS.extend(_EARLY_MODERN_PLACE_LINKS)


# Missões, abolição e novos movimentos (2026-12-29): cada evento/pessoa
# abre só nos lugares envolvidos, na época do atlas correspondente.
def _modlink(link_id,label,title,event_ids,note,places):
    return {"id":link_id,"short_label":label,"title":title,"timeline_event_ids":event_ids,"note":note,"places":places,"era_id":"missoes-abolicao-novos-movimentos"}

_MODERN_PLACE_LINKS=[
    _modlink("moderna-cane-ridge-second-awakening", "Cane Ridge 1801", "Cane Ridge 1801 — lugares envolvidos", ["cane-ridge-second-awakening"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("cane-ridge-kentucky", "principal", _LUGAR_EVENTO, "Cane Ridge 1801", "Lugar envolvido em Cane Ridge 1801."), ("boston", "principal", _LUGAR_EVENTO, "Cane Ridge 1801", "Lugar envolvido em Cane Ridge 1801.")]),
    _modlink("moderna-british-foreign-bible-society", "Sociedade Bíblica 1804", "Sociedade Bíblica 1804 — lugares envolvidos", ["british-foreign-bible-society"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("london", "principal", _LUGAR_EVENTO, "Sociedade Bíblica 1804", "Lugar envolvido em Sociedade Bíblica 1804.")]),
    _modlink("moderna-abolition-slave-trade-1807", "Tráfico abolido 1807", "Tráfico abolido 1807 — lugares envolvidos", ["abolition-slave-trade-1807"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("london", "principal", _LUGAR_EVENTO, "Tráfico abolido 1807", "Lugar envolvido em Tráfico abolido 1807."), ("liverpool", "principal", _LUGAR_EVENTO, "Tráfico abolido 1807", "Lugar envolvido em Tráfico abolido 1807.")]),
    _modlink("moderna-brazil-court-religious-tolerance", "Rio 1808", "Rio 1808 — lugares envolvidos", ["brazil-court-religious-tolerance"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("rio-de-janeiro", "principal", _LUGAR_EVENTO, "Rio 1808", "Lugar envolvido em Rio 1808."), ("lisbon", "principal", _LUGAR_EVENTO, "Rio 1808", "Lugar envolvido em Rio 1808.")]),
    _modlink("moderna-judson-burma-missions", "Judson 1813", "Judson 1813 — lugares envolvidos", ["judson-burma-missions"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("yangon", "principal", _LUGAR_EVENTO, "Judson 1813", "Lugar envolvido em Judson 1813."), ("boston", "principal", _LUGAR_EVENTO, "Judson 1813", "Lugar envolvido em Judson 1813."), ("serampore", "principal", _LUGAR_EVENTO, "Judson 1813", "Lugar envolvido em Judson 1813.")]),
    _modlink("moderna-ame-church-richard-allen", "AME 1816", "AME 1816 — lugares envolvidos", ["ame-church-richard-allen"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("philadelphia", "principal", _LUGAR_EVENTO, "AME 1816", "Lugar envolvido em AME 1816."), ("new-york", "principal", _LUGAR_EVENTO, "AME 1816", "Lugar envolvido em AME 1816.")]),
    _modlink("moderna-mormon-church-founded", "Mórmons 1830", "Mórmons 1830 — lugares envolvidos", ["mormon-church-founded"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("palmyra-new-york", "principal", _LUGAR_EVENTO, "Mórmons 1830", "Lugar envolvido em Mórmons 1830."), ("salt-lake-city", "principal", _LUGAR_EVENTO, "Mórmons 1830", "Lugar envolvido em Mórmons 1830.")]),
    _modlink("moderna-british-slavery-abolition-1833", "Abolição britânica 1833", "Abolição britânica 1833 — lugares envolvidos", ["british-slavery-abolition-1833"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("london", "principal", _LUGAR_EVENTO, "Abolição britânica 1833", "Lugar envolvido em Abolição britânica 1833."), ("montego-bay", "principal", _LUGAR_EVENTO, "Abolição britânica 1833", "Lugar envolvido em Abolição britânica 1833."), ("georgetown-demerara", "principal", _LUGAR_EVENTO, "Abolição britânica 1833", "Lugar envolvido em Abolição britânica 1833.")]),
    _modlink("moderna-oxford", "Oxford 1833", "Oxford 1833 — lugares envolvidos", ["oxford"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("oxford", "principal", _LUGAR_EVENTO, "Oxford 1833", "Lugar envolvido em Oxford 1833."), ("london", "principal", _LUGAR_EVENTO, "Oxford 1833", "Lugar envolvido em Oxford 1833.")]),
    _modlink("moderna-strauss-life-of-jesus", "Strauss 1835", "Strauss 1835 — lugares envolvidos", ["strauss-life-of-jesus"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("tuebingen", "principal", _LUGAR_EVENTO, "Strauss 1835", "Lugar envolvido em Strauss 1835."), ("berlin", "principal", _LUGAR_EVENTO, "Strauss 1835", "Lugar envolvido em Strauss 1835.")]),
    _modlink("moderna-millerite-great-disappointment", "Desapontamento 1844", "Desapontamento 1844 — lugares envolvidos", ["millerite-great-disappointment"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("boston", "principal", _LUGAR_EVENTO, "Desapontamento 1844", "Lugar envolvido em Desapontamento 1844."), ("new-york", "principal", _LUGAR_EVENTO, "Desapontamento 1844", "Lugar envolvido em Desapontamento 1844.")]),
    _modlink("moderna-wichern-inner-mission", "Missão Interior 1848", "Missão Interior 1848 — lugares envolvidos", ["wichern-inner-mission"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("hamburg", "principal", _LUGAR_EVENTO, "Missão Interior 1848", "Lugar envolvido em Missão Interior 1848."), ("berlin", "principal", _LUGAR_EVENTO, "Missão Interior 1848", "Lugar envolvido em Missão Interior 1848.")]),
    _modlink("moderna-taiping-rebellion-christianity", "Taiping 1851", "Taiping 1851 — lugares envolvidos", ["taiping-rebellion-christianity"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("nanjing", "principal", _LUGAR_EVENTO, "Taiping 1851", "Lugar envolvido em Taiping 1851."), ("shanghai", "principal", _LUGAR_EVENTO, "Taiping 1851", "Lugar envolvido em Taiping 1851.")]),
    _modlink("moderna-immaculate-conception-1854", "Imaculada 1854", "Imaculada 1854 — lugares envolvidos", ["immaculate-conception-1854"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("rome", "principal", _LUGAR_EVENTO, "Imaculada 1854", "Lugar envolvido em Imaculada 1854."), ("paris", "principal", _LUGAR_EVENTO, "Imaculada 1854", "Lugar envolvido em Imaculada 1854.")]),
    _modlink("moderna-livingstone-missionary-travels", "Livingstone 1857", "Livingstone 1857 — lugares envolvidos", ["livingstone-missionary-travels"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("cape-town", "principal", _LUGAR_EVENTO, "Livingstone 1857", "Lugar envolvido em Livingstone 1857."), ("luanda", "principal", _LUGAR_EVENTO, "Livingstone 1857", "Lugar envolvido em Livingstone 1857."), ("quelimane", "principal", _LUGAR_EVENTO, "Livingstone 1857", "Lugar envolvido em Livingstone 1857."), ("london", "principal", _LUGAR_EVENTO, "Livingstone 1857", "Lugar envolvido em Livingstone 1857.")]),
    _modlink("moderna-darwin-origin-of-species", "Darwin 1859", "Darwin 1859 — lugares envolvidos", ["darwin-origin-of-species"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("downe-kent", "principal", _LUGAR_EVENTO, "Darwin 1859", "Lugar envolvido em Darwin 1859."), ("london", "principal", _LUGAR_EVENTO, "Darwin 1859", "Lugar envolvido em Darwin 1859."), ("oxford", "principal", _LUGAR_EVENTO, "Darwin 1859", "Lugar envolvido em Darwin 1859.")]),
    _modlink("moderna-brazil-presbyterian-church-1862", "Presbiterianos Rio 1862", "Presbiterianos Rio 1862 — lugares envolvidos", ["brazil-presbyterian-church-1862"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("rio-de-janeiro", "principal", _LUGAR_EVENTO, "Presbiterianos Rio 1862", "Lugar envolvido em Presbiterianos Rio 1862."), ("salvador-bahia", "principal", _LUGAR_EVENTO, "Presbiterianos Rio 1862", "Lugar envolvido em Presbiterianos Rio 1862.")]),
    _modlink("moderna-crowther-niger-bishop", "Crowther 1864", "Crowther 1864 — lugares envolvidos", ["crowther-niger-bishop"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("lagos", "principal", _LUGAR_EVENTO, "Crowther 1864", "Lugar envolvido em Crowther 1864."), ("freetown", "principal", _LUGAR_EVENTO, "Crowther 1864", "Lugar envolvido em Crowther 1864."), ("london", "principal", _LUGAR_EVENTO, "Crowther 1864", "Lugar envolvido em Crowther 1864.")]),
    _modlink("moderna-hudson-taylor-china-inland-mission", "Hudson Taylor 1865", "Hudson Taylor 1865 — lugares envolvidos", ["hudson-taylor-china-inland-mission"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("shanghai", "principal", _LUGAR_EVENTO, "Hudson Taylor 1865", "Lugar envolvido em Hudson Taylor 1865."), ("beijing", "principal", _LUGAR_EVENTO, "Hudson Taylor 1865", "Lugar envolvido em Hudson Taylor 1865."), ("london", "principal", _LUGAR_EVENTO, "Hudson Taylor 1865", "Lugar envolvido em Hudson Taylor 1865.")]),
    _modlink("moderna-emancipation-black-churches", "Emancipação 1865", "Emancipação 1865 — lugares envolvidos", ["emancipation-black-churches"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("washington-dc", "principal", _LUGAR_EVENTO, "Emancipação 1865", "Lugar envolvido em Emancipação 1865."), ("atlanta", "principal", _LUGAR_EVENTO, "Emancipação 1865", "Lugar envolvido em Emancipação 1865."), ("philadelphia", "principal", _LUGAR_EVENTO, "Emancipação 1865", "Lugar envolvido em Emancipação 1865.")]),
    _modlink("moderna-vatican-i-infallibility", "Vaticano I 1870", "Vaticano I 1870 — lugares envolvidos", ["vatican-i-infallibility"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("rome", "principal", _LUGAR_EVENTO, "Vaticano I 1870", "Lugar envolvido em Vaticano I 1870.")]),
    _modlink("moderna-keswick-holiness-1875", "Keswick 1875", "Keswick 1875 — lugares envolvidos", ["keswick-holiness-1875"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("keswick", "principal", _LUGAR_EVENTO, "Keswick 1875", "Lugar envolvido em Keswick 1875."), ("london", "principal", _LUGAR_EVENTO, "Keswick 1875", "Lugar envolvido em Keswick 1875.")]),
    _modlink("moderna-salvation-army-booth", "Exército de Salvação 1878", "Exército de Salvação 1878 — lugares envolvidos", ["salvation-army-booth"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("london", "principal", _LUGAR_EVENTO, "Exército de Salvação 1878", "Lugar envolvido em Exército de Salvação 1878.")]),
    _modlink("moderna-congo-berlin-conference-missions", "Berlim/Congo 1885", "Berlim/Congo 1885 — lugares envolvidos", ["congo-berlin-conference-missions"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("berlin", "principal", _LUGAR_EVENTO, "Berlim/Congo 1885", "Lugar envolvido em Berlim/Congo 1885."), ("brussels", "principal", _LUGAR_EVENTO, "Berlim/Congo 1885", "Lugar envolvido em Berlim/Congo 1885."), ("mbanza-kongo", "principal", _LUGAR_EVENTO, "Berlim/Congo 1885", "Lugar envolvido em Berlim/Congo 1885.")]),
    _modlink("moderna-student-volunteer-movement", "Voluntários 1886", "Voluntários 1886 — lugares envolvidos", ["student-volunteer-movement"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("northfield-massachusetts", "principal", _LUGAR_EVENTO, "Voluntários 1886", "Lugar envolvido em Voluntários 1886."), ("new-york", "principal", _LUGAR_EVENTO, "Voluntários 1886", "Lugar envolvido em Voluntários 1886.")]),
    _modlink("moderna-brazil-abolition-1888", "Abolição Brasil 1888", "Abolição Brasil 1888 — lugares envolvidos", ["brazil-abolition-1888"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("rio-de-janeiro", "principal", _LUGAR_EVENTO, "Abolição Brasil 1888", "Lugar envolvido em Abolição Brasil 1888."), ("salvador-bahia", "principal", _LUGAR_EVENTO, "Abolição Brasil 1888", "Lugar envolvido em Abolição Brasil 1888."), ("recife", "principal", _LUGAR_EVENTO, "Abolição Brasil 1888", "Lugar envolvido em Abolição Brasil 1888.")]),
    _modlink("moderna-ramabai-mukti-mission", "Ramabai 1889", "Ramabai 1889 — lugares envolvidos", ["ramabai-mukti-mission"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("pune", "principal", _LUGAR_EVENTO, "Ramabai 1889", "Lugar envolvido em Ramabai 1889.")]),
    _modlink("moderna-harnack-what-is-christianity", "Harnack 1900", "Harnack 1900 — lugares envolvidos", ["harnack-what-is-christianity"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("berlin", "principal", _LUGAR_EVENTO, "Harnack 1900", "Lugar envolvido em Harnack 1900.")]),
    _modlink("moderna-boxer-martyrs-china", "Boxer 1900", "Boxer 1900 — lugares envolvidos", ["boxer-martyrs-china"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("beijing", "principal", _LUGAR_EVENTO, "Boxer 1900", "Lugar envolvido em Boxer 1900."), ("shanghai", "principal", _LUGAR_EVENTO, "Boxer 1900", "Lugar envolvido em Boxer 1900.")]),
    _modlink("moderna-welsh-revival-1904", "Gales 1904", "Gales 1904 — lugares envolvidos", ["welsh-revival-1904"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("swansea", "principal", _LUGAR_EVENTO, "Gales 1904", "Lugar envolvido em Gales 1904."), ("london", "principal", _LUGAR_EVENTO, "Gales 1904", "Lugar envolvido em Gales 1904.")]),
    _modlink("moderna-azusa", "Azusa 1906", "Azusa 1906 — lugares envolvidos", ["azusa"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("los-angeles", "principal", _LUGAR_EVENTO, "Azusa 1906", "Lugar envolvido em Azusa 1906."), ("chicago", "principal", _LUGAR_EVENTO, "Azusa 1906", "Lugar envolvido em Azusa 1906."), ("new-york", "principal", _LUGAR_EVENTO, "Azusa 1906", "Lugar envolvido em Azusa 1906.")]),
    _modlink("moderna-pyongyang-revival-1907", "Pyongyang 1907", "Pyongyang 1907 — lugares envolvidos", ["pyongyang-revival-1907"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("pyongyang", "principal", _LUGAR_EVENTO, "Pyongyang 1907", "Lugar envolvido em Pyongyang 1907."), ("seoul", "principal", _LUGAR_EVENTO, "Pyongyang 1907", "Lugar envolvido em Pyongyang 1907.")]),
    _modlink("moderna-rauschenbusch-social-gospel", "Evangelho social 1907", "Evangelho social 1907 — lugares envolvidos", ["rauschenbusch-social-gospel"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("rochester-new-york", "principal", _LUGAR_EVENTO, "Evangelho social 1907", "Lugar envolvido em Evangelho social 1907."), ("new-york", "principal", _LUGAR_EVENTO, "Evangelho social 1907", "Lugar envolvido em Evangelho social 1907.")]),
    _modlink("moderna-scofield-reference-bible", "Scofield 1909", "Scofield 1909 — lugares envolvidos", ["scofield-reference-bible"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("chicago", "principal", _LUGAR_EVENTO, "Scofield 1909", "Lugar envolvido em Scofield 1909."), ("new-york", "principal", _LUGAR_EVENTO, "Scofield 1909", "Lugar envolvido em Scofield 1909.")]),
    _modlink("moderna-fundamentals", "Fundamentals 1910", "Fundamentals 1910 — lugares envolvidos", ["fundamentals"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("chicago", "principal", _LUGAR_EVENTO, "Fundamentals 1910", "Lugar envolvido em Fundamentals 1910."), ("los-angeles", "principal", _LUGAR_EVENTO, "Fundamentals 1910", "Lugar envolvido em Fundamentals 1910.")]),
    _modlink("moderna-edinburgh", "Edimburgo 1910", "Edimburgo 1910 — lugares envolvidos", ["edinburgh"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("edinburgh", "principal", _LUGAR_EVENTO, "Edimburgo 1910", "Lugar envolvido em Edimburgo 1910."), ("london", "principal", _LUGAR_EVENTO, "Edimburgo 1910", "Lugar envolvido em Edimburgo 1910.")]),
    _modlink("moderna-charles-finney", "Charles G. Finney", "Charles G. Finney — lugares envolvidos", ["charles-finney"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("oberlin-ohio", "principal", _LUGAR_EVENTO, "Charles G. Finney", "Lugar envolvido em Charles G. Finney."), ("rochester-new-york", "principal", _LUGAR_EVENTO, "Charles G. Finney", "Lugar envolvido em Charles G. Finney.")]),
    _modlink("moderna-richard-allen", "Richard Allen", "Richard Allen — lugares envolvidos", ["richard-allen"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("philadelphia", "principal", _LUGAR_EVENTO, "Richard Allen", "Lugar envolvido em Richard Allen.")]),
    _modlink("moderna-adoniram-judson", "Adoniram Judson", "Adoniram Judson — lugares envolvidos", ["adoniram-judson"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("yangon", "principal", _LUGAR_EVENTO, "Adoniram Judson", "Lugar envolvido em Adoniram Judson.")]),
    _modlink("moderna-ann-judson", "Ann Hasseltine Judson", "Ann Hasseltine Judson — lugares envolvidos", ["ann-judson"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("yangon", "principal", _LUGAR_EVENTO, "Ann Hasseltine Judson", "Lugar envolvido em Ann Hasseltine Judson.")]),
    _modlink("moderna-joseph-smith", "Joseph Smith", "Joseph Smith — lugares envolvidos", ["joseph-smith"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("palmyra-new-york", "principal", _LUGAR_EVENTO, "Joseph Smith", "Lugar envolvido em Joseph Smith.")]),
    _modlink("moderna-john-henry-newman", "John Henry Newman", "John Henry Newman — lugares envolvidos", ["john-henry-newman"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("oxford", "principal", _LUGAR_EVENTO, "John Henry Newman", "Lugar envolvido em John Henry Newman."), ("rome", "principal", _LUGAR_EVENTO, "John Henry Newman", "Lugar envolvido em John Henry Newman.")]),
    _modlink("moderna-david-friedrich-strauss", "David Friedrich Strauss", "David Friedrich Strauss — lugares envolvidos", ["david-friedrich-strauss"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("tuebingen", "principal", _LUGAR_EVENTO, "David Friedrich Strauss", "Lugar envolvido em David Friedrich Strauss.")]),
    _modlink("moderna-ellen-white", "Ellen G. White", "Ellen G. White — lugares envolvidos", ["ellen-white"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("boston", "principal", _LUGAR_EVENTO, "Ellen G. White", "Lugar envolvido em Ellen G. White.")]),
    _modlink("moderna-johann-hinrich-wichern", "Johann Hinrich Wichern", "Johann Hinrich Wichern — lugares envolvidos", ["johann-hinrich-wichern"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("hamburg", "principal", _LUGAR_EVENTO, "Johann Hinrich Wichern", "Lugar envolvido em Johann Hinrich Wichern.")]),
    _modlink("moderna-pius-ix", "Pio IX", "Pio IX — lugares envolvidos", ["pius-ix"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("rome", "principal", _LUGAR_EVENTO, "Pio IX", "Lugar envolvido em Pio IX.")]),
    _modlink("moderna-david-livingstone", "David Livingstone", "David Livingstone — lugares envolvidos", ["david-livingstone"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("cape-town", "principal", _LUGAR_EVENTO, "David Livingstone", "Lugar envolvido em David Livingstone."), ("quelimane", "principal", _LUGAR_EVENTO, "David Livingstone", "Lugar envolvido em David Livingstone.")]),
    _modlink("moderna-charles-darwin", "Charles Darwin", "Charles Darwin — lugares envolvidos", ["charles-darwin"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("downe-kent", "principal", _LUGAR_EVENTO, "Charles Darwin", "Lugar envolvido em Charles Darwin."), ("london", "principal", _LUGAR_EVENTO, "Charles Darwin", "Lugar envolvido em Charles Darwin.")]),
    _modlink("moderna-ashbel-simonton", "Ashbel Green Simonton", "Ashbel Green Simonton — lugares envolvidos", ["ashbel-simonton"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("rio-de-janeiro", "principal", _LUGAR_EVENTO, "Ashbel Green Simonton", "Lugar envolvido em Ashbel Green Simonton.")]),
    _modlink("moderna-samuel-ajayi-crowther", "Samuel Ajayi Crowther", "Samuel Ajayi Crowther — lugares envolvidos", ["samuel-ajayi-crowther"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("lagos", "principal", _LUGAR_EVENTO, "Samuel Ajayi Crowther", "Lugar envolvido em Samuel Ajayi Crowther."), ("freetown", "principal", _LUGAR_EVENTO, "Samuel Ajayi Crowther", "Lugar envolvido em Samuel Ajayi Crowther.")]),
    _modlink("moderna-hudson-taylor", "Hudson Taylor", "Hudson Taylor — lugares envolvidos", ["hudson-taylor"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("shanghai", "principal", _LUGAR_EVENTO, "Hudson Taylor", "Lugar envolvido em Hudson Taylor."), ("beijing", "principal", _LUGAR_EVENTO, "Hudson Taylor", "Lugar envolvido em Hudson Taylor.")]),
    _modlink("moderna-frederick-douglass", "Frederick Douglass", "Frederick Douglass — lugares envolvidos", ["frederick-douglass"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("washington-dc", "principal", _LUGAR_EVENTO, "Frederick Douglass", "Lugar envolvido em Frederick Douglass."), ("rochester-new-york", "principal", _LUGAR_EVENTO, "Frederick Douglass", "Lugar envolvido em Frederick Douglass.")]),
    _modlink("moderna-william-booth", "William Booth", "William Booth — lugares envolvidos", ["william-booth"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("london", "principal", _LUGAR_EVENTO, "William Booth", "Lugar envolvido em William Booth.")]),
    _modlink("moderna-catherine-booth", "Catherine Booth", "Catherine Booth — lugares envolvidos", ["catherine-booth"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("london", "principal", _LUGAR_EVENTO, "Catherine Booth", "Lugar envolvido em Catherine Booth.")]),
    _modlink("moderna-pandita-ramabai", "Pandita Ramabai", "Pandita Ramabai — lugares envolvidos", ["pandita-ramabai"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("pune", "principal", _LUGAR_EVENTO, "Pandita Ramabai", "Lugar envolvido em Pandita Ramabai.")]),
    _modlink("moderna-adolf-von-harnack", "Adolf von Harnack", "Adolf von Harnack — lugares envolvidos", ["adolf-von-harnack"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("berlin", "principal", _LUGAR_EVENTO, "Adolf von Harnack", "Lugar envolvido em Adolf von Harnack.")]),
    _modlink("moderna-evan-roberts", "Evan Roberts", "Evan Roberts — lugares envolvidos", ["evan-roberts"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("swansea", "principal", _LUGAR_EVENTO, "Evan Roberts", "Lugar envolvido em Evan Roberts.")]),
    _modlink("moderna-william-seymour", "William J. Seymour", "William J. Seymour — lugares envolvidos", ["william-seymour"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("los-angeles", "principal", _LUGAR_EVENTO, "William J. Seymour", "Lugar envolvido em William J. Seymour.")]),
    _modlink("moderna-walter-rauschenbusch", "Walter Rauschenbusch", "Walter Rauschenbusch — lugares envolvidos", ["walter-rauschenbusch"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("rochester-new-york", "principal", _LUGAR_EVENTO, "Walter Rauschenbusch", "Lugar envolvido em Walter Rauschenbusch."), ("new-york", "principal", _LUGAR_EVENTO, "Walter Rauschenbusch", "Lugar envolvido em Walter Rauschenbusch.")]),
    _modlink("moderna-cyrus-scofield", "Cyrus I. Scofield", "Cyrus I. Scofield — lugares envolvidos", ["cyrus-scofield"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("chicago", "principal", _LUGAR_EVENTO, "Cyrus I. Scofield", "Lugar envolvido em Cyrus I. Scofield.")]),
    _modlink("moderna-john-r-mott", "John R. Mott", "John R. Mott — lugares envolvidos", ["john-r-mott"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("new-york", "principal", _LUGAR_EVENTO, "John R. Mott", "Lugar envolvido em John R. Mott."), ("edinburgh", "principal", _LUGAR_EVENTO, "John R. Mott", "Lugar envolvido em John R. Mott.")]),
    _modlink("moderna-spurgeon", "Charles Spurgeon", "Charles Spurgeon — lugares envolvidos", ["spurgeon"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("london", "principal", _LUGAR_EVENTO, "Charles Spurgeon", "Lugar envolvido em Charles Spurgeon.")]),
]
_EVENT_PLACE_LINKS.extend(_MODERN_PLACE_LINKS)


# Guerras, pentecostalismo e Sul global (2026-12-29): cada evento/pessoa
# abre só nos lugares envolvidos, na época do atlas correspondente.
def _glink(link_id,label,title,event_ids,note,places):
    return {"id":link_id,"short_label":label,"title":title,"timeline_event_ids":event_ids,"note":note,"places":places,"era_id":"guerras-pentecostalismo-sul-global"}

_CONTEMP_PLACE_LINKS=[
    _glink("contemp-brazil-pentecostal-roots", "Pentecostalismo Brasil 1910–14", "Pentecostalismo Brasil 1910–14 — lugares envolvidos", ["brazil-pentecostal-roots"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("belem-para", "principal", _LUGAR_EVENTO, "Pentecostalismo Brasil 1910–14", "Lugar envolvido em Pentecostalismo Brasil 1910–14."), ("sao-paulo", "principal", _LUGAR_EVENTO, "Pentecostalismo Brasil 1910–14", "Lugar envolvido em Pentecostalismo Brasil 1910–14.")]),
    _glink("contemp-wwi-churches-1914", "Igrejas e a Grande Guerra", "Igrejas e a Grande Guerra — lugares envolvidos", ["wwi-churches-1914"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("sarajevo", "principal", _LUGAR_EVENTO, "Igrejas e a Grande Guerra", "Lugar envolvido em Igrejas e a Grande Guerra."), ("berlin", "principal", _LUGAR_EVENTO, "Igrejas e a Grande Guerra", "Lugar envolvido em Igrejas e a Grande Guerra."), ("paris", "principal", _LUGAR_EVENTO, "Igrejas e a Grande Guerra", "Lugar envolvido em Igrejas e a Grande Guerra."), ("london", "principal", _LUGAR_EVENTO, "Igrejas e a Grande Guerra", "Lugar envolvido em Igrejas e a Grande Guerra.")]),
    _glink("contemp-russian-revolution-persecution-1917", "Revolução Russa 1917", "Revolução Russa 1917 — lugares envolvidos", ["russian-revolution-persecution-1917"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("petrograd", "principal", _LUGAR_EVENTO, "Revolução Russa 1917", "Lugar envolvido em Revolução Russa 1917."), ("moscow", "principal", _LUGAR_EVENTO, "Revolução Russa 1917", "Lugar envolvido em Revolução Russa 1917.")]),
    _glink("contemp-barth-romans-1919", "Barth, Romanos 1919", "Barth, Romanos 1919 — lugares envolvidos", ["barth-romans-1919"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("basel", "principal", _LUGAR_EVENTO, "Barth, Romanos 1919", "Lugar envolvido em Barth, Romanos 1919."), ("zurich", "principal", _LUGAR_EVENTO, "Barth, Romanos 1919", "Lugar envolvido em Barth, Romanos 1919.")]),
    _glink("contemp-kimbangu-african-churches-1921", "Kimbangu 1921", "Kimbangu 1921 — lugares envolvidos", ["kimbangu-african-churches-1921"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("nkamba", "principal", _LUGAR_EVENTO, "Kimbangu 1921", "Lugar envolvido em Kimbangu 1921."), ("kinshasa", "principal", _LUGAR_EVENTO, "Kimbangu 1921", "Lugar envolvido em Kimbangu 1921."), ("lagos", "principal", _LUGAR_EVENTO, "Kimbangu 1921", "Lugar envolvido em Kimbangu 1921.")]),
    _glink("contemp-scopes-trial-1925", "Scopes 1925", "Scopes 1925 — lugares envolvidos", ["scopes-trial-1925"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("dayton-tennessee", "principal", _LUGAR_EVENTO, "Scopes 1925", "Lugar envolvido em Scopes 1925.")]),
    _glink("contemp-cristero-war-mexico-1926", "Cristeros 1926", "Cristeros 1926 — lugares envolvidos", ["cristero-war-mexico-1926"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("mexico-city", "principal", _LUGAR_EVENTO, "Cristeros 1926", "Lugar envolvido em Cristeros 1926.")]),
    _glink("contemp-barmen", "Barmen 1934", "Barmen 1934 — lugares envolvidos", ["barmen"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("wuppertal-barmen", "principal", _LUGAR_EVENTO, "Barmen 1934", "Lugar envolvido em Barmen 1934."), ("berlin", "principal", _LUGAR_EVENTO, "Barmen 1934", "Lugar envolvido em Barmen 1934.")]),
    _glink("contemp-holocaust-and-churches-1938", "Shoah e igrejas", "Shoah e igrejas — lugares envolvidos", ["holocaust-and-churches-1938"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("oswiecim-auschwitz", "principal", _LUGAR_EVENTO, "Shoah e igrejas", "Lugar envolvido em Shoah e igrejas."), ("berlin", "principal", _LUGAR_EVENTO, "Shoah e igrejas", "Lugar envolvido em Shoah e igrejas."), ("amsterdam", "principal", _LUGAR_EVENTO, "Shoah e igrejas", "Lugar envolvido em Shoah e igrejas.")]),
    _glink("contemp-neo-evangelicalism-1942", "Neoevangelicalismo 1942", "Neoevangelicalismo 1942 — lugares envolvidos", ["neo-evangelicalism-1942"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("chicago", "principal", _LUGAR_EVENTO, "Neoevangelicalismo 1942", "Lugar envolvido em Neoevangelicalismo 1942."), ("los-angeles", "principal", _LUGAR_EVENTO, "Neoevangelicalismo 1942", "Lugar envolvido em Neoevangelicalismo 1942."), ("new-york", "principal", _LUGAR_EVENTO, "Neoevangelicalismo 1942", "Lugar envolvido em Neoevangelicalismo 1942.")]),
    _glink("contemp-world-council-churches", "CMI 1948", "CMI 1948 — lugares envolvidos", ["world-council-churches"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("amsterdam", "principal", _LUGAR_EVENTO, "CMI 1948", "Lugar envolvido em CMI 1948."), ("geneva", "principal", _LUGAR_EVENTO, "CMI 1948", "Lugar envolvido em CMI 1948.")]),
    _glink("contemp-china-church-1949", "China 1949", "China 1949 — lugares envolvidos", ["china-church-1949"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("beijing", "principal", _LUGAR_EVENTO, "China 1949", "Lugar envolvido em China 1949."), ("shanghai", "principal", _LUGAR_EVENTO, "China 1949", "Lugar envolvido em China 1949."), ("fuzhou", "principal", _LUGAR_EVENTO, "China 1949", "Lugar envolvido em China 1949.")]),
    _glink("contemp-brazil-pentecostal-second-wave-1951", "Segunda onda 1951", "Segunda onda 1951 — lugares envolvidos", ["brazil-pentecostal-second-wave-1951"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("sao-paulo", "principal", _LUGAR_EVENTO, "Segunda onda 1951", "Lugar envolvido em Segunda onda 1951."), ("rio-de-janeiro", "principal", _LUGAR_EVENTO, "Segunda onda 1951", "Lugar envolvido em Segunda onda 1951.")]),
    _glink("contemp-televangelism-1955", "Televangelismo", "Televangelismo — lugares envolvidos", ["televangelism-1955"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("tulsa", "principal", _LUGAR_EVENTO, "Televangelismo", "Lugar envolvido em Televangelismo."), ("los-angeles", "principal", _LUGAR_EVENTO, "Televangelismo", "Lugar envolvido em Televangelismo.")]),
    _glink("contemp-charismatic-renewal", "Renovação carismática 1960", "Renovação carismática 1960 — lugares envolvidos", ["charismatic-renewal"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("van-nuys", "principal", _LUGAR_EVENTO, "Renovação carismática 1960", "Lugar envolvido em Renovação carismática 1960."), ("rome", "principal", _LUGAR_EVENTO, "Renovação carismática 1960", "Lugar envolvido em Renovação carismática 1960.")]),
    _glink("contemp-vatican-ii", "Vaticano II", "Vaticano II — lugares envolvidos", ["vatican-ii"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("rome", "principal", _LUGAR_EVENTO, "Vaticano II", "Lugar envolvido em Vaticano II.")]),
    _glink("contemp-mlk-birmingham-1963", "King, Birmingham 1963", "King, Birmingham 1963 — lugares envolvidos", ["mlk-birmingham-1963"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("birmingham-alabama", "principal", _LUGAR_EVENTO, "King, Birmingham 1963", "Lugar envolvido em King, Birmingham 1963."), ("atlanta", "principal", _LUGAR_EVENTO, "King, Birmingham 1963", "Lugar envolvido em King, Birmingham 1963."), ("washington-dc", "principal", _LUGAR_EVENTO, "King, Birmingham 1963", "Lugar envolvido em King, Birmingham 1963.")]),
    _glink("contemp-cultural-revolution-china-1966", "Revolução Cultural", "Revolução Cultural — lugares envolvidos", ["cultural-revolution-china-1966"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("beijing", "principal", _LUGAR_EVENTO, "Revolução Cultural", "Lugar envolvido em Revolução Cultural."), ("shanghai", "principal", _LUGAR_EVENTO, "Revolução Cultural", "Lugar envolvido em Revolução Cultural.")]),
    _glink("contemp-medellin-liberation-theology-1968", "Medellín 1968", "Medellín 1968 — lugares envolvidos", ["medellin-liberation-theology-1968"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("medellin", "principal", _LUGAR_EVENTO, "Medellín 1968", "Lugar envolvido em Medellín 1968."), ("san-salvador", "principal", _LUGAR_EVENTO, "Medellín 1968", "Lugar envolvido em Medellín 1968."), ("sao-paulo", "principal", _LUGAR_EVENTO, "Medellín 1968", "Lugar envolvido em Medellín 1968.")]),
    _glink("contemp-lausanne-covenant", "Lausanne 1974", "Lausanne 1974 — lugares envolvidos", ["lausanne-covenant"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("lausanne", "principal", _LUGAR_EVENTO, "Lausanne 1974", "Lugar envolvido em Lausanne 1974.")]),
    _glink("contemp-megachurch-willow-creek-1975", "Willow Creek 1975", "Willow Creek 1975 — lugares envolvidos", ["megachurch-willow-creek-1975"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("south-barrington", "principal", _LUGAR_EVENTO, "Willow Creek 1975", "Lugar envolvido em Willow Creek 1975."), ("chicago", "principal", _LUGAR_EVENTO, "Willow Creek 1975", "Lugar envolvido em Willow Creek 1975.")]),
    _glink("contemp-women-ordination-1976", "Ordenação de mulheres", "Ordenação de mulheres — lugares envolvidos", ["women-ordination-1976"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("philadelphia-ordination", "principal", _LUGAR_EVENTO, "Ordenação de mulheres", "Lugar envolvido em Ordenação de mulheres."), ("new-york", "principal", _LUGAR_EVENTO, "Ordenação de mulheres", "Lugar envolvido em Ordenação de mulheres.")]),
    _glink("contemp-iurd-neopentecostalism-1977", "Igreja Universal 1977", "Igreja Universal 1977 — lugares envolvidos", ["iurd-neopentecostalism-1977"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("rio-de-janeiro", "principal", _LUGAR_EVENTO, "Igreja Universal 1977", "Lugar envolvido em Igreja Universal 1977."), ("sao-paulo", "principal", _LUGAR_EVENTO, "Igreja Universal 1977", "Lugar envolvido em Igreja Universal 1977.")]),
    _glink("contemp-john-paul-ii-poland-1979", "João Paulo II 1979", "João Paulo II 1979 — lugares envolvidos", ["john-paul-ii-poland-1979"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("krakow", "principal", _LUGAR_EVENTO, "João Paulo II 1979", "Lugar envolvido em João Paulo II 1979."), ("rome", "principal", _LUGAR_EVENTO, "João Paulo II 1979", "Lugar envolvido em João Paulo II 1979.")]),
    _glink("contemp-berlin-wall-churches-1989", "Muro de Berlim 1989", "Muro de Berlim 1989 — lugares envolvidos", ["berlin-wall-churches-1989"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("leipzig", "principal", _LUGAR_EVENTO, "Muro de Berlim 1989", "Lugar envolvido em Muro de Berlim 1989."), ("berlin", "principal", _LUGAR_EVENTO, "Muro de Berlim 1989", "Lugar envolvido em Muro de Berlim 1989.")]),
    _glink("contemp-rwanda-genocide-churches-1994", "Ruanda 1994", "Ruanda 1994 — lugares envolvidos", ["rwanda-genocide-churches-1994"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("kigali", "principal", _LUGAR_EVENTO, "Ruanda 1994", "Lugar envolvido em Ruanda 1994.")]),
    _glink("contemp-september-11-churches-2001", "11 de setembro", "11 de setembro — lugares envolvidos", ["september-11-churches-2001"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("new-york", "principal", _LUGAR_EVENTO, "11 de setembro", "Lugar envolvido em 11 de setembro."), ("washington-dc", "principal", _LUGAR_EVENTO, "11 de setembro", "Lugar envolvido em 11 de setembro.")]),
    _glink("contemp-clergy-sex-abuse-crisis-2002", "Crise dos abusos", "Crise dos abusos — lugares envolvidos", ["clergy-sex-abuse-crisis-2002"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("boston", "principal", _LUGAR_EVENTO, "Crise dos abusos", "Lugar envolvido em Crise dos abusos."), ("rome", "principal", _LUGAR_EVENTO, "Crise dos abusos", "Lugar envolvido em Crise dos abusos.")]),
    _glink("contemp-cape-town-global-south-2010", "Cidade do Cabo 2010", "Cidade do Cabo 2010 — lugares envolvidos", ["cape-town-global-south-2010"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("cape-town", "principal", _LUGAR_EVENTO, "Cidade do Cabo 2010", "Lugar envolvido em Cidade do Cabo 2010."), ("lagos", "principal", _LUGAR_EVENTO, "Cidade do Cabo 2010", "Lugar envolvido em Cidade do Cabo 2010."), ("seoul", "principal", _LUGAR_EVENTO, "Cidade do Cabo 2010", "Lugar envolvido em Cidade do Cabo 2010.")]),
    _glink("contemp-pope-francis-2013", "Papa Francisco", "Papa Francisco — lugares envolvidos", ["pope-francis-2013"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("buenos-aires", "principal", _LUGAR_EVENTO, "Papa Francisco", "Lugar envolvido em Papa Francisco."), ("rome", "principal", _LUGAR_EVENTO, "Papa Francisco", "Lugar envolvido em Papa Francisco.")]),
    _glink("contemp-isis-persecution-2014", "ISIS e perseguição", "ISIS e perseguição — lugares envolvidos", ["isis-persecution-2014"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("mosul", "principal", _LUGAR_EVENTO, "ISIS e perseguição", "Lugar envolvido em ISIS e perseguição."), ("damascus", "principal", _LUGAR_EVENTO, "ISIS e perseguição", "Lugar envolvido em ISIS e perseguição.")]),
    _glink("contemp-refugee-crisis-europe-2015", "Refugiados 2015", "Refugiados 2015 — lugares envolvidos", ["refugee-crisis-europe-2015"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("berlin", "principal", _LUGAR_EVENTO, "Refugiados 2015", "Lugar envolvido em Refugiados 2015."), ("athens", "principal", _LUGAR_EVENTO, "Refugiados 2015", "Lugar envolvido em Refugiados 2015."), ("rome", "principal", _LUGAR_EVENTO, "Refugiados 2015", "Lugar envolvido em Refugiados 2015.")]),
    _glink("contemp-brazil-evangelical-politics-2018", "Evangélicos e política", "Evangélicos e política — lugares envolvidos", ["brazil-evangelical-politics-2018"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("brasilia", "principal", _LUGAR_EVENTO, "Evangélicos e política", "Lugar envolvido em Evangélicos e política."), ("sao-paulo", "principal", _LUGAR_EVENTO, "Evangélicos e política", "Lugar envolvido em Evangélicos e política."), ("rio-de-janeiro", "principal", _LUGAR_EVENTO, "Evangélicos e política", "Lugar envolvido em Evangélicos e política.")]),
    _glink("contemp-covid-churches-2020", "Covid-19 e igrejas", "Covid-19 e igrejas — lugares envolvidos", ["covid-churches-2020"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("rome", "principal", _LUGAR_EVENTO, "Covid-19 e igrejas", "Lugar envolvido em Covid-19 e igrejas."), ("new-york", "principal", _LUGAR_EVENTO, "Covid-19 e igrejas", "Lugar envolvido em Covid-19 e igrejas."), ("sao-paulo", "principal", _LUGAR_EVENTO, "Covid-19 e igrejas", "Lugar envolvido em Covid-19 e igrejas.")]),
    _glink("contemp-ukraine-war-churches-2022", "Ucrânia 2022", "Ucrânia 2022 — lugares envolvidos", ["ukraine-war-churches-2022"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("kyiv", "principal", _LUGAR_EVENTO, "Ucrânia 2022", "Lugar envolvido em Ucrânia 2022."), ("moscow", "principal", _LUGAR_EVENTO, "Ucrânia 2022", "Lugar envolvido em Ucrânia 2022.")]),
    _glink("contemp-ai-digital-faith-2023", "IA e fé digital", "IA e fé digital — lugares envolvidos", ["ai-digital-faith-2023"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("seoul", "principal", _LUGAR_EVENTO, "IA e fé digital", "Lugar envolvido em IA e fé digital."), ("sao-paulo", "principal", _LUGAR_EVENTO, "IA e fé digital", "Lugar envolvido em IA e fé digital."), ("new-york", "principal", _LUGAR_EVENTO, "IA e fé digital", "Lugar envolvido em IA e fé digital.")]),
    _glink("contemp-louis-francescon", "Louis Francescon", "Louis Francescon — lugares envolvidos", ["louis-francescon"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("sao-paulo", "principal", _LUGAR_EVENTO, "Louis Francescon", "Lugar envolvido em Louis Francescon."), ("chicago", "principal", _LUGAR_EVENTO, "Louis Francescon", "Lugar envolvido em Louis Francescon.")]),
    _glink("contemp-daniel-berg", "Daniel Berg", "Daniel Berg — lugares envolvidos", ["daniel-berg"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("belem-para", "principal", _LUGAR_EVENTO, "Daniel Berg", "Lugar envolvido em Daniel Berg.")]),
    _glink("contemp-gunnar-vingren", "Gunnar Vingren", "Gunnar Vingren — lugares envolvidos", ["gunnar-vingren"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("belem-para", "principal", _LUGAR_EVENTO, "Gunnar Vingren", "Lugar envolvido em Gunnar Vingren.")]),
    _glink("contemp-frida-vingren", "Frida Vingren", "Frida Vingren — lugares envolvidos", ["frida-vingren"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("belem-para", "principal", _LUGAR_EVENTO, "Frida Vingren", "Lugar envolvido em Frida Vingren."), ("rio-de-janeiro", "principal", _LUGAR_EVENTO, "Frida Vingren", "Lugar envolvido em Frida Vingren.")]),
    _glink("contemp-simon-kimbangu", "Simon Kimbangu", "Simon Kimbangu — lugares envolvidos", ["simon-kimbangu"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("nkamba", "principal", _LUGAR_EVENTO, "Simon Kimbangu", "Lugar envolvido em Simon Kimbangu.")]),
    _glink("contemp-watchman-nee", "Watchman Nee", "Watchman Nee — lugares envolvidos", ["watchman-nee"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("fuzhou", "principal", _LUGAR_EVENTO, "Watchman Nee", "Lugar envolvido em Watchman Nee."), ("shanghai", "principal", _LUGAR_EVENTO, "Watchman Nee", "Lugar envolvido em Watchman Nee.")]),
    _glink("contemp-aimee-mcpherson", "Aimee Semple McPherson", "Aimee Semple McPherson — lugares envolvidos", ["aimee-mcpherson"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("los-angeles", "principal", _LUGAR_EVENTO, "Aimee Semple McPherson", "Lugar envolvido em Aimee Semple McPherson.")]),
    _glink("contemp-corrie-ten-boom", "Corrie ten Boom", "Corrie ten Boom — lugares envolvidos", ["corrie-ten-boom"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("amsterdam", "principal", _LUGAR_EVENTO, "Corrie ten Boom", "Lugar envolvido em Corrie ten Boom.")]),
    _glink("contemp-manoel-de-mello", "Manoel de Mello", "Manoel de Mello — lugares envolvidos", ["manoel-de-mello"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("sao-paulo", "principal", _LUGAR_EVENTO, "Manoel de Mello", "Lugar envolvido em Manoel de Mello.")]),
    _glink("contemp-oral-roberts", "Oral Roberts", "Oral Roberts — lugares envolvidos", ["oral-roberts"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("tulsa", "principal", _LUGAR_EVENTO, "Oral Roberts", "Lugar envolvido em Oral Roberts.")]),
    _glink("contemp-martin-luther-king", "Martin Luther King Jr.", "Martin Luther King Jr. — lugares envolvidos", ["martin-luther-king"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("atlanta", "principal", _LUGAR_EVENTO, "Martin Luther King Jr.", "Lugar envolvido em Martin Luther King Jr.."), ("birmingham-alabama", "principal", _LUGAR_EVENTO, "Martin Luther King Jr.", "Lugar envolvido em Martin Luther King Jr..")]),
    _glink("contemp-gustavo-gutierrez", "Gustavo Gutiérrez", "Gustavo Gutiérrez — lugares envolvidos", ["gustavo-gutierrez"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("medellin", "principal", _LUGAR_EVENTO, "Gustavo Gutiérrez", "Lugar envolvido em Gustavo Gutiérrez.")]),
    _glink("contemp-oscar-romero", "Óscar Romero", "Óscar Romero — lugares envolvidos", ["oscar-romero"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("san-salvador", "principal", _LUGAR_EVENTO, "Óscar Romero", "Lugar envolvido em Óscar Romero.")]),
    _glink("contemp-john-stott", "John Stott", "John Stott — lugares envolvidos", ["john-stott"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("london", "principal", _LUGAR_EVENTO, "John Stott", "Lugar envolvido em John Stott."), ("lausanne", "principal", _LUGAR_EVENTO, "John Stott", "Lugar envolvido em John Stott.")]),
    _glink("contemp-desmond-tutu", "Desmond Tutu", "Desmond Tutu — lugares envolvidos", ["desmond-tutu"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("cape-town", "principal", _LUGAR_EVENTO, "Desmond Tutu", "Lugar envolvido em Desmond Tutu.")]),
    _glink("contemp-mother-teresa", "Madre Teresa de Calcutá", "Madre Teresa de Calcutá — lugares envolvidos", ["mother-teresa"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("pune", "principal", _LUGAR_EVENTO, "Madre Teresa de Calcutá", "Lugar envolvido em Madre Teresa de Calcutá."), ("rome", "principal", _LUGAR_EVENTO, "Madre Teresa de Calcutá", "Lugar envolvido em Madre Teresa de Calcutá.")]),
    _glink("contemp-john-paul-ii", "João Paulo II", "João Paulo II — lugares envolvidos", ["john-paul-ii"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("krakow", "principal", _LUGAR_EVENTO, "João Paulo II", "Lugar envolvido em João Paulo II."), ("rome", "principal", _LUGAR_EVENTO, "João Paulo II", "Lugar envolvido em João Paulo II.")]),
    _glink("contemp-edir-macedo", "Edir Macedo", "Edir Macedo — lugares envolvidos", ["edir-macedo"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("rio-de-janeiro", "principal", _LUGAR_EVENTO, "Edir Macedo", "Lugar envolvido em Edir Macedo."), ("sao-paulo", "principal", _LUGAR_EVENTO, "Edir Macedo", "Lugar envolvido em Edir Macedo.")]),
    _glink("contemp-david-yonggi-cho", "David Yonggi Cho", "David Yonggi Cho — lugares envolvidos", ["david-yonggi-cho"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("seoul", "principal", _LUGAR_EVENTO, "David Yonggi Cho", "Lugar envolvido em David Yonggi Cho.")]),
    _glink("contemp-bill-hybels", "Bill Hybels", "Bill Hybels — lugares envolvidos", ["bill-hybels"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("south-barrington", "principal", _LUGAR_EVENTO, "Bill Hybels", "Lugar envolvido em Bill Hybels.")]),
    _glink("contemp-rick-warren", "Rick Warren", "Rick Warren — lugares envolvidos", ["rick-warren"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("los-angeles", "principal", _LUGAR_EVENTO, "Rick Warren", "Lugar envolvido em Rick Warren.")]),
    _glink("contemp-pope-francis", "Papa Francisco", "Papa Francisco — lugares envolvidos", ["pope-francis"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("buenos-aires", "principal", _LUGAR_EVENTO, "Papa Francisco", "Lugar envolvido em Papa Francisco."), ("rome", "principal", _LUGAR_EVENTO, "Papa Francisco", "Lugar envolvido em Papa Francisco.")]),
    _glink("contemp-leonardo-boff", "Leonardo Boff", "Leonardo Boff — lugares envolvidos", ["leonardo-boff"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("rio-de-janeiro", "principal", _LUGAR_EVENTO, "Leonardo Boff", "Lugar envolvido em Leonardo Boff.")]),
    _glink("contemp-rubem-alves", "Rubem Alves", "Rubem Alves — lugares envolvidos", ["rubem-alves"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("sao-paulo", "principal", _LUGAR_EVENTO, "Rubem Alves", "Lugar envolvido em Rubem Alves.")]),
    _glink("contemp-barth", "Karl Barth", "Karl Barth — lugares envolvidos", ["barth"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("basel", "principal", _LUGAR_EVENTO, "Karl Barth", "Lugar envolvido em Karl Barth.")]),
    _glink("contemp-bonhoeffer", "Dietrich Bonhoeffer", "Dietrich Bonhoeffer — lugares envolvidos", ["bonhoeffer"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("berlin", "principal", _LUGAR_EVENTO, "Dietrich Bonhoeffer", "Lugar envolvido em Dietrich Bonhoeffer.")]),
    _glink("contemp-graham", "Billy Graham", "Billy Graham — lugares envolvidos", ["graham"], "Mapa filtrado do evento/pessoa; exemplos regionais são nomeados no título e na nota.", [("los-angeles", "principal", _LUGAR_EVENTO, "Billy Graham", "Lugar envolvido em Billy Graham."), ("new-york", "principal", _LUGAR_EVENTO, "Billy Graham", "Lugar envolvido em Billy Graham."), ("london", "principal", _LUGAR_EVENTO, "Billy Graham", "Lugar envolvido em Billy Graham.")]),
]
_EVENT_PLACE_LINKS.extend(_CONTEMP_PLACE_LINKS)


def _label(name, latitude, longitude, kind):
    return {"name": name, "latitude": latitude, "longitude": longitude, "kind": kind}


# Rótulos geográficos com o nome da época, para a base estilizada de atlas do
# frontend. Coordenada = posição tipográfica aproximada na região (ver
# docstring do módulo); kind: mar | rio | regiao | reino | provincia.
_LABELS_BY_ERA = {
    "patriarcas": [
        _label("Mar Grande", 33.60, 33.80, "mar"),
        _label("Canaã", 32.00, 35.30, "regiao"),
        _label("Neguebe", 30.85, 34.80, "regiao"),
        _label("Mar Salgado", 31.30, 35.55, "mar"),
        _label("Egito", 29.00, 31.00, "regiao"),
        _label("Arã", 36.80, 38.80, "regiao"),
        _label("Mesopotâmia", 32.50, 45.50, "regiao"),
    ],
    "exodo-conquista": [
        _label("Mar Grande", 33.60, 33.80, "mar"),
        _label("Egito", 29.50, 31.00, "regiao"),
        _label("Mar de Juncos (identificação debatida)", 29.00, 32.90, "mar"),
        _label("Deserto do Sinai", 29.30, 33.80, "regiao"),
        _label("Canaã", 32.20, 35.25, "regiao"),
        _label("Rio Jordão", 32.20, 35.55, "rio"),
        _label("Amom", 32.00, 36.00, "regiao"),
        _label("Moabe", 31.30, 35.85, "regiao"),
        _label("Edom", 30.30, 35.60, "regiao"),
    ],
    "juizes": [
        _label("Mar Grande", 33.60, 33.80, "mar"),
        _label("Filisteia", 31.60, 34.55, "regiao"),
        _label("Judá", 31.50, 35.10, "regiao"),
        _label("Efraim", 32.15, 35.25, "regiao"),
        _label("Galileia", 32.85, 35.45, "regiao"),
        _label("Gileade", 32.25, 35.75, "regiao"),
        _label("Amom", 32.00, 36.05, "regiao"),
        _label("Moabe", 31.30, 35.85, "regiao"),
    ],
    "monarquia-unida": [
        _label("Mar Grande", 33.60, 33.80, "mar"),
        _label("Israel", 32.30, 35.30, "reino"),
        _label("Judá", 31.45, 35.10, "regiao"),
        _label("Filisteia", 31.60, 34.55, "regiao"),
        _label("Fenícia", 33.70, 35.55, "regiao"),
        _label("Aram-Damasco", 33.60, 36.50, "reino"),
        _label("Amom", 32.00, 36.05, "regiao"),
        _label("Moabe", 31.30, 35.85, "regiao"),
        _label("Edom", 30.30, 35.60, "regiao"),
    ],
    "reinos-divididos": [
        _label("Mar Grande", 33.60, 33.80, "mar"),
        _label("Israel (Norte)", 32.60, 35.35, "reino"),
        _label("Judá (Sul)", 31.45, 35.10, "reino"),
        _label("Fenícia", 33.70, 35.55, "regiao"),
        _label("Aram-Damasco", 33.60, 36.50, "reino"),
        _label("Assíria", 36.20, 43.20, "reino"),
        _label("Amom", 32.00, 36.05, "regiao"),
        _label("Moabe", 31.30, 35.85, "regiao"),
        _label("Edom", 30.30, 35.60, "regiao"),
    ],
    "exilio": [
        _label("Mar Grande", 33.60, 33.80, "mar"),
        _label("Judá", 31.60, 35.15, "regiao"),
        _label("Fenícia", 33.70, 35.55, "regiao"),
        _label("Babilônia", 32.60, 44.60, "reino"),
        _label("Egito", 29.50, 31.00, "regiao"),
    ],
    "persa": [
        _label("Mar Grande", 33.60, 33.80, "mar"),
        _label("Yehud (Judá)", 31.70, 35.25, "provincia"),
        _label("Samaria", 32.30, 35.30, "provincia"),
        _label("Além do Rio (Eber-Nari)", 33.80, 36.30, "provincia"),
        _label("Babilônia", 32.60, 44.60, "provincia"),
        _label("Pérsia", 32.80, 48.40, "regiao"),
        _label("Egito", 29.50, 31.00, "provincia"),
    ],
    "helenistico": [
        _label("Mar Grande", 33.80, 33.50, "mar"),
        _label("Egito ptolemaico", 29.50, 31.00, "reino"),
        _label("Síria selêucida", 35.80, 37.00, "reino"),
        _label("Judeia", 31.70, 35.25, "regiao"),
        _label("Samaria", 32.30, 35.30, "regiao"),
        _label("Galileia", 32.85, 35.45, "regiao"),
        _label("Fenícia", 33.70, 35.55, "regiao"),
        _label("Chipre", 35.10, 33.00, "regiao"),
    ],
    "romano-nt": [
        _label("Mar Mediterrâneo (Mar Grande)", 33.80, 33.50, "mar"),
        _label("Judéia", 31.60, 35.15, "provincia"),
        _label("Samaria", 32.30, 35.30, "regiao"),
        _label("Galileia", 32.85, 35.45, "regiao"),
        _label("Peréia", 31.90, 35.70, "regiao"),
        _label("Decápole", 32.50, 35.95, "regiao"),
        _label("Síria", 35.30, 37.20, "provincia"),
        _label("Egito", 29.50, 31.00, "provincia"),
    ],
    "igreja-primitiva": [
        _label("Mar Mediterrâneo", 36.50, 28.00, "mar"),
        _label("Judéia", 31.60, 35.15, "provincia"),
        _label("Síria", 35.30, 37.20, "provincia"),
        _label("Chipre", 35.10, 33.00, "provincia"),
        _label("Galácia", 39.20, 32.50, "provincia"),
        _label("Ásia", 38.60, 28.60, "provincia"),
        _label("Macedônia", 40.70, 23.30, "provincia"),
        _label("Acaia (Grécia)", 38.30, 22.80, "provincia"),
        _label("Itália", 41.90, 13.20, "regiao"),
        _label("Egito", 29.50, 31.00, "provincia"),
    ],
    "igreja-patristica": [
        _label("Mar Mediterrâneo", 36.50, 20.00, "mar"),
        _label("Gália", 47.50, 3.50, "provincia"),
        _label("Itália", 42.50, 13.50, "regiao"),
        _label("Norte da África", 33.00, 5.00, "provincia"),
        _label("Ásia Menor", 39.50, 32.50, "provincia"),
        _label("Síria", 35.30, 37.20, "provincia"),
        _label("Egito", 28.50, 31.00, "provincia"),
        _label("Capadócia", 38.80, 35.20, "provincia"),
        _label("Bitínia", 40.90, 30.20, "provincia"),
    ],
    "cristianismo-medieval": [
        _label("Mar Mediterrâneo", 36.50, 18.00, "mar"),
        _label("Europa latina", 48.50, 8.00, "regiao"),
        _label("Bizâncio", 40.50, 30.00, "reino"),
        _label("Mundo islâmico", 30.00, 35.00, "regiao"),
        _label("Rus de Kiev", 51.50, 30.00, "regiao"),
        _label("Al-Andalus / Ibéria", 39.50, -4.00, "regiao"),
        _label("Inglaterra", 52.80, -1.50, "regiao"),
        _label("Arábia", 24.00, 43.00, "regiao"),
    ],
    "reforma-contrarreforma": [
        _label("Mar Mediterrâneo", 36.50, 18.00, "mar"),
        _label("Europa católica", 46.50, 5.00, "regiao"),
        _label("Terras luteranas", 53.50, 13.00, "regiao"),
        _label("Inglaterra", 52.80, -1.50, "regiao"),
        _label("Europa ortodoxa", 52.50, 30.00, "regiao"),
        _label("Império Otomano", 40.50, 30.00, "reino"),
        _label("Atlântico", 35.00, -35.00, "mar"),
    ],
    "ortodoxia-pietismo-avivamentos": [
        _label("Oceano Atlântico", 18.00, -38.00, "mar"),
        _label("Europa", 50.00, 14.00, "regiao"),
        _label("França", 46.80, 2.50, "reino"),
        _label("Inglaterra", 52.60, -1.60, "reino"),
        _label("Holanda", 52.30, 5.40, "regiao"),
        _label("Alemanha", 51.10, 10.40, "regiao"),
        _label("Rússia", 56.50, 36.00, "reino"),
        _label("Império Otomano", 39.50, 31.00, "reino"),
        _label("Brasil", -12.00, -52.00, "regiao"),
        _label("Nova Inglaterra", 43.20, -71.50, "regiao"),
        _label("Congo", -5.50, 16.50, "regiao"),
        _label("Índia", 21.00, 78.00, "regiao"),
        _label("China", 33.00, 109.00, "reino"),
        _label("Coreia", 37.80, 128.20, "reino"),
    ],
    "missoes-abolicao-novos-movimentos": [
        _label("Oceano Atlântico", 18.00, -38.00, "mar"),
        _label("Europa", 50.00, 14.00, "regiao"),
        _label("Inglaterra", 52.60, -1.60, "reino"),
        _label("Alemanha", 51.10, 10.40, "regiao"),
        _label("Estados Unidos", 39.00, -98.00, "reino"),
        _label("Brasil", -12.00, -52.00, "regiao"),
        _label("África", 2.00, 22.00, "regiao"),
        _label("Congo", -3.00, 23.00, "regiao"),
        _label("Índia", 21.00, 78.00, "regiao"),
        _label("China", 33.00, 109.00, "reino"),
        _label("Coreia", 37.80, 128.20, "reino"),
        _label("Birmânia", 21.00, 96.00, "regiao"),
        _label("Império Otomano", 39.50, 31.00, "reino"),
        _label("Oceano Pacífico", 15.00, -124.00, "mar"),
    ],
    "guerras-pentecostalismo-sul-global": [
        _label("Oceano Atlântico", 18.00, -38.00, "mar"),
        _label("Europa", 50.00, 14.00, "regiao"),
        _label("Rússia", 57.00, 90.00, "reino"),
        _label("Estados Unidos", 39.00, -98.00, "reino"),
        _label("Brasil", -12.00, -52.00, "regiao"),
        _label("América Latina", -8.00, -68.00, "regiao"),
        _label("África", 2.00, 22.00, "regiao"),
        _label("Oriente Médio", 29.00, 42.00, "regiao"),
        _label("China", 33.00, 109.00, "reino"),
        _label("Coreia", 37.80, 128.20, "reino"),
        _label("Índia", 21.00, 78.00, "regiao"),
        _label("Oceano Pacífico", 15.00, -124.00, "mar"),
    ],
}
@lru_cache(maxsize=1)
def _catalog_by_id() -> dict:
    """Primeira ocorrência de cada lugar do catálogo editorial, por id."""
    catalog = {}
    for point in list_known_points():
        catalog.setdefault(point.id, point)
    return catalog


def _resolve_city(entry: dict, catalog: dict) -> dict:
    place_id = entry.get("place_id")
    if not place_id:  # entrada editorial sem catálogo: nunca inventa coordenada
        return {"id": None, "name": entry["name"], "status": "unresolved",
                "role": entry.get("role"), "note": entry.get("note"),
                "latitude": None, "longitude": None,
                "modern_name": None, "modern_region": None,
                "location_confidence": None, "identification_basis": None}
    point = catalog.get(place_id)
    if point is None:  # catálogo mudou: degrada para unresolved, sem quebrar a API
        return {"id": place_id, "name": place_id, "status": "unresolved",
                "role": entry.get("role"), "note": entry.get("note"),
                "latitude": None, "longitude": None,
                "modern_name": None, "modern_region": None,
                "location_confidence": None, "identification_basis": None}
    return {"id": point.id, "name": point.name, "status": "resolved",
            "role": entry.get("role"), "note": entry.get("note"),
            "latitude": point.latitude, "longitude": point.longitude,
            "modern_name": point.modern_name, "modern_region": point.modern_region,
            "location_confidence": point.location_confidence,
            "identification_basis": point.identification_basis}


@lru_cache(maxsize=1)
def _timeline_events_by_id() -> dict:
    """Eventos e registros de duração (vidas de autores) por id, no mesmo
    formato mínimo: selecionar uma vida na linha do tempo também abre o
    mapa filtrado da sede conhecida."""
    from app.services.timeline_data import EVENTS, TIMELINE_SPANS
    items = {event["id"]: event for event in EVENTS}
    for span in TIMELINE_SPANS:
        items.setdefault(span["id"], {
            "id": span["id"], "title": span["name"],
            "date_label": span.get("date_label"),
            "description": span.get("role"),
            "references": span.get("references") or [],
            "precision": span.get("precision")})
    return items


def _resolve_route(entry: dict, catalog: dict, city_notes: dict | None = None) -> dict:
    points, place_names, stops = [], [], []
    references = entry.get("stop_references") or []
    for index, place_id in enumerate(entry["place_ids"]):
        point = catalog.get(place_id)
        if point is None:
            continue  # ponto fora do catálogo nunca vira coordenada
        points.append([point.latitude, point.longitude])
        place_names.append(point.name)
        stops.append({
            "order": len(stops) + 1,
            "place_id": place_id,
            "name": point.name,
            "modern_name": point.modern_name,
            "latitude": point.latitude,
            "longitude": point.longitude,
            "location_confidence": point.location_confidence,
            # Ligação parada -> texto; o acontecimento em si é a nota da
            # cidade já curada nesta época (sem duplicar conteúdo).
            "reference": references[index] if index < len(references) else None,
            "note": (city_notes or {}).get(place_id),
        })
    events_by_id = _timeline_events_by_id()
    events = [events_by_id[event_id]
              for event_id in entry.get("timeline_event_ids") or []
              if event_id in events_by_id]
    def _event_payload(event):
        return {"id": event["id"], "title": event["title"],
                "date_label": event.get("date_label"),
                "description": event.get("description"),
                "references": event.get("references") or [],
                "precision": event.get("precision")}
    return {"name": entry["name"], "place_ids": list(entry["place_ids"]),
            "place_names": place_names, "points": points, "stops": stops,
            "id": entry.get("id"), "short_label": entry.get("short_label"),
            "timeline_events": [_event_payload(event) for event in events],
            "timeline_event": _event_payload(events[0]) if events else None,
            "note": entry["note"], "confidence": entry["confidence"],
            "schematic": True}


def _resolve_place_link(entry: dict, catalog: dict, city_notes: dict | None = None) -> dict:
    """Lugar(es) de um evento sem rota: principal primeiro, alternativas
    debatidas nomeadas. ``stops`` reaproveita o formato das paradas para o
    frontend filtrar o mapa, mas ``kind="places"`` impede linha/setas:
    alternativa não é etapa de viagem."""
    points, place_names, stops = [], [], []
    for place_id, role, basis, reference, note in entry["places"]:
        point = catalog.get(place_id)
        if point is None:
            continue
        points.append([point.latitude, point.longitude])
        place_names.append(point.name)
        stops.append({
            "order": len(stops) + 1,
            "place_id": place_id,
            "name": point.name,
            "modern_name": point.modern_name,
            "latitude": point.latitude,
            "longitude": point.longitude,
            "location_confidence": point.location_confidence,
            "reference": reference,
            "note": note or (city_notes or {}).get(place_id),
            "role": role,
            "basis": basis,
        })
    events_by_id = _timeline_events_by_id()
    events = [events_by_id[event_id]
              for event_id in entry.get("timeline_event_ids") or []
              if event_id in events_by_id]
    def _event_payload(event):
        return {"id": event["id"], "title": event["title"],
                "date_label": event.get("date_label"),
                "description": event.get("description"),
                "references": event.get("references") or [],
                "precision": event.get("precision")}
    return {"kind": "places", "name": entry["title"],
            "place_ids": [place[0] for place in entry["places"]],
            "place_names": place_names, "points": points, "stops": stops,
            "id": entry["id"], "short_label": entry["short_label"],
            "timeline_events": [_event_payload(event) for event in events],
            "timeline_event": _event_payload(events[0]) if events else None,
            "note": entry["note"], "confidence": "disputed"
            if any(place[1] == "alternativa_debatida" for place in entry["places"])
            else "approximate",
            "schematic": True}


def list_atlas_eras() -> dict:
    """Lista resumida das épocas do atlas (sem polígonos nem cidades)."""
    return {
        "version": ATLAS_ERAS_VERSION,
        "eras": [
            {"id": era["id"], "timeline_era_id": era["timeline_era_id"],
             "title": era["title"], "period_label": era["period_label"],
             "summary": era["summary"],
             "territory_count": len(era["territories"]),
             "city_count": len(era["cities"]),
             "route_count": len(era["routes"]),
             # Ligação rota->eventos no resumo: a linha do tempo descobre em
             # qual época do atlas mora a rota do evento selecionado, sem
             # lista hardcoded no frontend.
             "route_links": [
                 {"route_id": route["id"],
                  "timeline_event_ids": list(route["timeline_event_ids"])}
                 for route in era["routes"] if route.get("id")],
             "place_links": [
                 {"route_id": link["id"],
                  "timeline_event_ids": list(link["timeline_event_ids"])}
                 for link in _EVENT_PLACE_LINKS
                 if link.get("era_id", "igreja-primitiva") == era["id"]],
             "label_count": len(_LABELS_BY_ERA.get(era["id"], []))}
            for era in _ERAS
        ],
    }


def get_atlas_era(era_id: str) -> dict | None:
    """Detalhe de uma época, com cidades/rotas resolvidas pelo catálogo.

    Retorna ``None`` para época inexistente (a API traduz para 404).
    """
    era = next((item for item in _ERAS if item["id"] == era_id), None)
    if era is None:
        return None
    catalog = _catalog_by_id()
    detail = copy.deepcopy({key: era[key] for key in
                            ("id", "timeline_era_id", "title", "period_label",
                             "summary", "uncertainty_note", "sources", "territories")})
    detail["version"] = ATLAS_ERAS_VERSION
    detail["labels"] = copy.deepcopy(_LABELS_BY_ERA.get(era["id"], []))
    detail["cities"] = [_resolve_city(entry, catalog) for entry in era["cities"]]
    city_notes = {entry["place_id"]: entry.get("note")
                  for entry in era["cities"] if entry.get("place_id")}
    detail["routes"] = [_resolve_route(entry, catalog, city_notes)
                        for entry in era["routes"]]
    # Composição de livros mora nesta época do atlas: os eventos são do
    # período romano da cronologia, mas os lugares (Patmos, Roma, Éfeso…)
    # são os da igreja primitiva — mesmo desenho das viagens de Paulo.
    detail["place_links"] = [
        _resolve_place_link(entry, catalog, city_notes)
        for entry in _EVENT_PLACE_LINKS
        if entry.get("era_id", "igreja-primitiva") == era["id"]]
    return detail
