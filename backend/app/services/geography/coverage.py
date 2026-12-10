"""Inventário cronológico da cobertura cartográfica editorial."""
from app.services.geography.catalog import list_known_points, list_routes

PERIODS = [
 {"id":"primeval","order":1,"period":"Origens e mundo primevo","references":"Gênesis 1–11","status":"not_mappable","maps":[],"places":[],"note":"Não há localidades históricas identificáveis com segurança. Não atribuir coordenadas ao Éden ou a lugares pré-diluvianos."},
 {"id":"patriarchs","order":2,"period":"Patriarcas: Abraão, Isaque e Jacó","references":"Gênesis 12–50","status":"partial","maps":["abraham-journey"],"places":["ur-of-chaldeans","haran","shechem","bethel","negev","egypt-delta","beersheba","gerar","mahanaim","penuel","dothan"],"note":"Há pontos para parte das jornadas de Abraão. Foram acrescentados pontos para Berseba, Gerar, Maanaim, Peniel/Penuel e Dotã. A cobertura das narrativas de Isaque, Jacó e José continua parcial; o Egito permanece como região ampla, sem cidade de chegada inventada."},
 {"id":"exodus","order":3,"period":"Êxodo e peregrinação no deserto","references":"Êxodo; Números; Deuteronômio","status":"partial","maps":["exodus"],"places":["pi-ramesses","kadesh-barnea","mount-nebo","plains-of-moab"],"note":"Pi-Ramessés/Qantir e o sítio candidato de Cades-Barneia estão cadastrados; Monte Nebo e as Planícies de Moabe foram acrescentados como referências do trecho final. Faltam localidades verificadas da rota; travessia, monte Sinai e várias estações do deserto permanecem debatidos ou sem identificação segura."},
 {"id":"conquest","order":4,"period":"Entrada em Canaã e conquista","references":"Josué","status":"partial","maps":[],"places":["jericho","hazor","lachish","gibeon","debir"],"note":"Jericó, Hazor, Laquis, Gibeão e Debir estão cadastradas. A identificação de Debir com Khirbet Rabud permanece discutida; faltam Ai, cidades do sul e do norte e uma visão territorial das tribos, sem presumir que o registro arqueológico prove sozinho a narrativa da conquista."},
 {"id":"judges","order":5,"period":"Período dos Juízes","references":"Juízes; Rute; 1 Samuel 1–7","status":"partial","maps":[],"places":["shiloh","gibeon","bethel","shechem","zorah","eshtaol","beth-shemesh","ramah-benjamin","mizpah-benjamin","gibeah-saul","mount-tabor","taanach","megiddo","jezreel","harod-spring","gilead-region","jabesh-gilead"],"note":"Além dos ciclos de Débora, Gideão, Sansão e Samuel, foi acrescentado um marcador simbólico para a região de Gileade e Jabes-Gileade com identificação arqueológica debatida. A Mispa de Gileade de Jefté permanece sem pino específico: as propostas de localização não são consensuais e não devem ser confundidas com Mispa de Benjamim."}},
 {"id":"united-monarchy","order":6,"period":"Monarquia unida: Saul, Davi e Salomão","references":"1–2 Samuel; 1 Reis 1–11; Crônicas","status":"partial","maps":["united-monarchy"],"places":["jerusalem","hebron","gath","rabbah","damascus","hamath","ezion-geber","gaza","tiphsah","gibeah-saul","ramah-benjamin","mizpah-benjamin","en-gedi","azekah","socoh-shefelah","jabesh-gilead","keilah","gezer"],"note":"Inclui referências dos ciclos de Saul, Davi e Salomão, entre elas Jabes-Gileade, Queila e Gezer. A localização de Jabes-Gileade permanece debatida; Queila tem identificação bem aceita; Gezer é segura como sítio, mas a atribuição de suas grandes construções a Salomão depende da cronologia arqueológica adotada. Ziclague e Adulão continuam sem pinos específicos.}},
 {"id":"divided-kingdom","order":7,"period":"Reinos de Israel e Judá","references":"1 Reis 12–22; 2 Reis; profetas","status":"partial","maps":["divided-kingdom"],"places":["jerusalem","gezer","damascus","samaria","jezreel","megiddo","hazor"],"note":"Há esquema inicial; Gezer, Megido e Hazor já possuem referências geográficas, mas faltam cidades e capitais do reino do Norte, fronteiras variáveis, centros proféticos e campanhas imperiais."},
 {"id":"exile","order":8,"period":"Queda de Israel e exílio de Judá","references":"2 Reis 17; 24–25; Jeremias; Ezequiel; Daniel","status":"not_started","maps":[],"places":[],"note":"Falta mapear Samaria, Jerusalém, rotas de deportação e centros babilônicos."},
 {"id":"return","order":9,"period":"Retorno e reconstrução","references":"Esdras; Neemias; Ageu; Zacarias; Malaquias","status":"not_started","maps":[],"places":[],"note":"Falta cobertura das rotas de retorno, Jerusalém e Yehud."},
 {"id":"second-temple","order":10,"period":"Períodos persa, helenístico e hasmoneu","references":"Contexto entre o Antigo e o Novo Testamento","status":"not_started","maps":[],"places":[],"note":"Falta atlas por fases; não tratar séculos diferentes como um único mapa político."},
 {"id":"jesus-early-life","order":11,"period":"Nascimento e infância de Jesus","references":"Mateus 1–2; Lucas 1–2","status":"partial","maps":[],"places":["bethlehem","jerusalem","nazareth","egypt-delta"],"note":"Localidades principais cadastradas; falta uma camada dinâmica revisada que respeite diferenças entre Mateus e Lucas."},
 {"id":"jesus-ministry","order":12,"period":"Ministério de Jesus","references":"Evangelhos","status":"partial","maps":[],"places":["jerusalem","jericho","capernaum","canah-galilee","bethany","nazareth"],"note":"Alguns centros cadastrados; falta organizar viagens e regiões por episódio."},
 {"id":"early-church","order":13,"period":"Igreja primitiva e expansão apostólica","references":"Atos; cartas do Novo Testamento","status":"partial","maps":["paul-first-journey"],"places":["joppa"],"note":"Primeira viagem de Paulo cadastrada; faltam demais viagens e centros apostólicos."},
 {"id":"later-apostolic","order":14,"period":"Últimas décadas apostólicas e século I","references":"Cartas gerais; Apocalipse","status":"not_started","maps":[],"places":[],"note":"Falta cobertura das comunidades e províncias romanas mencionadas."},
]

def get_geography_coverage():
 points={p.id for p in list_known_points()}
 routes={r.id for r in list_routes()}
 result=[]
 for item in PERIODS:
  row=dict(item)
  row["mapped_places"]=[p for p in item["places"] if p in points]
  row["mapped_places_count"]=len(row["mapped_places"])
  row["available_maps"]=[m for m in item["maps"] if m in routes or m in {"abraham-journey","exodus","united-monarchy","divided-kingdom"}]
  row["coverage_percent"]=round(100*len(row["mapped_places"])/len(item["places"])) if item["places"] else 0
  result.append(row)
 return result
