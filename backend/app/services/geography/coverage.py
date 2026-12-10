"""Inventário cronológico da cobertura cartográfica editorial."""
from app.services.geography.catalog import list_known_points, list_routes

PERIODS = [
 {"id":"primeval","order":1,"period":"Origens e mundo primevo","references":"Gênesis 1–11","status":"not_mappable","maps":[],"places":[],"note":"Não há localidades históricas identificáveis com segurança. Não atribuir coordenadas ao Éden ou a lugares pré-diluvianos."},
 {"id":"patriarchs","order":2,"period":"Patriarcas: Abraão, Isaque e Jacó","references":"Gênesis 12–50","status":"partial","maps":["abraham-journey","patriarchs-family-context"],"places":["ur-of-chaldeans","haran","shechem","bethel","negev","egypt-delta","beersheba","gerar","mahanaim","penuel","dothan"],"note":"Há um mapa específico da jornada de Abraão e um mapa contextual separado para narrativas de Isaque, Jacó e José. Berseba, Gerar, Maanaim, Peniel/Penuel e Dotã estão cadastrados. O Egito permanece como região ampla, sem cidade de chegada inventada; algumas identificações patriarcais continuam debatidas."},
 {"id":"exodus","order":3,"period":"Êxodo e peregrinação no deserto","references":"Êxodo; Números; Deuteronômio","status":"partial","maps":["exodus","exodus-context"],"places":["pi-ramesses","kadesh-barnea","mount-nebo","plains-of-moab"],"note":"O mapa contextual registra Pi-Ramessés/Qantir, o sítio candidato de Cades-Barneia, Monte Nebo e Planícies de Moabe, sem ligar esses pontos como uma rota. O ponto da travessia, a localização do Sinai e várias estações do deserto permanecem debatidos ou sem identificação segura."},
 {"id":"conquest","order":4,"period":"Entrada em Canaã e conquista","references":"Josué","status":"partial","maps":["joshua-entry-context"],"places":["plains-of-moab","shittim-region","jordan-jericho","jericho","hazor","lachish","gibeon","debir"],"note":"O contexto regional da entrada foi acrescentado: planícies de Moabe, Sitim como região de identificação debatida, trecho do Jordão diante de Jericó e Jericó. O mapa é contextual, sem linha de rota nem afirmação sobre o ponto exato da travessia. Hazor, Laquis, Gibeão e Debir também estão cadastradas; a identificação de Debir com Khirbet Rabud permanece discutida. Ainda faltam Ai, cidades do sul e do norte e uma visão territorial das tribos."},
 {"id":"judges","order":5,"period":"Período dos Juízes","references":"Juízes; Rute; 1 Samuel 1–7","status":"partial","maps":["judges-context"],"places":["shiloh","gibeon","bethel","shechem","zorah","eshtaol","beth-shemesh","ramah-benjamin","mizpah-benjamin","gibeah-saul","mount-tabor","taanach","megiddo","jezreel","harod-spring","gilead-region","jabesh-gilead"],"note":"O mapa regional reúne referências dos ciclos de Débora, Gideão, Sansão, Jefté e Samuel sem conectá-las como uma única jornada. Gileade é região ampla; Jabes-Gileade e várias identificações permanecem debatidas. A Mispa de Gileade de Jefté permanece sem pino específico: as propostas de localização não são consensuais e não devem ser confundidas com Mispa de Benjamim."},
 {"id":"united-monarchy","order":6,"period":"Monarquia unida: Saul, Davi e Salomão","references":"1–2 Samuel; 1 Reis 1–11; Crônicas","status":"partial","maps":["united-monarchy"],"places":["jerusalem","hebron","gath","rabbah","damascus","hamath","ezion-geber","gaza","tiphsah","gibeah-saul","ramah-benjamin","mizpah-benjamin","en-gedi","azekah","socoh-shefelah","jabesh-gilead","keilah","gezer"],"note":"Inclui referências dos ciclos de Saul, Davi e Salomão, entre elas Jabes-Gileade, Queila e Gezer. A localização de Jabes-Gileade permanece debatida; Queila tem identificação bem aceita; Gezer é segura como sítio, mas a atribuição de suas grandes construções a Salomão depende da cronologia arqueológica adotada. Ziclague e Adulão continuam sem pinos específicos."},
 {"id":"divided-kingdom","order":7,"period":"Reinos de Israel e Judá","references":"1 Reis 12–22; 2 Reis; profetas","status":"partial","maps":["divided-kingdom"],"places":["jerusalem","gezer","damascus","samaria","jezreel","megiddo","hazor","dan","tirzah","mount-carmel","zarephath"],"note":"Há esquema inicial; Gezer, Megido, Hazor, Dã, Tirza, Samaria, Carmelo e Sarepta já possuem referências geográficas. Ainda faltam outros centros proféticos, fronteiras variáveis e campanhas imperiais; Tirza tem identificação predominante, mas não definitiva, e o Carmelo é representado como cordilheira."},
 {"id":"exile","order":8,"period":"Queda de Israel e exílio de Judá","references":"2 Reis 17; 24–25; Jeremias; Ezequiel; Daniel","status":"partial","maps":["exile-context"],"places":["samaria","jerusalem","babylon","nineveh","susa","daniel-tomb-susa-tradition"],"note":"O mapa contextual distingue Samaria e Nínive no cenário assírio de Jerusalém e Babilônia no exílio judaíta. Susã e a tradição local sobre o túmulo atribuído a Daniel são tratadas separadamente no mapa do período persa. Destinos específicos de deportados e canais da Babilônia ainda não estão identificados com segurança."},
 {"id":"return","order":9,"period":"Retorno e reconstrução","references":"Esdras; Neemias; Ageu; Zacarias; Malaquias","status":"partial","maps":["persian-return-context"],"places":["babylon","susa","ecbatana","jerusalem","samaria","mount-gerizim"],"note":"Centros contextuais cadastrados: Babilônia, Susã, Acmeta/Ecbatana, Jerusalém, Samaria e Monte Gerizim. O mapa é regional, sem linha de retorno: Esdras descreve deslocamentos, mas não fornece paradas suficientes para reconstruir uma rota precisa. O Gerizim contextualiza a tradição samaritana e o desenvolvimento religioso da região, sem presumir que todos os episódios de Esdras–Neemias já se refiram ao santuário posterior."},
 {"id":"second-temple","order":10,"period":"Períodos persa, helenístico e hasmoneu","references":"Contexto entre o Antigo e o Novo Testamento","status":"partial","maps":["persian-return-context","hellenistic-centers-context","herodian-judea-context"],"places":["jerusalem","samaria","mount-gerizim","susa","ecbatana","alexandria-egypt","antioch-syria","seleucia","ptolemais-acre","caesarea-maritima","qumran","masada","herodium","machaerus"],"note":"Camadas persa, helenística e herodiana parcialmente cadastradas: Susã, Acmeta, Gerizim, Alexandria, Antioquia, Selêucia, Ptolemaida, Cesareia Marítima, Qumran, Massada, Heródio e Maquero. Qumran não é nomeado no Novo Testamento e sua relação com os essênios e os manuscritos é debatida; a identificação do túmulo de Herodes no Heródio também não é definitiva. Faltam atlas políticos por fases e a cobertura do período hasmoneu."},
 {"id":"jesus-early-life","order":11,"period":"Nascimento e infância de Jesus","references":"Mateus 1–2; Lucas 1–2","status":"partial","maps":["jesus-early-life-context"],"places":["bethlehem","jerusalem","nazareth","egypt-delta"],"note":"O mapa contextual reúne Belém, Jerusalém, Nazaré e a região do Egito, mantendo separados os episódios de Mateus e Lucas e sem impor uma sequência harmonizada."},
 {"id":"jesus-ministry","order":12,"period":"Ministério de Jesus","references":"Evangelhos","status":"partial","maps":["herodian-judea-context","jesus-ministry-context"],"places":["jerusalem","jericho","capernaum","canah-galilee","bethany","nazareth","machaerus","herodium"],"note":"O mapa contextual reúne localidades dos Evangelhos sem traçar uma rota cronológica única. Maquero aparece como identificação histórica segundo Josefo, embora os Evangelhos não nomeiem a fortaleza; Heródio permanece contexto herodiano regional, não cenário explicitamente mencionado nos Evangelhos."},
 {"id":"early-church","order":13,"period":"Igreja primitiva e expansão apostólica","references":"Atos; cartas do Novo Testamento","status":"partial","maps":["paul-first-journey","paul-macedonia-achaia-context","paul-third-journey","paul-voyage-to-rome","hellenistic-centers-context","herodian-judea-context"],"places":["joppa","alexandria-egypt","antioch-syria","seleucia","ptolemais-acre","caesarea-maritima","alexandria-troas","samothrace","neapolis-macedonia","philippi","amphipolis","apollonia-macedonia","thessalonica","berea","athens","corinth","cenchreae","ephesus","miletus","assos","mitylene","chios","samos","cos","rhodes","patara","tyre","sidon","myra","cnidus","salmone","fair-havens","cauda","malta","syracuse","rhegium","puteoli","appii-forum","three-taverns","rome"],"note":"As três viagens de Paulo e a viagem como prisioneiro até Roma possuem mapas com ordem narrativa e sem linhas de rota. A cobertura inclui escalas marítimas, cidades e pontos de encontro, distinguindo locais de passagem, paradas e identificações aproximadas. As demais redes de Atos e as comunidades apostólicas continuam em revisão."},
 {"id":"later-apostolic","order":14,"period":"Últimas décadas apostólicas e século I","references":"Cartas gerais; Apocalipse","status":"partial","maps":["seven-churches-revelation"],"places":["ephesus","smyrna","pergamon","thyatira","sardis","philadelphia-asia","laodicea","patmos"],"note":"As sete cidades destinatárias do Apocalipse e Patmos estão cadastradas em mapa contextual. Ainda faltam outras comunidades das cartas gerais, redes regionais e locais associados à tradição apostólica posterior."},
]

