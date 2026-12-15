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

ATLAS_ERAS_VERSION = "1.0"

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


def _territory(name, kind, color, polygon, confidence, note):
    return {"name": name, "kind": kind, "color": color, "polygon": polygon,
            "confidence": confidence, "note": note}


def _city(place_id, role, note):
    return {"place_id": place_id, "role": role, "note": note}


def _unresolved(name, role, note):
    return {"name": name, "status": "unresolved", "role": role, "note": note}


def _route(name, place_ids, note, confidence="approximate"):
    return {"name": name, "place_ids": place_ids, "note": note, "confidence": confidence}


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
            _route("Campanhas de Josué no sul (esquemático)",
                   ["jericho", "gibeon", "lachish", "debir"],
                   "Ordem simplificada de Josué 9–10; não é reconstrução de marcha militar.", "approximate"),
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
            _unresolved("Mispa de Gileade", "episódio",
                        "Cidade de Jefté sem localização consensual; não confundir com Mispa de Benjamim."),
        ],
        "routes": [
            _route("Sansão na fronteira filisteia (esquemático)",
                   ["zorah", "eshtaol", "beth-shemesh"],
                   "Ordem simplificada de Juízes 13–16 na região de Zorá/Estaol.", "approximate"),
            _route("Débora, Baraque e Gideão no norte (esquemático)",
                   ["mount-tabor", "jezreel", "harod-spring"],
                   "Marcos regionais de Juízes 4–7; não é um único itinerário histórico.", "approximate"),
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
        ],
        "routes": [
            _route("Eixo do reino do Norte (esquemático)",
                   ["dan", "hazor", "megiddo", "samaria", "bethel"],
                   "Linha norte–sul pelos centros do reino de Israel; não é estrada reconstruída.",
                   "approximate"),
            _route("Judá: de Jerusalém ao sul (esquemático)",
                   ["jerusalem", "lachish", "beersheba"],
                   "Marcos do reino de Judá em direção ao Neguebe.", "approximate"),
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
        ],
        "routes": [
            _route("Deportação para a Babilônia (origem–destino, esquemático)",
                   ["jerusalem", "babylon"],
                   "Liga origem e destino dos deportados; o caminho real das marchas é desconhecido.",
                   "disputed"),
            _route("Fuga para o Egito (esquemático)",
                   ["mizpah-benjamin", "jerusalem", "egypt-delta"],
                   "Sequência simplificada de Jeremias 41–43.", "approximate"),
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
        ],
        "cities": [
            _city("jerusalem", "reconstrução", "Templo e muros reconstruídos (Ed 3–6; Ne 3)."),
            _city("mount-gerizim", "santuário samaritano", "Monte do santuário samaritano posterior (cf. Jo 4)."),
            _city("samaria", "capital provincial", "Capital da província vizinha de Samaria."),
            _city("babylon", "diáspora", "Origem dos grupos que retornam (Ed 1–2)."),
            _city("susa", "corte persa", "Corte de inverno dos reis persas; cenário de Ester e Neemias 1."),
            _city("ecbatana", "corte persa", "Capital de verão; onde o decreto de Ciro foi arquivado (Ed 6)."),
        ],
        "routes": [
            _route("Retorno da Babilônia a Jerusalém (origem–destino, esquemático)",
                   ["babylon", "jerusalem"],
                   "Esdras registra os deslocamentos sem paradas suficientes para reconstruir o caminho.",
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
        ],
        "routes": [
            _route("Do Egito ptolemaico a Jerusalém (esquemático)",
                   ["alexandria-egypt", "ptolemais-acre", "jerusalem"],
                   "Eixo costeiro de campanhas e comércio; não é itinerário reconstruído.", "approximate"),
            _route("Da Síria selêucida a Jerusalém (esquemático)",
                   ["antioch-syria", "damascus", "jerusalem"],
                   "Eixo das campanhas selêucidas narradas em 1–2 Macabeus.", "approximate"),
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
            _unresolved("Sicar (Samaria)", "ministério",
                        "Cidade do encontro com a samaritana (Jo 4), sem entrada verificada no catálogo."),
        ],
        "routes": [
            _route("Ministério na Galileia (marcos, esquemático)",
                   ["nazareth", "canah-galilee", "capernaum"],
                   "Marcos do ministério galileu; os Evangelhos não dão um itinerário único.", "approximate"),
            _route("Subida a Jerusalém (esquemático)",
                   ["jericho", "bethany", "jerusalem"],
                   "Eixo da subida final narrada nos Evangelhos sinóticos.", "approximate"),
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
        ],
        "routes": [
            _route("Primeira viagem missionária de Paulo (ordem de Atos 13–14)",
                   ["antioch-syria", "seleucia", "salamis", "paphos", "perga",
                    "pisidian-antioch", "iconium", "lystra", "derbe"],
                   "Ordem do relato; o retorno pelas mesmas cidades não é repetido e o traçado "
                   "entre pontos é esquemático.", "approximate"),
            _route("Sete igrejas do Apocalipse (ordem de Ap 2–3)",
                   ["ephesus", "smyrna", "pergamon", "thyatira", "sardis",
                    "philadelphia-asia", "laodicea"],
                   "Ordem das cartas no Apocalipse, que segue um circuito plausível da província da Ásia.",
                   "approximate"),
        ],
    },
]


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


def _resolve_route(entry: dict, catalog: dict) -> dict:
    points, place_names = [], []
    for place_id in entry["place_ids"]:
        point = catalog.get(place_id)
        if point is None:
            continue  # ponto fora do catálogo nunca vira coordenada
        points.append([point.latitude, point.longitude])
        place_names.append(point.name)
    return {"name": entry["name"], "place_ids": list(entry["place_ids"]),
            "place_names": place_names, "points": points,
            "note": entry["note"], "confidence": entry["confidence"],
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
    detail["routes"] = [_resolve_route(entry, catalog) for entry in era["routes"]]
    return detail