def _unique_point_index():
 """Deduplica localidades e prefere a definição que já possui fontes cadastradas."""
 points = {}
 for point in list_known_points():
  current = points.get(point.id)
  if current is None or (not current.sources and point.sources):
   points[point.id] = point
 return points


def get_geography_coverage():
 point_index = _unique_point_index()
 routes = {route.id for route in list_routes()}
 result = []
 for item in PERIODS:
  row = dict(item)
  mapped = [point_index[place_id] for place_id in item["places"] if place_id in point_index]
  with_sources = [point for point in mapped if point.sources]
  without_sources = [point for point in mapped if not point.sources]
  row["mapped_places"] = [point.id for point in mapped]
  row["mapped_places_count"] = len(mapped)
  row["mapped_places_with_sources"] = [point.id for point in with_sources]
  row["mapped_places_without_sources"] = [point.id for point in without_sources]
  row["source_coverage_percent"] = round(100 * len(with_sources) / len(mapped)) if mapped else 0
  row["available_maps"] = [
   map_id for map_id in item["maps"]
   if map_id in routes or map_id in {"abraham-journey", "exodus", "united-monarchy", "divided-kingdom"}
  ]
  # Compatibilidade: este percentual mede presença no catálogo, não maturidade histórica.
  row["coverage_percent"] = round(100 * len(mapped) / len(item["places"])) if item["places"] else 0
  row["coverage_basis"] = "localidades cadastradas / localidades previstas no inventário; não representa validação histórica"
  result.append(row)
 return result


def get_geography_source_audit():
 """Resumo global da rastreabilidade documental das localidades do catálogo."""
 point_index = _unique_point_index()
 documented = [point for point in point_index.values() if point.sources]
 undocumented = [point for point in point_index.values() if not point.sources]
 return {
  "total_unique_places": len(point_index),
  "places_with_sources": len(documented),
  "places_without_sources": len(undocumented),
  "identification_basis_counts": {
   basis: sum(1 for point in point_index.values() if point.identification_basis == basis)
   for basis in sorted({point.identification_basis for point in point_index.values()})
  },
  "source_type_counts": {
   source_type: sum(1 for point in point_index.values() for source in point.sources if source.source_type == source_type)
   for source_type in sorted({source.source_type for point in point_index.values() for source in point.sources})
  },
  "source_classification_method": "Classificação inicial baseada no publicador/domínio e na descrição cadastrada; requer revisão editorial do conteúdo integral.",
  "total_source_entries": sum(len(point.sources) for point in point_index.values()),
  "classified_source_entries": sum(
   1 for point in point_index.values() for source in point.sources
   if source.source_type != "not_classified" and source.evidence_role != "not_assessed"
  ),
  "source_classification_percent": round(
   100 * sum(1 for point in point_index.values() for source in point.sources
             if source.source_type != "not_classified" and source.evidence_role != "not_assessed")
   / sum(len(point.sources) for point in point_index.values())
  ) if any(point.sources for point in point_index.values()) else 0,
  "unclassified_source_entries": sum(
   1 for point in point_index.values() for source in point.sources
   if source.source_type == "not_classified" or source.evidence_role == "not_assessed"
  ),
  "unassessed_identification_basis": [
   {"id": point.id, "name": point.name}
   for point in sorted(point_index.values(), key=lambda item: item.name.casefold())
   if point.identification_basis == "not_assessed"
  ],
  "source_coverage_percent": round(100 * len(documented) / len(point_index)) if point_index else 0,
  "unreferenced_places": [
   {"id": point.id, "name": point.name, "location_confidence": point.location_confidence}
   for point in sorted(undocumented, key=lambda item: item.name.casefold())
  ],
 }
