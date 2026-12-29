"""Base cronológica compartilhada. Datas aproximadas e controvérsias são explicitadas."""
from __future__ import annotations
import re, unicodedata
from typing import Any

from app.services.timeline_event_details import attach_event_details
from app.services.timeline_people import attach_people_details

ERAS = [
{"id":"origens","title":"Mundo primevo","period":"Gênesis 1–11","axis_mode":"sequence","description":"Criação, primeiras gerações, dilúvio e Babel. A linha representa a sequência narrativa, não uma escala de anos nem uma cronologia histórica absoluta."},
{"id":"genealogias","title":"Genealogias e contemporâneos","period":"Gênesis 5 e 11; anos relativos calculados a partir das idades do texto massorético","axis_mode":"relative_year","description":"Sobreposição das vidas dos patriarcas calculada pelas idades genealógicas. O eixo usa anos relativos desde a criação, não datas a.C. ou d.C. A leitura é condicional ao texto massorético e às relações genealógicas adotadas."},
{"id":"patriarcas","title":"Patriarcas","period":"Gênesis 12–50; cronologia absoluta discutida","axis_mode":"year","description":"Abraão, Isaque, Jacó e José. As posições no eixo são reconstruções aproximadas, não datas fornecidas diretamente pelo texto."},
{"id":"egito","title":"Israel no Egito","period":"Da chegada da família de Jacó ao chamado de Moisés","axis_mode":"sequence","description":"A permanência no Egito, o crescimento dos descendentes de Israel e o surgimento de Moisés. A sequência bíblica é apresentada sem fixar data absoluta ou identificar o faraó sem base suficiente."},
{"id":"exodo","title":"Êxodo, deserto e conquista","period":"Da permanência no Egito à entrada e ocupação de Canaã","axis_mode":"sequence","description":"Da permanência de Israel no Egito à libertação, aliança no Sinai, jornada pelo deserto, entrada e estabelecimento em Canaã. A sequência dos acontecimentos é apresentada independentemente da hipótese de data absoluta."},
{"id":"juizes","title":"Juízes e monarquia unida","period":"c. 1200–931 a.C.; datas aproximadas","description":"Ciclos regionais de opressão e libertação, transição por Samuel e monarquia de Saul, Davi e Salomão. Os períodos dos juízes podem se sobrepor; as posições de episódios sem data absoluta são esquemáticas, enquanto os reinados usam reconstruções históricas aproximadas."},
{"id":"reinos","title":"Reinos divididos e exílio","period":"931–539 a.C.","description":"Linhagens dos reis de Israel e Judá, profetas dos dois reinos, impérios assírio e babilônico, queda de Samaria e destruição de Jerusalém. Datas aproximadas; corregências, reinados rivais e sincronismos são explicitados."},
{"id":"persa","title":"Período persa e retorno","period":"539–332 a.C.","description":"Retornos do exílio, reconstrução do templo, reorganização de Yehud, vida judaica na diáspora persa e relações religiosas com Samaria. Datas e reconstruções debatidas são identificadas."},
{"id":"helenistico","title":"Período helenístico","period":"332–63 a.C.","description":"Alexandre, reinos helenísticos, crise sob Antíoco IV e revolta dos Macabeus."},
{"id":"romano","title":"Judeia romana e Novo Testamento","period":"63 a.C.–c. 100 d.C.","description":"Domínio romano, vida de Jesus, movimento apostólico e composição dos escritos do Novo Testamento."},
{"id":"igreja_antiga","title":"Igreja antiga","period":"c. 100–590","description":"Expansão cristã, controvérsias teológicas e concílios antigos."},
{"id":"medieval","title":"Cristianismo medieval","period":"c. 590–1517","description":"Do pontificado de Gregório Magno à véspera da Reforma: islamismo, cristianização da Europa, ícones e Filioque, cisma Oriente-Ocidente, reforma gregoriana, cruzadas, universidades e escolástica, ordens mendicantes, papado de Avignon, cisma ocidental, Hus, imprensa e humanismo bíblico."},
{"id":"reforma","title":"Reforma e Contrarreforma","period":"1517–1648","description":"Das 95 teses à Paz de Vestfália: reformas luterana, reformada, anabatista e anglicana, Reforma católica e Trento, missões globais, guerras de religião e confissões que moldam as igrejas até hoje."},
{"id":"pos_reforma","title":"Ortodoxia, pietismo e avivamentos","period":"1648–1800","description":"Da Paz de Vestfália ao fim do século XVIII: ortodoxia confessional e seus críticos, pietismo e morávios, avivamentos atlânticos, tolerância e perseguição, escravidão e abolicionismo nascente, missões e cristianismos do Brasil, do Congo, da Índia, da China e da Coreia, Iluminismo e revoluções."},
{"id":"moderna","title":"Período moderno","period":"1800–1914","description":"Missões globais organizadas, sociedades bíblicas, abolição, novos movimentos e expansão do cristianismo."},
{"id":"contemporanea","title":"Período contemporâneo","period":"1914–atualidade","description":"Movimentos teológicos, concílios e expansão global do cristianismo."}
]
# Anos a.C. são negativos; anos d.C. positivos. Não há ano zero.
EVENTS: list[dict[str, Any]] = [
{"id":"origens-genesis","era_id":"origens","order":10,"title":"Criação","year":None,"sequence_order":10,"date_label":"Sem datação histórica absoluta consensual","precision":"undated","description":"Gênesis apresenta Deus como Criador e descreve a formação do mundo e da humanidade. A narrativa estabelece a base teológica do restante da Bíblia; não atribuímos a ela um ano histórico consensual.","references":["Gênesis 1–2"],"ranges":[["Gênesis",1,2]],"sources":["Gênesis 1–2; estudos introdutórios de Gênesis e da literatura do Antigo Oriente Próximo."]},
{"id":"fall","era_id":"origens","order":20,"title":"Queda e ruptura da humanidade","year":None,"sequence_order":20,"date_label":"Sequência narrativa de Gênesis; sem datação absoluta consensual","precision":"undated","description":"Gênesis narra a desobediência humana e suas consequências para a relação com Deus, com o próximo e com a criação.","references":["Gênesis 3"],"ranges":[["Gênesis",3,3]],"sources":["Gênesis 3."]},
{"id":"cain-abel","era_id":"origens","order":30,"title":"Caim e Abel","year":None,"sequence_order":30,"date_label":"Narrativa das primeiras gerações; sem datação absoluta","precision":"undated","description":"O relato apresenta o conflito entre os irmãos e o primeiro homicídio narrado na Bíblia. A sequência pertence às narrativas primevas, sem localização ou data histórica verificável.","references":["Gênesis 4"],"ranges":[["Gênesis",4,4]],"sources":["Gênesis 4."]},
{"id":"noah-flood","era_id":"origens","order":40,"title":"Noé e o dilúvio","year":None,"sequence_order":40,"date_label":"Narrativa primeva; datação histórica discutida","precision":"undated","description":"Gênesis apresenta o dilúvio, a preservação de Noé e sua família e a aliança posterior. As relações entre o relato bíblico e tradições antigas do Oriente Próximo são estudadas, mas não permitem fixar um ano histórico consensual.","references":["Gênesis 5–9"],"ranges":[["Gênesis",5,9]],"sources":["Gênesis 5–9; estudos comparativos das tradições do dilúvio no Antigo Oriente Próximo."]},
{"id":"babel","era_id":"origens","order":50,"title":"Babel e a dispersão dos povos","year":None,"sequence_order":50,"date_label":"Narrativa primeva; sem datação absoluta consensual","precision":"undated","description":"A narrativa de Babel encerra o bloco de Gênesis 1–11 e prepara a transição literária para a história de Abraão. Não há identificação arqueológica consensual da torre ou de sua data.","references":["Gênesis 10–11"],"ranges":[["Gênesis",10,11]],"sources":["Gênesis 10–11."]},
{"id":"patriarchs","era_id":"patriarcas","order":60,"title":"Abraão: chamado e aliança","year":-2000,"date_label":"Período patriarcal; propostas aproximadas no início do segundo milênio a.C.","precision":"approximate_disputed","description":"A narrativa acompanha o chamado de Abrão, sua jornada, as promessas e a aliança. A localização do ciclo na cronologia do segundo milênio a.C. é uma reconstrução ampla, não uma data diretamente fornecida pelo texto.","references":["Gênesis 12–25"],"ranges":[["Gênesis",12,25]],"sources":["Gênesis 12–25; Society of Biblical Literature, introduções e cronologias do Antigo Testamento."]},
{"id":"isaac","era_id":"patriarcas","order":70,"title":"Isaque e a continuidade da promessa","year":-1950,"date_label":"Período patriarcal; cronologia absoluta discutida","precision":"approximate_disputed","description":"Os relatos acompanham o nascimento de Isaque, a continuidade da promessa e os episódios centrais de sua família. A narrativa se sobrepõe parcialmente ao ciclo de Abraão e ao início do ciclo de Jacó.","references":["Gênesis 21–28"],"ranges":[["Gênesis",21,28]],"sources":["Gênesis 21–28."]},
{"id":"jacob","era_id":"patriarcas","order":80,"title":"Jacó, suas famílias e a formação das tribos","year":-1900,"date_label":"Período patriarcal; cronologia absoluta discutida","precision":"approximate_disputed","description":"A narrativa acompanha Jacó, sua família, a mudança de nome para Israel e os acontecimentos que preparam a ida de seus descendentes ao Egito.","references":["Gênesis 25–36"],"ranges":[["Gênesis",25,36]],"sources":["Gênesis 25–36."]},
{"id":"joseph-egypt","era_id":"patriarcas","order":90,"title":"José no Egito e a migração da família de Jacó","year":-1850,"date_label":"Período patriarcal; cronologia absoluta discutida","precision":"approximate_disputed","description":"O ciclo de José narra sua ida ao Egito, sua ascensão na administração do país e a chegada de sua família. O episódio prepara o cenário do livro de Êxodo.","references":["Gênesis 37–50"],"ranges":[["Gênesis",37,50]],"sources":["Gênesis 37–50."]},
{"id":"egypt-sojourn","era_id":"egito","order":10,"sequence_order":10,"title":"Permanência de Israel no Egito","year":None,"date_label":"Sequência narrativa; sem data absoluta consensual","precision":"undated","description":"Êxodo começa retomando a memória de José e descreve o crescimento dos descendentes de Israel e a mudança de sua condição no Egito. A relação dos 430 anos com a cronologia patriarcal é interpretada de formas diferentes.","references":["Êxodo 1:1–14; 12:40–41"],"ranges":[["Êxodo",1,1],["Êxodo",12,12]],"sources":["Êxodo 1:1–14; 12:40–41"]},
{"id":"moses-birth","era_id":"egito","order":20,"sequence_order":20,"title":"Nascimento e preservação de Moisés","year":None,"date_label":"Sequência narrativa; sem data absoluta consensual","precision":"undated","description":"Moisés nasce em meio à política de opressão do faraó e é preservado por sua família. O texto não identifica nominalmente o faraó nem fornece uma data de calendário.","references":["Êxodo 1:15–2:10"],"ranges":[["Êxodo",1,2]],"sources":["Êxodo 1:15–2:10"]},
{"id":"moses-midyan","era_id":"egito","order":30,"sequence_order":30,"title":"Moisés em Midiã","year":None,"date_label":"Sequência narrativa; sem data absoluta consensual","precision":"undated","description":"Depois de fugir do Egito, Moisés vive em Midiã. Atos 7 apresenta uma moldura de quarenta anos antes de seu retorno; Êxodo narra os acontecimentos sem fixar datas absolutas.","references":["Êxodo 2:11–25; Atos 7:23–30"],"ranges":[["Êxodo",2,2],["Atos",7,7]],"sources":["Êxodo 2:11–25; Atos 7:23–30"]},
{"id":"burning-bush","era_id":"egito","order":40,"sequence_order":40,"title":"Chamado de Moisés","year":None,"date_label":"Sequência narrativa; sem data absoluta consensual","precision":"undated","description":"Deus chama Moisés na sarça e o envia de volta ao Egito para conduzir Israel para fora da escravidão.","references":["Êxodo 3–4"],"ranges":[["Êxodo",3,4]],"sources":["Êxodo 3–4"]},
{"id":"exodus","era_id":"exodo","order":30,"title":"Êxodo do Egito e libertação de Israel","year":None,"sequence_order":20,"date_label":"Êxodo; propostas históricas no século XV ou XIII a.C.","precision":"approximate_disputed","description":"A narrativa descreve a libertação de Israel sob a liderança de Moisés. A posição do êxodo na sequência bíblica é clara; sua correlação com a cronologia histórica do Egito permanece debatida.","references":["Gênesis 15:13–16","Êxodo 1–15","Êxodo 12:40–41","1 Reis 6:1","Atos 7:23–36"],"ranges":[["Êxodo",1,15]],"sources":["Gênesis 15:13–16; Êxodo 12:40–41; 1 Reis 6:1; Atos 7:23–36."],"dating_explanation":"Algumas reconstruções situam o êxodo por volta de 1446 a.C.; outras o situam no século XIII, frequentemente por volta de 1260–1270 a.C. A Bíblia oferece durações e idades que ajudam a reconstruir a sequência, mas não fornecem por si só uma correspondência universalmente aceita com o calendário egípcio. Êxodo 12:40–41 menciona 430 anos; Gênesis 15:13 fala em 400 anos de aflição. A forma de relacionar esses períodos e o alcance da permanência no Egito são discutidos. Por isso, a linha do tempo apresenta primeiro a sequência e as durações textuais, sem transformar uma hipótese de ano em certeza.","chronology_steps":[{"label":"Permanência dos descendentes de Israel e período de aflição","duration":"430 anos em Êxodo 12:40–41; 400 anos de aflição em Gênesis 15:13","basis":"Gênesis 15:13–16; Êxodo 12:40–41","note":"Os textos podem estar contando períodos relacionados, mas não necessariamente idênticos. Há diferenças de tradição textual e interpretação sobre se os 430 anos abrangem apenas o Egito ou um período mais amplo dos patriarcas."},{"label":"Moisés foge para Midiã","duration":"Por volta dos 40 anos de idade","basis":"Atos 7:23–29","note":"A idade aparece no discurso de Estêvão em Atos. Êxodo 2 narra a fuga sem informar a idade."},{"label":"Moisés em Midiã","duration":"Cerca de 40 anos","basis":"Atos 7:30","note":"Atos situa o chamado de Moisés na sarça após esse período. Combinado com a idade de 40 anos na fuga, sugere retorno por volta dos 80 anos."},{"label":"Moisés diante de Faraó e o êxodo","duration":"Moisés tinha 80 anos ao falar com Faraó","basis":"Êxodo 7:7","note":"A idade é informada diretamente no texto. O cálculo de 80 anos depende da sequência de Atos 7 e Êxodo."},{"label":"Jornada de Israel pelo deserto","duration":"40 anos","basis":"Números 14:33–34; Deuteronômio 8:2","note":"A duração é apresentada explicitamente na narrativa; não equivale a uma data de calendário."},{"label":"Morte de Moisés","duration":"120 anos de idade","basis":"Deuteronômio 34:7","note":"O texto informa a idade de Moisés ao morrer, completando a sequência tradicional de três períodos de quarenta anos em Atos 7:23, 30, 36."}]},
{"id":"sinai-wilderness","era_id":"exodo","order":40,"title":"Aliança no Sinai e jornada pelo deserto","year":None,"sequence_order":30,"date_label":"Durante a jornada de Israel após o êxodo; duração narrativa de 40 anos","precision":"approximate","description":"A narrativa apresenta a aliança no Sinai e a formação de Israel durante a jornada pelo deserto. A posição relativa é clara, ainda que a data absoluta dependa da cronologia adotada.","references":["Êxodo 16–40","Levítico","Números","Deuteronômio"],"ranges":[["Êxodo",16,40],["Levítico",1,27],["Números",1,36],["Deuteronômio",1,34]],"sources":["Êxodo 19–24; Números 14:33–34; Deuteronômio 8:2."]},
{"id":"joshua-entry-canaan","era_id":"exodo","order":45,"title":"Transição para Josué e entrada em Canaã","year":None,"sequence_order":50,"date_label":"Após os 40 anos no deserto; data absoluta aproximada","precision":"approximate","description":"Após a morte de Moisés, Josué assume a liderança. Israel atravessa o Jordão, acampa em Gilgal e inicia a ocupação da terra. A sequência em relação ao êxodo e à jornada no deserto é mais segura que qualquer ano absoluto proposto.","dating_explanation":"Se for adotada a proposta de um êxodo por volta de 1446 a.C., a entrada em Canaã costuma ser situada aproximadamente em 1406 a.C., após os quarenta anos no deserto. Se for adotada uma proposta de êxodo no século XIII, por volta de 1260–1270 a.C., a entrada seria estimada aproximadamente entre 1220 e 1230 a.C. São cálculos condicionais, não datas fornecidas diretamente pelo texto bíblico; a posição do evento depois da jornada no deserto é muito mais segura que o ano.","references":["Deuteronômio 31–34","Josué 1–5"],"ranges":[["Deuteronômio",31,34],["Josué",1,5]],"sources":["Josué 1–5; Deuteronômio 34."]},
{"id":"conquest-canaan","era_id":"exodo","order":70,"title":"Conquista e distribuição da terra","year":None,"sequence_order":70,"date_label":"Período posterior à entrada em Canaã; duração e cronologia discutidas","precision":"approximate","description":"Os relatos de Josué descrevem campanhas, alianças, ocupação e distribuição territorial entre as tribos. A narrativa não deve ser reduzida a um único ano.","references":["Josué 6–24"],"ranges":[["Josué",6,24]],"sources":["Livro de Josué; Juízes 1."]},
{"id":"moses-return-egypt","era_id":"egito","order":50,"sequence_order":50,"title":"Moisés retorna ao Egito","year":None,"date_label":"Sequência narrativa após o chamado; sem data absoluta","precision":"undated","description":"Moisés retorna ao Egito com Arão para comunicar a mensagem divina aos anciãos de Israel e confrontar Faraó. O texto descreve a missão e a resistência inicial, sem identificar o faraó pelo nome.","references":["Êxodo 4:18–31; 5:1–23"],"ranges":[["Êxodo",4,5]],"sources":["Êxodo 4:18–5:23."]},
{"id":"plagues-passover","era_id":"egito","order":60,"sequence_order":60,"title":"Confronto com Faraó, pragas e Páscoa","year":None,"date_label":"Sequência narrativa do ciclo de libertação","precision":"undated","description":"O confronto entre Moisés e Faraó culmina nas pragas, na instituição da Páscoa e na saída de Israel. O relato apresenta a Páscoa como memória fundadora da libertação; a identificação do faraó e a data absoluta permanecem discutidas.","references":["Êxodo 7–13:16"],"ranges":[["Êxodo",7,13]],"sources":["Êxodo 7–13."]},
{"id":"red-sea-crossing","era_id":"exodo","order":35,"sequence_order":25,"title":"Travessia do mar e cântico de libertação","year":None,"date_label":"Após a saída do Egito; localização exata debatida","precision":"undated","description":"Israel atravessa as águas enquanto o exército egípcio é derrotado; o cântico de Êxodo 15 interpreta o acontecimento como libertação realizada por Deus. A identificação geográfica precisa do local da travessia é debatida.","references":["Êxodo 13:17–15:21"],"ranges":[["Êxodo",13,15]],"sources":["Êxodo 13:17–15:21."]},
{"id":"wilderness-provision","era_id":"exodo","order":36,"sequence_order":27,"title":"Água, maná e codornizes no deserto","year":None,"date_label":"Jornada pelo deserto; sequência narrativa","precision":"undated","description":"Os relatos apresentam as necessidades de água e alimento, a provisão do maná e das codornizes e a formação da confiança de Israel durante a jornada. Os episódios precedem a chegada ao Sinai na sequência de Êxodo.","references":["Êxodo 15:22–17:7"],"ranges":[["Êxodo",15,17]],"sources":["Êxodo 15:22–17:7."]},
{"id":"sinai-covenant","era_id":"exodo","order":41,"sequence_order":32,"title":"Aliança no Sinai e entrega da Lei","year":None,"date_label":"No Sinai; período de aproximadamente um ano na narrativa","precision":"approximate","description":"Israel chega ao Sinai, recebe os mandamentos e estabelece uma aliança. Êxodo 19–24 organiza o encontro, as palavras da aliança e sua ratificação; a narrativa situa a permanência no Sinai antes da partida em Números 10:11–12.","references":["Êxodo 19–24; Números 10:11–12"],"ranges":[["Êxodo",19,24],["Números",10,10]],"sources":["Êxodo 19–24; Números 10:11–12."]},
{"id":"golden-calf","era_id":"exodo","order":42,"sequence_order":34,"title":"Bezerro de ouro e renovação da aliança","year":None,"date_label":"Durante a permanência no Sinai","precision":"undated","description":"Enquanto Moisés está no monte, o povo faz o bezerro de ouro. O episódio expõe a ruptura da aliança e é seguido por intercessão, juízo e renovação da relação pactual.","references":["Êxodo 32–34"],"ranges":[["Êxodo",32,34]],"sources":["Êxodo 32–34."]},
{"id":"tabernacle","era_id":"exodo","order":43,"sequence_order":36,"title":"Construção e dedicação do tabernáculo","year":None,"date_label":"No Sinai, antes da partida; sequência de Êxodo","precision":"undated","description":"As instruções para o santuário são executadas e o tabernáculo é erguido. Êxodo 40:17 fornece uma referência temporal interna: o primeiro dia do primeiro mês do segundo ano após a saída do Egito.","references":["Êxodo 25–31; 35–40:17"],"ranges":[["Êxodo",25,31],["Êxodo",35,40]],"sources":["Êxodo 25–31; 35–40."]},
{"id":"spies-kadesh","era_id":"exodo","order":46,"sequence_order":45,"title":"Os doze espias e a crise em Cades","year":None,"date_label":"Na aproximação de Canaã; sequência narrativa","precision":"undated","description":"Os espias exploram Canaã; o relatório da maioria provoca medo e rebelião, enquanto Josué e Calebe defendem a confiança em Deus. A geração adulta é condenada a peregrinar no deserto, com exceções indicadas no próprio texto.","references":["Números 13–14; Deuteronômio 1:19–46"],"ranges":[["Números",13,14],["Deuteronômio",1,1]],"sources":["Números 13–14; Deuteronômio 1."]},
{"id":"balaam-moab","era_id":"exodo","order":48,"sequence_order":47,"title":"Balaão, Balaque e as campinas de Moabe","year":None,"date_label":"Fim da jornada no deserto; antes da entrada em Canaã","precision":"undated","description":"Balaque procura usar Balaão contra Israel, mas as bênçãos pronunciadas substituem as maldições pretendidas. O ciclo termina com advertências sobre a infidelidade de Israel nas campinas de Moabe.","references":["Números 22–25; 31:8, 16"],"ranges":[["Números",22,25],["Números",31,31]],"sources":["Números 22–25; 31:8,16."]},
{"id":"moses-death","era_id":"exodo","order":49,"sequence_order":49,"title":"Morte de Moisés e transição da liderança","year":None,"date_label":"Ao fim dos quarenta anos no deserto; antes da entrada","precision":"approximate","description":"Moisés prepara Josué, pronuncia discursos finais e morre nas campinas de Moabe. Deuteronômio informa sua idade de 120 anos e afirma que Josué assume a liderança; a narrativa não oferece um ano de calendário absoluto.","references":["Números 27:12–23; Deuteronômio 31–34; Josué 1:1–9"],"ranges":[["Números",27,27],["Deuteronômio",31,34],["Josué",1,1]],"sources":["Números 27:12–23; Deuteronômio 31–34; Josué 1."]},
{"id":"jericho-crossing","era_id":"exodo","order":52,"sequence_order":52,"title":"Travessia do Jordão e memorial em Gilgal","year":None,"date_label":"Entrada em Canaã; sequência narrativa","precision":"undated","description":"Israel atravessa o Jordão em frente a Jericó, e pedras memoriais são erguidas em Gilgal. O texto relaciona a travessia à confirmação da liderança de Josué e à entrada na terra prometida.","references":["Josué 3–4"],"ranges":[["Josué",3,4]],"sources":["Josué 3–4."]},
{"id":"jericho-fall","era_id":"exodo","order":54,"sequence_order":54,"title":"Jericó e o início das campanhas em Canaã","year":None,"date_label":"Primeira campanha narrada após a travessia","precision":"undated","description":"O relato apresenta a queda de Jericó e, em seguida, a crise ligada a Ai. A narrativa associa a derrota inicial à transgressão de Acã e a retomada da campanha à restauração da obediência comunitária.","references":["Josué 5:13–8:35"],"ranges":[["Josué",5,8]],"sources":["Josué 5:13–8:35."]},
{"id":"joshua-southern-campaign","era_id":"exodo","order":56,"sequence_order":56,"title":"Campanha no sul de Canaã","year":None,"date_label":"Ciclo das campanhas de Josué; sem data absoluta","precision":"undated","description":"Josué 9–10 descreve a aliança com Gibeão e a campanha contra uma coalizão de reis do sul. O texto apresenta uma narrativa teológica e militar; não deve ser convertida em mapa de fronteiras exatas sem evidência adicional.","references":["Josué 9–10"],"ranges":[["Josué",9,10]],"sources":["Josué 9–10."]},
{"id":"joshua-northern-campaign","era_id":"exodo","order":58,"sequence_order":58,"title":"Campanha no norte e síntese das conquistas","year":None,"date_label":"Ciclo das campanhas de Josué; sem data absoluta","precision":"undated","description":"Josué 11 narra a campanha contra uma coalizão do norte; Josué 12 apresenta uma lista de reis derrotados. A síntese não significa que cada território tenha sido ocupado de modo uniforme ou simultâneo.","references":["Josué 11–12"],"ranges":[["Josué",11,12]],"sources":["Josué 11–12."]},
{"id":"tribal-allotments","era_id":"exodo","order":60,"sequence_order":60,"title":"Distribuição territorial entre as tribos","year":None,"date_label":"Após as campanhas; processo narrado em Josué 13–21","precision":"undated","description":"A narrativa descreve a distribuição das heranças tribais, cidades levíticas e cidades de refúgio. O texto também preserva áreas ainda não ocupadas e tensões entre as tribos, impedindo uma leitura simplista de conquista total e instantânea.","references":["Josué 13–21"],"ranges":[["Josué",13,21]],"sources":["Josué 13–21."]},
{"id":"joshua-covenant-renewal","era_id":"exodo","order":62,"sequence_order":62,"title":"Discursos finais e renovação da aliança em Siquém","year":None,"date_label":"Encerramento do livro de Josué; sem data absoluta","precision":"undated","description":"Josué reúne o povo, relembra a história da ação divina e chama Israel à fidelidade. O livro encerra com renovação da aliança e registros sobre a morte de Josué e de Eleazar.","references":["Josué 23–24"],"ranges":[["Josué",23,24]],"sources":["Josué 23–24."]},
{"id":"judges","era_id":"juizes","order":50,"title":"Período dos juízes","year":-1150,"date_label":"c. 1200–1050 a.C. (aproximado)","precision":"approximate","description":"Lideranças regionais e ciclos de conflito e libertação; a cronologia e possíveis sobreposições são discutidas.","references":["Juízes","Rute","1 Samuel 1–7"],"ranges":[["Juízes",1,21],["Rute",1,4],["1 Samuel",1,7]],"sources":["ESV Global Study Bible, Old Testament timeline."]},
{"id":"judges-transition","era_id":"juizes","order":51,"title":"Geração após Josué e conquista incompleta","year":-1200,"date_label":"Início aproximado do período dos juízes; século XII a.C.","precision":"approximate_disputed","description":"Juízes 1–2 retoma a situação das tribos após a morte de Josué, registra conquistas incompletas e apresenta a geração que não conhecia o Senhor nem as obras realizadas por ele. O texto funciona como introdução teológica aos ciclos seguintes; não é uma datação exata de todos os episódios do capítulo.","references":["Josué 24:29–33; Juízes 1:1–3:6"],"ranges":[["Josué",24,24],["Juízes",1,3]],"sources":["Juízes 1–3; Iain Provan, V. Philips Long e Tremper Longman III, A Biblical History of Israel (Westminster John Knox Press, 2003), cap. 7."],"historical_context_note":"A posição no eixo é uma referência ampla ao início do período, não um ano fornecido pelo texto. Juízes 1–2 resume e antecipa temas que reaparecem no corpo do livro."},
{"id":"othniel-cycle","era_id":"juizes","order":52,"title":"Otniel e a primeira libertação narrada","year":-1180,"date_label":"Início do período dos juízes; datação ilustrativa","precision":"approximate_disputed","description":"Após a opressão de oito anos por Cusã-Risataim, Otniel é levantado como libertador; a terra tem descanso por quarenta anos (Juízes 3:7–11). Os números são os do texto bíblico; a posição absoluta no século XII a.C. é apenas aproximada.","references":["Juízes 3:7–11"],"ranges":[["Juízes",3,3]],"sources":["Juízes 3:7–11; ESV Global Study Bible, “The Judges” (quadro cronológico)."],"historical_figures":[{"name":"Otniel","role":"Juiz/libertador de Judá."},{"name":"Cusã-Risataim","role":"Rei de Arã-Naaraim associado à opressão de oito anos."}],"historical_context_note":"O texto informa oito anos de opressão e quarenta de descanso, não um ano a.C. para Otniel. Não somar esses períodos como se cada ciclo tivesse necessariamente começado após o anterior em todo o território."},
{"id":"ehud-shamgar","era_id":"juizes","order":53,"title":"Eúde, libertação de Moabe e Shamgar","year":-1160,"date_label":"Período dos juízes; posição aproximada","precision":"approximate_disputed","description":"Eúde conduz a libertação de Israel do domínio de Eglom, rei de Moabe; o texto menciona dezoito anos de opressão e oitenta anos de descanso. Shamgar aparece em uma nota breve como libertador contra os filisteus, sem duração de atuação informada.","references":["Juízes 3:12–31"],"ranges":[["Juízes",3,3]],"sources":["Juízes 3:12–31; ESV Global Study Bible, “The Judges” (quadro cronológico)."],"historical_figures":[{"name":"Eúde","role":"Juiz benjamita que liberta Israel de Moabe."},{"name":"Shamgar","role":"Libertador que derrota seiscentos filisteus; o texto não informa duração."},{"name":"Eglom","role":"Rei de Moabe."}],"historical_context_note":"Os oitenta anos de descanso associados a Eúde não devem ser interpretados automaticamente como uma barra nacional exclusiva; a presença de Shamgar e as referências posteriores a diferentes regiões recomendam cautela."},
{"id":"deborah-barak","era_id":"juizes","order":54,"title":"Débora, Baraque e a derrota de Sísera","year":-1140,"date_label":"Período dos juízes; século XII a.C. em reconstruções aproximadas","precision":"approximate_disputed","description":"Débora exerce liderança profética e judicial; Baraque reúne forças contra Sísera, comandante do exército de Jabim. Jael mata Sísera, e o cântico de Juízes 5 celebra a libertação. O texto menciona vinte anos de opressão e quarenta anos de descanso.","references":["Juízes 4–5"],"ranges":[["Juízes",4,5]],"sources":["Juízes 4–5; ESV Global Study Bible, “The Judges” (quadro cronológico)."],"historical_figures":[{"name":"Débora","role":"Profetisa e juíza de Israel."},{"name":"Baraque","role":"Líder militar de Naftali chamado por Débora."},{"name":"Jael","role":"Queneia que mata Sísera."},{"name":"Sísera","role":"Comandante do exército de Jabim."},{"name":"Jabim","role":"Rei cananeu associado a Hazor."}],"historical_context_note":"O texto situa a opressão e o descanso, mas não fornece data a.C. A posição no eixo é esquemática; não deve ser usada para calcular a duração total do período."},
{"id":"gideon-abimelech","era_id":"juizes","order":55,"title":"Gideão, os midianitas e Abimeleque","year":-1120,"date_label":"Período dos juízes; posição aproximada","precision":"approximate_disputed","description":"Após sete anos de opressão midianita, Gideão conduz a libertação. O texto relata quarenta anos de tranquilidade; depois da morte de Gideão, Abimeleque toma o poder em Siquém por três anos, episódio marcado por violência e disputa interna.","references":["Juízes 6–9"],"ranges":[["Juízes",6,9]],"sources":["Juízes 6–9; ESV Global Study Bible, “The Judges” (quadro cronológico)."],"historical_figures":[{"name":"Gideão","role":"Juiz de Manassés e libertador contra Midiã."},{"name":"Abimeleque","role":"Filho de Gideão que busca reinar em Siquém por três anos."},{"name":"Jotão","role":"Filho de Gideão que denuncia a tomada de poder de Abimeleque."}],"historical_context_note":"Os três anos de Abimeleque são informados em Juízes 9:22; não o classificar como juiz levantado por Deus. Os quarenta anos de descanso e os três anos de Abimeleque pertencem à sequência literária, mas não resolvem sozinhos a cronologia absoluta."},
{"id":"tola-jair","era_id":"juizes","order":56,"title":"Tola e Jair exercem liderança em Israel","year":-1100,"date_label":"Período dos juízes; século XI a.C. em estimativas amplas","precision":"approximate_disputed","description":"Tola julga Israel por vinte e três anos; depois dele, Jair, o gileadita, julga por vinte e dois anos. As notas são breves e não descrevem uma campanha de libertação comparável aos ciclos anteriores.","references":["Juízes 10:1–5"],"ranges":[["Juízes",10,10]],"sources":["Juízes 10:1–5; ESV Global Study Bible, “The Judges” (quadro cronológico)."],"historical_figures":[{"name":"Tola","role":"Juiz de Issacar."},{"name":"Jair","role":"Juiz gileadita; seus trinta filhos montavam trinta jumentos e controlavam trinta cidades."}],"historical_context_note":"As durações de vinte e três e vinte e dois anos são textuais. A data a.C. é aproximada e não deve ser confundida com uma datação fornecida por Juízes."},
{"id":"jephthah-ammon","era_id":"juizes","order":57,"title":"Jefté e o conflito com os amonitas","year":-1080,"date_label":"Período dos juízes; cronologia relativa discutida","precision":"approximate_disputed","description":"Israel enfrenta opressão amonita e filisteia. Jefté, chamado pelos anciãos de Gileade, conduz a guerra contra Amom; antes da batalha, faz um voto precipitado que gera uma narrativa difícil e muito debatida. Seu período como juiz é de seis anos.","references":["Juízes 10:6–12:7"],"ranges":[["Juízes",10,12]],"sources":["Juízes 10:6–12:7; ESV Global Study Bible, “The Judges” (quadro cronológico)."],"historical_figures":[{"name":"Jefté","role":"Líder gileadita e juiz de Israel."}],"historical_context_note":"Juízes 10:7 menciona simultaneamente filisteus e amonitas como opressores, em frentes distintas. Juízes 11:26 preserva a afirmação de trezentos anos de ocupação israelita em cidades da Transjordânia; sua relação com as cronologias propostas é discutida. Não usar o voto de Jefté como exemplo de devoção a ser imitado sem examinar o contexto narrativo."},
{"id":"minor-judges","era_id":"juizes","order":58,"title":"Ibzã, Elom e Abdom","year":-1070,"date_label":"Parte final do período dos juízes; posição aproximada","precision":"approximate_disputed","description":"Depois de Jefté, o texto registra três lideranças breves: Ibzã por sete anos, Elom por dez e Abdom por oito. As narrativas enfatizam famílias, descendência, cidades e sepultamento, sem relatar grandes campanhas militares.","references":["Juízes 12:8–15"],"ranges":[["Juízes",12,12]],"sources":["Juízes 12:8–15; ESV Global Study Bible, “The Judges” (quadro cronológico)."],"historical_figures":[{"name":"Ibzã","role":"Juiz de Belém; a identificação exata da cidade é discutida."},{"name":"Elom","role":"Juiz de Zebulom."},{"name":"Abdom","role":"Juiz efraimita."}],"historical_context_note":"As durações são informadas no texto. A identificação de Belém em Juízes 12:8 não deve ser fixada sem ressalva como Belém de Judá."},
{"id":"samson-philistines","era_id":"juizes","order":59,"title":"Sansão e a pressão filisteia","year":-1060,"date_label":"Final do período dos juízes; século XI a.C. em estimativas amplas","precision":"approximate_disputed","description":"O texto situa o nascimento e a atuação de Sansão durante quarenta anos de domínio filisteu. Sansão julga Israel por vinte anos e seus episódios se concentram na fronteira entre Israel e os filisteus. Sua atuação não é descrita como liderança de um exército nacional.","references":["Juízes 13–16"],"ranges":[["Juízes",13,16]],"sources":["Juízes 13–16; ESV Global Study Bible, “The Judges” (quadro cronológico)."],"historical_figures":[{"name":"Sansão","role":"Juiz de Israel, consagrado como nazireu desde o nascimento."},{"name":"Dalila","role":"Mulher ligada à revelação do segredo da força de Sansão."}],"historical_context_note":"Os quarenta anos de domínio filisteu e os vinte anos de atuação de Sansão não são períodos consecutivos: os vinte anos ocorrem dentro do contexto de domínio filisteu. A posição no eixo é aproximada e não resolve possíveis sobreposições com lideranças em outras regiões."},
{"id":"judges-epilogue-dan","era_id":"juizes","order":60,"title":"Ídolo de Mica e migração da tribo de Dã","year":-1180,"date_label":"Possivelmente fase inicial do período; localização cronológica discutida","precision":"approximate_disputed","description":"Juízes 17–18 narra a instalação de um santuário doméstico por Mica, a contratação de um levita e a migração de parte da tribo de Dã para Laís, renomeada Dã. Embora apareça no fim do livro, o episódio não precisa ter ocorrido depois de Sansão; a genealogia do levita e a migração tribal apontam para uma fase antiga, mas a data exata é debatida.","references":["Juízes 17–18; Josué 19:40–48"],"ranges":[["Juízes",17,18],["Josué",19,19]],"sources":["Juízes 17–18; Kregel, Introduction to Judges (excerto sobre o epílogo e a cronologia); VoxViva, “Timing of the epilogue”."],"historical_figures":[{"name":"Mica","role":"Efraimita que instala um santuário doméstico."},{"name":"Jônatas","role":"Levita associado à casa de Mica e depois ao santuário de Dã; a identificação genealógica é debatida."}],"historical_context_note":"O epílogo é organizado por tema, não necessariamente em ordem cronológica. A datação na fase inicial é uma hipótese baseada nas referências genealógicas; não a tratar como certeza."},
{"id":"judges-epilogue-gibeah","era_id":"juizes","order":61,"title":"Crime em Gibeá e guerra contra Benjamim","year":-1170,"date_label":"Possivelmente fase inicial do período; datação discutida","precision":"approximate_disputed","description":"Juízes 19–21 narra o abuso e a morte da concubina do levita, a assembleia das tribos e a guerra contra Benjamim. O texto menciona Fineias, filho de Eleazar, como sacerdote; esse dado genealógico levou intérpretes a situar o episódio relativamente cedo, mas a cronologia exata não é explicitada.","references":["Juízes 19–21; Josué 22:13; Números 25:7–13"],"ranges":[["Juízes",19,21],["Josué",22,22],["Números",25,25]],"sources":["Juízes 19–21; Kregel, Introduction to Judges (excerto sobre o epílogo e a cronologia); VoxViva, “Timing of the epilogue”."],"historical_figures":[{"name":"Fineias","role":"Filho de Eleazar e neto de Arão; sacerdote mencionado em Juízes 20:28."}],"historical_context_note":"O episódio aparece no epílogo temático, mas Fineias, filho de Eleazar, sugere um cenário de geração anterior a muitos juízes posteriores. A inferência não permite datar o episódio com precisão."},
{"id":"ruth-judges-period","era_id":"juizes","order":62,"title":"Rute, Noemi e Boaz em Belém","year":-1100,"date_label":"Em algum momento do período dos juízes; data não identificada","precision":"approximate_disputed","description":"Rute começa situando a história nos dias em que os juízes governavam. A narrativa acompanha a ida de Elimeleque e sua família a Moabe durante uma fome, o retorno de Noemi com Rute e o casamento de Rute com Boaz. Obede nasce e se torna avô de Davi.","references":["Rute 1–4; Mateus 1:5–6"],"ranges":[["Rute",1,4],["Mateus",1,5]],"sources":["Rute 1:1–4:22; Paul Ray, “The Story of Ruth: A Chronological and Genealogical Perspective”, Journal of the Adventist Theological Society 20/1–2 (2009), pp. 3–18."],"historical_figures":[{"name":"Rute","role":"Moabita que se integra à família de Noemi e à linhagem de Davi."},{"name":"Noemi","role":"Viúva que retorna de Moabe a Belém."},{"name":"Boaz","role":"Parente resgatador que se casa com Rute."},{"name":"Obede","role":"Filho de Rute e Boaz, avô de Davi."}],"historical_context_note":"Rute 1:1 não identifica qual juiz governava. Propostas tradicionais associam a história a diferentes juízes; estudos modernos frequentemente evitam uma data precisa. A posição no eixo é apenas um marcador de contexto, não a afirmação de que Rute viveu em 1100 a.C."},
{"id":"eli-samuel-transition","era_id":"juizes","order":63,"title":"Eli, infância de Samuel e recuperação da arca","year":-1050,"date_label":"Final do período dos juízes; datação aproximada","precision":"approximate_disputed","description":"1 Samuel apresenta Eli como sacerdote e juiz por quarenta anos, o nascimento e chamado de Samuel, a captura da arca pelos filisteus e seu retorno. Samuel passa a julgar Israel e conduz o povo em Mizpá. O episódio prepara a transição narrativa para o pedido por um rei, desenvolvido a partir de 1 Samuel 8.","references":["1 Samuel 1–7; 1 Samuel 4:18; 7:15–17"],"ranges":[["1 Samuel",1,7]],"sources":["1 Samuel 1–7; Iain Provan, V. Philips Long e Tremper Longman III, A Biblical History of Israel (2003), cap. 8."],"historical_figures":[{"name":"Eli","role":"Sacerdote e juiz; julga Israel por quarenta anos segundo 1 Samuel 4:18."},{"name":"Samuel","role":"Profeta e juiz que conduz Israel antes do estabelecimento da monarquia."}],"historical_context_note":"A idade e a duração de Eli são dadas no texto; a data a.C. não. Atos 13:20–21 é interpretado de modos diferentes na relação entre os cerca de 450 anos e o período dos juízes. A soma dos períodos não deve ser tratada como uma cronologia contínua sem examinar as sobreposições."},
{"id":"saul-first-king","era_id":"juizes","order":71,"title":"Saul é ungido e reconhecido como rei","year":-1050,"date_label":"Início aproximado da monarquia; c. 1050 a.C.","precision":"approximate_disputed","description":"Após o pedido por um rei, Samuel unge Saul; ele é reconhecido publicamente e conduz Israel contra os amonitas. O texto preserva a tensão entre a instituição da monarquia e a advertência profética sobre seus riscos.","references":["1 Samuel 8–12"],"ranges":[["1 Samuel",8,12]],"sources":["1 Samuel 8–12; ESV Global Study Bible, Old Testament timeline."],"historical_figures":[{"name":"Samuel","role":"Profeta e juiz que unge Saul."},{"name":"Saul","role":"Primeiro rei de Israel."},{"name":"Naás","role":"Rei amonita derrotado na campanha de Jabes-Gileade."}]},
{"id":"saul-rejected-david-anointed","era_id":"juizes","order":72,"title":"Saul é rejeitado; Davi é ungido","year":-1035,"date_label":"Durante o reinado de Saul; data exata não informada","precision":"approximate_disputed","description":"Os relatos de 1 Samuel 13–16 apresentam a rejeição de Saul, a escolha de Davi e sua unção por Samuel. A narrativa passa a acompanhar a tensão entre o rei ainda no trono e o futuro rei escolhido.","references":["1 Samuel 13–16"],"ranges":[["1 Samuel",13,16]],"sources":["1 Samuel 13–16."],"historical_figures":[{"name":"Saul","role":"Rei de Israel."},{"name":"Samuel","role":"Profeta que anuncia a rejeição de Saul e unge Davi."},{"name":"Davi","role":"Filho de Jessé, ungido como futuro rei."}]},
{"id":"david-goliath","era_id":"juizes","order":73,"title":"Davi e Golias; ascensão na corte de Saul","year":-1030,"date_label":"Durante o reinado de Saul; posição aproximada","precision":"approximate_disputed","description":"Davi enfrenta Golias e passa a ocupar lugar de destaque na corte e no exército. O sucesso de Davi desperta ciúme e hostilidade em Saul, preparando o conflito entre ambos.","references":["1 Samuel 17–18"],"ranges":[["1 Samuel",17,18]],"sources":["1 Samuel 17–18."],"historical_figures":[{"name":"Davi","role":"Jovem guerreiro de Belém, futuro rei."},{"name":"Golias","role":"Guerreiro filisteu de Gate."},{"name":"Saul","role":"Rei de Israel."},{"name":"Jônatas","role":"Filho de Saul e aliado de Davi."}]},
{"id":"saul-pursues-david","era_id":"juizes","order":74,"title":"Saul persegue Davi no deserto","year":-1020,"date_label":"Últimos anos do reinado de Saul; cronologia aproximada","precision":"approximate_disputed","description":"Davi foge da perseguição de Saul, reúne um grupo de seguidores e evita matar o rei em ocasiões narradas. O texto mostra a crescente ruptura entre Saul e Davi, mas também a recusa de Davi em tomar o trono pela violência contra o ungido do Senhor.","references":["1 Samuel 19–30"],"ranges":[["1 Samuel",19,30]],"sources":["1 Samuel 19–30."],"historical_figures":[{"name":"Davi","role":"Fugitivo e líder de um grupo de seguidores."},{"name":"Saul","role":"Rei que persegue Davi."},{"name":"Jônatas","role":"Filho de Saul e amigo de Davi."},{"name":"Abigail","role":"Mulher de Nabal que depois se torna esposa de Davi."}]},
{"id":"saul-death-gilboa","era_id":"juizes","order":75,"title":"Morte de Saul e de seus filhos no monte Gilboa","year":-1010,"date_label":"c. 1010 a.C.; fim aproximado do reinado de Saul","precision":"approximate","description":"Israel é derrotado pelos filisteus; Saul e seus filhos morrem no monte Gilboa. A morte de Saul encerra seu reinado e abre a transição para Davi, que inicialmente governa Judá em Hebrom.","references":["1 Samuel 31; 2 Samuel 1"],"ranges":[["1 Samuel",31,31],["2 Samuel",1,1]],"sources":["1 Samuel 31; 2 Samuel 1; ESV Global Study Bible, Old Testament timeline."],"historical_figures":[{"name":"Saul","role":"Primeiro rei de Israel."},{"name":"Jônatas","role":"Filho de Saul."},{"name":"Davi","role":"Futuro sucessor, então ligado a Ziclague."}]},
{"id":"david-kingdom-united","era_id":"juizes","order":81,"title":"Davi reina em Hebrom e une as tribos","year":-1003,"date_label":"c. 1010–1003 a.C. em Judá; depois rei de todo Israel","precision":"approximate","description":"Após a morte de Saul, Davi é reconhecido como rei em Hebrom, primeiro sobre Judá. Depois, as tribos o reconhecem como rei sobre todo Israel. A narrativa distingue os sete anos e seis meses em Hebrom dos trinta e três anos em Jerusalém.","references":["2 Samuel 2–5:5; 1 Crônicas 11:1–3"],"ranges":[["2 Samuel",2,5],["1 Crônicas",11,11]],"sources":["2 Samuel 2:1–5:5; 1 Crônicas 11:1–3; ESV Global Study Bible, Old Testament timeline."],"historical_figures":[{"name":"Davi","role":"Rei primeiro em Judá e depois sobre todo Israel."},{"name":"Isbosete","role":"Filho de Saul reconhecido como rei por parte de Israel durante a disputa sucessória."},{"name":"Abner","role":"Comandante ligado à casa de Saul."}]},
{"id":"david-jerusalem-ark","era_id":"juizes","order":82,"title":"Jerusalém torna-se capital e a arca é levada à cidade","year":-1000,"date_label":"Início do reinado de Davi sobre todo Israel; data aproximada","precision":"approximate","description":"Davi conquista Jerusalém e a estabelece como centro político. A arca da aliança é levada à cidade em uma narrativa que destaca a centralidade do culto e a presença de Deus no meio do povo.","references":["2 Samuel 5:6–6:23; 1 Crônicas 11:4–9; 13–16"],"ranges":[["2 Samuel",5,6],["1 Crônicas",11,16]],"sources":["2 Samuel 5:6–6:23; 1 Crônicas 11:4–9; 13–16."],"historical_figures":[{"name":"Davi","role":"Rei que estabelece Jerusalém como capital."},{"name":"Mical","role":"Filha de Saul e esposa de Davi."},{"name":"Uzá","role":"Morre ao tocar na arca durante o transporte."}]},
{"id":"davidic-covenant","era_id":"juizes","order":83,"title":"Aliança davídica e promessa de uma dinastia","year":-995,"date_label":"Durante o reinado de Davi; data aproximada","precision":"approximate_disputed","description":"Por meio do profeta Natã, Davi recebe a promessa de uma casa/dinastia e de um reino estabelecido. O texto torna esse episódio central para a esperança real posterior e para as leituras messiânicas do cânon.","references":["2 Samuel 7; 1 Crônicas 17; Salmo 89; Salmo 132"],"ranges":[["2 Samuel",7,7],["1 Crônicas",17,17],["Salmos",89,89],["Salmos",132,132]],"sources":["2 Samuel 7; 1 Crônicas 17; Salmos 89 e 132."],"historical_figures":[{"name":"Davi","role":"Rei que recebe a promessa dinástica."},{"name":"Natã","role":"Profeta que transmite a palavra divina."}]},
{"id":"david-family-crisis","era_id":"juizes","order":84,"title":"Queda de Davi e crise dentro de sua casa","year":-990,"date_label":"Durante o reinado de Davi; data aproximada","precision":"approximate_disputed","description":"O relato de Bate-Seba e Urias é seguido pela confrontação de Natã e por conflitos na família real, incluindo Amnom, Absalão e a rebelião contra Davi. A narrativa não permite reduzir as consequências a uma única data ou a uma fórmula simplista de punição.","references":["2 Samuel 11–20; 1 Crônicas 20"],"ranges":[["2 Samuel",11,20],["1 Crônicas",20,20]],"sources":["2 Samuel 11–20; 1 Crônicas 20."],"historical_figures":[{"name":"Davi","role":"Rei de Israel."},{"name":"Bate-Seba","role":"Esposa de Urias e depois de Davi."},{"name":"Urias","role":"Soldado hitita morto após ordem de Davi."},{"name":"Natã","role":"Profeta que confronta Davi."},{"name":"Absalão","role":"Filho de Davi que lidera uma rebelião."}]},
{"id":"david-final-years","era_id":"juizes","order":85,"title":"Últimos anos de Davi e preparação para o templo","year":-975,"date_label":"Fim do reinado de Davi; c. 970 a.C. em cronologias aproximadas","precision":"approximate","description":"Os relatos finais de Samuel e Crônicas apresentam o censo, a crise associada à eira de Araúna, as preparações para a construção do templo e a organização da sucessão. Davi designa Salomão como sucessor, embora a transição ainda enfrente disputa na corte.","references":["2 Samuel 24; 1 Crônicas 21–29; 1 Reis 1"],"ranges":[["2 Samuel",24,24],["1 Crônicas",21,29],["1 Reis",1,1]],"sources":["2 Samuel 24; 1 Crônicas 21–29; 1 Reis 1; ESV Global Study Bible, Old Testament timeline."],"historical_figures":[{"name":"Davi","role":"Rei que prepara a sucessão e os materiais para o templo."},{"name":"Salomão","role":"Filho escolhido para suceder Davi."},{"name":"Adonias","role":"Filho de Davi que reivindica o trono."},{"name":"Natã","role":"Profeta que intervém na sucessão."}]},
{"id":"solomon-temple","era_id":"juizes","order":91,"title":"Salomão assume o trono e constrói o primeiro templo","year":-966,"date_label":"Construção iniciada c. 966/967 a.C.; ano calculado a partir de 1 Reis 6:1","precision":"approximate_disputed","description":"Salomão consolida o reino, organiza a administração e inicia a construção do templo no quarto ano de seu reinado. A dedicação do templo é narrada em 1 Reis 8 e 2 Crônicas 5–7.","references":["1 Reis 1–8; 2 Crônicas 1–7"],"ranges":[["1 Reis",1,8],["2 Crônicas",1,7]],"sources":["1 Reis 1–8; 2 Crônicas 1–7; ESV Global Study Bible, Old Testament timeline."],"historical_figures":[{"name":"Salomão","role":"Rei de Israel e construtor do primeiro templo."},{"name":"Hirão","role":"Rei de Tiro que coopera no fornecimento de materiais e artesãos."},{"name":"Natã","role":"Profeta mencionado na transição dinástica."}],"historical_context_note":"1 Reis 6:1 situa o início da construção no quarto ano de Salomão e no 480º ano após o êxodo. A data a.C. depende da cronologia adotada para o êxodo e para os reinados; 966/967 a.C. é uma reconstrução amplamente usada, não uma data escrita no versículo."},
{"id":"solomon-later-reign","era_id":"juizes","order":92,"title":"Sabedoria, prosperidade e relações internacionais de Salomão","year":-950,"date_label":"Durante o reinado de Salomão; c. 970–931 a.C.","precision":"approximate","description":"Os relatos destacam a sabedoria atribuída a Salomão, a visita da rainha de Sabá, projetos de construção, comércio e relações com reinos vizinhos. O retrato positivo é acompanhado por advertências sobre tributos, trabalho compulsório e concentração de riqueza.","references":["1 Reis 3–10; 2 Crônicas 1–9"],"ranges":[["1 Reis",3,10],["2 Crônicas",1,9]],"sources":["1 Reis 3–10; 2 Crônicas 1–9."],"historical_figures":[{"name":"Salomão","role":"Rei de Israel."},{"name":"Rainha de Sabá","role":"Soberana que visita Salomão."},{"name":"Hirão","role":"Rei de Tiro e parceiro comercial."}]},
{"id":"solomon-apostasy-division","era_id":"juizes","order":93,"title":"Desvio de Salomão e anúncio da ruptura do reino","year":-931,"date_label":"Fim do reinado de Salomão; c. 931/930 a.C.","precision":"approximate","description":"1 Reis 11 relata que alianças matrimoniais e a tolerância a cultos estrangeiros desviam Salomão. O texto anuncia adversários e, por meio de Aías, a perda de grande parte do reino pela casa de Davi. A divisão política propriamente dita ocorre depois da morte de Salomão e é narrada separadamente em 1 Reis 12.","references":["1 Reis 11; 2 Crônicas 9"],"ranges":[["1 Reis",11,11],["2 Crônicas",9,9]],"sources":["1 Reis 11–12; 2 Crônicas 9–10; ESV Global Study Bible, Old Testament timeline."],"historical_figures":[{"name":"Salomão","role":"Rei de Israel."},{"name":"Jeroboão filho de Nebate","role":"Adversário de Salomão e futuro rei do Norte."},{"name":"Roboão","role":"Filho e sucessor de Salomão."},{"name":"Aías de Siló","role":"Profeta que anuncia a divisão a Jeroboão."}]},
{"id":"saul","era_id":"juizes","order":70,"title":"Reinado de Saul","year":-1050,"date_label":"c. 1050–1010 a.C.","precision":"approximate","description":"A tradição bíblica apresenta Saul como primeiro rei de Israel; as datas são aproximadas.","references":["1 Samuel 8–31"],"ranges":[["1 Samuel",8,31]],"sources":["ESV Global Study Bible, Old Testament timeline."]},
{"id":"david","era_id":"juizes","order":80,"title":"Reinado de Davi","year":-1010,"date_label":"c. 1010–971 a.C.","precision":"approximate","description":"Davi estabelece Jerusalém como centro político e religioso, segundo a narrativa bíblica.","references":["2 Samuel","1 Crônicas 11–29"],"ranges":[["2 Samuel",1,24],["1 Crônicas",11,29]],"sources":["ESV Global Study Bible, Old Testament timeline."]},
{"id":"solomon","era_id":"juizes","order":90,"title":"Salomão e construção do primeiro templo","year":-971,"date_label":"c. 971–931 a.C.","precision":"approximate","description":"A narrativa bíblica associa Salomão à construção do templo em Jerusalém.","references":["1 Reis 1–11","2 Crônicas 1–9"],"ranges":[["1 Reis",1,11],["2 Crônicas",1,9]],"sources":["ESV Global Study Bible, Old Testament timeline."]},
{"id":"kingdom-split","era_id":"reinos","order":90,"title":"Divisão da monarquia: Israel e Judá","year":-931,"date_label":"c. 931/930 a.C.; cronologias variam um ano","precision":"approximate","description":"Após a morte de Salomão, a assembleia em Siquém termina com a ruptura política: as tribos do Norte rejeitam Roboão e reconhecem Jeroboão. O texto também apresenta a resposta de Roboão e a advertência de Semaías que impede uma guerra imediata entre os dois reinos. Este marcador trata da divisão em si; os acontecimentos posteriores são registrados separadamente.","references":["1 Reis 12:1–24","2 Crônicas 10–11:4"],"ranges":[["1 Reis",12,12],["2 Crônicas",10,11]],"historical_figures":[{"name":"Roboão","role":"Filho de Salomão e rei de Judá após a ruptura.","references":"1 Reis 12:1–24"},{"name":"Jeroboão I","role":"Líder das tribos do Norte e primeiro rei do reino de Israel.","references":"1 Reis 12:20"},{"name":"Semaías","role":"Profeta que transmite a ordem de não guerrear contra os irmãos israelitas.","references":"1 Reis 12:21–24; 2 Crônicas 11:2–4"}],"historical_context_note":"A data de 931/930 a.C. é uma reconstrução baseada nos sincronismos dos reinados, não uma data explicitada em 1 Reis 12. A divisão política não deve ser confundida com o início de todas as tensões religiosas, que se desenvolvem nos episódios seguintes.","sources":["1 Reis 12:1–24; 2 Crônicas 10–11:4; Society of Biblical Literature, Introduction to the Hebrew Bible, Modern Chronology."]},
{"id":"shishak-campaign","era_id":"reinos","order":91,"title":"Campanha de Shoshenq I (Shishak) contra Judá","year":-925,"date_label":"c. 925 a.C.; associação cronológica aproximada","precision":"approximate_disputed","description":"1 Reis relata que Shishak, rei do Egito, atacou Jerusalém no quinto ano de Roboão e levou tesouros do templo e do palácio. Em Karnak, uma lista monumental de topônimos registra uma campanha de Shoshenq I na região. A identificação de Shishak com Shoshenq I é amplamente adotada, mas a lista egípcia não descreve a rota até Jerusalém nem confirma cada detalhe do relato bíblico.","references":["1 Reis 14:25–28","2 Crônicas 12:1–12"],"ranges":[["1 Reis",14,14],["2 Crônicas",12,12]],"historical_figures":[{"name":"Roboão","role":"Rei de Judá durante a campanha descrita em Reis e Crônicas."},{"name":"Shoshenq I (Shishak)","role":"Faraó associado à campanha egípcia registrada em Karnak."}],"historical_context_note":"A data aproximada de 925 a.C. é usada como sincronismo importante em muitas reconstruções da Idade do Ferro. A lista de Karnak e os textos bíblicos têm escopos diferentes; não se deve desenhar uma rota militar precisa a partir deles.","sources":["1 Reis 14:25–28; 2 Crônicas 12:1–12; Hendrik J. Bruins, Johannes van der Plicht e Amihai Mazar, “14C dates from Tel Rehov: Iron-Age chronology, pharaohs, and Hebrew kings”, Science 300 (2003); Kevin A. Wilson, The Campaign of Pharaoh Shoshenq I into Palestine (2005)."]},
{"id":"omri-samaria","era_id":"reinos","order":92,"title":"Onri consolida a dinastia e estabelece Samaria","year":-880,"date_label":"Século IX a.C.; data aproximada","precision":"approximate_disputed","description":"Onri vence a disputa pelo trono do Norte, compra o monte de Samaria e estabelece ali a capital do reino. A estela de Mesa, rei de Moabe, menciona Onri e a dominação israelita sobre territórios moabitas, oferecendo uma fonte extrabíblica importante para o contexto da dinastia.","references":["1 Reis 16:21–28"],"ranges":[["1 Reis",16,16]],"historical_figures":[{"name":"Onri","role":"Rei de Israel que estabelece Samaria como capital."},{"name":"Tibni","role":"Rival de Onri na disputa pelo trono, mencionado em 1 Reis 16:21–22."}],"historical_context_note":"A estela de Mesa é uma inscrição real moabita, escrita da perspectiva de Mesa. Ela confirma que Onri era lembrado como rei de Israel e descreve conflitos e domínio territorial, mas sua retórica não deve ser lida como relato neutro de todos os acontecimentos.","sources":["1 Reis 16:21–28; André Lemaire, “Israel and Judah: (c.931–587 bce)”, The Oxford History of the Holy Land (2023); Cambridge, Against Moab, capítulo “King Mesha’s Vision of Moab”."]},
{"id":"elijah-carmel","era_id":"reinos","order":94,"title":"Elias confronta os profetas de Baal no monte Carmelo","year":-860,"date_label":"Durante o reinado de Acabe; data exata desconhecida","precision":"approximate_disputed","description":"No contexto da seca e da política religiosa de Acabe e Jezabel, Elias convoca o povo ao Carmelo e confronta os profetas de Baal. O relato termina com a chuva e a fuga de Elias diante da ameaça de Jezabel. O episódio é uma narrativa teológica sobre fidelidade a YHWH, não apenas uma disputa entre líderes religiosos.","references":["1 Reis 17–19"],"ranges":[["1 Reis",17,19]],"historical_figures":[{"name":"Elias","role":"Profeta que confronta o culto a Baal."},{"name":"Acabe","role":"Rei de Israel durante o episódio."},{"name":"Jezabel","role":"Rainha associada à promoção do culto a Baal no relato."}],"historical_context_note":"A narrativa não fornece um ano para o confronto. Sua posição no século IX a.C. decorre do reinado de Acabe e das reconstruções cronológicas dos reis do Norte.","sources":["1 Reis 17–19; Society of Biblical Literature, The Kingdoms of Israel and Judah in the Eighth and Seventh Centuries B.C.E. (Antoon Schoors)."]},
{"id":"naboth-vineyard","era_id":"reinos","order":95,"title":"A vinha de Nabote e o confronto de Elias com Acabe","year":-855,"date_label":"Durante o reinado de Acabe; data aproximada","precision":"approximate_disputed","description":"Acabe deseja a vinha de Nabote; Jezabel organiza uma acusação falsa que leva à execução de Nabote e à apropriação da propriedade. Elias confronta o rei e anuncia juízo sobre sua casa. O texto denuncia abuso de poder, manipulação judicial e violência contra a herança familiar.","references":["1 Reis 21"],"ranges":[["1 Reis",21,21]],"historical_figures":[{"name":"Nabote","role":"Proprietário de Jezreel que se recusa a entregar a vinha herdada."},{"name":"Acabe","role":"Rei que deseja a propriedade e responde à trama de Jezabel."},{"name":"Jezabel","role":"Organiza a falsa acusação contra Nabote."},{"name":"Elias","role":"Profeta que confronta Acabe."}],"historical_context_note":"O capítulo não informa a data do episódio. A posição é aproximada dentro do reinado de Acabe; não representa um ano calculado a partir do texto.","sources":["1 Reis 21; André Lemaire, “Israel and Judah: (c.931–587 bce)”, The Oxford History of the Holy Land (2023)."]},
{"id":"ahab-death-ramoth","era_id":"reinos","order":96,"title":"Morte de Acabe na batalha de Ramote-Gileade","year":-853,"date_label":"c. 853 a.C.; sincronismo aproximado","precision":"approximate","description":"Acabe e Jeosafá participam de uma campanha para recuperar Ramote-Gileade. Micaías, filho de Inlá, adverte contra a confiança nos profetas da corte. Acabe é mortalmente ferido; o episódio encerra seu reinado e prepara a sucessão de Acazias e Jorão no Norte.","references":["1 Reis 22:1–40","2 Crônicas 18"],"ranges":[["1 Reis",22,22],["2 Crônicas",18,18]],"historical_figures":[{"name":"Acabe","role":"Rei de Israel morto após a batalha."},{"name":"Jeosafá","role":"Rei de Judá aliado de Acabe na campanha."},{"name":"Micaías, filho de Inlá","role":"Profeta que anuncia a derrota e a morte do rei."}],"historical_context_note":"A batalha de Qarqar, em 853 a.C., é um marco assírio usado para ancorar a cronologia do período de Acabe. A identificação da campanha bíblica de Ramote-Gileade com esse mesmo ano é uma reconstrução cronológica, não uma data fornecida em 1 Reis 22.","sources":["1 Reis 22:1–40; 2 Crônicas 18; Society of Biblical Literature, The Kingdoms of Israel and Judah in the Eighth and Seventh Centuries B.C.E.; André Lemaire, “Israel and Judah: (c.931–587 bce)”, The Oxford History of the Holy Land (2023)."]},
{"id":"moab-revolt-mesha","era_id":"reinos","order":97,"title":"Mesa de Moabe se revolta contra Israel","year":-850,"date_label":"Após a morte de Acabe; século IX a.C.","precision":"approximate_disputed","description":"2 Reis relata que Mesa, rei de Moabe, deixa de pagar tributo após a morte de Acabe. Jorão de Israel organiza uma campanha com Jeosafá de Judá e o rei de Edom. A estela de Mesa apresenta a perspectiva moabita sobre a dominação israelita e as campanhas de reconquista; os relatos não coincidem em todos os detalhes e a relação exata entre as campanhas é debatida.","references":["2 Reis 1:1; 3:4–27"],"ranges":[["2 Reis",1,1],["2 Reis",3,3]],"historical_figures":[{"name":"Mesa","role":"Rei de Moabe que rompe o pagamento de tributo e registra suas campanhas em uma estela."},{"name":"Jorão","role":"Rei de Israel durante a campanha narrada em 2 Reis 3."},{"name":"Jeosafá","role":"Rei de Judá que participa da campanha."},{"name":"Rei de Edom","role":"Aliado dos reis de Israel e Judá na expedição."}],"historical_context_note":"A estela de Mesa é fonte independente para o conflito entre Moabe e Israel, mas é uma inscrição real de caráter comemorativo. A cronologia e a correspondência entre as campanhas descritas na estela e 2 Reis 3 permanecem discutidas; não se deve forçar uma harmonização completa.","sources":["2 Reis 1:1; 3:4–27; Estela de Mesa (KAI 181); Cambridge, Against Moab, capítulo “King Mesha’s Vision of Moab”; “The Mesha Inscription and Relations with Moab and Edom”."]},
{"id":"jehu-coup","era_id":"reinos","order":98,"title":"Jeú derruba a casa de Acabe e assume o trono de Israel","year":-841,"date_label":"c. 841 a.C.; data aproximada","precision":"approximate","description":"Jeú é ungido por um discípulo de Eliseu e lidera uma revolta que mata Jorão de Israel, Acazias de Judá e Jezabel. A dinastia de Onri termina; Jeú inicia uma nova dinastia no reino do Norte. O relato também descreve a eliminação dos descendentes de Acabe e a destruição do centro de culto a Baal em Samaria.","references":["2 Reis 9–10"],"ranges":[["2 Reis",9,10]],"historical_figures":[{"name":"Jeú","role":"Comandante que lidera o golpe e se torna rei de Israel."},{"name":"Jorão","role":"Rei de Israel, filho de Acabe, morto por Jeú."},{"name":"Acazias","role":"Rei de Judá morto durante a revolta."},{"name":"Jezabel","role":"Rainha morta durante o golpe."},{"name":"Eliseu","role":"Profeta cuja comunidade envia o mensageiro para ungir Jeú."}],"historical_context_note":"A data de c. 841 a.C. é ancorada na cronologia assíria e nas referências ao tributo de Jeú a Salmaneser III. A inscrição do Obelisco Negro representa Jeú submetendo-se ao rei assírio; isso oferece um marco externo, embora não confirme todos os detalhes narrados em 2 Reis 9–10.","sources":["2 Reis 9–10; Obelisco Negro de Salmaneser III; André Lemaire, “Israel and Judah: (c.931–587 bce)”, The Oxford History of the Holy Land (2023)."]},
{"id":"athaliah-joash","era_id":"reinos","order":99,"title":"Atalia assume o trono; Joás é preservado e coroado","year":-835,"date_label":"c. 841–835 a.C.; sequência aproximada","precision":"approximate_disputed","description":"Após a morte de Acazias, Atalia elimina parte da descendência real e assume o poder em Judá. Jeoseba esconde Joás, que permanece protegido no templo. Anos depois, o sacerdote Joiada organiza sua coroação e a queda de Atalia, restaurando a linhagem davídica no trono.","references":["2 Reis 11","2 Crônicas 22:10–23:21"],"ranges":[["2 Reis",11,11],["2 Crônicas",22,23]],"historical_figures":[{"name":"Atalia","role":"Rainha que assume o governo de Judá após a morte de Acazias."},{"name":"Joás","role":"Herdeiro davídico preservado e coroado rei ainda criança."},{"name":"Jeoseba","role":"Mulher que esconde e protege Joás."},{"name":"Joiada","role":"Sacerdote que organiza a coroação e a queda de Atalia."}],"historical_context_note":"A sequência de 2 Reis 11 e 2 Crônicas 22–23 é clara; as datas a.C. e a duração exata do governo de Atalia dependem da harmonização das cronologias dos reis. O texto apresenta uma crise dinástica específica em Judá, não uma segunda linhagem permanente de reis.","sources":["2 Reis 11; 2 Crônicas 22:10–23:21; Society of Biblical Literature, The Kingdoms of Israel and Judah in the Eighth and Seventh Centuries B.C.E."]},
{"id":"jonah-jeroboam-ii","era_id":"reinos","order":105,"title":"Missão de Jonas a Nínive — contexto do reinado de Jeroboão II","year":-780,"date_label":"Século VIII a.C.; atividade de Jonas associada ao reinado de Jeroboão II (c. 793–753 a.C.)","precision":"approximate_disputed","description":"2 Reis identifica Jonas, filho de Amitai, como profeta durante o reinado de Jeroboão II e o associa à restauração das fronteiras de Israel. O livro de Jonas narra sua missão a Nínive, mas não informa o nome do rei contemporâneo nem a data da missão. Relacioná-la ao período de Jeroboão II é uma associação contextual plausível, não uma data explícita do próprio livro.","references":["2 Reis 14:23–29","Jonas 1–4"],"ranges":[["2 Reis",14,14],["Jonas",1,4],["Amós",1,1],["Oseias",1,1]],"historical_figures":[{"name":"Jeroboão II","role":"Rei de Israel","references":"2 Reis 14:23–29"},{"name":"Uzias (Azarias)","role":"Rei de Judá contemporâneo na referência cronológica de Amós","references":"Amós 1:1; 2 Reis 15:1–7"},{"name":"Jonas, filho de Amitai","role":"Profeta de Gate-Hefer, mencionado durante o reinado de Jeroboão II","references":"2 Reis 14:25; Jonas 1:1"},{"name":"Amós","role":"Profeta cujo ministério é situado nos dias de Uzias e Jeroboão II","references":"Amós 1:1"},{"name":"Oseias","role":"Profeta cujo cabeçalho situa seu ministério, entre outros reis, nos dias de Jeroboão II","references":"Oseias 1:1"}],"historical_context_note":"A associação de Jonas a Jeroboão II vem de 2 Reis 14:25. Amós 1:1 e Oseias 1:1 ajudam a reconstruir o ambiente profético do período. Esses textos não provam que todos os ministérios ou episódios ocorreram simultaneamente, nem datam explicitamente a missão a Nínive.","sources":["2 Reis 14:23–29; Amós 1:1; Oseias 1:1; 2 Reis 15:1–7."]},
{"id":"omri-ahab-elijah","era_id":"reinos","order":93,"title":"Dinastia de Onri e contexto dos ministérios de Elias e Eliseu","year":-860,"date_label":"Século IX a.C.; reinados e ministérios com sobreposições parciais","precision":"approximate_disputed","description":"Este marcador resume a consolidação da dinastia do Norte e o contexto mais amplo dos ministérios de Elias e Eliseu. Os episódios específicos — como o confronto no Carmelo, a vinha de Nabote, a morte de Acabe e a revolta de Jeú — aparecem em marcadores próprios. A presença de Jeosafá em parte dos relatos não significa que todos os personagens atuaram juntos durante todo o período.","references":["1 Reis 16:21–34","2 Reis 2–8:15","2 Crônicas 20"],"ranges":[["1 Reis",16,16],["2 Reis",2,8],["2 Crônicas",20,20]],"historical_figures":[{"name":"Onri","role":"Rei de Israel e fundador da dinastia associada a Samaria","references":"1 Reis 16:21–28"},{"name":"Acabe","role":"Rei de Israel durante parte central do ciclo de Elias","references":"1 Reis 16:29–22:40"},{"name":"Jeosafá","role":"Rei de Judá; aparece em episódios diplomáticos e militares com Acabe e seus sucessores","references":"1 Reis 22; 2 Crônicas 18–20"},{"name":"Elias","role":"Profeta atuante nos reinados de Acabe e Acazias","references":"1 Reis 17–19; 21; 2 Reis 1"},{"name":"Eliseu","role":"Profeta chamado no ciclo de Elias e ativo em reinados posteriores do Norte","references":"1 Reis 19:19–21; 2 Reis 2–8"},{"name":"Micaías, filho de Inlá","role":"Profeta consultado no episódio da campanha de Acabe e Jeosafá","references":"1 Reis 22; 2 Crônicas 18"}],"historical_context_note":"As narrativas situam Elias e Eliseu em uma sequência que atravessa mais de um reinado. A inclusão de Jeosafá e Micaías decorre dos episódios de 1 Reis 22 e 2 Crônicas 18–20; não significa que todos os ministérios tenham a mesma duração ou coincidam integralmente.","sources":["1 Reis 16–22; 2 Reis 1–8; 2 Crônicas 18–20."]},
{"id":"ahaz-isaiah-crisis","era_id":"reinos","order":109,"title":"Acaz, Isaías e a crise siro-efraimita","year":-735,"date_label":"c. 735–732 a.C.; cronologia aproximada da crise","precision":"approximate_disputed","description":"Durante o reinado de Acaz, Judá enfrenta a pressão de Israel (Efraim) e Arã. Isaías 7–8 interpreta teologicamente a crise e menciona o contexto da ameaça contra Jerusalém. 2 Reis e 2 Crônicas narram a política de Acaz e a intervenção assíria. O cabeçalho de Miqueias também inclui o reinado de Acaz entre os períodos de seu ministério, sem datar cada oráculo.","references":["2 Reis 16","2 Crônicas 28","Isaías 7–8","Miqueias 1:1","Oseias 1:1"],"ranges":[["2 Reis",16,16],["2 Crônicas",28,28],["Isaías",7,8],["Miqueias",1,1],["Oseias",1,1]],"historical_figures":[{"name":"Acaz","role":"Rei de Judá durante a crise siro-efraimita","references":"2 Reis 16; 2 Crônicas 28"},{"name":"Peca","role":"Rei de Israel (Efraim), aliado de Rezim contra Judá","references":"2 Reis 16:5; Isaías 7:1"},{"name":"Rezim","role":"Rei de Arã-Damasco, aliado de Peca contra Judá","references":"2 Reis 16:5; Isaías 7:1"},{"name":"Isaías","role":"Profeta que confronta Acaz durante a crise","references":"Isaías 7–8"},{"name":"Miqueias","role":"Profeta cujo cabeçalho inclui o reinado de Acaz","references":"Miqueias 1:1"},{"name":"Tiglate-Pileser III","role":"Rei assírio cuja intervenção é solicitada por Acaz","references":"2 Reis 16:7–9; 2 Crônicas 28:16–21"}],"historical_context_note":"Isaías 7–8 está diretamente ligado à crise narrada no período de Acaz. Miqueias 1:1 e Oseias 1:1 são cabeçalhos amplos de ministério; não devem ser usados para atribuir automaticamente todos os oráculos desses livros a esse episódio.","sources":["2 Reis 16; 2 Crônicas 28; Isaías 7–8; Miqueias 1:1; Oseias 1:1."]},
{"id":"hezekiah-isaiah-micah","era_id":"reinos","order":114,"title":"Reformas de Ezequias e contexto dos ministérios proféticos em Judá","year":-700,"date_label":"Final do século VIII e início do século VII a.C.; reinado de Ezequias geralmente situado c. 715–686 a.C.","precision":"approximate_disputed","description":"Reis e Crônicas apresentam as reformas religiosas de Ezequias, a reorganização do culto e a preparação de Judá diante da pressão assíria. Os cabeçalhos de Isaías, Miqueias e Oseias situam seus ministérios em períodos que incluem Ezequias, mas isso não significa que cada mensagem desses livros tenha sido proferida durante seu reinado, nem datam individualmente cada oráculo. A campanha de Senaqueribe em 701 a.C. aparece em marcador próprio.","references":["2 Reis 18:1–12; 20","2 Crônicas 29–31","Isaías 1:1","Miqueias 1:1","Oseias 1:1"],"ranges":[["2 Reis",18,18],["2 Reis",20,20],["2 Crônicas",29,31],["Isaías",1,1],["Miqueias",1,1],["Oseias",1,1]],"historical_figures":[{"name":"Ezequias","role":"Rei de Judá associado às reformas religiosas e à reorganização do culto","references":"2 Reis 18:1–12; 20; 2 Crônicas 29–31"},{"name":"Isaías","role":"Profeta cujo cabeçalho situa seu ministério nos dias de Uzias, Jotão, Acaz e Ezequias","references":"Isaías 1:1"},{"name":"Miqueias","role":"Profeta cujo cabeçalho situa seu ministério nos dias de Jotão, Acaz e Ezequias","references":"Miqueias 1:1"},{"name":"Oseias","role":"Profeta cujo cabeçalho inclui Ezequias entre os reis de Judá contemporâneos ao seu ministério","references":"Oseias 1:1"}],"historical_context_note":"Os cabeçalhos proféticos oferecem referências cronológicas importantes, mas não delimitam com precisão a duração de cada ministério nem datam individualmente todas as mensagens. A campanha de Senaqueribe é um episódio específico dentro do reinado, não a totalidade do período.","sources":["2 Reis 18–20; 2 Crônicas 29–32; Isaías 1:1; 36–39; Miqueias 1:1; Oseias 1:1."]},
{"id":"josiah-jeremiah-zephaniah","era_id":"reinos","order":119,"title":"Reformas de Josias e início do ministério de Jeremias","year":-620,"date_label":"Final do século VII a.C.; reinado de Josias c. 640–609 a.C.","precision":"approximate_disputed","description":"Reis e Crônicas narram as reformas de Josias. Jeremias informa que recebeu seu chamado no décimo terceiro ano do rei; o cabeçalho de Sofonias situa sua atividade nos dias de Josias. Essas referências conectam os profetas ao período, mas não estabelecem que seus ministérios tenham coincidido integralmente.","references":["2 Reis 22–23","2 Crônicas 34–35","Jeremias 1:1–3","Sofonias 1:1"],"ranges":[["2 Reis",22,23],["2 Crônicas",34,35],["Jeremias",1,1],["Sofonias",1,1]],"historical_figures":[{"name":"Josias","role":"Rei de Judá associado às reformas religiosas narradas em Reis e Crônicas","references":"2 Reis 22–23; 2 Crônicas 34–35"},{"name":"Jeremias","role":"Profeta cujo chamado é situado no décimo terceiro ano de Josias","references":"Jeremias 1:1–3"},{"name":"Sofonias","role":"Profeta cujo cabeçalho situa sua atividade durante o reinado de Josias","references":"Sofonias 1:1"},{"name":"Hulda","role":"Profetisa consultada durante as reformas de Josias","references":"2 Reis 22:14–20; 2 Crônicas 34:22–28"},{"name":"Neco II","role":"Faraó do Egito envolvido no episódio final do reinado de Josias","references":"2 Reis 23:29–30; 2 Crônicas 35:20–24"}],"historical_context_note":"Jeremias 1:2 fornece uma referência explícita ao décimo terceiro ano de Josias. Sofonias 1:1 o situa no mesmo reinado, sem fornecer o ano exato. A datação de partes de Jeremias e a extensão do ministério de Sofonias são questões discutidas.","sources":["2 Reis 22–23; 2 Crônicas 34–35; Jeremias 1:1–3; Sofonias 1:1."]},
{"id":"ezekiel-first-vision","era_id":"reinos","order":126,"title":"Ezequiel inicia suas visões entre os deportados","year":-593,"date_label":"c. 593 a.C.; quinto ano do exílio de Joaquim","precision":"well_attested","description":"Ezequiel situa sua primeira visão no quinto ano do exílio do rei Joaquim, junto ao rio Quebar, na Babilônia. O marcador registra o início do ministério profético conforme a data interna do livro; não representa a data de composição de todo o livro nem o começo de todo o exílio.","references":["Ezequiel 1:1–3"],"ranges":[["Ezequiel",1,1]],"historical_figures":[{"name":"Ezequiel","role":"Profeta entre os deportados, cuja primeira visão é datada no quinto ano do exílio do rei Joaquim."},{"name":"Joaquim (Jeconias)","role":"Rei de Judá deportado em 597 a.C.; seu exílio serve como referência cronológica para a visão de Ezequiel."}],"historical_context_note":"Ezequiel 1:2 relaciona a data ao quinto ano do exílio do rei Joaquim. A cronologia é uma referência interna do livro; as discussões sobre a data de composição e a organização literária de Ezequiel são questões distintas.","sources":["Ezequiel 1:1–3; Martti Nissinen, “Assyrian and Babylonian Sources”, Oxford Handbook of the Historical Books of the Hebrew Bible."]},
{"id":"darius-haggai-zechariah","era_id":"persa","order":135,"title":"Ageu e Zacarias impulsionam a retomada da reconstrução","year":-520,"date_label":"520–518 a.C.; mensagens datadas no reinado de Dario I","precision":"approximate","description":"As mensagens de Ageu e Zacarias são datadas nos anos de Dario I e incentivam Zorobabel e Josué a retomar a obra. Esdras 5:1–2 relaciona os profetas à retomada da construção. A conclusão do templo é registrada separadamente em Esdras 6:15.","references":["Ageu 1:1; 2:1, 10, 20","Zacarias 1:1, 7; 7:1","Esdras 5:1–2"],"ranges":[["Ageu",1,2],["Zacarias",1,8],["Esdras",5,5]],"historical_figures":[{"name":"Dario I","role":"Rei persa cujo segundo ano é indicado nos cabeçalhos de Ageu e Zacarias","references":"Ageu 1:1; Zacarias 1:1; 7:1"},{"name":"Zorobabel","role":"Governador de Judá envolvido na reconstrução do templo","references":"Ageu 1:1, 12–14; Esdras 5:2"},{"name":"Josué, filho de Jeozadaque","role":"Sumo sacerdote associado à reconstrução do templo","references":"Ageu 1:1, 12–14; Zacarias 3; Esdras 5:2"},{"name":"Ageu","role":"Profeta cujas mensagens são datadas no segundo ano de Dario I","references":"Ageu 1:1; 2:1, 10, 20"},{"name":"Zacarias","role":"Profeta cujo cabeçalho também situa suas mensagens no reinado de Dario I","references":"Zacarias 1:1, 7; 7:1"}],"historical_context_note":"Ageu e Zacarias fornecem datas internas explícitas no reinado de Dario I. O evento se refere à reconstrução do templo, não à data de composição final de todos os livros envolvidos.","sources":["Ageu 1–2; Zacarias 1–8; Esdras 4:24; 5–6."]},
{"id":"menahem-assyrian-tribute","era_id":"reinos","order":107,"title":"Menaém paga tributo a Tiglate-Pileser III","year":-738,"date_label":"c. 743–738 a.C.; data exata debatida","precision":"approximate_disputed","description":"Diante da pressão assíria, Menaém reúne prata dos homens ricos de Israel e paga tributo a Pul, rei da Assíria. Fontes assírias também registram tributo de um governante de Samaria, geralmente identificado com Menaém. A data precisa e a relação entre as listas de tributo e as campanhas assírias são discutidas.","references":["2 Reis 15:17–22","1 Crônicas 5:26"],"ranges":[["2 Reis",15,15],["1 Crônicas",5,5]],"historical_figures":[{"name":"Menaém","role":"Rei de Israel que paga tributo para fortalecer sua posição."},{"name":"Tiglate-Pileser III (Pul)","role":"Rei da Assíria que expande o domínio assírio no Levante."}],"historical_context_note":"A Cambridge Ancient History observa que a data do tributo é incerta; propostas situam o pagamento entre 743 e 738 a.C. Não se deve apresentar um desses anos como informação explícita de 2 Reis.","sources":["2 Reis 15:17–22; 1 Crônicas 5:26; T. C. Mitchell, “Israel and Judah from the Coming of Assyrian Domination until the Fall of Samaria”, The Cambridge Ancient History III.2."]},
{"id":"tiglath-pileser-annexations","era_id":"reinos","order":110,"title":"Tiglate-Pileser III conquista territórios do Norte e deporta populações","year":-732,"date_label":"734–732 a.C.; campanhas assírias no Levante","precision":"approximate","description":"As campanhas de Tiglate-Pileser III atingem cidades e territórios de Israel, especialmente regiões do Norte e da Transjordânia. 2 Reis registra a perda de territórios e a deportação de habitantes; 1 Crônicas também associa deportações de tribos transjordanianas à ação dos reis assírios. A expansão assíria reduz a autonomia do reino do Norte, que permanece por mais alguns anos sob reis vassalos.","references":["2 Reis 15:29; 16:5–9","1 Crônicas 5:6, 26","Isaías 7–8"],"ranges":[["2 Reis",15,16],["1 Crônicas",5,5],["Isaías",7,8]],"historical_figures":[{"name":"Tiglate-Pileser III","role":"Rei assírio responsável pela expansão e reorganização imperial."},{"name":"Peca","role":"Rei de Israel durante parte da crise e das perdas territoriais."},{"name":"Acaz","role":"Rei de Judá que busca apoio assírio contra Israel e Arã."}],"historical_context_note":"A datação das campanhas e a sequência dos reinados de Peca e Menaém variam entre reconstruções. O marcador resume a expansão assíria sem atribuir todos os versículos a uma única campanha.","sources":["2 Reis 15:29; 16:5–9; 1 Crônicas 5:6, 26; T. C. Mitchell, The Cambridge Ancient History III.2, capítulo 29."]},
{"id":"sennacherib-701","era_id":"reinos","order":115,"title":"Senaqueribe invade Judá e cerca as cidades fortificadas","year":-701,"date_label":"701 a.C.; campanha assíria bem ancorada em fontes externas","precision":"well_attested","description":"No reinado de Ezequias, Senaqueribe conduz uma campanha contra Judá, conquista Laquis e pressiona Jerusalém. Reis, Crônicas e Isaías apresentam relatos relacionados, com ênfases próprias. Os anais assírios e os relevos de Laquis oferecem testemunhos externos da campanha; a narrativa bíblica destaca o cerco psicológico e a libertação de Jerusalém.","references":["2 Reis 18:13–19:37; 20:6","2 Crônicas 32:1–23","Isaías 36–37"],"ranges":[["2 Reis",18,19],["2 Crônicas",32,32],["Isaías",36,37]],"historical_figures":[{"name":"Senaqueribe","role":"Rei da Assíria que lidera a campanha de 701 a.C."},{"name":"Ezequias","role":"Rei de Judá durante a invasão."},{"name":"Isaías","role":"Profeta que transmite a palavra divina durante a crise."},{"name":"Rabsaqué","role":"Alto oficial assírio que fala diante de Jerusalém."}],"historical_context_note":"A campanha de 701 a.C. é atestada nos anais assírios e nos relevos que representam a conquista de Laquis. A inscrição assíria apresenta a submissão de Ezequias e o pagamento de tributo; o texto bíblico enfatiza que Jerusalém não foi tomada. As fontes devem ser comparadas sem apagar suas diferentes perspectivas e propósitos.","sources":["2 Reis 18:13–19:37; 2 Crônicas 32:1–23; Isaías 36–37; Dan’el Kahn, Sennacherib’s Campaign Against Judah: A Source Analysis of Isaiah 36–37 (2020); David Ussishkin, “The Lachish Reliefs”."]},
{"id":"carchemish-605","era_id":"reinos","order":122,"title":"Batalha de Carquemis e ascensão da Babilônia","year":-605,"date_label":"605 a.C.; marco da transição do domínio assírio-egípcio para o babilônico","precision":"well_attested","description":"As forças babilônicas de Nabucodonosor derrotam o exército egípcio em Carquemis, consolidando o domínio da Babilônia sobre a região. Jeremias situa uma profecia contra o Egito nesse contexto; 2 Reis descreve a mudança de dependência política de Jeoaquim, e Daniel abre sua narrativa com a chegada de Nabucodonosor a Jerusalém, embora a relação exata entre as referências cronológicas de Daniel 1:1 e Jeremias 25:1 seja debatida.","references":["Jeremias 46:2","2 Reis 24:1","Daniel 1:1–2"],"ranges":[["Jeremias",46,46],["2 Reis",24,24],["Daniel",1,1]],"historical_figures":[{"name":"Nabucodonosor II","role":"Príncipe herdeiro e comandante babilônico na batalha; depois rei da Babilônia."},{"name":"Neco II","role":"Faraó do Egito derrotado na campanha."},{"name":"Jeoaquim","role":"Rei de Judá durante a mudança da hegemonia regional."},{"name":"Jeremias","role":"Profeta que situa um oráculo contra o Egito no ano da batalha."}],"historical_context_note":"A batalha é datada em 605 a.C. por cronologias babilônicas e egípcias. Daniel 1:1 apresenta um sincronismo que é debatido em relação a Jeremias 25:1; não se deve harmonizar a diferença sem explicitar as propostas interpretativas.","sources":["Jeremias 46:2; 2 Reis 24:1; Daniel 1:1–2; Society of Biblical Literature, Introduction to the Hebrew Bible, Modern Chronology."]},
{"id":"hosea-northern-kingdom","era_id":"reinos","order":108,"title":"Ministério de Oseias e últimas décadas do reino do Norte","year":-735,"date_label":"Aproximadamente c. 750–722 a.C.; datas e sincronismos discutidos","precision":"approximate_disputed","description":"O cabeçalho de Oseias situa seu ministério durante os reinados de Uzias, Jotão, Acaz e Ezequias em Judá e de Jeroboão II em Israel. O livro acompanha a infidelidade do reino do Norte e anuncia seu juízo. A queda de Samaria em 722/721 a.C. é o desfecho histórico do reino, mas não se deve tratar cada oráculo como se tivesse sido pronunciado imediatamente antes da queda.","references":["Oseias 1:1; 1–14","2 Reis 14:23–17:6","2 Crônicas 26–28","Amós 1:1"],"ranges":[["Oseias",1,14],["2 Reis",14,17],["2 Crônicas",26,28],["Amós",1,1]],"historical_figures":[{"name":"Jeroboão II","role":"Rei de Israel mencionado no cabeçalho de Oseias","references":"Oseias 1:1; 2 Reis 14:23–29"},{"name":"Uzias (Azarias)","role":"Rei de Judá mencionado no cabeçalho de Oseias","references":"Oseias 1:1; 2 Reis 15:1–7; 2 Crônicas 26"},{"name":"Jotão","role":"Rei de Judá mencionado no cabeçalho de Oseias","references":"Oseias 1:1; 2 Reis 15:32–38; 2 Crônicas 27"},{"name":"Acaz","role":"Rei de Judá mencionado no cabeçalho de Oseias","references":"Oseias 1:1; 2 Reis 16; 2 Crônicas 28"},{"name":"Ezequias","role":"Rei de Judá mencionado no cabeçalho de Oseias","references":"Oseias 1:1; 2 Reis 18–20"},{"name":"Oseias","role":"Profeta cujo livro situa seu ministério ao longo de vários reinados","references":"Oseias 1:1"},{"name":"Amós","role":"Profeta cujo cabeçalho o situa nos dias de Uzias e Jeroboão II","references":"Amós 1:1"}],"historical_context_note":"O cabeçalho de Oseias é uma moldura cronológica ampla, não uma data individual para cada capítulo. As listas de reis e a sequência dos últimos governantes do Norte têm problemas de corregências e sincronismos; por isso, o período é apresentado como aproximação.","sources":["Oseias 1:1; 2 Reis 14–17; 2 Crônicas 26–28; Amós 1:1."]},
{"id":"samaria","era_id":"reinos","order":112,"title":"Queda de Samaria","year":-722,"date_label":"722/721 a.C.","precision":"well_attested","description":"A Assíria conquista Samaria; o reino do Norte deixa de existir como monarquia independente.","references":["2 Reis 17","Isaías 7–10","Oséias"],"ranges":[["2 Reis",17,17]],"sources":["Society of Biblical Literature, Introduction to the Hebrew Bible, Modern Chronology."]},
{"id":"jerusalem-597","era_id":"reinos","order":125,"title":"Deportação de 597 a.C.","year":-597,"date_label":"597 a.C.","precision":"well_attested","description":"Jerusalém é capturada e parte da elite de Judá é deportada para a Babilônia; episódio ligado ao contexto de Ezequiel.","references":["2 Reis 24:10–17","Ezequiel 1:1–3"],"ranges":[["2 Reis",24,24],["Ezequiel",1,1]],"sources":["Society of Biblical Literature, Introduction to the Hebrew Bible, Modern Chronology."]},
{"id":"josiah-death-megiddo","era_id":"reinos","order":120,"title":"Josias morre na batalha de Megido","year":-609,"date_label":"609 a.C.; datação amplamente adotada","precision":"well_attested","description":"Josias enfrenta o faraó Neco II em Megido e morre. Reis registra sua morte e o transporte de seu corpo a Jerusalém; Crônicas oferece uma narrativa mais extensa da campanha. O acontecimento encerra o longo reinado de Josias e abre uma crise sucessória em Judá.","references":["2 Reis 23:29–30","2 Crônicas 35:20–27"],"ranges":[["2 Reis",23,23],["2 Crônicas",35,35]],"historical_figures":[{"name":"Josias","role":"Rei de Judá morto no confronto em Megido."},{"name":"Neco II","role":"Faraó do Egito cuja campanha ao norte é interrompida pelo confronto com Josias."}],"historical_context_note":"A data de 609 a.C. é a posição predominante na bibliografia; há propostas minoritárias de revisão cronológica. O texto bíblico não fornece o ano em calendário moderno, que é reconstruído a partir de sincronismos e fontes egípcias e babilônicas.","sources":["2 Reis 23:29–30; 2 Crônicas 35:20–27; Marvin A. Sweeney, Oxford Bibliographies: Jeremiah (2021); Paul K. Hooker e John H. Hayes, “The Year of Josiah’s Death: 609 or 610 BCE?”."]},
{"id":"jehoahaz-deposed","era_id":"reinos","order":121,"title":"Jeoacaz é deposto por Neco II e levado ao Egito","year":-609,"date_label":"609 a.C.; reinado de cerca de três meses","precision":"well_attested","description":"Após a morte de Josias, o povo da terra estabelece Jeoacaz como rei. Neco II o depõe, impõe tributo a Judá e coloca Eliaquim no trono, mudando seu nome para Jeoaquim. Jeoacaz é levado ao Egito, onde morre. Jeremias também lamenta o destino do rei chamado Salum.","references":["2 Reis 23:31–35","2 Crônicas 36:1–4","Jeremias 22:10–12"],"ranges":[["2 Reis",23,23],["2 Crônicas",36,36],["Jeremias",22,22]],"historical_figures":[{"name":"Jeoacaz (Salum)","role":"Filho de Josias que reina brevemente antes de ser levado ao Egito."},{"name":"Neco II","role":"Faraó que depõe Jeoacaz e escolhe seu sucessor."},{"name":"Jeoaquim (Eliaquim)","role":"Filho de Josias colocado no trono por Neco II."}],"historical_context_note":"O episódio mostra Judá sob forte interferência egípcia antes da supremacia babilônica. O texto de 2 Reis informa o tributo e a mudança de rei; não devemos confundir essa deportação de um monarca para o Egito com as deportações posteriores para a Babilônia.","sources":["2 Reis 23:31–35; 2 Crônicas 36:1–4; Jeremias 22:10–12; Marvin A. Sweeney, Oxford Bibliographies: Jeremiah (2021)."]},
{"id":"judah-first-babylonian-subjugation","era_id":"reinos","order":123,"title":"Judá é submetido à Babilônia no contexto de 605 a.C.","year":-605,"date_label":"605/604 a.C.; detalhes da primeira deportação são debatidos","precision":"approximate_disputed","description":"Após a vitória babilônica em Carquemis, Nabucodonosor passa a exercer domínio sobre a região. 2 Reis relata que Jeoaquim se torna seu vassalo; Daniel 1 e 2 Crônicas 36 associam a campanha a Jerusalém e à retirada de utensílios do templo e de cativos. A extensão e a data exata dessa primeira deportação são discutidas, e não devem ser confundidas com a deportação bem documentada de Joaquim em 597 a.C.","references":["2 Reis 24:1–7","2 Crônicas 36:5–8","Daniel 1:1–2","Jeremias 25:1; 46:2"],"ranges":[["2 Reis",24,24],["2 Crônicas",36,36],["Daniel",1,1],["Jeremias",25,25],["Jeremias",46,46]],"historical_figures":[{"name":"Jeoaquim","role":"Rei de Judá submetido à Babilônia e posteriormente rebelado."},{"name":"Nabucodonosor II","role":"Rei da Babilônia que estabelece sua hegemonia sobre Judá."},{"name":"Daniel","role":"Personagem cuja narrativa situa sua ida à Babilônia no início do domínio de Nabucodonosor."}],"historical_context_note":"Jeremias 25:1 situa a palavra profética no quarto ano de Jeoaquim e primeiro de Nabucodonosor; Daniel 1:1 usa o terceiro ano de Jeoaquim. Diferentes sistemas de contagem dos anos régios podem explicar parte da diferença; a interpretação histórica de Daniel 1:1 continua discutida. A datação 605/604 e o número de deportados nessa fase não devem ser apresentados com a mesma certeza da deportação de 597 a.C.","sources":["2 Reis 24:1–7; 2 Crônicas 36:5–8; Daniel 1:1–2; Jeremias 25:1; 46:2; NET Bible, Daniel 1:1 notes; Martti Nissinen, “Assyrian and Babylonian Sources”, Oxford Handbook of the Historical Books of the Hebrew Bible."]},
{"id":"gedaliah-assassination","era_id":"reinos","order":128,"title":"Gedalias é assassinado; sobreviventes fogem para o Egito","year":-582,"date_label":"582 a.C.; deportação adicional segundo Jeremias 52:30","precision":"approximate","description":"Depois da destruição de Jerusalém, Gedalias é nomeado governador sobre os que permanecem em Judá. Ele é assassinado por Ismael, filho de Netanias. Temendo represálias babilônicas, um grupo de sobreviventes foge para o Egito e leva Jeremias consigo. Jeremias 52 também registra uma deportação adicional no vigésimo terceiro ano de Nabucodonosor.","references":["2 Reis 25:22–26","Jeremias 40–43","Jeremias 52:30"],"ranges":[["2 Reis",25,25],["Jeremias",40,43],["Jeremias",52,52]],"historical_figures":[{"name":"Gedalias","role":"Governador nomeado pelos babilônios sobre a população remanescente de Judá."},{"name":"Ismael, filho de Netanias","role":"Responsável pelo assassinato de Gedalias."},{"name":"Jeremias","role":"Profeta levado ao Egito após a fuga dos sobreviventes."},{"name":"Joanã, filho de Careá","role":"Líder que tenta proteger os sobreviventes e depois conduz o grupo ao Egito."}],"historical_context_note":"Jeremias 52:30 situa uma deportação adicional no vigésimo terceiro ano de Nabucodonosor, geralmente calculado em 582/581 a.C. O texto não explica detalhadamente se ela decorreu diretamente do assassinato de Gedalias; a ligação cronológica deve ser tratada com cautela.","sources":["2 Reis 25:22–26; Jeremias 40–43; 52:30; Marvin A. Sweeney, Oxford Bibliographies: Jeremiah (2021)."]},
{"id":"jehoiachin-released","era_id":"reinos","order":129,"title":"Joaquim é libertado e recebe lugar de honra na Babilônia","year":-562,"date_label":"562/561 a.C.; após a ascensão de Evil-Merodaque","precision":"well_attested","description":"No ano em que Evil-Merodaque sucede Nabucodonosor, Joaquim (Jeconias), antigo rei de Judá, é retirado da prisão. Recebe tratamento honroso e uma posição acima dos demais reis cativos. O relato encerra 2 Reis com uma nota de esperança para a linhagem davídica durante o exílio, sem significar que Judá já tivesse recuperado sua independência.","references":["2 Reis 25:27–30","Jeremias 52:31–34"],"ranges":[["2 Reis",25,25],["Jeremias",52,52]],"historical_figures":[{"name":"Joaquim (Jeconias)","role":"Antigo rei de Judá libertado do cárcere após décadas de exílio."},{"name":"Evil-Merodaque (Amel-Marduque)","role":"Rei da Babilônia que concede liberdade e honra a Joaquim."}],"historical_context_note":"A cronologia babilônica situa a ascensão de Amel-Marduque em 562/561 a.C. A libertação de Joaquim é registrada tanto em 2 Reis 25 quanto em Jeremias 52. O texto descreve uma mudança de condição pessoal, não o retorno imediato dos exilados nem a restauração do reino.","sources":["2 Reis 25:27–30; Jeremias 52:31–34; Martti Nissinen, “Assyrian and Babylonian Sources”, Oxford Handbook of the Historical Books of the Hebrew Bible."]},
{"id":"jerusalem-586","era_id":"reinos","order":127,"title":"Queda de Jerusalém e destruição do primeiro templo","year":-586,"date_label":"586 a.C. (algumas cronologias usam 587)","precision":"well_attested","description":"Os babilônios destroem Jerusalém e o templo. A data aparece como 586 ou 587 a.C.","references":["2 Reis 25","2 Crônicas 36","Lamentações","Jeremias 39; 52"],"ranges":[["2 Reis",25,25],["2 Crônicas",36,36],["Lamentações",1,5],["Jeremias",39,39],["Jeremias",52,52]],"sources":["Society of Biblical Literature, Introduction to the Hebrew Bible; BiblicalTraining, Chronology of the Old Testament."]},
{"id":"cyrus","era_id":"persa","order":131,"title":"Ciro conquista a Babilônia","year":-539,"date_label":"539 a.C.","precision":"well_attested","description":"Ciro II conquista a Babilônia; o domínio persa abre caminho para políticas de retorno.","references":["Daniel 5","Esdras 1:1–4"],"ranges":[["Daniel",5,6],["Esdras",1,6]],"sources":["Society of Biblical Literature, Introduction to the Hebrew Bible, Modern Chronology."]},
{"id":"return","era_id":"persa","order":132,"title":"Primeiro retorno e retomada da vida de culto em Jerusalém","year":-537,"date_label":"c. 538–536 a.C.; primeira fase do retorno","precision":"approximate","description":"O decreto atribuído a Ciro permite o retorno e a reconstrução do templo. Esdras 1–3 descreve o retorno de grupos, a restauração do altar e o lançamento dos fundamentos. A conclusão do templo pertence a uma etapa posterior, no reinado de Dario I.","references":["Esdras 1–3","2 Crônicas 36:22–23"],"ranges":[["Esdras",1,3],["2 Crônicas",36,36]],"sources":["Society of Biblical Literature, Introduction to the Hebrew Bible, Modern Chronology."]},
{"id":"second-temple-completed","era_id":"persa","order":137,"title":"O segundo templo é concluído em Jerusalém","year":-516,"date_label":"516/515 a.C.; sexto ano de Dario I","precision":"well_attested","description":"Esdras registra que o templo foi concluído no sexto ano do reinado de Dario I. A data é uma das âncoras cronológicas mais firmes do período persa e encerra a etapa de reconstrução incentivada por Ageu e Zacarias.","references":["Esdras 6:13–18"],"ranges":[["Esdras",6,6]],"historical_figures":[{"name":"Dario I","role":"Rei persa durante cujo sexto ano o templo foi concluído."},{"name":"Zorobabel","role":"Governador associado à reconstrução."},{"name":"Josué, filho de Jeozadaque","role":"Sumo sacerdote associado à comunidade restaurada."}],"historical_context_note":"A conclusão é situada no sexto ano de Dario I, geralmente em 516/515 a.C. A dedicação e a celebração da Páscoa são descritas em Esdras 6; não se deve confundir essa conclusão com o início do retorno sob Ciro.","sources":["Esdras 6:13–22; Encyclopaedia Iranica, Judeo-Persian Communities II: Achaemenid Period."]},
{"id":"esther-persian-court","era_id":"persa","order":138,"title":"Ester torna-se rainha no reinado de Assuero","year":-479,"date_label":"Contexto do reinado de Xerxes I (486–465 a.C.); data interna aproximada","precision":"approximate","description":"O livro de Ester situa sua narrativa na corte de Assuero, geralmente identificado com Xerxes I. O banquete inicial ocorre no terceiro ano do reinado e a escolha de Ester como rainha no sétimo ano. O texto não fornece equivalência direta com um ano a.C. moderno; a posição no reinado é a referência principal.","references":["Ester 1:1–3; 2:16–18; 3:7"],"ranges":[["Ester",1,10]],"historical_figures":[{"name":"Assuero (geralmente identificado com Xerxes I)","role":"Rei persa na corte em que se passa o livro de Ester."},{"name":"Ester","role":"Judia que se torna rainha e intervém em favor de seu povo."},{"name":"Mardoqueu","role":"Parente e tutor de Ester, cuja atuação é central na narrativa."}],"historical_context_note":"A identificação de Assuero com Xerxes I é a posição mais comum, mas deve ser apresentada como identificação histórica, não como nome explicitamente fornecido pelo texto hebraico. A data de 479 a.C. é apenas uma referência aproximada dentro do reinado, não a data de todos os episódios do livro.","sources":["Ester 1–10; Jenny Rose, Oxford Bibliographies in Biblical Studies, The Persian Period (2015/2018); Encyclopaedia Iranica, Achaemenid History."]},
{"id":"nehemiah-wall","era_id":"persa","order":142,"title":"Neemias reconstrói os muros de Jerusalém","year":-445,"date_label":"c. 445 a.C.; vigésimo ano de Artaxerxes I","precision":"approximate","description":"Após receber notícias sobre a situação de Jerusalém, Neemias obtém autorização de Artaxerxes para ir à cidade. Organiza a reconstrução dos muros diante de oposição e a obra é concluída em 52 dias, segundo o relato. A data tradicional é c. 445 a.C.; diferenças de contagem do ano régio podem produzir 445/444.","references":["Neemias 1:1–4; 2:1–8; 4–6"],"ranges":[["Neemias",1,6]],"historical_figures":[{"name":"Neemias","role":"Oficial da corte persa enviado como governador para reorganizar Jerusalém e supervisionar os muros."},{"name":"Artaxerxes I","role":"Rei persa que autoriza a missão de Neemias."},{"name":"Sambalate, Tobias e Gesém","role":"Oponentes mencionados no relato da reconstrução."}],"historical_context_note":"Neemias 2:1 fornece o vigésimo ano de Artaxerxes, mas a conversão para 445/444 a.C. depende do sistema de calendário e da contagem dos anos régios. A conclusão em 52 dias é a afirmação narrativa de Neemias 6:15.","sources":["Neemias 1–6; Ellen F. Davis, Opening Israel’s Scriptures, Oxford University Press (2019); Oxford Bibliographies, The Persian Period."]},
{"id":"ezra-nehemiah","era_id":"persa","order":140,"title":"Esdras chega a Jerusalém no reinado de Artaxerxes I","year":-458,"date_label":"c. 458 a.C.; sétimo ano de Artaxerxes I, na cronologia tradicional","precision":"approximate","description":"Esdras, sacerdote e escriba, chega a Jerusalém com autorização real para ensinar a lei e reorganizar a comunidade. A cronologia tradicional o situa no sétimo ano de Artaxerxes I, em 458 a.C.; propostas alternativas o colocam no reinado de Artaxerxes II, por volta de 398 a.C., o que altera sua relação cronológica com Neemias.","historical_context_note":"A ordem relativa entre Esdras e Neemias é debatida. A leitura tradicional identifica o rei de Esdras 7 como Artaxerxes I (458 a.C.); outra reconstrução identifica Artaxerxes II e situa a chegada de Esdras por volta de 398 a.C. O texto bíblico fornece o sétimo ano do rei, mas a identificação do monarca e a conversão para calendário moderno são reconstruções históricas.","references":["Esdras 7–10"],"ranges":[["Esdras",7,10]],"sources":["Esdras 7:1–10; Encyclopaedia Iranica, Judeo-Persian Communities II: Achaemenid Period; Oxford Academic, Ellen F. Davis, Opening Israel’s Scriptures (2019)."]},
{"id":"darius-decree-temple","era_id":"persa","order":136,"title":"Dario I confirma o decreto de Ciro e autoriza a reconstrução","year":-519,"date_label":"c. 520–519 a.C.; segundo ano de Dario I","precision":"approximate","description":"Após a retomada da obra incentivada por Ageu e Zacarias, uma investigação nos arquivos reais confirma o decreto atribuído a Ciro. Dario I determina que a reconstrução continue e ordena que os custos sejam cobertos pelos recursos da administração provincial. O relato bíblico apresenta a decisão como parte do processo que levou à conclusão do templo.","references":["Esdras 5:3–6:12"],"ranges":[["Esdras",5,6]],"historical_figures":[{"name":"Dario I","role":"Rei persa que confirma a autorização e determina apoio administrativo à reconstrução."},{"name":"Tatenai","role":"Governador da região a oeste do Eufrates que questiona a obra e envia consulta à corte."},{"name":"Zorobabel e Josué","role":"Lideranças judaítas associadas à reconstrução."}],"historical_context_note":"Esdras 6 situa a decisão no reinado de Dario e a relaciona ao decreto anterior de Ciro. A data aproximada decorre da sequência do segundo ano de Dario e das mensagens proféticas de Ageu e Zacarias; não é uma data de calendário explicitada no texto.","sources":["Esdras 5:3–6:12; Cambridge History of Judaism, The Persian Period; Encyclopaedia Iranica, Judeo-Persian Communities II: Achaemenid Period."]},
{"id":"purim-established","era_id":"persa","order":139,"title":"Ester e Mardoqueu instituem a celebração de Purim","year":-474,"date_label":"c. 474/473 a.C.; décimo segundo ano de Xerxes I, na identificação usual de Assuero","precision":"approximate_disputed","description":"Depois da reversão do decreto contra os judeus, Ester e Mardoqueu enviam cartas para estabelecer a celebração anual de Purim. O livro situa o sorteio de Pur no décimo segundo ano de Assuero e relaciona a festa à memória do livramento. A equivalência com 474/473 a.C. depende da identificação usual de Assuero com Xerxes I e da conversão do calendário régio.","references":["Ester 3:7; 8:9–17; 9:20–32"],"ranges":[["Ester",3,3],["Ester",8,9]],"historical_figures":[{"name":"Ester","role":"Rainha que intercede pelo povo judeu e participa da instituição da celebração."},{"name":"Mardoqueu","role":"Autor das cartas que estabelecem a memória anual de Purim."},{"name":"Assuero (geralmente identificado com Xerxes I)","role":"Rei persa no contexto narrativo do livro."}],"historical_context_note":"O livro de Ester fornece os meses e os anos do reinado, mas não nomeia Assuero como Xerxes. A data moderna é uma reconstrução condicional; a instituição da festa é o foco do marcador.","sources":["Ester 3:7; 8:9–17; 9:20–32; Encyclopaedia Iranica, Achaemenid History; Jenny Rose, Oxford Bibliographies in Biblical Studies, The Persian Period."]},
{"id":"gerizim-sanctuary","record_type":"historical_context","era_id":"persa","order":141,"title":"Santuário judaíta/samaritano no Monte Gerizim no período persa","year":-450,"date_label":"c. século V a.C.; fase inicial do santuário arqueologicamente debatida","precision":"approximate_disputed","description":"Evidências arqueológicas indicam atividade cultual no Monte Gerizim durante o período persa, antes da monumentalização helenística do complexo. A identificação da fase mais antiga como templo plenamente desenvolvido ou santuário menor permanece discutida. O marcador registra o contexto religioso da região, não um episódio narrado diretamente na Bíblia.","references":["Evidência arqueológica do Monte Gerizim; estudos sobre as relações entre Samaria e Judá no período persa"],"ranges":[],"historical_context_note":"Escavações apontam para uma fase persa do santuário, possivelmente por volta de meados do século V a.C.; pesquisadores divergem sobre sua forma e função nessa etapa. Não se deve projetar automaticamente para esse período a estrutura monumental conhecida da fase helenística, nem tratar o achado como confirmação de uma narrativa bíblica específica.","sources":["Gary N. Knoppers, Jews and Samaritans: The Origins and History of Their Early Relations (Oxford University Press, 2013), capítulo 5; Society of Biblical Literature, The History of Israel in the Persian Period, seção 6.8.3."]},
{"id":"torah-reading-covenant","era_id":"persa","order":143,"title":"Leitura pública da Lei e renovação da aliança","year":-445,"date_label":"c. 445/444 a.C. na cronologia tradicional de Neemias","precision":"approximate","description":"Após a reconstrução dos muros, a comunidade se reúne para ouvir a leitura do livro da Lei. Esdras e os levitas explicam o texto, o povo responde em arrependimento e celebra a Festa das Cabanas; em seguida, os líderes formalizam um compromisso comunitário de fidelidade à aliança. O episódio destaca a centralidade da leitura e interpretação pública das Escrituras na reorganização de Judá.","references":["Neemias 8–10"],"ranges":[["Neemias",8,10]],"historical_figures":[{"name":"Esdras","role":"Sacerdote e escriba que lê e ensina a Lei ao povo."},{"name":"Neemias","role":"Governador presente no processo de reorganização da comunidade."},{"name":"Levitas","role":"Explicam o sentido da leitura para que o povo compreenda."}],"historical_context_note":"A posição cronológica segue a sequência literária de Neemias e a data tradicional da missão de Neemias sob Artaxerxes I. A relação exata entre as atividades de Esdras e Neemias é debatida, portanto a data não deve ser tratada como absoluta.","sources":["Neemias 8–10; Lester L. Grabbe, Oxford Bibliographies in Biblical Studies, Ezra-Nehemiah (2015); Cambridge History of Judaism, The Persian Period."]},
{"id":"nehemiah-reforms","era_id":"persa","order":144,"title":"Neemias retorna e promove reformas na comunidade","year":-433,"date_label":"c. 433–432 a.C.; trigésimo segundo ano de Artaxerxes I","precision":"approximate_disputed","description":"Neemias 13 relata que, após um período na corte, Neemias retorna a Jerusalém e confronta problemas na administração do templo, na observância do sábado e nos casamentos com mulheres de povos vizinhos. O capítulo descreve medidas concretas de reorganização comunitária. O ano exato do retorno depende da contagem do reinado de Artaxerxes e da reconstrução da sequência narrativa.","references":["Neemias 13:4–31"],"ranges":[["Neemias",13,13]],"historical_figures":[{"name":"Neemias","role":"Governador que retorna a Jerusalém e executa reformas."},{"name":"Artaxerxes I","role":"Rei persa cujo trigésimo segundo ano é mencionado em Neemias 13:6."},{"name":"Eliasibe","role":"Sumo sacerdote associado ao episódio da câmara cedida a Tobias."}],"historical_context_note":"Neemias 13:6 menciona o trigésimo segundo ano de Artaxerxes, geralmente convertido em 433/432 a.C. O texto não fornece um calendário moderno para cada reforma; o marcador representa o retorno e as medidas narradas no capítulo.","sources":["Neemias 13; Lester L. Grabbe, Oxford Bibliographies in Biblical Studies, Ezra-Nehemiah (2015); Cambridge History of Judaism, The Persian Period."]},
{"id":"malachi-ministry","era_id":"persa","order":145,"title":"Ministério de Malaquias no contexto do segundo templo","year":-425,"date_label":"Provavelmente século V a.C.; propostas em torno de 450–400 a.C.","precision":"approximate_disputed","description":"Malaquias confronta práticas sacerdotais inadequadas, injustiça social, infidelidade conjugal e negligência dos dízimos. O livro pressupõe o funcionamento do templo e menciona um governador, situando seu contexto no período persa. As semelhanças temáticas com Esdras e Neemias aproximam seu contexto do século V a.C., mas o texto não nomeia um rei nem fornece uma data exata.","references":["Malaquias 1–4"],"ranges":[["Malaquias",1,4]],"historical_context_note":"A datação no período persa é amplamente aceita, mas a posição exata em relação a Esdras e Neemias é incerta. O intervalo 450–400 a.C. é uma aproximação contextual, não uma data explícita do livro. Também há discussão sobre se “Malaquias” é nome próprio ou designação de mensageiro.","sources":["Malaquias 1–4; Lester L. Grabbe, Oxford Bibliographies in Biblical Studies, Ezra-Nehemiah (2015); An Introduction to the Book of Malachi, Bible.org."]},
{"id":"elephantine-temple-letter","record_type":"historical_context","era_id":"persa","order":146,"title":"Comunidade judaica de Elefantina pede apoio para reconstruir seu templo","year":-407,"date_label":"407 a.C.; carta aramaica datada no décimo sétimo ano de Dario II","precision":"well_attested","description":"Uma comunidade judaica que servia na guarnição persa de Elefantina, no sul do Egito, envia uma petição para obter autorização e apoio à reconstrução de seu templo dedicado a YHW, destruído anteriormente. A carta de 407 a.C. é um testemunho documental independente sobre a diversidade da vida judaica no Império Persa, fora de Judá e de Jerusalém.","references":["Papiros de Elefantina: AP 30–31; TAD A4.7–A4.8"],"ranges":[],"historical_context_note":"Os papiros aramaicos de Elefantina documentam uma comunidade judaíta no Egito e uma petição datada de 407 a.C. A existência desse templo não deve ser confundida com o templo de Jerusalém; o documento revela pluralidade de práticas e centros de culto no período. A destruição do santuário ocorreu antes da petição, mas sua data exata é menos segura.","sources":["Encyclopaedia Iranica, Judeo-Persian Communities II: Achaemenid Period; Bezalel Porten, Archives from Elephantine (University of California Press, 1968); Mark S. Smith, Divine Epithets as Perspectival Discourse (2022), seção sobre a carta de Elefantina."]},
{"id":"alexander","era_id":"helenistico","order":160,"title":"Conquistas de Alexandre","year":-336,"date_label":"336–323 a.C.","precision":"well_attested","description":"Alexandre conquista o Império Persa; após sua morte, seus generais dividem territórios, incluindo a região da Judeia.","references":["Contexto de Daniel 8; 11"],"ranges":[["Daniel",8,11]],"sources":["Society of Biblical Literature, Introduction to the Hebrew Bible, Modern Chronology."]},
{"id":"alexander-levant","era_id":"helenistico","order":161,"title":"Alexandre conquista o Levante e incorpora a Judeia","year":-332,"date_label":"332 a.C.; data aproximada para a conquista da região","precision":"approximate","description":"A campanha de Alexandre leva a região da Judeia do domínio persa ao mundo político macedônio-helenístico. As fontes antigas não descrevem com segurança uma conquista específica de Jerusalém; tradições judaicas posteriores sobre o encontro de Alexandre com o sumo sacerdote devem ser identificadas como tradições, não como relato contemporâneo confirmado.","references":["Contexto histórico de Daniel 8; 11"],"ranges":[["Daniel",8,11]],"sources":["Carol Bakhos, The Hellenistic Period in History and Memory, Posen Library."]},
{"id":"diadochi","era_id":"helenistico","order":162,"title":"Morte de Alexandre e guerras dos sucessores","year":-323,"date_label":"323–301 a.C.; guerras dos Diádocos","precision":"well_attested","description":"Após a morte de Alexandre, seus generais — os Diádocos — disputam o controle do império. A região da Judeia muda de esfera de influência durante os conflitos; não se deve imaginar uma divisão imediata e estável em 323 a.C.","references":["Contexto histórico de Daniel 8; 11"],"ranges":[["Daniel",8,11]],"sources":["Carol Bakhos, The Hellenistic Period in History and Memory, Posen Library; Yonatan Adler, Between Yahwism and Judaism, Cambridge University Press."]},
{"id":"ptolemaic-control","era_id":"helenistico","order":163,"title":"A Judeia passa ao domínio ptolomaico","year":-301,"date_label":"301 a.C.; consolidação do controle ptolomaico","precision":"approximate","description":"Após a batalha de Ipsos e as guerras entre os sucessores de Alexandre, Ptolomeu I consolida o controle sobre a Síria meridional, incluindo a Judeia. O domínio ptolomaico permanece por cerca de um século, embora a região continue inserida na disputa entre as dinastias helenísticas.","references":["Contexto histórico do período helenístico"],"ranges":[],"sources":["Carol Bakhos, The Hellenistic Period in History and Memory, Posen Library."]},
{"id":"zenon-papyri","record_type":"historical_context","era_id":"helenistico","order":164,"title":"Os papiros de Zenão documentam a Judeia ptolomaica","year":-260,"date_label":"c. 260–258 a.C.; viagem e arquivo de Zenão","precision":"well_attested","description":"Documentos gregos preservados no arquivo de Zenão, funcionário ligado a Apolônio, ministro das finanças de Ptolemeu II, registram atividades administrativas, econômicas e relações entre o Egito e a Palestina. Os papiros mencionam pessoas e localidades da região, inclusive integrantes da família dos Tobias. São fontes documentais contemporâneas importantes para a vida cotidiana sob os Ptolomeus, embora não ofereçam uma narrativa completa da Judeia.","references":["Arquivo dos papiros de Zenão; documentos P.Cair.Zen."],"ranges":[],"historical_context_note":"A viagem de Zenão à Palestina é geralmente situada em 260/259 a.C.; os documentos do arquivo abrangem um conjunto mais amplo de datas. O material permite observar administração, comércio e elites locais, mas não deve ser usado para preencher lacunas além do que os documentos efetivamente registram.","sources":["Sylvie Honigman, Christophe Nihan e Oded Lipschits (eds.), Times of Transition: Judea in the Early Hellenistic Period (Penn State University Press, 2021), capítulo 10; Cambridge History of Religions in the Ancient World, Judaism in Palestine in the Hellenistic-Roman Periods (2013); The Zenon Papyri, Cambridge University Press."]},
{"id":"tobiad-family-ptolemaic","record_type":"historical_context","era_id":"helenistico","order":165,"title":"A família dos Tobias ganha destaque na administração ptolomaica","year":-250,"date_label":"Século III a.C.; atividade documentada sobretudo em meados do século","precision":"approximate_disputed","description":"Fontes documentais e literárias apontam para membros da família dos Tobias atuando em redes administrativas e econômicas ligadas ao governo ptolomaico. Os papiros de Zenão registram contatos com Tobias; Josefo preserva uma narrativa posterior sobre a ascensão dos Tobias e sua relação com a arrecadação de impostos. A reconstrução da genealogia e de alguns episódios da narrativa de Josefo é discutida.","references":["Papiros de Zenão; Josefo, Antiguidades Judaicas 12.4.1–11 (§157–236)"],"ranges":[],"historical_context_note":"Os papiros são documentação contemporânea para contatos e atividades econômicas; a narrativa detalhada de Josefo foi escrita muito depois e contém elementos cuja historicidade é debatida. Não se deve apresentar toda a história dos Tobias como comprovada pelos papiros.","sources":["Cambridge History of Religions in the Ancient World, Judaism in Palestine in the Hellenistic-Roman Periods (2013); Oxford Handbook of Biblical Studies, seção sobre os papiros de Zenão; Bezalel Porten e C. J. H. van der Kooij, The Elephantine Papyri in English (1996)."]},
{"id":"raphia-battle","record_type":"historical_context","era_id":"helenistico","order":166,"title":"Batalha de Ráfia: Ptolomeu IV derrota Antíoco III","year":-217,"date_label":"217 a.C.; Quarta Guerra Síria","precision":"well_attested","description":"Ptolomeu IV derrota Antíoco III perto de Ráfia, no sul da Palestina. A vitória mantém a Celessíria sob controle ptolomaico por aproximadamente mais dezessete anos e adia a conquista selêucida da região. A batalha é importante para compreender por que a Judeia permaneceu sob os Ptolomeus até a fase final da Quinta Guerra Síria.","references":["Políbio, Histórias 5.79–87; Decreto de Ráfia (217 a.C.)"],"ranges":[],"historical_context_note":"A batalha é datada de junho de 217 a.C. A presença do conflito no território da Palestina não significa que a batalha tenha ocorrido na Judeia; Ráfia corresponde à região costeira ao sul de Gaza. O marcador mostra o contexto geopolítico regional.","sources":["John F. Lazenby, Raphia, battle of, Oxford Classical Dictionary (2016); Bezalel Bar-Kochva, The Seleucid Army: Organization and Tactics in the Great Campaigns (1976), capítulo sobre Ráfia; Decreto de Ráfia (217 a.C.)."]},
{"id":"septuagint-torah","era_id":"helenistico","order":167,"title":"A Torá começa a ser traduzida para o grego","year":-250,"date_label":"Meados ou segunda metade do século III a.C.","precision":"approximate","description":"A tradução grega do Pentateuco é situada em Alexandria, no Egito ptolomaico. Esse marco refere-se à Torá, não à tradução simultânea de toda a coleção que mais tarde seria chamada Septuaginta; os demais livros tiveram histórias de tradução e transmissão distintas, ao longo de períodos posteriores.","references":["Contexto judaico helenístico; tradição da Septuaginta"],"ranges":[],"sources":["Leonard J. Greenspoon e William A. Ross, Septuagint, Oxford Bibliographies in Biblical Studies (rev. 2024); Gilles Dorival, The Septuagint from Alexandria to Constantinople, Oxford University Press (2021)."]},
{"id":"seleucid-control-judea","era_id":"helenistico","order":168,"title":"Antíoco III conquista a Judeia dos Ptolomeus","year":-200,"date_label":"c. 200 a.C.; datação da Quinta Guerra Síria debatida","precision":"approximate_disputed","description":"Após a vitória selêucida sobre as forças ptolomaicas na Quinta Guerra Síria, a Judeia passa ao domínio selêucida. A data costuma ser situada em 200 a.C., embora estudos discutam 202–200 a.C. A mudança de soberania não significa que todas as instituições locais tenham sido imediatamente substituídas.","references":["Contexto histórico de Daniel 11"],"ranges":[["Daniel",11,11]],"sources":["Carol Bakhos, Judea under Ptolemaic and Seleucid Rule, Posen Library."]},
{"id":"antiochus-persecution","era_id":"helenistico","order":169,"title":"Antíoco IV e a crise do culto em Jerusalém","year":-167,"date_label":"167–164 a.C.; sequência e detalhes cronológicos debatidos","precision":"approximate_disputed","description":"Sob Antíoco IV, medidas contra práticas judaicas e a interrupção do culto no templo provocam uma crise que antecede e acompanha a revolta. 1 e 2 Macabeus são fontes antigas fundamentais para a narrativa, mas pertencem aos livros deuterocanônicos em tradições cristãs que os recebem e não integram o cânon protestante. A natureza, o alcance e a cronologia exata das medidas são discutidos por pesquisadores.","references":["1 Macabeus 1:20–64 (deuterocanônico)","2 Macabeus 5–6 (deuterocanônico)","Daniel 7–8; 11 (interpretações históricas debatidas)"],"ranges":[["1 Macabeus",1,1],["2 Macabeus",5,6],["Daniel",7,8],["Daniel",11,11]],"sources":["Oxford Bibliographies, Maccabean Revolt; Sylvie Honigman, Sacred Plunder and the Seleucid Near East; 1 Macabeus 1; 2 Macabeus 5–6."]},
{"id":"temple-rededication","era_id":"helenistico","order":171,"title":"O templo de Jerusalém é purificado e rededicado","year":-164,"date_label":"25 de quisleu; geralmente 164 a.C., com debate sobre 165/164","precision":"approximate_disputed","description":"Judas e seus aliados recuperam o templo e restauram o culto, acontecimento lembrado na festa da Dedicação (Hanukkah). 1 Macabeus 4:36–59 e 2 Macabeus 10:1–8 registram a rededicação. A data exata em relação à morte de Antíoco IV é discutida; 164 a.C. é uma reconstrução amplamente adotada, mas não deve ser apresentada como certeza absoluta.","references":["1 Macabeus 4:36–59 (deuterocanônico)","2 Macabeus 10:1–8 (deuterocanônico)","João 10:22–23 (menção posterior à festa da Dedicação)"],"ranges":[["1 Macabeus",4,4],["2 Macabeus",10,10],["João",10,10]],"sources":["Oxford Bibliographies, Maccabean Revolt; Sylvie Honigman, Sacred Plunder and the Seleucid Near East; Posen Library, Judea under Ptolemaic and Seleucid Rule."]},
{"id":"hasmonean-independence","era_id":"helenistico","order":174,"title":"Simão consolida a independência da Judeia","year":-142,"date_label":"142 a.C.; marco tradicional da independência hasmoneia","precision":"approximate","description":"Após a crise sucessória selêucida, Demétrio II concede privilégios a Simão, que é reconhecido como sumo sacerdote e líder político. 1 Macabeus situa nesse contexto a remoção do jugo estrangeiro e o início de uma fase de autonomia/independência judaica. A organização institucional e o reconhecimento externo evoluíram ao longo do período hasmoneu; 142 a.C. é um marco convencional, não o nascimento instantâneo de um Estado plenamente consolidado.","references":["1 Macabeus 13:41–42; 14:25–48 (deuterocanônico)"],"ranges":[["1 Macabeus",13,14]],"sources":["Posen Library, The Hasmoneans Claim the High Priesthood; Oxford Bibliographies, Maccabean Revolt."]},
{"id":"maccabees","era_id":"helenistico","order":170,"title":"Revolta dos Macabeus","year":-167,"date_label":"c. 167–160 a.C.","precision":"approximate_disputed","description":"A revolta liderada inicialmente por Matatias e continuada por seus filhos, especialmente Judas, enfrenta o poder selêucida. O movimento tem dimensões religiosas, políticas e militares; não foi um conflito simples entre todos os judeus e todos os gregos. 1 e 2 Macabeus são fontes antigas, recebidas como deuterocanônicas por algumas tradições cristãs e não canônicas no protestantismo.","references":["1 Macabeus 2–4 (deuterocanônico)","2 Macabeus 8–10 (deuterocanônico)"],"ranges":[["1 Macabeus",2,4],["2 Macabeus",8,10]],"sources":["Oxford Bibliographies, Maccabean Revolt; Posen Library, Judea under Ptolemaic and Seleucid Rule."]},
{"id":"jonathan-high-priest","era_id":"helenistico","order":175,"title":"Jônatas é reconhecido como sumo sacerdote","year":-152,"date_label":"152 a.C.; cronologia aproximada","precision":"approximate","description":"Jônatas, irmão de Judas Macabeu, recebe de Alexandre Balas o reconhecimento como sumo sacerdote. O episódio marca a transformação gradual da liderança da revolta em autoridade político-religiosa, negociada também com pretendentes ao trono selêucida.","references":["1 Macabeus 10:18–21 (deuterocanônico)"],"ranges":[["1 Macabeus",10,10]],"sources":["Tessa Rajak, Hasmoneans, Oxford Classical Dictionary; 1 Macabeus 10."]},
{"id":"simon-assassination","era_id":"helenistico","order":176,"title":"Simão é assassinado; João Hircano assume a liderança","year":-134,"date_label":"134/135 a.C.; divergência de um ano nas cronologias","precision":"approximate_disputed","description":"Simão e dois de seus filhos são mortos por Ptolomeu, genro de Simão. João Hircano escapa e sucede o pai na liderança. A transição é narrada em 1 Macabeus; cronologias modernas variam entre 135 e 134 a.C.","references":["1 Macabeus 16:11–24 (deuterocanônico)","Josefo, Antiguidades Judaicas 13.7"],"ranges":[["1 Macabeus",16,16]],"sources":["Tessa Rajak, Hasmoneans, Oxford Classical Dictionary; Chronology, Early Judaism and Its Modern Interpreters, SBL Press (2020)."]},
{"id":"john-hyrcanus","era_id":"helenistico","order":177,"title":"João Hircano I expande o Estado hasmoneu","year":-134,"date_label":"c. 134–104 a.C.","precision":"approximate","description":"Durante seu governo, a Judeia amplia seu território, incluindo campanhas e incorporações na Idumeia e Samaria. As mudanças foram graduais e as fontes antigas descrevem campanhas específicas; não se deve tratar todas as populações incorporadas como tendo adotado imediatamente uma identidade uniforme.","references":["Josefo, Antiguidades Judaicas 13.8–10","Contexto histórico do período hasmoneu"],"ranges":[],"sources":["The Hasmoneans and their State, Jagiellonian University Press, capítulo Local Administration; Tessa Rajak, Hasmoneans, Oxford Classical Dictionary."]},
{"id":"aristobulus-i","era_id":"helenistico","order":178,"title":"Aristóbulo I assume o título de rei","year":-104,"date_label":"104–103 a.C.","precision":"well_attested","description":"Judas Aristóbulo I, filho de João Hircano, assume o título de rei e reúne a realeza ao sumo sacerdócio, mudança importante na forma de governo hasmoneia. As fontes divergem em detalhes sobre sua política e sobre o tratamento de membros da própria família.","references":["Josefo, Antiguidades Judaicas 13.11"],"ranges":[],"sources":["Tessa Rajak, Hasmoneans, Oxford Classical Dictionary; Chronology, Early Judaism and Its Modern Interpreters, SBL Press (2020)."]},
{"id":"alexander-jannaeus","era_id":"helenistico","order":179,"title":"Alexandre Janeu governa como rei e sumo sacerdote","year":-103,"date_label":"103–76 a.C.","precision":"well_attested","description":"Alexandre Janeu amplia o território hasmoneu, mas seu reinado também é marcado por conflitos internos e violência política. A expansão territorial e a resistência de grupos judaicos devem ser apresentadas como processos complexos, não como consenso nacional em torno do governo.","references":["Josefo, Antiguidades Judaicas 13.12–15","Salmos de Salomão (contexto histórico e interpretação debatidos)"],"ranges":[],"sources":["David A. deSilva, Heirs of Phinehas: The Rise and Demise of the Hasmonean Dynasty, Oxford University Press (2024); The Hasmoneans and their State, Jagiellonian University Press."]},
{"id":"salome-alexandra","era_id":"helenistico","order":180,"title":"Salomé Alexandra assume o governo da Judeia","year":-76,"date_label":"76–67 a.C.","precision":"well_attested","description":"Após a morte de Alexandre Janeu, Salomé Alexandra governa a Judeia. Fontes antigas associam seu período a uma reorganização da influência de grupos religiosos, especialmente fariseus, embora a extensão e a natureza exata dessas relações sejam discutidas pelos historiadores.","references":["Josefo, Antiguidades Judaicas 13.16"],"ranges":[],"sources":["David A. deSilva, Heirs of Phinehas, Oxford University Press (2024); Chronology, Early Judaism and Its Modern Interpreters, SBL Press (2020)."]},
{"id":"hasmonean-civil-war","era_id":"helenistico","order":181,"title":"Disputa entre Hircano II e Aristóbulo II","year":-67,"date_label":"67–63 a.C.","precision":"well_attested","description":"Após a morte de Salomé Alexandra, seus filhos Hircano II e Aristóbulo II disputam o poder. A rivalidade envolve facções internas e interesses regionais; a intervenção de agentes romanos e de Pompeu transforma a disputa dinástica em caminho para a perda da autonomia política da Judeia.","references":["Josefo, Antiguidades Judaicas 14.1–4","Josefo, Guerra dos Judeus 1.5–7"],"ranges":[],"sources":["David A. deSilva, Heirs of Phinehas, Oxford University Press (2024); Cambridge History of Judaism, Palestine under Pompey and Caesar."]},
{"id":"herod-becomes-king","era_id":"romano","order":185,"title":"Herodes, o Grande, torna-se rei da Judeia","year":-37,"date_label":"37 a.C.; conquista de Jerusalém e consolidação do reinado","precision":"well_attested","description":"Com apoio romano, Herodes derrota Antígono II Matatias e assume o controle de Jerusalém, encerrando a linha de governo hasmoneu. Sua legitimidade dependia de Roma e de alianças políticas; a dinastia herodiana não era de origem hasmoneia, embora Herodes tenha se casado com Mariamne, da família hasmoneia.","references":["Josefo, Antiguidades Judaicas 14.15–16","Mateus 2 (memória evangélica de Herodes)"],"ranges":[["Mateus",2,2]],"sources":["Chronology, Early Judaism and Its Modern Interpreters, SBL Press (2020); Society of Biblical Literature, Overview of the Herodian Dynasty."]},
{"id":"pompey","era_id":"romano","order":180,"title":"Pompeu toma Jerusalém","year":-63,"date_label":"63 a.C.","precision":"well_attested","description":"A Judeia entra na esfera de domínio romano após a intervenção de Pompeu.","references":["Contexto do Segundo Templo"],"ranges":[],"sources":["Society of Biblical Literature, Introduction to the Hebrew Bible, Modern Chronology."]},
{"id":"herod-temple-expansion","era_id":"romano","order":186,"title":"Herodes inicia a grande ampliação do templo","year":-20,"date_label":"c. 20/19 a.C.; início da reconstrução herodiana","precision":"approximate","description":"Herodes inicia uma ampla reconstrução e expansão do complexo do templo de Jerusalém. A obra transformou o espaço conhecido no século I, mas foi executada por etapas e continuou muito depois da morte de Herodes; João 2:20 menciona 46 anos de obras no contexto do ministério de Jesus. Não se deve confundir o início do projeto com sua conclusão.","references":["Josefo, Antiguidades Judaicas 15.11.1","João 2:20"],"ranges":[["João",2,2]],"sources":["Josefo, Antiguidades Judaicas 15.11; Martin Goodman, Herod the Great: Jewish King in a Roman World (Yale University Press, 2024)."]},
{"id":"herod-death-partition","era_id":"romano","order":188,"title":"Morte de Herodes e divisão de seu reino","year":-4,"date_label":"4 a.C.; morte de Herodes e reorganização territorial","precision":"well_attested","description":"Após a morte de Herodes, Augusto confirma uma divisão do território entre seus herdeiros: Arquelau recebe Judeia, Samaria e Idumeia como etnarca; Herodes Antipas governa Galileia e Pereia como tetrarca; Filipe governa territórios do nordeste. Nenhum deles recebe o título de rei. A distribuição corresponde à reorganização romana, não a três Estados plenamente independentes.","references":["Josefo, Antiguidades Judaicas 17.8.1","Mateus 2:19–22","Lucas 3:1"],"ranges":[["Mateus",2,2],["Lucas",3,3]],"sources":["Josefo, Antiguidades Judaicas 17.8; Catholic Biblical Association, Rulers in Israel during the Roman Era; Martin Goodman, Herod the Great (2024)."]},
{"id":"archelaus-deposed-quirinius","era_id":"romano","order":189,"title":"Arquelau é deposto; Judeia passa à administração romana direta","year":6,"date_label":"6 d.C.; anexação da Judeia e recenseamento de Quirino","precision":"well_attested","description":"Augusto remove Arquelau após reclamações contra seu governo e incorpora seu território à administração provincial romana. Quirino, legado da Síria, supervisiona o recenseamento associado à reorganização fiscal. Josefo relaciona a reação ao censo à revolta de Judas, o Galileu. Esse recenseamento de 6 d.C. é posterior ao período de Herodes, o Grande, e não deve ser automaticamente identificado com o recenseamento mencionado em Lucas 2; a relação entre as cronologias de Mateus e Lucas é debatida.","references":["Josefo, Antiguidades Judaicas 17.13; 18.1","Atos 5:37","Lucas 2:1–2","Mateus 2:22"],"ranges":[["Atos",5,5],["Lucas",2,2],["Mateus",2,2]],"sources":["Josefo, Antiguidades Judaicas 17.13; 18.1; Cambridge Ancient History, The Augustan Empire; Catholic Biblical Association, Rulers in Israel during the Roman Era."]},
{"id":"antipas-tiberias","era_id":"romano","order":190,"title":"Antipas fortalece seu governo e funda Tiberíades","year":20,"date_label":"c. 19/20 d.C.; fundação de Tiberíades","precision":"approximate","description":"Herodes Antipas desenvolve Tiberíades como nova cidade e centro administrativo da Galileia, nomeando-a em honra ao imperador Tibério. A cidade ajuda a compreender o cenário político e urbano da Galileia no ministério de Jesus. A cronologia exata da fundação varia ligeiramente nas reconstruções modernas.","references":["Josefo, Antiguidades Judaicas 18.2.3","Lucas 3:1"],"ranges":[["Lucas",3,3]],"sources":["Josefo, Antiguidades Judaicas 18.2; Cambridge Ancient History, The Augustan Empire; Catholic Biblical Association, Rulers in Israel during the Roman Era."]},
{"id":"john-baptist-execution","era_id":"romano","order":194,"title":"Herodes Antipas manda executar João Batista","year":29,"date_label":"c. 28–30 d.C.; data aproximada","precision":"approximate_disputed","description":"João Batista denuncia a união de Antipas com Herodias e é preso e executado. Marcos e Mateus preservam a memória evangélica do episódio; Josefo também registra a execução de João, mas oferece uma explicação política diferente para a prisão e morte. O ano exato não é informado pelas fontes e permanece aproximado.","references":["Marcos 6:14–29","Mateus 14:1–12","Josefo, Antiguidades Judaicas 18.5.2"],"ranges":[["Marcos",6,6],["Mateus",14,14]],"sources":["Josefo, Antiguidades Judaicas 18.5.2; E. P. Sanders, The Historical Figure of Jesus; Catholic Biblical Association, Rulers in Israel during the Roman Era."]},
{"id":"pilate-prefecture","era_id":"romano","order":192,"title":"Pôncio Pilatos governa a Judeia","year":26,"date_label":"26–36 d.C.; mandato aproximado","precision":"well_attested","description":"Pôncio Pilatos exerce a autoridade romana na Judeia durante o governo de Tibério. Os Evangelhos situam o julgamento de Jesus sob sua autoridade; fontes antigas, especialmente Josefo e Fílon, também o mencionam. A designação administrativa exata do cargo variou na historiografia, e a inscrição de Cesareia confirma o nome e o título de prefeito (praefectus).","references":["Lucas 3:1","Mateus 27","Marcos 15","João 18–19","Josefo, Antiguidades Judaicas 18.3.1–2","Fílon, Embaixada a Gaio 299–305"],"ranges":[["Lucas",3,3],["Mateus",27,27],["Marcos",15,15],["João",18,19]],"sources":["Inscrição de Cesareia Marítima de Pôncio Pilatos; Josefo, Antiguidades Judaicas 18.3; Fílon, Embaixada a Gaio 299–305; Catholic Biblical Association, Rulers in Israel during the Roman Era."]},
{"id":"agrippa-first-rule","era_id":"romano","order":198,"title":"Herodes Agripa I governa a Judeia","year":41,"date_label":"41–44 d.C.; restauração temporária de um reino herodiano","precision":"well_attested","description":"Cláudio concede a Herodes Agripa I um território que reúne Judeia, Samaria e Galileia, restaurando temporariamente uma monarquia herodiana mais ampla. Atos 12 situa nesse contexto a perseguição à comunidade de Jerusalém e a morte de Tiago, irmão de João, além do episódio da prisão de Pedro. Agripa morre em 44 d.C.; o relato de Atos e a narrativa de Josefo são fontes distintas e devem ser comparados sem pressupor identidade completa de ênfase.","references":["Atos 12:1–23","Josefo, Antiguidades Judaicas 19.5.1–2"],"ranges":[["Atos",12,12]],"sources":["Josefo, Antiguidades Judaicas 19.5; Cambridge Ancient History, The Roman Near East; Catholic Biblical Association, Rulers in Israel during the Roman Era."]},
{"id":"jesus","era_id":"romano","order":191,"title":"Vida, ministério, morte e ressurreição de Jesus","year":30,"date_label":"Final do século I a.C. – primeira metade do século I d.C.; datas exatas debatidas","precision":"approximate_disputed","description":"Os Evangelhos narram a vida e o ministério de Jesus sob domínio romano. O nascimento e o ano da crucificação são discutidos; propostas para a crucificação incluem 30 ou 33 d.C.","references":["Mateus","Marcos","Lucas","João"],"ranges":[["Mateus",1,28],["Marcos",1,16],["Lucas",1,24],["João",1,21]],"sources":["Oxford Academic, Chronology, Oxford Handbook of Early Christian Studies."]},
{"id":"jerusalem-council","era_id":"romano","order":200,"title":"Concílio de Jerusalém","year":49,"date_label":"c. 48–51 d.C. (datação aproximada)","precision":"approximate_disputed","description":"Atos 15 e Gálatas 2 são relacionados à reunião que debateu a inclusão de gentios nas comunidades cristãs. A data proposta varia, frequentemente situada por volta de 48–51 d.C.","references":["Atos 15","Gálatas 2:1–10"],"ranges":[["Atos",15,15],["Gálatas",2,2]],"sources":["Oxford Academic, Chronology, Oxford Handbook of Early Christian Studies.","Oxford Handbook of Religion and Europe, Chronology."]},
{"id":"pentecost","era_id":"romano","order":196,"title":"Pentecostes e primeiras comunidades cristãs","year":30,"date_label":"c. 30–50 d.C.","precision":"approximate","description":"Atos descreve o surgimento e a expansão inicial das comunidades cristãs em Jerusalém e no Mediterrâneo oriental.","references":["Atos 1–12"],"ranges":[["Atos",1,12]],"sources":["Oxford Academic, Chronology, Oxford Handbook of Early Christian Studies."]},
{"id":"paul","era_id":"romano","order":210,"title":"Viagens missionárias de Paulo","year":50,"date_label":"c. 46–60 d.C. (aproximado)","precision":"approximate","description":"As viagens de Paulo são reconstruídas pela combinação de Atos e cartas paulinas; detalhes cronológicos são debatidos.","references":["Atos 13–28","Gálatas","1–2 Coríntios","Romanos"],"ranges":[["Atos",13,28],["Romanos",1,16],["1 Coríntios",1,16],["2 Coríntios",1,13],["Gálatas",1,6]],"sources":["Oxford Academic, Chronology, Oxford Handbook of Early Christian Studies."]},
{"id":"agrippa-ii-territories","era_id":"romano","order":209,"title":"Agripa II recebe territórios ao norte e nordeste da Galileia","year":53,"date_label":"53 d.C.; reorganização territorial sob Cláudio","precision":"well_attested","description":"Cláudio transfere Agripa II de Cálcis para um território maior, incluindo regiões ao norte e nordeste do lago da Galileia. Ele se torna uma autoridade regional importante no período final de Atos. Agripa II não deve ser confundido com seu pai, Agripa I, que morreu em 44 d.C.","references":["Atos 25–26 (Agripa II e Berenice no julgamento de Paulo)","Josefo, Antiguidades Judaicas 20.7.1"],"ranges":[["Atos",25,26]],"sources":["David M. Jacobson, Iulius Agrippa (2) II, Oxford Classical Dictionary (2016; rev. 2022); Josefo, Antiguidades Judaicas 20.7.1."]},
{"id":"paul-caesarea-felix","era_id":"romano","order":212,"title":"Paulo permanece preso em Cesareia sob Félix","year":58,"date_label":"c. 57–59 d.C.; duração aproximada de dois anos","precision":"approximate_disputed","description":"Após sua prisão em Jerusalém, Paulo é transferido para Cesareia e permanece sob custódia durante o governo de Félix. Atos descreve audiências, adiamentos e a expectativa de suborno. As datas exatas da chegada de Félix e da sucessão por Festo são debatidas; por isso, 57–59 é uma reconstrução aproximada, não uma data explícita do texto bíblico.","references":["Atos 23:23–35","Atos 24:1–27"],"ranges":[["Atos",23,24]],"sources":["Josefo, Antiguidades Judaicas 20.7–8; F. F. Bruce, The Book of the Acts (NICNT), cronologia de Atos; Oxford Handbook of the Historical Books of the Hebrew Bible, contexto romano."]},
{"id":"paul-hearing-festus-agrippa","era_id":"romano","order":213,"title":"Paulo apela a César e se defende diante de Festo e Agripa II","year":59,"date_label":"c. 59 d.C.; data aproximada","precision":"approximate_disputed","description":"Festo sucede Félix como governador. Durante a audiência diante de Festo, Agripa II e Berenice, Paulo relata sua experiência e sua missão; após apelar a César, é enviado a Roma. Atos apresenta a avaliação de Agripa de que Paulo poderia ser libertado se não tivesse apelado. A data depende da cronologia discutida da sucessão dos governadores.","references":["Atos 25:1–27","Atos 26:1–32"],"ranges":[["Atos",25,26]],"sources":["Josefo, Antiguidades Judaicas 20.8.9; Oxford Classical Dictionary, Agrippa II; F. F. Bruce, The Book of the Acts."]},
{"id":"paul-voyage-malta","era_id":"romano","order":214,"title":"Paulo viaja para Roma e passa o inverno em Malta","year":60,"date_label":"c. 59–60 d.C.; cronologia aproximada","precision":"approximate_disputed","description":"Paulo é enviado a Roma como prisioneiro. A viagem inclui tempestade, naufrágio e a permanência de inverno em Malta. Atos descreve a rota e os episódios, mas a data exata depende da reconstrução da cronologia de Festo e da prisão em Cesareia.","references":["Atos 27:1–44","Atos 28:1–11"],"ranges":[["Atos",27,28]],"sources":["F. F. Bruce, The Book of the Acts; D. A. Carson e Douglas J. Moo, An Introduction to the New Testament, tabela cronológica de Paulo."]},
{"id":"paul-rome-house-arrest","era_id":"romano","order":215,"title":"Paulo permanece em prisão domiciliar em Roma","year":61,"date_label":"c. 60–62 d.C.; dois anos mencionados em Atos","precision":"approximate_disputed","description":"Atos termina relatando que Paulo viveu por dois anos em alojamento próprio, recebendo visitantes e anunciando o reino de Deus sem impedimento. O texto não narra o resultado final do processo, uma libertação, uma segunda prisão ou sua morte. As datas 60–62 são uma reconstrução comum, mas outras cronologias são propostas.","references":["Atos 28:16–31"],"ranges":[["Atos",28,28]],"sources":["F. F. Bruce, The Book of the Acts; D. A. Carson e Douglas J. Moo, An Introduction to the New Testament, cronologia de Paulo."]},
{"id":"james-brother-jesus-execution","era_id":"romano","order":216,"title":"Tiago, irmão de Jesus, é executado em Jerusalém","year":62,"date_label":"62 d.C.; data transmitida por Josefo","precision":"well_attested","description":"Josefo relata que o sumo sacerdote Anano aproveitou um intervalo na administração romana para reunir um conselho e mandar executar Tiago, irmão de Jesus chamado Cristo, junto com outros. O episódio é uma fonte extrabíblica importante sobre a liderança da comunidade de Jerusalém. Não confundir este Tiago com Tiago, filho de Zebedeu, cuja morte é narrada em Atos 12.","references":["Josefo, Antiguidades Judaicas 20.9.1","Gálatas 1:19 (identificação de Tiago, irmão do Senhor)"],"ranges":[["Gálatas",1,1]],"sources":["Josefo, Antiguidades Judaicas 20.9.1; Oxford Classical Dictionary, James the Just."]},
{"id":"rome-fire-neronian-persecution","era_id":"romano","order":217,"title":"Incêndio de Roma e perseguição de Nero aos cristãos da cidade","year":64,"date_label":"64 d.C.; incêndio em julho e repressão posterior","precision":"well_attested","description":"Após o grande incêndio de Roma, Tácito relata que Nero atribuiu aos cristãos a responsabilidade e os submeteu a punições em Roma. A passagem documenta uma repressão local na capital; não prova, por si só, um decreto de perseguição uniforme em todo o Império. Tácito escreve décadas depois, e sua descrição deve ser lida como fonte romana hostil ao grupo.","references":["Tácito, Anais 15.38–44"],"ranges":[],"sources":["Tácito, Anais 15.38–44; Oxford Classical Dictionary, Nero; ESV Global Study Bible, New Testament Timeline."]},
{"id":"first-jewish-revolt","era_id":"romano","order":218,"title":"Começa a Primeira Revolta Judaica contra Roma","year":66,"date_label":"66 d.C.; início da guerra que culminaria em 70","precision":"well_attested","description":"A revolta contra Roma começa em meio a tensões fiscais, políticas, sociais e religiosas. A crise se intensifica após confrontos e a perda de controle romano em Jerusalém. Agripa II tenta dissuadir a população, segundo Josefo, mas não consegue impedir a guerra. Este marcador antecede a destruição de Jerusalém e do templo em 70 d.C., já registrada separadamente na cronologia.","references":["Josefo, Guerra dos Judeus 2.8–19","Contexto histórico de Marcos 13; Mateus 24; Lucas 21"],"ranges":[["Marcos",13,13],["Mateus",24,24],["Lucas",21,21]],"sources":["Josefo, Guerra dos Judeus 2.8–19; Oxford Classical Dictionary, Agrippa II; ESV Global Study Bible, New Testament Timeline."]},
{"id":"temple-70","era_id":"romano","order":220,"title":"Destruição de Jerusalém e do segundo templo","year":70,"date_label":"70 d.C.","precision":"well_attested","description":"Tropas romanas destroem Jerusalém e o templo durante a Primeira Guerra Judaico-Romana.","references":["Marcos 13","Mateus 24","Lucas 21"],"ranges":[["Marcos",13,13],["Mateus",24,24],["Lucas",21,21]],"sources":["Oxford Academic, Chronology, Oxford Handbook of Early Christian Studies."]},
{"id":"nt-james","era_id":"romano","order":230,"title":"Provável composição de Tiago","year":49,"date_label":"c. 40–62 d.C.; data muito debatida","precision":"plausible","description":"A carta de Tiago é frequentemente situada entre as décadas de 40 e 60 por leituras que a consideram muito antiga; outras propostas a colocam mais tarde no século I. A identificação do autor e o contexto social não permitem uma data exata.","references":["Tiago"],"ranges":[["Tiago",1,99]],"sources":["Benjamin L. Merkle, Introduction to the New Testament, The Gospel Coalition Biblical and Theological Commentary; Jonathan Bernier, Rethinking the Dates of the New Testament (Baker Academic, 2022)."]},
{"id":"nt-galatians","era_id":"romano","order":231,"title":"Provável composição de Gálatas","year":49,"date_label":"c. 48–55 d.C.; depende do destino e da cronologia de Paulo","precision":"approximate_disputed","description":"Gálatas pode ser uma das primeiras cartas paulinas. A data depende da identificação dos destinatários como igrejas da Galácia do Sul ou do Norte e da reconstrução das visitas de Paulo.","references":["Gálatas"],"ranges":[["Gálatas",1,99]],"sources":["Benjamin L. Merkle, Introduction to the New Testament, The Gospel Coalition Biblical and Theological Commentary; Jonathan Bernier, Rethinking the Dates of the New Testament (Baker Academic, 2022)."]},
{"id":"nt-1thess","era_id":"romano","order":232,"title":"Provável composição de 1 Tessalonicenses","year":50,"date_label":"c. 50–51 d.C.","precision":"well_attested","description":"Geralmente considerada a carta paulina preservada mais antiga, escrita durante a atividade de Paulo na região de Corinto.","references":["1 Tessalonicenses"],"ranges":[["1 Tessalonicenses",1,99]],"sources":["Benjamin L. Merkle, Introduction to the New Testament, The Gospel Coalition Biblical and Theological Commentary; Jonathan Bernier, Rethinking the Dates of the New Testament (Baker Academic, 2022)."]},
{"id":"nt-2thess","era_id":"romano","order":233,"title":"Provável composição de 2 Tessalonicenses","year":51,"date_label":"c. 50–52 d.C. (ou posterior, conforme autoria)","precision":"approximate_disputed","description":"A data depende da discussão sobre autoria: muitos a situam pouco depois de 1 Tessalonicenses; outros estudiosos entendem que é posterior e pseudônima.","references":["2 Tessalonicenses"],"ranges":[["2 Tessalonicenses",1,99]],"sources":["Benjamin L. Merkle, Introduction to the New Testament, The Gospel Coalition Biblical and Theological Commentary; Jonathan Bernier, Rethinking the Dates of the New Testament (Baker Academic, 2022)."]},
{"id":"nt-1cor","era_id":"romano","order":234,"title":"Provável composição de 1 Coríntios","year":55,"date_label":"c. 53–55 d.C.","precision":"well_attested","description":"Escrita por Paulo durante sua atividade em Éfeso, tratando de divisões, ética comunitária, culto, dons e ressurreição.","references":["1 Coríntios"],"ranges":[["1 Coríntios",1,99]],"sources":["Benjamin L. Merkle, Introduction to the New Testament, The Gospel Coalition Biblical and Theological Commentary; Jonathan Bernier, Rethinking the Dates of the New Testament (Baker Academic, 2022)."]},
{"id":"nt-2cor","era_id":"romano","order":235,"title":"Provável composição de 2 Coríntios","year":56,"date_label":"c. 55–56 d.C.","precision":"well_attested","description":"Relacionada à sequência de conflitos e reconciliação entre Paulo e a comunidade de Corinto; alguns estudiosos discutem se a carta preserva mais de uma unidade epistolar.","references":["2 Coríntios"],"ranges":[["2 Coríntios",1,99]],"sources":["Benjamin L. Merkle, Introduction to the New Testament, The Gospel Coalition Biblical and Theological Commentary; Jonathan Bernier, Rethinking the Dates of the New Testament (Baker Academic, 2022)."]},
{"id":"nt-romans","era_id":"romano","order":236,"title":"Provável composição de Romanos","year":57,"date_label":"c. 56–58 d.C.","precision":"well_attested","description":"Provavelmente escrita quando Paulo estava na região da Acaia, antes de sua viagem a Jerusalém. A carta apresenta sua exposição mais extensa do evangelho em diálogo com judeus e gentios.","references":["Romanos"],"ranges":[["Romanos",1,99]],"sources":["Benjamin L. Merkle, Introduction to the New Testament, The Gospel Coalition Biblical and Theological Commentary; Jonathan Bernier, Rethinking the Dates of the New Testament (Baker Academic, 2022)."]},
{"id":"nt-philippians","era_id":"romano","order":237,"title":"Provável composição de Filipenses","year":61,"date_label":"c. 54–62 d.C.; local de prisão debatido","precision":"approximate_disputed","description":"A carta é escrita da prisão. Roma é uma possibilidade tradicional, mas Éfeso e Cesareia também foram propostas; a data depende do local escolhido.","references":["Filipenses"],"ranges":[["Filipenses",1,99]],"sources":["Benjamin L. Merkle, Introduction to the New Testament, The Gospel Coalition Biblical and Theological Commentary; Jonathan Bernier, Rethinking the Dates of the New Testament (Baker Academic, 2022)."]},
{"id":"nt-philemon","era_id":"romano","order":238,"title":"Provável composição de Filemom","year":61,"date_label":"c. 54–62 d.C.; ligada à prisão de Paulo","precision":"approximate_disputed","description":"Bilhete pessoal associado a Colossenses em muitas reconstruções, mas a localização e a data exatas dependem da cronologia da prisão de Paulo.","references":["Filemom"],"ranges":[["Filemom",1,99]],"sources":["Benjamin L. Merkle, Introduction to the New Testament, The Gospel Coalition Biblical and Theological Commentary; Jonathan Bernier, Rethinking the Dates of the New Testament (Baker Academic, 2022)."]},
{"id":"nt-colossians","era_id":"romano","order":239,"title":"Provável composição de Colossenses","year":61,"date_label":"c. 60–62 d.C. na cronologia tradicional; autoria discutida","precision":"approximate_disputed","description":"Tradicionalmente atribuída a Paulo durante a prisão. Parte da pesquisa acadêmica questiona a autoria paulina direta e propõe data posterior.","references":["Colossenses"],"ranges":[["Colossenses",1,99]],"sources":["Benjamin L. Merkle, Introduction to the New Testament, The Gospel Coalition Biblical and Theological Commentary; Jonathan Bernier, Rethinking the Dates of the New Testament (Baker Academic, 2022)."]},
{"id":"nt-ephesians","era_id":"romano","order":240,"title":"Provável composição de Efésios","year":61,"date_label":"c. 60–62 d.C. na cronologia tradicional; autoria discutida","precision":"approximate_disputed","description":"A carta se apresenta como paulina e é frequentemente agrupada com as cartas da prisão. Muitos estudiosos discutem uma composição posterior por um discípulo paulino.","references":["Efésios"],"ranges":[["Efésios",1,99]],"sources":["Benjamin L. Merkle, Introduction to the New Testament, The Gospel Coalition Biblical and Theological Commentary; Jonathan Bernier, Rethinking the Dates of the New Testament (Baker Academic, 2022)."]},
{"id":"nt-mark","era_id":"romano","order":241,"title":"Provável composição de Marcos","year":68,"date_label":"c. 65–75 d.C.; frequentemente próximo de 70","precision":"approximate_disputed","description":"Em grande parte da pesquisa acadêmica, Marcos é o primeiro Evangelho escrito, em contexto próximo à guerra judaico-romana e à destruição do templo. Propostas anteriores também existem.","references":["Marcos"],"ranges":[["Marcos",1,99]],"sources":["Benjamin L. Merkle, Introduction to the New Testament, The Gospel Coalition Biblical and Theological Commentary; Jonathan Bernier, Rethinking the Dates of the New Testament (Baker Academic, 2022)."]},
{"id":"nt-hebrews","era_id":"romano","order":242,"title":"Provável composição de Hebreus","year":70,"date_label":"c. 60–95 d.C.; frequentemente antes ou perto de 70 em algumas propostas","precision":"approximate_disputed","description":"O escrito não identifica seu autor. A data é debatida; referências ao culto do templo são interpretadas de modos diferentes e não resolvem sozinhas a questão.","references":["Hebreus"],"ranges":[["Hebreus",1,99]],"sources":["Benjamin L. Merkle, Introduction to the New Testament, The Gospel Coalition Biblical and Theological Commentary; Jonathan Bernier, Rethinking the Dates of the New Testament (Baker Academic, 2022)."]},
{"id":"nt-matthew","era_id":"romano","order":243,"title":"Provável composição de Mateus","year":85,"date_label":"c. 80–90 d.C. na posição majoritária; propostas anteriores existem","precision":"approximate_disputed","description":"Muitos estudiosos situam Mateus depois de Marcos e após a guerra de 66–70, observando seu uso de Marcos e seu contexto judaico-cristão. Há propostas de data anterior.","references":["Mateus"],"ranges":[["Mateus",1,99]],"sources":["Benjamin L. Merkle, Introduction to the New Testament, The Gospel Coalition Biblical and Theological Commentary; Jonathan Bernier, Rethinking the Dates of the New Testament (Baker Academic, 2022)."]},
{"id":"nt-luke","era_id":"romano","order":244,"title":"Provável composição de Lucas","year":85,"date_label":"c. 80–90 d.C. na posição majoritária; propostas de 60–80","precision":"approximate_disputed","description":"A data depende da relação com Marcos e da interpretação do final de Atos. Alguns estudiosos propõem data anterior, inclusive antes de 70.","references":["Lucas"],"ranges":[["Lucas",1,99]],"sources":["Benjamin L. Merkle, Introduction to the New Testament, The Gospel Coalition Biblical and Theological Commentary; Jonathan Bernier, Rethinking the Dates of the New Testament (Baker Academic, 2022)."]},
{"id":"nt-acts","era_id":"romano","order":245,"title":"Provável composição de Atos","year":85,"date_label":"c. 80–90 d.C. na posição majoritária; propostas de 62–90","precision":"approximate_disputed","description":"A data depende da relação literária com Lucas e da leitura do encerramento do livro, que não narra o julgamento nem a morte de Paulo.","references":["Atos"],"ranges":[["Atos",1,99]],"sources":["Benjamin L. Merkle, Introduction to the New Testament, The Gospel Coalition Biblical and Theological Commentary; Jonathan Bernier, Rethinking the Dates of the New Testament (Baker Academic, 2022)."]},
{"id":"nt-1peter","era_id":"romano","order":246,"title":"Provável composição de 1 Pedro","year":63,"date_label":"c. 60–65 d.C. na leitura tradicional; propostas posteriores","precision":"approximate_disputed","description":"A carta se associa a Pedro e a comunidades da Ásia Menor. A autoria, o uso de secretário e o contexto de sofrimento são discutidos na pesquisa; algumas propostas a situam mais tarde no século I.","references":["1 Pedro"],"ranges":[["1 Pedro",1,99]],"sources":["Benjamin L. Merkle, Introduction to the New Testament, The Gospel Coalition Biblical and Theological Commentary; Jonathan Bernier, Rethinking the Dates of the New Testament (Baker Academic, 2022)."]},
{"id":"nt-jude","era_id":"romano","order":247,"title":"Provável composição de Judas","year":75,"date_label":"c. 65–90 d.C.; intervalo debatido","precision":"approximate_disputed","description":"A carta dialoga com tradições judaicas e enfrenta mestres considerados ameaçadores. Sua relação literária com 2 Pedro é importante para a datação e permanece discutida.","references":["Judas"],"ranges":[["Judas",1,99]],"sources":["Benjamin L. Merkle, Introduction to the New Testament, The Gospel Coalition Biblical and Theological Commentary; Jonathan Bernier, Rethinking the Dates of the New Testament (Baker Academic, 2022)."]},
{"id":"nt-john","era_id":"romano","order":248,"title":"Provável composição de João","year":95,"date_label":"c. 80–100 d.C.","precision":"approximate_disputed","description":"Muitos estudiosos situam o Evangelho no final do século I, possivelmente em etapas de composição. A relação entre o texto final e tradições anteriores é objeto de debate.","references":["João"],"ranges":[["João",1,99]],"sources":["Benjamin L. Merkle, Introduction to the New Testament, The Gospel Coalition Biblical and Theological Commentary; Jonathan Bernier, Rethinking the Dates of the New Testament (Baker Academic, 2022)."]},
{"id":"nt-1john","era_id":"romano","order":249,"title":"Provável composição de 1 João","year":95,"date_label":"c. 90–100 d.C.","precision":"approximate_disputed","description":"Frequentemente relacionada ao ambiente e à tradição do Evangelho de João, embora a relação exata entre os escritos joaninos seja discutida.","references":["1 João"],"ranges":[["1 João",1,99]],"sources":["Benjamin L. Merkle, Introduction to the New Testament, The Gospel Coalition Biblical and Theological Commentary; Jonathan Bernier, Rethinking the Dates of the New Testament (Baker Academic, 2022)."]},
{"id":"nt-2john","era_id":"romano","order":250,"title":"Provável composição de 2 João","year":95,"date_label":"c. 90–100 d.C.","precision":"approximate_disputed","description":"A breve carta é geralmente situada no mesmo ambiente joanino de 1 João e do Evangelho, sem consenso sobre a ordem precisa de composição.","references":["2 João"],"ranges":[["2 João",1,99]],"sources":["Benjamin L. Merkle, Introduction to the New Testament, The Gospel Coalition Biblical and Theological Commentary; Jonathan Bernier, Rethinking the Dates of the New Testament (Baker Academic, 2022)."]},
{"id":"nt-3john","era_id":"romano","order":251,"title":"Provável composição de 3 João","year":95,"date_label":"c. 90–100 d.C.","precision":"approximate_disputed","description":"A carta reflete conflitos de liderança e hospitalidade em comunidades cristãs. Sua data é normalmente associada ao conjunto joanino.","references":["3 João"],"ranges":[["3 João",1,99]],"sources":["Benjamin L. Merkle, Introduction to the New Testament, The Gospel Coalition Biblical and Theological Commentary; Jonathan Bernier, Rethinking the Dates of the New Testament (Baker Academic, 2022)."]},
{"id":"nt-revelation","era_id":"romano","order":252,"title":"Provável composição de Apocalipse","year":95,"date_label":"c. 90–96 d.C. na datação domicianista; alternativa nos anos 60","precision":"approximate_disputed","description":"A datação no reinado de Domiciano é amplamente defendida, mas existe uma proposta minoritária que situa o livro no período de Nero ou pouco depois. As imagens do livro devem ser lidas no contexto de suas primeiras comunidades da Ásia Menor.","references":["Apocalipse"],"ranges":[["Apocalipse",1,99]],"sources":["Benjamin L. Merkle, Introduction to the New Testament, The Gospel Coalition Biblical and Theological Commentary; Jonathan Bernier, Rethinking the Dates of the New Testament (Baker Academic, 2022)."]},
{"id":"nt-1timothy","era_id":"romano","order":253,"title":"Provável composição de 1 Timóteo","year":64,"date_label":"c. 62–67 d.C. na leitura tradicional; frequentemente posterior na pesquisa crítica","precision":"approximate_disputed","description":"A carta se apresenta como instrução de Paulo a Timóteo. Muitos estudiosos que questionam a autoria paulina direta a situam no final do século I ou início do II; outros defendem a data tradicional.","references":["1 Timóteo"],"ranges":[["1 Timóteo",1,99]],"sources":["Benjamin L. Merkle, Introduction to the New Testament, The Gospel Coalition Biblical and Theological Commentary; Jonathan Bernier, Rethinking the Dates of the New Testament (Baker Academic, 2022)."]},
{"id":"nt-titus","era_id":"romano","order":254,"title":"Provável composição de Tito","year":64,"date_label":"c. 62–67 d.C. na leitura tradicional; frequentemente posterior na pesquisa crítica","precision":"approximate_disputed","description":"Como 1 Timóteo, sua data depende fortemente da discussão sobre autoria das cartas pastorais. A proposta tradicional a associa aos últimos anos de Paulo.","references":["Tito"],"ranges":[["Tito",1,99]],"sources":["Benjamin L. Merkle, Introduction to the New Testament, The Gospel Coalition Biblical and Theological Commentary; Jonathan Bernier, Rethinking the Dates of the New Testament (Baker Academic, 2022)."]},
{"id":"nt-2timothy","era_id":"romano","order":255,"title":"Provável composição de 2 Timóteo","year":65,"date_label":"c. 64–67 d.C. na leitura tradicional; frequentemente posterior na pesquisa crítica","precision":"approximate_disputed","description":"A carta apresenta Paulo em prisão e próxima do fim da vida. A pesquisa discute se é testemunho direto dos últimos anos do apóstolo ou composição posterior em sua tradição.","references":["2 Timóteo"],"ranges":[["2 Timóteo",1,99]],"sources":["Benjamin L. Merkle, Introduction to the New Testament, The Gospel Coalition Biblical and Theological Commentary; Jonathan Bernier, Rethinking the Dates of the New Testament (Baker Academic, 2022)."]},
{"id":"nt-2peter","era_id":"romano","order":256,"title":"Provável composição de 2 Pedro","year":110,"date_label":"c. 80–120 d.C. em muitas propostas críticas; data anterior em leituras tradicionais","precision":"approximate_disputed","description":"É frequentemente considerada o escrito mais tardio do Novo Testamento na pesquisa crítica, em parte pela relação com Judas e pela referência à geração apostólica. Leituras tradicionais defendem autoria e data petrinas no século I.","references":["2 Pedro"],"ranges":[["2 Pedro",1,99]],"sources":["Benjamin L. Merkle, Introduction to the New Testament, The Gospel Coalition Biblical and Theological Commentary; Jonathan Bernier, Rethinking the Dates of the New Testament (Baker Academic, 2022)."]},
{"id":"nt-composition-overview","era_id":"romano","order":270,"title":"Panorama: composição dos 27 livros do Novo Testamento","year":90,"date_label":"c. 48–115 d.C.; síntese de propostas acadêmicas","precision":"approximate_disputed","description":"Os marcadores individuais desta linha apresentam intervalos prováveis para cada livro, não datas exatas. A cronologia de consenso mais comum situa as cartas paulinas autênticas nos anos 50, Marcos por volta de 65–75, Mateus e Lucas/Atos em torno de 80–90 e a literatura joanina e 2 Pedro entre o final do século I e início do II. Há propostas de composição mais antiga, como a defendida por Jonathan Bernier, e leituras tradicionais que atribuem mais livros diretamente aos apóstolos. A posição e a data de cada livro devem ser avaliadas individualmente.","references":["Cartas paulinas","Evangelhos","Atos","Apocalipse"],"ranges":[],"sources":["Oxford Academic, Chronology, Oxford Handbook of Early Christian Studies."]},
{"id":"nicaea","era_id":"igreja_antiga","order":265,"title":"Concílio de Niceia","year":325,"date_label":"325 d.C.","precision":"well_attested","description":"Convocado sob Constantino, tratou da controvérsia ariana e da relação do Filho com o Pai.","references":[],"ranges":[],"sources":["Christian History Institute, Important Events in Church History."]},
{"id":"edict-milan","era_id":"igreja_antiga","order":260,"title":"Edito de Milão","year":313,"date_label":"313 d.C.","precision":"well_attested","description":"Acordo associado a Constantino e Licínio que estabeleceu tolerância religiosa e favoreceu a liberdade de culto dos cristãos no Império Romano.","references":[],"ranges":[],"sources":["A Companion to Byzantium, seção Some Relevant Dates."]},
{"id":"constantinople","era_id":"igreja_antiga","order":280,"title":"Concílio de Constantinopla","year":381,"date_label":"381 d.C.","precision":"well_attested","description":"Reafirma a fé nicena e contribui para formulações trinitárias recebidas por amplas tradições cristãs.","references":[],"ranges":[],"sources":["Christian History Institute, Important Events in Church History."]},
{"id":"ephesus","era_id":"igreja_antiga","order":290,"title":"Concílio de Éfeso","year":431,"date_label":"431 d.C.","precision":"well_attested","description":"Concílio importante nas controvérsias cristológicas da Igreja antiga.","references":[],"ranges":[],"sources":["Christian History Institute, Important Events in Church History."]},
{"id":"chalcedon","era_id":"igreja_antiga","order":295,"title":"Concílio de Calcedônia","year":451,"date_label":"451 d.C.","precision":"well_attested","description":"Formulação cristológica que se tornou referência para diversas tradições, embora não tenha sido recebida por todas.","references":[],"ranges":[],"sources":["Christian History Institute, Important Events in Church History."]},
{"id":"clement-corinth-letter","era_id":"igreja_antiga","order":200,"title":"Primeira carta de Clemente aos coríntios","year":96,"date_label":"c. 90–100 d.C.; frequentemente situada nos anos 90","precision":"approximate","record_type":"historical_context","description":"A comunidade de Roma envia uma carta à igreja de Corinto em meio a uma crise de liderança e conflito comunitário. O escrito é uma das mais antigas fontes cristãs extra-bíblicas preservadas e integra a coleção tradicional dos Pais Apostólicos; sua autoria e data são tratadas com cautela.","references":[],"ranges":[],"sources":["Cambridge University Press, The Cambridge Companion to the Apostolic Fathers; 1 Clemente."]},
{"id":"pliny-trajan-christians","era_id":"igreja_antiga","order":205,"title":"Plínio, o Jovem, consulta Trajano sobre os cristãos","year":112,"date_label":"c. 111–113 d.C.","precision":"approximate","record_type":"historical_context","description":"Como governador da Bitínia-Ponto, Plínio consulta o imperador Trajano sobre como lidar com pessoas acusadas de serem cristãs. A correspondência e a resposta imperial são testemunhos não cristãos importantes sobre práticas comunitárias e procedimentos romanos; não descrevem uma perseguição geral uniforme em todo o império.","references":[],"ranges":[],"sources":["Plínio, o Jovem, Epístolas 10.96–97; Cambridge History of Christianity, Origins to Constantine."]},
{"id":"ignatius-letters-martyrdom","era_id":"igreja_antiga","order":210,"title":"Cartas e martírio de Inácio de Antioquia","year":110,"date_label":"c. 98–117 d.C.; frequentemente situado no reinado de Trajano","precision":"approximate_disputed","record_type":"historical_context","description":"As cartas atribuídas a Inácio, escritas durante sua viagem sob custódia rumo a Roma, oferecem testemunho sobre comunidades cristãs da Ásia Menor, liderança episcopal, unidade e martírio. A data exata, o percurso e alguns detalhes da tradição de seu martírio são discutidos.","references":[],"ranges":[],"sources":["Cartas de Inácio de Antioquia; Cambridge University Press, The Cambridge Companion to the Apostolic Fathers."]},
{"id":"polycarp-martyrdom","era_id":"igreja_antiga","order":215,"title":"Martírio de Policarpo de Esmirna","year":155,"date_label":"c. 155–156 d.C.; data debatida","precision":"approximate_disputed","record_type":"historical_context","description":"A comunidade de Esmirna preserva o relato do martírio de seu bispo Policarpo. O texto conhecido como Martírio de Policarpo é uma das primeiras narrativas cristãs de martírio preservadas; a data exata é discutida nas fontes antigas e na pesquisa moderna.","references":[],"ranges":[],"sources":["Martírio de Policarpo; Eusébio, História Eclesiástica 4.15; Cambridge University Press, The Cambridge History of Early Christian Literature."]},
{"id":"justin-martyrdom","era_id":"igreja_antiga","order":220,"title":"Justino Mártir é executado em Roma","year":165,"date_label":"c. 165 d.C.","precision":"approximate","record_type":"historical_context","description":"Justino, filósofo cristão e autor de apologias dirigidas às autoridades e ao público romano, é executado com companheiros. O episódio é conhecido por uma narrativa antiga de martírio, embora a data seja aproximada.","references":[],"ranges":[],"sources":["Atos de Justino e seus companheiros; Cambridge History of Early Christian Literature."]},
{"id":"lyons-vienne-persecution","era_id":"igreja_antiga","order":225,"title":"Perseguição às comunidades de Lião e Vienne","year":177,"date_label":"177 d.C.","precision":"well_attested","record_type":"historical_context","description":"Cristãos das comunidades de Lião e Vienne, na Gália, sofrem prisão, violência e execuções. A principal narrativa preservada está em uma carta da comunidade transmitida por Eusébio; o episódio mostra como ações locais podiam produzir perseguições severas sem constituir ainda uma política imperial contínua.","references":[],"ranges":[],"sources":["Eusébio, História Eclesiástica 5.1; Cambridge History of Christianity, Origins to Constantine."]},
{"id":"severan-persecution","era_id":"igreja_antiga","order":230,"title":"Medidas repressivas durante Septímio Severo","year":202,"date_label":"202–203 d.C.; alcance e aplicação debatidos","precision":"approximate_disputed","record_type":"historical_context","description":"Fontes cristãs associam o período a medidas contra conversões ao cristianismo e ao judaísmo e a episódios de repressão em regiões como África e Egito. A extensão de um suposto edito geral e sua aplicação concreta são discutidas; não se deve transformar todos os martírios locais em uma única campanha uniforme.","references":[],"ranges":[],"sources":["Eusébio, História Eclesiástica 6.1; Cambridge History of Christianity, Origins to Constantine."]},
{"id":"decian-persecution","era_id":"igreja_antiga","order":235,"title":"Perseguição de Décio e certificados de sacrifício","year":250,"date_label":"249–251 d.C.; medidas centrais em 250","precision":"well_attested","record_type":"historical_context","description":"O imperador Décio exige que habitantes do império realizem sacrifícios públicos, documentados por certificados conhecidos como libelli. A medida atinge cristãos em escala imperial e provoca prisões, mortes, fugas e debates posteriores sobre como receber de volta aqueles que haviam cedido. Não foi simplesmente uma ordem para procurar e executar todo cristão.","references":[],"ranges":[],"sources":["J. B. Rives, The Decree of Decius and the Religion of Empire, Journal of Roman Studies; papiros dos libelli; Eusébio, História Eclesiástica 6.39."]},
{"id":"valerian-persecution","era_id":"igreja_antiga","order":240,"title":"Perseguição sob Valeriano","year":258,"date_label":"257–260 d.C.","precision":"well_attested","record_type":"historical_context","description":"Valeriano promulga medidas dirigidas especialmente contra lideranças cristãs e reuniões de culto. Entre os mortos está Cipriano de Cartago, em 258. A política perde força após a captura do imperador pelos persas e a mudança de governo sob Galiano.","references":[],"ranges":[],"sources":["Cambridge History of Christianity, Persecutions: Genesis and Legacy; Cipriano, cartas e Atas de seu martírio."]},
{"id":"great-persecution","era_id":"igreja_antiga","order":245,"title":"Grande Perseguição de Diocleciano","year":303,"date_label":"303–311 d.C.; continuidade desigual conforme a região","precision":"well_attested","record_type":"historical_context","description":"A partir de 303, decretos imperiais determinam a destruição de igrejas, confisco e queima de escritos cristãos, prisão de integrantes do clero e exigências de sacrifício. A intensidade e a duração variam entre as regiões e ao longo da Tetrarquia; no Oriente, a repressão se prolonga além de sua suspensão no Ocidente.","references":[],"ranges":[],"sources":["Eusébio, História Eclesiástica, livro 8; Lactâncio, Sobre a morte dos perseguidores; Cambridge History of Christianity, Persecutions: Genesis and Legacy."]},
{"id":"galerius-toleration","era_id":"igreja_antiga","order":250,"title":"Edito de tolerância de Galério","year":311,"date_label":"311 d.C.","precision":"well_attested","record_type":"historical_context","description":"Pouco antes de morrer, Galério publica um edito que encerra oficialmente a perseguição em seu domínio e permite aos cristãos voltar a se reunir, sob condições. O texto reconhece que as tentativas de compelir os cristãos não alcançaram o resultado esperado; a situação ainda varia em partes do império.","references":[],"ranges":[],"sources":["Lactâncio, Sobre a morte dos perseguidores 34; Eusébio, História Eclesiástica 8.17; Cambridge History of Christianity."]},
{"id":"milvian-bridge","era_id":"igreja_antiga","order":255,"title":"Constantino vence a batalha da Ponte Mílvia","year":312,"date_label":"312 d.C.","precision":"well_attested","record_type":"historical_context","description":"Constantino derrota Maxêncio perto de Roma e consolida seu controle sobre o Ocidente. A associação da vitória a uma experiência religiosa de Constantino é transmitida por fontes cristãs posteriores com versões diferentes; a batalha é um marco político importante no caminho para a mudança da política imperial em relação aos cristãos.","references":[],"ranges":[],"sources":["Lactâncio, Sobre a morte dos perseguidores 44; Eusébio, Vida de Constantino 1.28–31; estudos modernos sobre Constantino."]},
{"id":"pachomian-monasticism","era_id":"igreja_antiga","order":262,"title":"Desenvolvimento do monaquismo comunitário no Egito","year":320,"date_label":"c. 320–350 d.C.; processo gradual","precision":"approximate","record_type":"historical_context","description":"Pachômio organiza comunidades monásticas cenobíticas no Egito, nas quais monges vivem sob regras e trabalho comuns. O movimento não surge de uma única fundação isolada: formas ascéticas individuais e comunitárias já se desenvolviam, e a tradição posterior associa a Pachômio papel decisivo na organização cenobítica.","references":[],"ranges":[],"sources":["Pachômio, regras e tradição biográfica; Cambridge Companion to Orthodox Christian Theology, chronology of the Eastern Churches."]},
{"id":"edict-thessalonica","era_id":"igreja_antiga","order":275,"title":"Edito de Tessalônica","year":380,"date_label":"380 d.C.","precision":"well_attested","record_type":"historical_context","description":"Teodósio I, Graciano e Valentiniano II determinam que a fé nicena seja a referência religiosa imperial. O edito marca uma mudança decisiva na relação entre poder imperial e cristianismo, mas não significa que toda a população tenha se tornado cristã de imediato nem que práticas religiosas anteriores tenham desaparecido instantaneamente.","references":[],"ranges":[],"sources":["Código Teodosiano 16.1.2; Oxford Handbook of Religion and Europe, Chronology."]},
{"id":"jerome-vulgate","era_id":"igreja_antiga","order":285,"title":"Jerônimo trabalha na tradução latina das Escrituras","year":390,"date_label":"c. 382–405 d.C.; processo em etapas","precision":"approximate","record_type":"historical_context","description":"Jerônimo revisa os Evangelhos em latim e traduz grande parte do Antigo Testamento a partir do hebraico, em um trabalho desenvolvido ao longo de anos. A chamada Vulgata não foi produzida de uma só vez nem corresponde a uma única edição concluída em uma data precisa.","references":[],"ranges":[],"sources":["Jerônimo, cartas e prefácios bíblicos; Oxford Handbook of Religion and Europe, Chronology."]},
{"id":"sack-of-rome-410","era_id":"igreja_antiga","order":288,"title":"Saque de Roma pelos visigodos","year":410,"date_label":"410 d.C.","precision":"well_attested","record_type":"historical_context","description":"As forças de Alarico saqueiam Roma. O acontecimento provoca ampla reflexão sobre a fragilidade do poder romano e o lugar dos cristãos na sociedade imperial; torna-se um dos contextos para a composição de A Cidade de Deus, de Agostinho, iniciada nos anos seguintes.","references":[],"ranges":[],"sources":["Agostinho, A Cidade de Deus; Oxford Handbook of Religion and Europe, Chronology."]},
{"id":"hagia-sophia-rebuilt","era_id":"igreja_antiga","order":305,"title":"Reconstrução da basílica de Santa Sofia em Constantinopla","year":537,"date_label":"537 d.C.","precision":"well_attested","record_type":"historical_context","description":"A grande igreja de Santa Sofia, reconstruída sob o imperador Justiniano, é dedicada em Constantinopla. O edifício torna-se um marco da arquitetura e da vida litúrgica imperial bizantina.","references":[],"ranges":[],"sources":["Cambridge Companion to Orthodox Christian Theology, chronology of the Eastern Churches; Procópio, Buildings."]},
{"id":"constantinople-ii","era_id":"igreja_antiga","order":310,"title":"Segundo Concílio de Constantinopla","year":553,"date_label":"553 d.C.","precision":"well_attested","record_type":"historical_context","description":"Convocado sob Justiniano, o concílio debate os chamados Três Capítulos e procura lidar com disputas cristológicas que continuavam após Calcedônia. Sua recepção foi desigual e gerou tensões, especialmente em partes do Ocidente.","references":[],"ranges":[],"sources":["Atas do Segundo Concílio de Constantinopla; Catholic University of America, Theology and Religious Studies Research Guide: Councils of the Church."]},
{"id":"schism","era_id":"medieval","order":570,"title":"Cisma entre Oriente e Ocidente","year":1054,"date_label":"1054 d.C. (marco convencional de processo mais longo)","precision":"approximate","description":"Legados romanos e o patriarca Miguel Cerulário trocam excomunhões em Constantinopla. 1054 vira marco convencional de um afastamento gradual por Filioque, primazia, liturgia, jurisdição e política; comunhão e cooperação não cessam de uma vez em todos os lugares.","references":[],"ranges":[],"sources":["Bula de excomunhão de Humberto de Silva Candida; ata sinodal de Miguel Cerulário; cartas de Leão IX e Cerulário."]},
{"id":"lateran","era_id":"medieval","order":615,"title":"Quarto Concílio de Latrão","year":1215,"date_label":"1215 d.C.","precision":"well_attested","description":"Inocêncio III reúne um grande concílio ocidental que trata de eucaristia e transubstanciação, reforma clerical, confissão anual, cruzada, dissidência e relações com judeus. É marco da igreja latina medieval, não concílio recebido do mesmo modo pelo Oriente.","references":[],"ranges":[],"sources":["Constituições do Quarto Concílio de Latrão (1215); cartas de Inocêncio III."]},
{"id":"constantinople-fall","era_id":"medieval","order":645,"title":"Queda de Constantinopla","year":1453,"date_label":"1453 d.C.","precision":"well_attested","description":"Mehmed II conquista Constantinopla e Constantino XI morre na defesa da cidade. O império bizantino termina, cristãos orientais passam a viver sob governo otomano com estatutos variados e a cidade se torna capital otomana.","references":[],"ranges":[],"sources":["Tratados de Münster e Osnabrück (1648); atas das negociações de Vestfália."]},
{"id":"reformation","era_id":"reforma","order":700,"title":"Marco convencional do início da Reforma Protestante","year":1517,"date_label":"1517 d.C.","precision":"well_attested","description":"As 95 teses de Lutero são usadas como marco tradicional; a Reforma teve antecedentes e desenvolvimentos plurais.","references":[],"ranges":[],"sources":["Christian History Institute, Important Events in Church History."]},
{"id":"worms","era_id":"reforma","order":710,"title":"Dieta de Worms","year":1521,"date_label":"1521 d.C.","precision":"well_attested","description":"Lutero é convocado perante a Dieta de Worms; episódio marcante da Reforma alemã.","references":[],"ranges":[],"sources":["Christian History Institute, Important Events in Church History."]},
{"id":"augsburg-confession","era_id":"reforma","order":740,"title":"Confissão de Augsburgo","year":1530,"date_label":"1530 d.C.","precision":"well_attested","description":"Documento confessional central do luteranismo, apresentado na Dieta de Augsburgo.","references":[],"ranges":[],"sources":["Christian History Institute, Important Events in Church History."]},
{"id":"calvin-institutes","era_id":"reforma","order":755,"title":"Primeira edição das Institutas de Calvino","year":1536,"date_label":"1536 d.C.","precision":"well_attested","description":"João Calvino publica a primeira edição de sua obra Institutas da Religião Cristã, que teria novas edições e ampliações posteriores.","references":[],"ranges":[],"sources":["Christian History Institute, Important Events in Church History."]},
{"id":"trent","era_id":"reforma","order":780,"title":"Concílio de Trento","year":1545,"date_label":"1545–1563 d.C.","precision":"well_attested","description":"Concílio que promove reformas e define posições doutrinárias católicas em meio às controvérsias da Reforma.","references":[],"ranges":[],"sources":["Christian History Institute, Important Events in Church History."]},
{"id":"synod-dort","era_id":"reforma","order":855,"title":"Sínodo de Dort","year":1618,"date_label":"1618–1619 d.C.","precision":"well_attested","description":"Sínodo reformado que respondeu à controvérsia remonstrante e produziu os Cânones de Dort, documento importante na tradição reformada.","references":[],"ranges":[],"sources":["Christian History Institute, Important Events in Church History."]},
{"id":"westphalia","era_id":"reforma","order":875,"title":"Paz de Vestfália","year":1648,"date_label":"1648 d.C.","precision":"well_attested","description":"Acordos encerram a Guerra dos Trinta Anos e reorganizam relações políticas e confessionais na Europa.","references":[],"ranges":[],"sources":["Jorge Sfrantzes; Miguel Critóbulo; Leonardo de Quios; fontes otomanas sobre a conquista."]},
{"id":"oxford","era_id":"moderna","order":350,"title":"Movimento de Oxford","year":1833,"date_label":"A partir de 1833 d.C.","precision":"well_attested","description":"Movimento de renovação anglicana que buscou recuperar aspectos da tradição histórica da Igreja.","references":[],"ranges":[],"sources":["Christian History Institute, Important Events in Church History."]},
{"id":"wesley","era_id":"pos_reforma","order":990,"title":"Experiência religiosa de John Wesley em Aldersgate","year":1738,"date_label":"1738 d.C.","precision":"well_attested","description":"Experiência de Wesley em Aldersgate, frequentemente considerada marco em sua trajetória espiritual e no desenvolvimento do metodismo.","references":[],"ranges":[],"sources":["Christian History Institute, Important Events in Church History; Christian History Institute, Important Events Chronological Listing."]},
{"id":"fundamentals","era_id":"moderna","order":360,"title":"Publicação de The Fundamentals","year":1910,"date_label":"1910–1915 d.C.","precision":"well_attested","description":"Série de ensaios que se tornou referência na história do fundamentalismo protestante e dos debates teológicos modernos.","references":[],"ranges":[],"sources":["Christian History Institute, Important Events in Church History."]},
{"id":"azusa","era_id":"moderna","order":365,"title":"Avivamento da Rua Azusa","year":1906,"date_label":"1906 d.C.","precision":"well_attested","description":"Reuniões de avivamento em Los Angeles associadas ao desenvolvimento do movimento pentecostal moderno e à sua expansão internacional.","references":[],"ranges":[],"sources":["Christian History Institute, Important Events in Church History; The Christian History Timeline."]},
{"id":"edinburgh","era_id":"moderna","order":366,"title":"Conferência Missionária de Edimburgo","year":1910,"date_label":"1910 d.C.","precision":"well_attested","description":"Conferência missionária internacional realizada na Escócia, importante marco do movimento missionário protestante e do movimento ecumênico moderno.","references":[],"ranges":[],"sources":["The Christian History Timeline, Christian History Institute."]},
{"id":"barmen","era_id":"contemporanea","order":370,"title":"Declaração de Barmen","year":1934,"date_label":"1934 d.C.","precision":"well_attested","description":"Declaração da Igreja Confessante na Alemanha contra a subordinação da Igreja à ideologia nacional-socialista.","references":[],"ranges":[],"sources":["Christian History Institute, Important Events in Church History."]},
{"id":"vatican-ii","era_id":"contemporanea","order":380,"title":"Concílio Vaticano II","year":1962,"date_label":"1962–1965 d.C.","precision":"well_attested","description":"Concílio que promoveu mudanças importantes na Igreja Católica Romana e em suas relações com o mundo e outras tradições cristãs.","references":[],"ranges":[],"sources":["Christian History Institute, Important Events in Church History."]}
]

EVENTS.append({"id":"genealogy-chronology","era_id":"genealogias","order":10,"title":"Cronologia das genealogias de Gênesis","year":None,"date_label":"Anos relativos; cálculo baseado no texto massorético","precision":"textual_calculation","description":"As idades de geração e os totais de vida de Gênesis 5 e 11 permitem calcular intervalos de vida e identificar contemporâneos. O cálculo não equivale a uma datação arqueológica ou a um calendário histórico absoluto.","references":["Gênesis 5:1–32","Gênesis 7:6","Gênesis 9:28–29","Gênesis 11:10–32","Gênesis 12:4","Atos 7:4"],"ranges":[["Gênesis",5,5],["Gênesis",11,11],["Atos",7,7]],"sources":["Texto massorético: Gênesis 5 e 11; Gênesis 7:6; 9:28–29; 12:4; Atos 7:4."]})
EVENTS.append({"id":"genealogy-flood","era_id":"genealogias","order":20,"title":"O dilúvio — Noé aos 600 anos","year":1656,"date_label":"Ano relativo 1656; cálculo massorético","precision":"textual_calculation","description":"Noé tinha 600 anos quando as águas do dilúvio vieram sobre a terra. Como seu nascimento é calculado no ano relativo 1056 a partir das idades de Gênesis 5, o início do dilúvio é situado no ano 1656 nesta reconstrução.","references":["Gênesis 7:6","Gênesis 8:13–14","Gênesis 9:28–29"],"ranges":[["Gênesis",7,7]],"sources":["Gênesis 5:28–32; 7:6; 9:28–29."]})
EVENTS.append({"id":"genealogy-methuselah-death","era_id":"genealogias","order":21,"title":"Morte calculada de Matusalém","year":1656,"date_label":"Ano relativo 1656; cálculo massorético","precision":"textual_calculation","description":"Somando os 187 anos de Enoque ao gerar Matusalém e os 969 anos de vida de Matusalém, sua morte cai no ano relativo 1656 — o mesmo ano calculado para o início do dilúvio. Gênesis registra as idades, mas não afirma que Matusalém morreu nas águas nem descreve a circunstância de sua morte.","references":["Gênesis 5:21–27","Gênesis 7:6"],"ranges":[["Gênesis",5,5]],"sources":["Cálculo a partir das idades registradas no texto massorético de Gênesis 5; não é uma data histórica absoluta."]})


# Acontecimentos complementares: ministério de Jesus, missão apostólica,
# formação histórica da Igreja e movimentos cristãos posteriores.
EVENTS.extend([
  {"id":"jesus-birth","era_id":"romano","order":187,"title":"Nascimento de Jesus","year":-5,"date_label":"Provavelmente entre 6 e 4 a.C.; ano exato desconhecido","precision":"approximate_disputed","description":"Os relatos de Mateus e Lucas situam o nascimento de Jesus no contexto do reinado de Herodes, o Grande. Como Herodes morreu provavelmente em 4 a.C., o nascimento costuma ser situado alguns anos antes da era cristã; a data exata permanece desconhecida.","references":["Mateus 1:18–2:23","Lucas 1:5; 2:1–7"],"ranges":[["Mateus",1,2],["Lucas",1,2]],"sources":["Mateus 2:1; Lucas 1:5; 2:1–7; cronologias históricas do reinado de Herodes, o Grande."]},
  {"id":"jesus-baptism","era_id":"romano","order":193,"title":"Batismo de Jesus e início do ministério público","year":27,"date_label":"c. 27–29 d.C.; data aproximada","precision":"approximate_disputed","description":"Jesus é batizado por João e inicia seu ministério público. Lucas relaciona o início da atividade de João ao décimo quinto ano de Tibério; a conversão desse marco em ano absoluto depende da contagem dos anos de reinado e da cronologia adotada.","references":["Mateus 3:13–17","Marcos 1:9–11","Lucas 3:1–23","João 1:19–34"],"ranges":[["Mateus",3,3],["Marcos",1,1],["Lucas",3,3],["João",1,1]],"sources":["Evangelhos; Lucas 3:1–23; cronologia do reinado de Tibério César."]},
  {"id":"jesus-crucifixion-resurrection","era_id":"romano","order":195,"title":"Crucificação e ressurreição de Jesus","year":30,"date_label":"30 ou 33 d.C.; propostas principais","precision":"approximate_disputed","description":"Jesus é executado sob a autoridade de Pôncio Pilatos e, segundo o testemunho central do Novo Testamento, ressuscita ao terceiro dia. A maioria das reconstruções situa a crucificação em 30 ou 33 d.C.; a linha não transforma uma das propostas em certeza.","references":["Mateus 27–28","Marcos 15–16","Lucas 23–24","João 19–20","1 Coríntios 15:3–8"],"ranges":[["Mateus",27,28],["Marcos",15,16],["Lucas",23,24],["João",19,20],["1 Coríntios",15,15]],"sources":["Relatos da paixão e ressurreição nos quatro Evangelhos; 1 Coríntios 15:3–8; estudos cronológicos do ministério de Jesus."]},
  {"id":"paul-conversion","era_id":"romano","order":197,"title":"Conversão e chamado de Paulo","year":34,"date_label":"c. 33–36 d.C.; cronologia aproximada","precision":"approximate_disputed","description":"Paulo passa de perseguidor da comunidade cristã a proclamador de Jesus como Messias. Gálatas e Atos oferecem marcos relativos, mas a data exata depende da reconstrução dos anos entre a conversão, as visitas a Jerusalém e o concílio.","references":["Atos 9:1–30","Atos 22:3–21","Atos 26:9–20","Gálatas 1:11–24"],"ranges":[["Atos",9,9],["Atos",22,22],["Atos",26,26],["Gálatas",1,1]],"sources":["Atos 9; 22; 26; Gálatas 1:11–24; cronologias das viagens de Paulo."]},
  {"id":"paul-first-journey","era_id":"romano","order":199,"title":"Primeira viagem missionária de Paulo e Barnabé","year":46,"date_label":"c. 46–48 d.C.; reconstrução aproximada","precision":"approximate_disputed","description":"Paulo e Barnabé partem de Antioquia, passam por Chipre e regiões da Ásia Menor e anunciam o evangelho em diversas cidades. A viagem estabelece comunidades que aparecem depois nas cartas paulinas.","references":["Atos 13–14"],"ranges":[["Atos",13,14]],"sources":["Atos 13–14; cronologias históricas das viagens paulinas."]},
  {"id":"paul-second-journey","era_id":"romano","order":201,"title":"Segunda viagem missionária de Paulo","year":49,"date_label":"c. 49–52 d.C.; reconstrução aproximada","precision":"approximate_disputed","description":"Paulo atravessa a Ásia Menor e alcança a Macedônia e a Acaia, com a participação de Silas e, em parte do percurso, Timóteo e Lucas. A missão leva a mensagem cristã a centros como Filipos, Tessalônica, Bereia, Atenas e Corinto.","references":["Atos 15:36–18:22","1 Tessalonicenses 1:1","1 Coríntios 1:14–17"],"ranges":[["Atos",15,18]],"sources":["Atos 15:36–18:22; cartas paulinas e cronologias do ministério de Paulo."]},
  {"id":"paul-third-journey","era_id":"romano","order":202,"title":"Terceira viagem missionária de Paulo","year":53,"date_label":"c. 53–57 d.C.; reconstrução aproximada","precision":"approximate_disputed","description":"Paulo fortalece comunidades na Galácia e na Frígia e permanece por longo período em Éfeso. A viagem inclui passagens pela Macedônia e Grécia e termina com seu retorno a Jerusalém.","references":["Atos 18:23–21:17","1 Coríntios 16:8–9","2 Coríntios 2:12–13"],"ranges":[["Atos",18,21]],"sources":["Atos 18:23–21:17; 1 Coríntios 16:8–9; 2 Coríntios 2:12–13."]},
  {"id":"paul-arrest-jerusalem","era_id":"romano","order":211,"title":"Paulo é preso em Jerusalém","year":57,"date_label":"c. 57 d.C.; data aproximada","precision":"approximate_disputed","description":"Após chegar a Jerusalém, Paulo é preso em meio a um tumulto no templo. O episódio inicia a sequência de custódia, audiências e transferência que o levará a Roma.","references":["Atos 21:17–23:35"],"ranges":[["Atos",21,23]],"sources":["Atos 21:17–23:35; cronologia da administração de Félix e Festo."]},
  {"id":"gospel-john-community","era_id":"romano","order":280,"title":"Consolidação das comunidades e tradições joaninas","year":90,"date_label":"Final do século I; datação e etapas de composição debatidas","precision":"approximate_disputed","description":"O Evangelho de João e as cartas joaninas são geralmente situados no contexto das últimas décadas do século I, embora sua relação literária, autoria e sequência de composição sejam debatidas. O marco não pressupõe que todos os escritos tenham sido produzidos no mesmo ano.","references":["João 20:30–31","1 João 1:1–4","2 João 1:1","3 João 1:1"],"ranges":[["João",20,21],["1 João",1,5],["2 João",1,1],["3 João",1,1]],"sources":["Prólogos e conclusões dos escritos joaninos; introduções acadêmicas ao corpus joanino."]},
  {"id": "apostles-destiny", "era_id": "romano", "order": 285, "title": "Destino dos apóstolos: o fim da geração apostólica", "year": 95, "date_label": "c. 44–100 d.C.; mortes e tradições ao longo da segunda metade do século I", "precision": "approximate_disputed", "description": "Atos narra a morte de Tiago, filho de Zebedeu, e para antes do fim dos demais apóstolos. Este registro reúne, apóstolo por apóstolo, o que o Novo Testamento diz, o que as fontes antigas preservam e o que é tradição posterior ou lenda — sem vender certeza onde a evidência não alcança. É a ponte entre a geração apostólica e os Padres apostólicos do período seguinte.", "references": ["Atos 12:1–2", "Atos 1:26", "João 21:18–23", "1 Clemente 5", "Eusébio, História Eclesiástica 2–3"], "ranges": [["Atos", 1, 1], ["Atos", 12, 12], ["João", 21, 21]], "sources": ["Novo Testamento; 1 Clemente 5; Inácio; Policarpo; Papias citado por Eusébio, História Eclesiástica; Josefo, Antiguidades Judaicas 20.200; Atos apócrifos e tradições posteriores nomeados como tais no conteúdo completo."]},
  {"id":"didache","era_id":"igreja_antiga","order":390,"title":"Circulação da Didaquê","year":100,"date_label":"Final do século I ou início do século II; datação debatida","precision":"approximate_disputed","description":"A Didaquê, também chamada Ensino dos Doze Apóstolos, preserva orientações sobre ética, batismo, jejum, oração, eucaristia e liderança comunitária. É uma das testemunhas mais importantes da vida e da prática de algumas comunidades cristãs antigas; não integra o cânon do Novo Testamento.","references":[],"ranges":[],"sources":["Didaquê 1–16; estudos acadêmicos sobre a literatura cristã do século I e II."]},
  {"id":"marcion-controversy","era_id":"igreja_antiga","order":400,"title":"Controvérsia de Marcião em Roma","year":144,"date_label":"c. 140–150 d.C.; data aproximada","precision":"approximate_disputed","description":"Marcião promove uma interpretação que rejeita as Escrituras judaicas e propõe uma coleção restrita de escritos cristãos. A controvérsia impulsiona debates sobre a relação entre Antigo e Novo Testamento e sobre os textos lidos pelas igrejas. Não se deve tratá-la como causa única ou instantânea da formação do cânon.","references":[],"ranges":[],"sources":["Irineu, Contra as Heresias 1.27; Tertuliano, Contra Marcião; estudos sobre a formação do cânon."]},
  {"id":"muratorian-fragment","era_id":"igreja_antiga","order":410,"title":"Testemunho do Fragmento Muratoriano","year":180,"date_label":"Final do século II; datação e origem discutidas","precision":"approximate_disputed","description":"O Fragmento Muratoriano apresenta uma lista antiga de escritos reconhecidos e discutidos em uma comunidade cristã. É evidência importante de que a delimitação de coleções de escritos cristãos ocorreu gradualmente e não de uma só vez.","references":[],"ranges":[],"sources":["Fragmento Muratoriano; estudos históricos sobre a formação do cânon do Novo Testamento."]},
  {"id":"origen-caesarea","era_id":"igreja_antiga","order":420,"title":"Atividade de Orígenes em Alexandria e Cesareia","year":230,"date_label":"Primeira metade do século III; atividade ao longo de décadas","precision":"approximate","description":"Orígenes desenvolve trabalho exegético, teológico e textual de grande influência, incluindo a comparação de versões do texto hebraico e grego nas Héxaplas. Sua obra evidencia a diversidade de debates e práticas intelectuais no cristianismo antigo.","references":[],"ranges":[],"sources":["Orígenes, obras exegéticas e fragmentos das Héxaplas; Eusébio, História Eclesiástica 6."]},
  {"id":"nicaea-canon-27-context","era_id":"igreja_antiga","order":430,"title":"Debates sobre listas de livros cristãos no século IV","year":367,"date_label":"367 d.C.; carta festal de Atanásio","precision":"well_attested","description":"Na Carta Festal 39, Atanásio apresenta a lista dos 27 livros do Novo Testamento que corresponde ao cânon amplamente recebido nas tradições cristãs posteriores. Outras comunidades e tradições ainda registravam diferenças; o processo histórico de recepção não se resume a uma única decisão conciliar.","references":[],"ranges":[],"sources":["Atanásio, Carta Festal 39 (367 d.C.); Eusébio, História Eclesiástica 3.25."]},
  {"id":"carthage-canon","era_id":"igreja_antiga","order":440,"title":"Concílio de Cartago e lista de livros bíblicos","year":397,"date_label":"397 d.C.; concílio regional no Norte da África","precision":"well_attested","description":"Um concílio regional em Cartago registra uma lista de livros bíblicos recebidos naquela comunidade. O testemunho é importante para a história da recepção do cânon no Ocidente latino, mas não deve ser descrito como se um concílio universal tivesse criado sozinho a Bíblia cristã.","references":[],"ranges":[],"sources":["Cânones de Cartago (397), em coleções de cânones africanos; estudos históricos da recepção do cânon."]},
  {"id":"gregory-great","era_id":"medieval","order":500,"title":"Pontificado de Gregório Magno","year":590,"date_label":"590–604 d.C.","precision":"well_attested","description":"Gregório I exerce o episcopado de Roma em um período de transformações políticas e pastorais no Ocidente. Sua atuação influencia a organização e a liturgia da Igreja latina e a missão enviada à Inglaterra.","references":[],"ranges":[],"sources":["Gregório Magno, cartas e obras pastorais; estudos sobre a Antiguidade tardia e o início da Idade Média."]},
  {"id":"islam-emergence","era_id":"medieval","order":510,"title":"Surgimento do Islã e expansão inicial","year":610,"date_label":"A partir de c. 610; expansão política a partir da década de 630","precision":"approximate","description":"O surgimento do Islã na Arábia e a expansão dos primeiros califados transformam o cenário político e religioso do Oriente Próximo, Norte da África e Mediterrâneo. As relações entre comunidades cristãs e autoridades muçulmanas variaram conforme região e período.","references":[],"ranges":[],"sources":["Fontes históricas tardo-antigas e islâmicas; estudos acadêmicos sobre o surgimento do Islã e o Mediterrâneo medieval."]},
  {"id":"charlemagne-coronation","era_id":"medieval","order":540,"title":"Coroação imperial de Carlos Magno","year":800,"date_label":"800 d.C.","precision":"well_attested","description":"Carlos Magno é coroado imperador em Roma pelo papa Leão III. O episódio simboliza uma nova configuração das relações entre poder político e Igreja no Ocidente latino; sua interpretação e significado foram disputados por contemporâneos e historiadores.","references":[],"ranges":[],"sources":["Anais Reais Francos; fontes sobre a coroação de 800 e o império carolíngio."]},
  {"id":"cyril-methodius-mission","era_id":"medieval","order":550,"title":"Missão de Cirilo e Metódio entre os povos eslavos","year":863,"date_label":"A partir de 863 d.C.","precision":"well_attested","description":"Os irmãos Cirilo e Metódio iniciam missão na Grande Morávia, contribuindo para a tradução de textos cristãos e o desenvolvimento de tradições litúrgicas em língua eslava. O episódio evidencia a diversidade linguística e cultural da expansão cristã.","references":[],"ranges":[],"sources":["Fontes hagiográficas antigas sobre Cirilo e Metódio; estudos da cristianização dos povos eslavos."]},
  {"id":"augustine-canterbury-mission","era_id":"medieval","order":505,"title":"Missão de Agostinho de Cantuária na Inglaterra","year":597,"date_label":"597 d.C.; chegada a Kent","precision":"well_attested","description":"Gregório Magno envia Agostinho e monges romanos a Kent. A missão se estabelece em Cantuária e interage com cristãos britânicos já existentes e com missionários irlandeses, num processo de cristianização mais amplo que uma única chegada.","references":[],"ranges":[],"sources":["Beda, História Eclesiástica do Povo Inglês 1.23-33; Gregório Magno, Registrum 11.56."]},
  {"id":"whitby-synod","era_id":"medieval","order":515,"title":"Sínodo de Whitby e o cálculo da Páscoa","year":664,"date_label":"664 d.C.","precision":"well_attested","description":"Na Nortúmbria, o rei Oswiu decide seguir o cálculo romano da Páscoa e a tonsura romana, em vez dos costumes associados a Iona. Beda apresenta o debate como escolha de unidade e autoridade, não como desaparecimento instantâneo das tradições célticas.","references":[],"ranges":[],"sources":["Beda, História Eclesiástica 3.25; Vida de Wilfrido de Estêvão de Ripon."]},
  {"id":"constantinople-iii","era_id":"medieval","order":520,"title":"Terceiro Concílio de Constantinopla e o monotelifismo","year":680,"date_label":"680-681 d.C.","precision":"well_attested","description":"O concílio condena o monotelifismo e confessa duas vontades e operações em Cristo, divina e humana, sem oposição pecaminosa. Também anatematiza o papa Honório I por cartas consideradas favoráveis à fórmula condenada, fato debatido nas leituras posteriores sobre autoridade papal.","references":[],"ranges":[],"sources":["Atas do Concílio de Constantinopla III; Máximo, o Confessor, Disputa com Pirro; cartas de Honório I."]},
  {"id":"islam-iberia-tours","era_id":"medieval","order":525,"title":"Expansão islâmica na Ibéria e batalha de Tours/Poitiers","year":711,"date_label":"711-732 d.C.","precision":"approximate","description":"Forças muçulmanas vencem o reino visigótico e grande parte da Península Ibérica passa a governos islâmicos, com comunidades cristãs e judaicas sob estatutos variados. Em 732, Carlos Martel derrota uma expedição omíada perto de Tours/Poitiers; o alcance estratégico da batalha é debatido.","references":[],"ranges":[],"sources":["Crônica Mozarábica de 754; fontes árabes posteriores; estudos da Ibéria omíada e da Gália franca."]},
  {"id":"iconoclasm-nicaea-ii","era_id":"medieval","order":530,"title":"Crise iconoclasta e Segundo Concílio de Niceia","year":726,"date_label":"726-787 d.C.; crise mais longa","precision":"approximate","description":"Imperadores bizantinos restringem ou destroem ícones; defensores distinguem veneração relativa da adoração devida só a Deus. Niceia II (787) restaura a veneração dos ícones, mas a controvérsia continua até 843 e sua recepção ocidental é complexa.","references":[],"ranges":[],"sources":["Atas de Niceia II (787); João Damasceno, Discursos contra os que caluniam as imagens; Teodoro Estudita, Antirréticos."]},
  {"id":"pepin-donation","era_id":"medieval","order":535,"title":"Doação de Pepino e os Estados Papais","year":754,"date_label":"754-756 d.C.","precision":"well_attested","description":"Pepino, o Breve, intervém na Itália contra os lombardos e entrega territórios ao papa Estêvão II. O acordo fortalece o poder temporal papal e a aliança franco-papal, com consequências duradouras para igreja e política ocidental.","references":[],"ranges":[],"sources":["Liber Pontificalis, vida de Estêvão II; Codex Carolinus; estudos dos Estados Papais."]},
  {"id":"triumph-orthodoxy","era_id":"medieval","order":545,"title":"Restauração dos ícones: Triunfo da Ortodoxia","year":843,"date_label":"843 d.C.","precision":"well_attested","description":"Sob a imperatriz Teodora e o patriarca Metódio, Constantinopla restaura publicamente os ícones e encerra a segunda fase iconoclasta. A festa do Triunfo da Ortodoxia guarda essa memória na tradição oriental.","references":[],"ranges":[],"sources":["Sinódico da Ortodoxia; Teófanes Continuado; estudos do iconoclasmo bizantino."]},
  {"id":"photian-schism-filioque","era_id":"medieval","order":555,"title":"Cisma fociano e a controvérsia do Filioque","year":867,"date_label":"867-879 d.C.; processo mais longo","precision":"approximate","description":"Fócio de Constantinopla e o papa Nicolau I entram em conflito por jurisdição, missão na Bulgária e a adição ocidental Filioque ao credo. Concílios rivais depõem e restauram Fócio; a reconciliação de 879-880 não resolve definitivamente a questão teológica.","references":[],"ranges":[],"sources":["Fócio, Mistagogia do Espírito Santo e cartas; atas de Constantinopla IV (869-870) e do concílio de 879-880."]},
  {"id":"cluny-reform","era_id":"medieval","order":560,"title":"Fundação de Cluny e reforma monástica","year":910,"date_label":"910 d.C.; expansão nos séculos X-XI","precision":"well_attested","description":"Guilherme da Aquitânia funda Cluny com ampla autonomia em relação a senhores locais e ao bispo. A rede cluniacense promove disciplina, liturgia e reforma, mas também acumula riqueza e poder, gerando críticas posteriores.","references":[],"ranges":[],"sources":["Carta de fundação de Cluny (910); costumes cluniacenses; estudos do monaquismo medieval."]},
  {"id":"rus-baptism","era_id":"medieval","order":565,"title":"Batismo de Vladimir e cristianização da Rus de Kiev","year":988,"date_label":"988 d.C.; processo gradual","precision":"approximate","description":"Vladimir de Kiev adota o cristianismo de tradição bizantina e promove batismos em Kiev. A cristianização da Rus é gradual e combina aliança política, missão, tradução e práticas anteriores; a narrativa da escolha das religiões é posterior e deve ser lida com cautela.","references":[],"ranges":[],"sources":["Crônica Primária (Povest vremennykh let); fontes bizantinas; estudos da Rus de Kiev."]},
  {"id":"canossa-investiture","era_id":"medieval","order":575,"title":"Canossa e a Querela das Investiduras","year":1077,"date_label":"1075-1122 d.C.; Canossa em 1077","precision":"well_attested","description":"Gregório VII e Henrique IV disputam quem investe bispos e abades e qual autoridade prevalece. A penitência de Canossa é episódio famoso, mas o conflito continua até a Concordata de Worms (1122), que distingue investidura espiritual e direitos temporais.","references":[],"ranges":[],"sources":["Gregório VII, Dictatus Papae e Registrum; Concordata de Worms (1122); crônicas contemporâneas."]},
  {"id":"universities-scholastic-beginnings","era_id":"medieval","order":580,"title":"Universidades e o nascimento da escolástica","year":1088,"date_label":"c.1088-século XII; processo","precision":"approximate","description":"Escolas urbanas e corporações de mestres e estudantes ganham forma em Bolonha, Paris, Oxford e outros centros. O método escolástico organiza perguntas, autoridades e objeções para ensinar teologia, direito, medicina e artes.","references":[],"ranges":[],"sources":["Estatutos universitários medievais; Abelardo, Sic et Non; Pedro Lombardo, Sentenças."]},
  {"id":"clermont-first-crusade","era_id":"medieval","order":585,"title":"Clermont e a Primeira Cruzada","year":1095,"date_label":"1095-1099 d.C.","precision":"well_attested","description":"Urbano II convoca uma expedição armada em auxílio aos cristãos orientais e pela libertação de Jerusalém. A resposta inclui peregrinação armada, interesses políticos e violência contra judeus na Europa e contra muçulmanos e cristãos no caminho e em Jerusalém.","references":[],"ranges":[],"sources":["Versões do discurso de Urbano II em crônicas; Gesta Francorum; Fulquério de Chartres; fontes árabes e judaicas."]},
  {"id":"anselm-cur-deus-homo","era_id":"medieval","order":590,"title":"Anselmo e Cur Deus Homo: por que Deus se fez homem?","year":1098,"date_label":"1094-1098 d.C.","precision":"well_attested","description":"Anselmo de Cantuária argumenta que a reconciliação humana exige alguém verdadeiramente Deus e verdadeiramente homem. Sua linguagem de satisfação influencia profundamente a teologia ocidental e é debatida até hoje.","references":[],"ranges":[],"sources":["Anselmo, Cur Deus Homo; Proslogion; cartas de Anselmo."]},
  {"id":"jerusalem-crusader-kingdom","era_id":"medieval","order":595,"title":"Reino cruzado de Jerusalém e seus vizinhos","year":1099,"date_label":"1099-1187 d.C.","precision":"well_attested","description":"Após a conquista de Jerusalém em 1099, formam-se estados latinos no Levante em relação de guerra, comércio e aliança com vizinhos muçulmanos, bizantinos e cristãos orientais. Saladino retoma Jerusalém em 1187.","references":[],"ranges":[],"sources":["Guilherme de Tiro, História; Ibn al-Athir; fontes latinas, árabes, armênias e siríacas."]},
  {"id":"cathars-waldensians-repression","era_id":"medieval","order":600,"title":"Cátaros, valdenses e a repressão à dissidência","year":1170,"date_label":"c.1170-1209 d.C.; processos distintos","precision":"approximate","description":"Movimentos de pobreza apostólica e grupos dualistas desafiam a igreja latina no sul da França e norte da Itália. Respostas vão de debate e incorporação à excomunhão, cruzada albigense e mecanismos inquisitoriais; as fontes perseguidoras exigem leitura crítica.","references":[],"ranges":[],"sources":["Atos do Terceiro Concílio de Latrão (1179); Pedro de Vaux-de-Cernay; fontes valdenses e registros inquisitoriais posteriores."]},
  {"id":"fourth-crusade-1204","era_id":"medieval","order":605,"title":"Quarta Cruzada e o saque de Constantinopla","year":1204,"date_label":"1204 d.C.","precision":"well_attested","description":"Cruzados e venezianos conquistam e saqueiam Constantinopla, capital cristã oriental, e instalam um império latino. O episódio aprofunda a ruptura Oriente-Ocidente e é lembrado de modos muito diferentes nas tradições.","references":[],"ranges":[],"sources":["Geoffroy de Villehardouin; Roberto de Clari; Nicetas Coniates, História; cartas de Inocêncio III."]},
  {"id":"mendicant-orders","era_id":"medieval","order":610,"title":"Franciscanos e dominicanos: ordens mendicantes","year":1209,"date_label":"1209-1216 d.C.; aprovações iniciais","precision":"well_attested","description":"Francisco de Assis e Domingos de Gusmão inspiram ordens que vivem de esmolas, pregam nas cidades e entram nas universidades. Elas renovam piedade e missão, mas também geram conflitos com clero secular e entre si.","references":[],"ranges":[],"sources":["Regra de São Francisco; Tomás de Celano; constituições dominicanas; Jordão da Saxônia."]},
  {"id":"aquinas-summa","era_id":"medieval","order":620,"title":"Tomás de Aquino e a Suma Teológica","year":1265,"date_label":"1265-1274 d.C.; obra inacabada","precision":"well_attested","description":"Tomás compõe uma síntese de teologia que usa Escritura, Padres e filosofia aristotélica em forma de questões disputadas. A Suma influencia o catolicismo e o diálogo teológico, sem encerrar debates escolásticos nem ser consenso de todas as tradições.","references":[],"ranges":[],"sources":["Tomás de Aquino, Suma Teológica; Suma contra os Gentios; comentários bíblicos."]},
  {"id":"lyons-ii-union","era_id":"medieval","order":625,"title":"Segundo Concílio de Lião e a tentativa de união","year":1274,"date_label":"1274 d.C.","precision":"well_attested","description":"Representantes bizantinos aceitam uma fórmula de união com Roma sob Miguel VIII, incluindo o Filioque e primazia papal. A união é rejeitada por grande parte do clero e povo bizantino e desfeita politicamente poucos anos depois.","references":[],"ranges":[],"sources":["Atas e constituições de Lião II; Jorge Paquimeres; cartas de Miguel VIII e Gregório X."]},
  {"id":"avignon-papacy","era_id":"medieval","order":630,"title":"Papado de Avignon e a crise da autoridade papal","year":1309,"date_label":"1309-1377 d.C.; antecedente em 1302","precision":"well_attested","description":"Após conflito com a França e a bula Unam Sanctam, os papas residem em Avignon por quase sete décadas. Administração e finanças se centralizam; críticos denunciam cativeiro babilônico, enquanto historiadores também veem governo eficaz e cultura de corte.","references":[],"ranges":[],"sources":["Bonifácio VIII, Unam Sanctam (1302); registros papais de Avignon; Petrarca, cartas."]},
  {"id":"western-schism","era_id":"medieval","order":635,"title":"Cisma do Ocidente: papas rivais","year":1378,"date_label":"1378-1417 d.C.","precision":"well_attested","description":"Eleições contestadas produzem obediências rivais em Roma e Avignon, depois também Pisa. O escândalo abala a credibilidade papal e fortalece conciliarismo e reformas nacionais até Constança.","references":[],"ranges":[],"sources":["Atas e tratados conciliares; Dietrich de Nieheim; Jean Gerson, obras sobre unidade da igreja."]},
  {"id":"constance-hus","era_id":"medieval","order":640,"title":"Concílio de Constança, Wycliffe e Jan Hus","year":1415,"date_label":"1414-1418 d.C.; Hus executado em 1415","precision":"well_attested","description":"Constança encerra o cisma ocidental, condena teses de Wycliffe e Hus e entrega Hus à execução apesar do salvo-conduto imperial. Hussitas resistem militar e teologicamente; leituras católicas, ortodoxas e evangélicas do episódio divergem.","references":[],"ranges":[],"sources":["Atas de Constança; Jan Hus, De Ecclesia e cartas; John Wycliffe, De Ecclesia."]},
  {"id":"printing-gutenberg-bible","era_id":"medieval","order":650,"title":"Imprensa de tipos móveis e a Bíblia de Gutenberg","year":1455,"date_label":"c.1450-1455 d.C.","precision":"approximate","description":"Oficinas de Mainz imprimem a Bíblia latina em larga escala para os padrões da época. A imprensa acelera circulação de textos bíblicos, clássicos e polêmicos, preparando condições culturais da Reforma sem determiná-la sozinha.","references":[],"ranges":[],"sources":["Bíblia de Gutenberg (exemplares sobreviventes); documentos de Mainz; estudos da história do livro."]},
  {"id":"spanish-inquisition-expulsion","era_id":"medieval","order":655,"title":"Inquisição espanhola e expulsão dos judeus","year":1478,"date_label":"1478-1492 d.C.","precision":"well_attested","description":"Os Reis Católicos obtêm autorização para uma inquisição sob forte controle régio e, após a queda de Granada, ordenam a expulsão dos judeus que não se convertessem. Conversos, judeus e depois muçulmanos sofrem vigilância, processos e exílio.","references":[],"ranges":[],"sources":["Bula Exigit sincerae devotionis (1478); Édito de Expulsão (1492); processos inquisitoriais e fontes judaicas."]},
  {"id":"erasmus-new-testament","era_id":"medieval","order":660,"title":"Erasmo publica o Novo Testamento grego","year":1516,"date_label":"1516 d.C.","precision":"well_attested","description":"Erasmo publica em Basileia o texto grego do Novo Testamento com tradução latina e anotações, usando manuscritos disponíveis e pressa editorial. Humanistas e reformadores usam a obra; Erasmo permanece católico e critica abusos sem aderir à Reforma protestante.","references":[],"ranges":[],"sources":["Erasmo, Novum Instrumentum (1516), prefácios e anotações; correspondência de Erasmo."]},
  {"id":"anabaptist-beginnings","era_id":"reforma","order":730,"title":"Início do movimento anabatista em Zurique","year":1525,"date_label":"1525 d.C.; marco convencional","precision":"well_attested","description":"Um grupo de reformadores em Zurique realiza batismos de adultos após profissão de fé, marco tradicional do início do movimento anabatista. O movimento se diversifica em comunidades e correntes distintas, não devendo ser reduzido a uma única organização.","references":[],"ranges":[],"sources":["Fontes da Reforma suíça; estudos históricos sobre os movimentos anabatistas do século XVI."]},
  {"id":"english-reformation","era_id":"reforma","order":750,"title":"Ruptura institucional da Igreja da Inglaterra com Roma","year":1534,"date_label":"1534 d.C.; Atos de Supremacia","precision":"well_attested","description":"O Parlamento inglês aprova o Ato de Supremacia, reconhecendo o monarca como autoridade suprema da Igreja da Inglaterra. A reforma inglesa teve etapas posteriores e mudanças doutrinárias durante diferentes reinados.","references":[],"ranges":[],"sources":["Ato de Supremacia de 1534; fontes parlamentares e estudos da Reforma inglesa."]},
  {"id":"westminster-assembly","era_id":"reforma","order":870,"title":"Assembleia de Westminster","year":1643,"date_label":"1643–1653 d.C.; período de reuniões","precision":"well_attested","description":"A Assembleia de Westminster produz documentos confessionais e catequéticos de grande influência em tradições presbiterianas e reformadas, incluindo a Confissão de Fé e os Catecismos de Westminster.","references":[],"ranges":[],"sources":["Confissão de Fé de Westminster; Catecismos Maior e Breve; registros históricos da Assembleia."]},
  {"id":"first-great-awakening","era_id":"pos_reforma","order":985,"title":"Primeiro Grande Despertamento","year":1734,"date_label":"Décadas de 1730–1740; datas variam conforme a região","precision":"approximate","description":"Movimentos de renovação e pregação associados, entre outros, a Jonathan Edwards, George Whitefield e outros líderes alcançam comunidades na América do Norte e nas Ilhas Britânicas. O fenômeno não foi um evento único nem teve uma liderança centralizada.","references":[],"ranges":[],"sources":["Sermões e escritos de Jonathan Edwards e George Whitefield; estudos históricos dos avivamentos atlânticos do século XVIII."]},
  {"id":"carey-modern-missions","era_id":"pos_reforma","order":1045,"title":"William Carey e a organização missionária batista moderna","year":1792,"date_label":"1792 d.C.; marco convencional do movimento missionário protestante moderno","precision":"well_attested","description":"A publicação do apelo missionário de William Carey e a formação da Sociedade Missionária Batista marcam um momento importante da organização de missões protestantes transoceânicas. O movimento missionário moderno teve antecedentes e múltiplas tradições.","references":[],"ranges":[],"sources":["William Carey, An Enquiry into the Obligations of Christians to Use Means for the Conversion of the Heathens (1792); registros da Baptist Missionary Society."]},
  {"id":"british-foreign-bible-society","era_id":"moderna","order":348,"title":"Fundação da Sociedade Bíblica Britânica e Estrangeira","year":1804,"date_label":"1804 d.C.","precision":"well_attested","description":"A sociedade é fundada em Londres para ampliar a circulação das Escrituras em diferentes línguas e regiões. O movimento das sociedades bíblicas se torna um componente importante da história da tradução, impressão e distribuição da Bíblia.","references":[],"ranges":[],"sources":["Registros históricos da British and Foreign Bible Society; estudos sobre sociedades bíblicas e tradução das Escrituras."]},
  {"id":"world-council-churches","era_id":"contemporanea","order":372,"title":"Fundação do Conselho Mundial de Igrejas","year":1948,"date_label":"1948 d.C.; assembleia de fundação em Amsterdã","precision":"well_attested","description":"Igrejas de diversas tradições fundam o Conselho Mundial de Igrejas, institucionalizando uma importante expressão do movimento ecumênico moderno. Nem todas as igrejas cristãs participam do organismo, e sua composição não representa a totalidade do cristianismo.","references":[],"ranges":[],"sources":["Documentos constitutivos e registros da assembleia de Amsterdã do Conselho Mundial de Igrejas (1948)."]},
  {"id":"charismatic-renewal","era_id":"contemporanea","order":374,"title":"Expansão da renovação carismática em igrejas históricas","year":1960,"date_label":"A partir de 1960; expansão ao longo das décadas seguintes","precision":"approximate","description":"Experiências e práticas associadas ao movimento carismático se difundem em comunidades anglicanas, luteranas, presbiterianas, católicas e outras tradições. O fenômeno apresenta expressões variadas e não deve ser confundido integralmente com o pentecostalismo clássico.","references":[],"ranges":[],"sources":["Relatos históricos e estudos acadêmicos sobre a renovação carismática do século XX."]},
  {"id":"lausanne-covenant","era_id":"contemporanea","order":376,"title":"Congresso Internacional de Evangelização Mundial em Lausanne","year":1974,"date_label":"1974 d.C.","precision":"well_attested","description":"O congresso reúne participantes de diferentes países e tradições evangélicas e produz o Pacto de Lausanne, documento influente sobre evangelização mundial, missão e responsabilidade cristã no mundo.","references":[],"ranges":[],"sources":["Pacto de Lausanne (1974); documentos do Congresso Internacional de Evangelização Mundial."]}
]);


EVENTS.extend([
  {"id":"daniel-nebuchadnezzar-dream","era_id":"reinos","order":124,"title":"Daniel interpreta o sonho da estátua de Nabucodonosor","year":-603,"date_label":"c. 603 a.C.; segundo ano de Nabucodonosor segundo a contagem narrativa de Daniel","precision":"approximate_disputed","description":"Daniel interpreta o sonho do rei sobre uma grande estátua formada por diferentes materiais. A narrativa apresenta uma sequência de reinos e afirma que o Deus de Israel estabelece um reino que não será destruído. A conversão do segundo ano de Nabucodonosor em ano absoluto depende da contagem de seus anos de reinado.","references":["Daniel 2:1–49"],"ranges":[["Daniel",2,2]],"sources":["Daniel 2:1–49; cronologias do reinado de Nabucodonosor II e convenções de contagem dos anos régios."]},
  {"id":"daniel-fall-babylon","era_id":"persa","order":130,"title":"Queda da Babilônia no reinado de Belsazar","year":-539,"date_label":"539 a.C.; conquista persa da Babilônia","precision":"well_attested","description":"Daniel 5 narra o banquete de Belsazar, a inscrição interpretada por Daniel e a queda do reino. A conquista de Babilônia por Ciro II em 539 a.C. é historicamente atestada; a identificação e a posição de Belsazar no governo neobabilônico são corroboradas por fontes cuneiformes, embora ele não tenha sido o último rei formal da Babilônia.","references":["Daniel 5:1–31"],"ranges":[["Daniel",5,5]],"sources":["Daniel 5; Crônica de Nabonido; documentos cuneiformes sobre Belsazar e a conquista persa de Babilônia."]},
  {"id":"daniel-lions-den","era_id":"persa","order":133,"title":"Daniel na cova dos leões","year":-538,"date_label":"Contexto narrativo do início do domínio medo-persa; data exata não estabelecida","precision":"approximate_disputed","description":"Daniel continua servindo sob a administração do novo regime e é lançado na cova dos leões por causa de sua prática de oração. O relato menciona Dario, o medo; sua identificação histórica e a relação do episódio com a sucessão de Ciro são debatidas. A data indicada é apenas uma referência contextual aproximada.","references":["Daniel 6:1–28"],"ranges":[["Daniel",6,6]],"sources":["Daniel 6; estudos históricos e exegéticos sobre Dario, o medo, e a transição babilônico-persa."]},
  {"id":"daniel-final-visions","era_id":"persa","order":134,"title":"Visões finais de Daniel no período de Ciro","year":-536,"date_label":"Terceiro ano de Ciro; c. 536 a.C. em uma reconstrução usual","precision":"approximate","description":"Daniel 10–12 situa a visão final no terceiro ano de Ciro, rei da Pérsia. O texto oferece um marco régio explícito, embora a conversão para o calendário moderno dependa da cronologia e da contagem dos anos de reinado.","references":["Daniel 10:1–12:13"],"ranges":[["Daniel",10,12]],"sources":["Daniel 10:1–12:13; cronologia do reinado de Ciro II."]}
]);

# Reforma e Contrarreforma (2026-12-27): continuação cronológica após a
# Idade Média, de 1517 à Paz de Vestfália, no mesmo padrão de conteúdo
# completo no próprio evento.
EVENTS.extend([
  {"id": "leipzig-debate", "era_id": "reforma", "order": 705, "title": "Debate de Leipzig: autoridade da Escritura e dos concílios", "year": 1519, "date_label": "1519 d.C.", "precision": "well_attested", "description": "Em Leipzig, Lutero debate com João Eck e afirma que concílios podem errar e que a Escritura é a autoridade final acima de papa e concílios. O debate transforma uma disputa sobre indulgências em ruptura sobre quem guarda a fé.", "references": [], "ranges": [], "sources": ["Atas do Debate de Leipzig (1519); Lutero, Resolutio sobre a autoridade do papa; Eck, Obelisci."]},
  {"id": "luther-german-new-testament", "era_id": "reforma", "order": 715, "title": "Lutero traduz o Novo Testamento para o alemão", "year": 1522, "date_label": "1522 d.C.; Bíblia completa em 1534", "precision": "well_attested", "description": "Refugiado no castelo de Wartburg, Lutero traduz o Novo Testamento do grego de Erasmo para um alemão que o povo entende. A Bíblia na língua do povo vira o motor popular da Reforma e molda a própria língua alemã.", "references": [], "ranges": [], "sources": ["Lutero, Septembertestament (1522); Carta sobre a arte de traduzir (1530)."]},
  {"id": "zurich-disputations", "era_id": "reforma", "order": 720, "title": "Disputas de Zurique e a reforma de Zuínglio", "year": 1523, "date_label": "1523 d.C.; processo até 1525", "precision": "well_attested", "description": "O conselho de Zurique convoca disputas públicas e decide pela pregação de Zuínglio: imagens removidas, missa substituída pela ceia memorial e clero podendo casar. Nasce a reforma suíça, mais radical na forma que a de Lutero.", "references": [], "ranges": [], "sources": ["Zuínglio, 67 Artigos (1523); atas das disputas de Zurique."]},
  {"id": "peasants-war", "era_id": "reforma", "order": 725, "title": "Guerra dos Camponeses e Thomas Müntzer", "year": 1524, "date_label": "1524–1525 d.C.", "precision": "well_attested", "description": "Camponeses alemães se levantam contra senhores e impostos invocando o evangelho; Lutero condena a revolta e os príncipes a esmagam com dezenas de milhares de mortos. Müntzer é executado e a Reforma aprende, a custo de sangue, a se separar da revolução social.", "references": [], "ranges": [], "sources": ["Doze Artigos dos camponeses (1525); Lutero, Contra as hordas salteadoras e assassinas dos camponeses; Müntzer, sermões e cartas."]},
  {"id": "marburg-colloquy", "era_id": "reforma", "order": 735, "title": "Colóquio de Marburgo: Lutero e Zuínglio dividem-se na ceia", "year": 1529, "date_label": "1529 d.C.", "precision": "well_attested", "description": "Filipe de Hesse reúne Lutero e Zuínglio para unir os protestantes; concordam em 14 artigos e dividem-se no 15º, a presença de Cristo na ceia. A mesa que deveria unir marca a fronteira entre luteranos e reformados.", "references": [], "ranges": [], "sources": ["Artigos de Marburgo (1529); relatos do colóquio."]},
  {"id": "munster-anabaptists", "era_id": "reforma", "order": 745, "title": "Münster anabatista radical e sua queda", "year": 1534, "date_label": "1534–1535 d.C.", "precision": "well_attested", "description": "Anabatistas apocalípticos tomam Münster, impõem batismo adulto, poligamia e terror em nome da Nova Jerusalém; a cidade é sitiada e os líderes executados. O episódio mancha o nome anabatista por séculos, embora a maioria pacífica o rejeitasse.", "references": [], "ranges": [], "sources": ["Crônicas de Münster; atas do processo de João de Leiden; escritos de Bernhard Rothmann."]},
  {"id": "jesuits-founded", "era_id": "reforma", "order": 760, "title": "Companhia de Jesus aprovada: os jesuítas", "year": 1540, "date_label": "1540 d.C.", "precision": "well_attested", "description": "Paulo III aprova a Companhia de Jesus de Inácio de Loyola: ordem móvel, obediente ao papa, voltada a escolas, missões e reconquista católica. Os jesuítas serão a ponta de lança da Reforma católica no mundo inteiro, inclusive no Brasil.", "references": [], "ranges": [], "sources": ["Fórmula do Instituto (1540); Inácio de Loyola, Exercícios Espirituais; Constituições da Companhia."]},
  {"id": "regensburg-colloquy", "era_id": "reforma", "order": 765, "title": "Colóquio de Ratisbona: a reunião que quase foi", "year": 1541, "date_label": "1541 d.C.", "precision": "well_attested", "description": "Teólogos católicos e protestantes, com Bucer, Melanchthon e o cardeal Contarini, chegam a acordo sobre justificação em Ratisbona, mas Roma e Lutero rejeitam o compromisso. É a última grande tentativa de reunião antes de Trento fechar as portas.", "references": [], "ranges": [], "sources": ["Livro de Ratisbona (1541); correspondência de Contarini e Melanchthon."]},
  {"id": "geneva-ordinances", "era_id": "reforma", "order": 770, "title": "Calvino retorna a Genebra: as Ordenanças Eclesiásticas", "year": 1541, "date_label": "1541 d.C.", "precision": "well_attested", "description": "Genebra chama Calvino de volta e aprova as Ordenanças: pastores, mestres, presbíteros e diáconos, consistório disciplinando a cidade e ensino bíblico diário. Genebra vira a 'Roma protestante' e escola de reformadores para a Europa.", "references": [], "ranges": [], "sources": ["Calvino, Ordenanças Eclesiásticas (1541); registros do conselho de Genebra."]},
  {"id": "roman-inquisition", "era_id": "reforma", "order": 775, "title": "Inquisição romana e o Índice de livros proibidos", "year": 1542, "date_label": "1542–1559 d.C.; processo mais longo", "precision": "well_attested", "description": "Roma cria a Inquisição romana (1542) e publica o primeiro Índice de livros proibidos (1559): censura, processos e fogueiras contra a dissidência na Itália. A Reforma católica tem rosto de renovação espiritual e também de repressão.", "references": [], "ranges": [], "sources": ["Bula Licet ab initio (1542); Índice de Paulo IV (1559); processos do Santo Ofício."]},
  {"id": "global-catholic-missions", "era_id": "reforma", "order": 785, "title": "Missões católicas globais: Xavier, Las Casas e o Brasil", "year": 1549, "date_label": "A partir de 1549 d.C.; processo global", "precision": "well_attested", "description": "Francisco Xavier chega ao Japão, jesuítas desembarcam no Brasil com Manuel da Nóbrega e Bartolomeu de Las Casas denuncia a destruição dos povos indígenas. O cristianismo torna-se global sob bandeiras coloniais, com conversão, violência e resistência entrelaçadas.", "references": [], "ranges": [], "sources": ["Cartas de Xavier e de Nóbrega; Las Casas, Brevíssima relação da destruição das Índias (1552)."]},
  {"id": "servetus-execution", "era_id": "reforma", "order": 790, "title": "Execução de Miguel Serveto em Genebra", "year": 1553, "date_label": "1553 d.C.", "precision": "well_attested", "description": "Miguel Serveto, que negava a Trindade e o batismo infantil, é queimado em Genebra com aprovação de Calvino e de outras igrejas reformadas. O episódio vira o símbolo do limite da tolerância protestante e provoca a defesa da liberdade de consciência.", "references": [], "ranges": [], "sources": ["Serveto, Restituição do Cristianismo (1553); Calvino, Defesa da fé ortodoxa; Castellio, Sobre os hereges (1554)."]},
  {"id": "augsburg-peace", "era_id": "reforma", "order": 795, "title": "Paz de Augsburgo: cuius regio, eius religio", "year": 1555, "date_label": "1555 d.C.", "precision": "well_attested", "description": "O Império reconhece luteranos e católicos e permite que cada príncipe escolha a religião do seu território. A paz encerra a primeira fase das guerras de religião alemãs, mas exclui reformados e anabatistas e entrega a fé dos súditos ao governante.", "references": [], "ranges": [], "sources": ["Texto da Paz de Augsburgo (1555)."]},
  {"id": "elizabethan-settlement", "era_id": "reforma", "order": 800, "title": "Acordo Isabelino e os 39 Artigos", "year": 1559, "date_label": "1559–1563 d.C.", "precision": "well_attested", "description": "Isabel I estabelece uma igreja inglesa protestante com liturgia católica na forma: Livro de Oração Comum, supremacia real e os 39 Artigos. Nasce o anglicanismo como via média disputada por católicos e puritanos.", "references": [], "ranges": [], "sources": ["Ato de Uniformidade (1559); 39 Artigos (1563); Livro de Oração Comum."]},
  {"id": "scottish-reformation", "era_id": "reforma", "order": 805, "title": "Reforma escocesa e John Knox", "year": 1560, "date_label": "1560 d.C.", "precision": "well_attested", "description": "O Parlamento escocês aprova a Confissão Escocesa, abole a jurisdição papal e proíbe a missa; John Knox e os lordes protestantes fundam uma igreja presbiteriana que marcará a Escócia e o mundo de língua inglesa.", "references": [], "ranges": [], "sources": ["Confissão Escocesa (1560); Knox, História da Reforma na Escócia."]},
  {"id": "teresa-avila-reform", "era_id": "reforma", "order": 810, "title": "Teresa de Ávila e o Carmelo descalço", "year": 1562, "date_label": "1562 d.C.; fundações até 1582", "precision": "well_attested", "description": "Teresa de Ávila funda o convento de São José e reforma o Carmelo com pobreza, oração e escrita mística em castelhano. Com João da Cruz, mostra que a Reforma católica também foi renovação interior, não só reação a Lutero.", "references": [], "ranges": [], "sources": ["Teresa de Ávila, Livro da Vida; Caminho de Perfeição; Castelo Interior."]},
  {"id": "heidelberg-catechism", "era_id": "reforma", "order": 815, "title": "Catecismo de Heidelberg: o consolo na vida e na morte", "year": 1563, "date_label": "1563 d.C.", "precision": "well_attested", "description": "O Palatinado publica o Catecismo de Heidelberg, de Ursino e Oleviano: 129 perguntas que começam pelo único consolo do cristão. Torna-se o catecismo reformado mais amado e é usado até hoje em igrejas de origem holandesa e alemã.", "references": [], "ranges": [], "sources": ["Catecismo de Heidelberg (1563)."]},
  {"id": "dutch-iconoclasm-revolt", "era_id": "reforma", "order": 820, "title": "Iconoclasmo e revolta nos Países Baixos", "year": 1566, "date_label": "1566–1568 d.C.; guerra mais longa", "precision": "well_attested", "description": "Pregações ao ar livre e destruição de imagens inflamam os Países Baixos; a repressão espanhola do duque de Alba empurra a região à revolta que criará a República Holandesa reformada e um refúgio para dissidentes de toda a Europa.", "references": [], "ranges": [], "sources": ["Relatos do Beeldenstorm (1566); Guilherme de Orange, Apologia (1581)."]},
  {"id": "saint-bartholomew", "era_id": "reforma", "order": 825, "title": "Noite de São Bartolomeu: massacre de huguenotes", "year": 1572, "date_label": "1572 d.C.", "precision": "well_attested", "description": "Após o casamento de Henrique de Navarra com Margarida de Valois, milhares de protestantes franceses são massacrados em Paris e nas províncias. O massacre marca a memória huguenote e empurra a França a décadas de guerras de religião.", "references": [], "ranges": [], "sources": ["Relatos contemporâneos católicos e huguenotes; éditos reais de 1572."]},
  {"id": "formula-of-concord", "era_id": "reforma", "order": 830, "title": "Fórmula de Concórdia e o Livro de Concórdia luterano", "year": 1577, "date_label": "1577–1580 d.C.", "precision": "well_attested", "description": "Após disputas internas, teólogos luteranos fecham a Fórmula de Concórdia e publicam o Livro de Concórdia com as confissões luteranas. O luteranismo ganha fronteira doutrinária própria, distinta de reformados e católicos.", "references": [], "ranges": [], "sources": ["Fórmula de Concórdia (1577); Livro de Concórdia (1580)."]},
  {"id": "edict-of-nantes", "era_id": "reforma", "order": 835, "title": "Édito de Nantes: tolerância limitada na França", "year": 1598, "date_label": "1598 d.C.", "precision": "well_attested", "description": "Henrique IV concede aos huguenotes liberdade de culto em lugares definidos e direitos civis, encerrando as guerras de religião francesas. É tolerância real, mas revogável: Luís XIV a anulará em 1685.", "references": [], "ranges": [], "sources": ["Texto do Édito de Nantes (1598)."]},
  {"id": "baptist-beginnings-amsterdam", "era_id": "reforma", "order": 840, "title": "Batistas em Amsterdã: Smyth e Helwys", "year": 1609, "date_label": "1609–1612 d.C.", "precision": "well_attested", "description": "Exilados ingleses em Amsterdã, liderados por John Smyth e Thomas Helwys, formam a primeira igreja batista: batismo de crentes, igreja livre do Estado e liberdade de consciência para todos. Helwys volta a Londres e morre na prisão por essa defesa.", "references": [], "ranges": [], "sources": ["Helwys, Uma breve declaração do mistério da iniquidade (1612); confissões batistas de Amsterdã."]},
  {"id": "king-james-bible", "era_id": "reforma", "order": 845, "title": "Bíblia King James: a tradução que moldou o inglês", "year": 1611, "date_label": "1611 d.C.", "precision": "well_attested", "description": "Comissões de tradutores publicam a Bíblia autorizada de Jaime I, a partir dos textos originais e de traduções anteriores. A King James molda a língua inglesa e a piedade de milhões, embora sua recepção inicial tenha sido lenta.", "references": [], "ranges": [], "sources": ["Prefácio dos tradutores da King James (1611); regras de tradução de Hampton Court."]},
  {"id": "thirty-years-war", "era_id": "reforma", "order": 850, "title": "Guerra dos Trinta Anos: confissão e devastação", "year": 1618, "date_label": "1618–1648 d.C.", "precision": "well_attested", "description": "A revolta boêmia vira guerra europeia entre católicos e protestantes, com intervenção dinamarquesa, sueca e francesa. A Alemanha perde talvez um terço da população; a guerra ensina à Europa o custo de impor fé pela espada.", "references": [], "ranges": [], "sources": ["Tratados e crônicas da guerra; Grimmelshausen, Simplicissimus (1668)."]},
  {"id": "mayflower-pilgrims", "era_id": "reforma", "order": 860, "title": "Peregrinos do Mayflower e a Nova Inglaterra", "year": 1620, "date_label": "1620 d.C.", "precision": "well_attested", "description": "Separados ingleses exilados em Leiden atravessam o Atlântico e fundam Plymouth, com pacto de autogoverno. A colonização puritana da Nova Inglaterra mistura fé, liberdade para si e violência contra os povos nativos.", "references": [], "ranges": [], "sources": ["Pacto do Mayflower (1620); Bradford, Da Plantação de Plymouth."]},
  {"id": "cyril-lucaris-confession", "era_id": "reforma", "order": 865, "title": "Confissão de Cirilo Lucaris: ortodoxos e reformados", "year": 1629, "date_label": "1629 d.C.; condenações em 1638–1642", "precision": "well_attested", "description": "O patriarca de Constantinopla Cirilo Lucaris publica uma confissão de fé com forte tom reformado; sínodos ortodoxos a condenam depois de sua execução. O episódio mostra o encontro, e o limite, entre ortodoxia e Reforma.", "references": [], "ranges": [], "sources": ["Confissão de Lucaris (1629); atas dos sínodos de Constantinopla (1638) e Iași (1642)."]},
])

# Ortodoxia, pietismo e avivamentos (2026-12-29): continuação cronológica
# após a Reforma, de 1648 a 1800, no mesmo padrão de conteúdo completo
# no próprio evento. Despertamento, Aldersgate e Carey, que já existiam
# como resumo na era moderna, foram movidos para cá e ganharam detalhe.
EVENTS.extend([
  {"id": "charles-i-execution", "era_id": "pos_reforma", "order": 880, "title": "Execução de Carlos I e a Commonwealth puritana", "year": 1649, "date_label": "1649 d.C.; guerra civil 1642–1651", "precision": "well_attested", "description": "Após a guerra civil inglesa, Carlos I é julgado e executado e a Inglaterra vira república sob puritanos e Cromwell. O experimento mistura liberdade de consciência, autoritarismo militar e violência na Irlanda.", "references": [], "ranges": [], "sources": ["Sentença do tribunal contra Carlos I (1649); Milton, Tenure of Kings and Magistrates (1649); Agreement of the People (1647–1649)."]},
  {"id": "quakers-fox-pendle", "era_id": "pos_reforma", "order": 885, "title": "George Fox no monte Pendle e os quakers", "year": 1652, "date_label": "1652 d.C.; movimento desde o fim da década de 1640", "precision": "well_attested", "description": "Fox anuncia a luz interior de Cristo em cada pessoa e nasce um movimento sem clero nem liturgia, com mulheres pregando e recusa de juramentos e armas, perseguido por puritanos e anglicanos.", "references": [], "ranges": [], "sources": ["Fox, Journal; Margaret Fell, Womens Speaking Justified (1666); Barclay, Apology for the True Christian Divinity (1678)."]},
  {"id": "dutch-brazil-end", "era_id": "pos_reforma", "order": 890, "title": "Fim do Brasil holandês: Recife, tolerância e escravidão", "year": 1654, "date_label": "1630–1654 d.C.; expulsão final em 1654", "precision": "well_attested", "description": "No Recife de Maurício de Nassau convivem reformados holandeses, católicos, judeus da primeira sinagoga das Américas e africanos escravizados. A expulsão dos holandeses em 1654 encerra o experimento e espalha a diáspora judaica.", "references": [], "ranges": [], "sources": ["Barléu, História dos feitos no Brasil (1647); atas da Igreja Reformada do Recife; cartas de Maurício de Nassau."]},
  {"id": "pascal-provincial-letters", "era_id": "pos_reforma", "order": 895, "title": "Pascal e as Cartas Provinciais: graça contra casuística", "year": 1656, "date_label": "1656–1657 d.C.", "precision": "well_attested", "description": "Blaise Pascal defende Port-Royal e os jansenistas com ironia devastadora contra a moral casuística jesuíta. A disputa católica sobre graça e liberdade expõe a França de Luís XIV.", "references": [], "ranges": [], "sources": ["Pascal, Cartas Provinciais (1656–1657); Inocêncio X, Cum occasione (1653); Jansênio, Augustinus (1640)."]},
  {"id": "great-ejection-1662", "era_id": "pos_reforma", "order": 900, "title": "Ato de Uniformidade e a Grande Ejeção puritana", "year": 1662, "date_label": "1662 d.C.", "precision": "well_attested", "description": "Cerca de dois mil ministros recusam o Livro de Oração Comum revisado e perdem seus púlpitos. John Bunyan passa anos preso por pregar sem licença.", "references": [], "ranges": [], "sources": ["Ato de Uniformidade (1662); Bunyan, Grace Abounding (1666); Baxter, Reliquiae Baxterianae."]},
  {"id": "spinoza-tractatus", "era_id": "pos_reforma", "order": 905, "title": "Spinoza e o Tratado Teológico-Político", "year": 1670, "date_label": "1670 d.C.", "precision": "well_attested", "description": "Publicado anonimamente em Amsterdã, o tratado defende ler a Bíblia historicamente e separar fé de filosofia e de poder político. É condenado por igrejas e autoridades.", "references": [], "ranges": [], "sources": ["Spinoza, Tratado Teológico-Político (1670), caps. 7 e 20; Ética (1677), parte 1."]},
  {"id": "jerusalem-synod-dositheus", "era_id": "pos_reforma", "order": 910, "title": "Sínodo de Jerusalém e a Confissão de Dositeu", "year": 1672, "date_label": "1672 d.C.", "precision": "well_attested", "description": "A ortodoxia oriental responde à confissão calvinizante de Cirilo Lucaris afirmando tradição, sacramentos e veneração. Dositeu define fronteiras sem virar católico nem protestante.", "references": [], "ranges": [], "sources": ["Confissão de Dositeu e atos do Sínodo de Jerusalém (1672); Confissão de Cirilo Lucaris (1629)."]},
  {"id": "spener-pia-desideria", "era_id": "pos_reforma", "order": 915, "title": "Spener e Pia Desideria: nasce o pietismo", "year": 1675, "date_label": "1675 d.C.", "precision": "well_attested", "description": "Philipp Jakob Spener propõe pequenos grupos de estudo, novo nascimento e prática viva dentro da igreja luterana, contra uma ortodoxia que ele via fria e contenciosa.", "references": [], "ranges": [], "sources": ["Spener, Pia Desideria (1675); Arndt, Cristianismo Verdadeiro (1605–1610)."]},
  {"id": "bunyan-pilgrims-progress", "era_id": "pos_reforma", "order": 920, "title": "O Peregrino de Bunyan: a alegoria que atravessou o mundo", "year": 1678, "date_label": "1678 d.C.; segunda parte em 1684", "precision": "well_attested", "description": "Escrita por um pregador preso, a jornada de Cristão da Cidade da Destruição à Celestial vira o livro devocional protestante mais traduzido depois da Bíblia.", "references": [], "ranges": [], "sources": ["Bunyan, O Peregrino (1678); Grace Abounding to the Chief of Sinners (1666)."]},
  {"id": "pennsylvania-holy-experiment", "era_id": "pos_reforma", "order": 925, "title": "William Penn e a Pensilvânia: o experimento sagrado", "year": 1681, "date_label": "1681–1682 d.C.; carta de privilégios em 1701", "precision": "well_attested", "description": "O quaker William Penn funda uma colônia com liberdade de consciência ampla para a época. O experimento convive com tratados indígenas depois quebrados e com a escravidão.", "references": [], "ranges": [], "sources": ["Penn, Frame of Government (1682); Charter of Privileges (1701); Some Fruits of Solitude (1693)."]},
  {"id": "revocation-edict-nantes", "era_id": "pos_reforma", "order": 930, "title": "Revogação do Édito de Nantes e o êxodo huguenote", "year": 1685, "date_label": "1685 d.C.", "precision": "well_attested", "description": "Luís XIV revoga a tolerância aos protestantes franceses. Dragonnades, conversões forçadas e um êxodo de centenas de milhares espalham huguenotes pela Europa e pelo Atlântico.", "references": [], "ranges": [], "sources": ["Édito de Fontainebleau (1685); Édito de Nantes (1598); Bayle, Commentaire philosophique (1686)."]},
  {"id": "toleration-act-locke", "era_id": "pos_reforma", "order": 935, "title": "Ato de Tolerância inglês e a carta de Locke", "year": 1689, "date_label": "1689 d.C.", "precision": "well_attested", "description": "Após a Revolução Gloriosa, dissidentes protestantes ganham alívio legal limitado, enquanto católicos e antitrinitários ficam de fora. Locke argumenta que fé não se impõe por força.", "references": [], "ranges": [], "sources": ["Ato de Tolerância (1689); Locke, Carta sobre a Tolerância (1689); Bill of Rights (1689)."]},
  {"id": "london-baptist-confession", "era_id": "pos_reforma", "order": 940, "title": "Segunda Confissão Batista de Londres", "year": 1689, "date_label": "1677/1689 d.C.", "precision": "well_attested", "description": "Batistas particulares confessam teologia reformada com batismo só de crentes e liberdade de consciência. O documento molda confissões batistas até hoje, inclusive no Brasil.", "references": [], "ranges": [], "sources": ["Segunda Confissão Batista de Londres (1689); Primeira Confissão (1644)."]},
  {"id": "salem-witch-trials", "era_id": "pos_reforma", "order": 945, "title": "Julgamentos de bruxaria de Salém", "year": 1692, "date_label": "1692–1693 d.C.", "precision": "well_attested", "description": "Medo, evidência espectral e tribunais especiais levam dezenove pessoas à forca e um homem a ser esmagado. A colônia depois reconhece o erro e pede perdão.", "references": [], "ranges": [], "sources": ["Mather, Wonders of the Invisible World (1693); Calef, More Wonders (1700); registros do tribunal; confissão de Samuel Sewall (1697)."]},
  {"id": "palmares-zumbi", "era_id": "pos_reforma", "order": 950, "title": "Palmares e Zumbi: fé negra sob escravidão", "year": 1695, "date_label": "c. 1605–1695 d.C.; morte de Zumbi em 1695", "precision": "approximate", "description": "O quilombo de Palmares resiste por décadas no interior de Pernambuco e Alagoas. Nele e nas irmandades do Rosário, africanos escravizados mantêm fé, memória e resistência.", "references": [], "ranges": [], "sources": ["Relatos coloniais portugueses e holandeses sobre Palmares; acordo de Ganga Zumba (1678); historiografia de Flávio dos Santos Gomes."]},
  {"id": "francke-halle", "era_id": "pos_reforma", "order": 955, "title": "Francke e Halle: orfanato, escolas e Bíblia barata", "year": 1698, "date_label": "1695–1698 d.C.; instituições em expansão", "precision": "well_attested", "description": "August Hermann Francke transforma pietismo em instituições: orfanato, escolas, universidade, imprensa e Bíblias baratas que alcançam pobres e missionários.", "references": [], "ranges": [], "sources": ["Francke, Pietas Hallensis (1701); regulamentos das instituições de Halle; Canstein e a imprensa bíblica."]},
  {"id": "kimpa-vita-congo", "era_id": "pos_reforma", "order": 960, "title": "Kimpa Vita e o movimento antoniano no Congo", "year": 1704, "date_label": "1704–1706 d.C.", "precision": "well_attested", "description": "A profetisa Beatriz Kimpa Vita prega um Cristo próximo dos congoleses e a reunificação do reino. É queimada como herege em 1706, com apoio de missionários capuchinhos.", "references": [], "ranges": [], "sources": ["Relatos capuchinhos de Bernardo da Gallo e Lorenzo da Lucca (fontes hostis); historiografia de John K. Thornton."]},
  {"id": "tranquebar-mission", "era_id": "pos_reforma", "order": 965, "title": "Missão de Tranquebar: protestantes na Índia", "year": 1706, "date_label": "1706 d.C.; Novo Testamento tâmil em 1714", "precision": "well_attested", "description": "Ziegenbalg e Plütschau chegam à colônia dinamarquesa de Tranquebar e começam tradução, imprensa e escola em tâmil, em conflito com a companhia comercial.", "references": [], "ranges": [], "sources": ["Cartas e relatórios de Ziegenbalg a Halle; Novo Testamento em tâmil (1714); Genealogia dos deuses malabares."]},
  {"id": "watts-hymns", "era_id": "pos_reforma", "order": 970, "title": "Isaac Watts e o canto congregacional", "year": 1707, "date_label": "1707 d.C.; salmos imitados em 1719", "precision": "well_attested", "description": "Watts reescreve salmos em linguagem cristã e compõe hinos para a congregação cantar a fé com entendimento, mudando o culto evangélico em inglês e depois no mundo.", "references": [], "ranges": [], "sources": ["Watts, Hymns and Spiritual Songs (1707); Psalms of David Imitated (1719)."]},
  {"id": "peter-great-holy-synod", "era_id": "pos_reforma", "order": 975, "title": "Pedro, o Grande, e o Santo Sínodo russo", "year": 1721, "date_label": "1721 d.C.", "precision": "well_attested", "description": "O Regulamento Espiritual abole o patriarcado e coloca a Igreja Ortodoxa Russa sob um sínodo controlado pelo Estado, arranjo que dura até 1917.", "references": [], "ranges": [], "sources": ["Regulamento Espiritual (1721); escritos de Feofan Prokopovich."]},
  {"id": "herrnhut-moravian-renewal", "era_id": "pos_reforma", "order": 980, "title": "Herrnhut e a renovação morávia", "year": 1727, "date_label": "1722–1727 d.C.; missões a partir de 1732", "precision": "well_attested", "description": "Refugiados morávios acolhidos por Zinzendorf formam uma comunidade de oração que envia missionários desproporcionais ao seu tamanho, inclusive ao Caribe escravista.", "references": [], "ranges": [], "sources": ["Discursos e hinos de Zinzendorf; relatos da comunidade de Herrnhut; missão a St. Thomas (1732)."]},
  {"id": "whitefield-open-air", "era_id": "pos_reforma", "order": 995, "title": "Whitefield e a pregação ao ar livre", "year": 1739, "date_label": "1739 d.C.; viagens atlânticas até 1770", "precision": "well_attested", "description": "George Whitefield prega a multidões fora das igrejas, usa a imprensa como ninguém e cruza o Atlântico sete vezes. Também defende a escravidão na Geórgia, sombra que não se apaga.", "references": [], "ranges": [], "sources": ["Diário e cartas de Whitefield; sermões; Franklin, Autobiografia (trechos sobre Whitefield)."]},
  {"id": "chinese-rites-controversy", "era_id": "pos_reforma", "order": 1000, "title": "Controvérsia dos ritos chineses", "year": 1742, "date_label": "1704–1742 d.C.; proibição final em 1742", "precision": "well_attested", "description": "Roma proíbe aos cristãos chineses os ritos aos ancestrais e a Confúcio, encerrando a acomodação jesuíta de Ricci e ferindo a igreja na China por gerações.", "references": [], "ranges": [], "sources": ["Bento XIV, Ex quo singulari (1742); Clemente XI, Ex illa die (1715); Ricci, O Verdadeiro Significado do Senhor do Céu (1603)."]},
  {"id": "brainerd-native-mission", "era_id": "pos_reforma", "order": 1005, "title": "David Brainerd entre os povos indígenas", "year": 1747, "date_label": "1743–1747 d.C.", "precision": "well_attested", "description": "O diário do jovem missionário entre os lenape, editado por Jonathan Edwards, vira modelo de piedade missionária e também objeto de crítica pelo olhar colonial.", "references": [], "ranges": [], "sources": ["Diário de Brainerd (edição de Edwards, 1749); cartas de Brainerd."]},
  {"id": "lisbon-earthquake", "era_id": "pos_reforma", "order": 1010, "title": "Terremoto de Lisboa e a pergunta pelo mal", "year": 1755, "date_label": "1 de novembro de 1755 d.C.", "precision": "well_attested", "description": "No Dia de Todos os Santos, terremoto, tsunami e incêndio destroem Lisboa. Pregadores falam de juízo, Voltaire pergunta pelo mal e Pombal reconstrói a cidade.", "references": [], "ranges": [], "sources": ["Voltaire, Poema sobre o desastre de Lisboa (1756) e Cândido (1759); carta de Rousseau a Voltaire (1756); relatos contemporâneos."]},
  {"id": "pombal-expels-jesuits", "era_id": "pos_reforma", "order": 1015, "title": "Pombal expulsa os jesuítas de Portugal e do Brasil", "year": 1759, "date_label": "1759 d.C.; supressão da Companhia em 1773", "precision": "well_attested", "description": "Após a Guerra Guaranítica e o atentado contra D. José I, Pombal expulsa a Companhia de Jesus dos domínios portugueses. Em 1773 o papa suprime a ordem no mundo inteiro.", "references": [], "ranges": [], "sources": ["Lei de expulsão de 3 de setembro de 1759; Diretório dos Índios (1757); Clemente XIV, Dominus ac Redemptor (1773)."]},
  {"id": "american-independence-religious-liberty", "era_id": "pos_reforma", "order": 1020, "title": "Independência americana e liberdade religiosa", "year": 1776, "date_label": "1776–1791 d.C.", "precision": "well_attested", "description": "A nova república desmonta igrejas estabelecidas e protege liberdade de religião na Primeira Emenda, enquanto mantém a escravidão como contradição fundante.", "references": [], "ranges": [], "sources": ["Declaração de Independência (1776); Estatuto da Virgínia para a Liberdade Religiosa (1786); Primeira Emenda (1791)."]},
  {"id": "raikes-sunday-schools", "era_id": "pos_reforma", "order": 1025, "title": "Robert Raikes e as escolas dominicais", "year": 1780, "date_label": "1780 d.C.; divulgação a partir de 1783", "precision": "well_attested", "description": "Crianças trabalhadoras de Gloucester aprendem a ler aos domingos. A escola dominical vira movimento global de alfabetização e evangelização infantil.", "references": [], "ranges": [], "sources": ["Raikes no Gloucester Journal (1783); relatórios da Sunday School Society (1785)."]},
  {"id": "korean-catholic-beginnings", "era_id": "pos_reforma", "order": 1030, "title": "Começos leigos do catolicismo coreano", "year": 1784, "date_label": "1784 d.C.; perseguições a partir de 1791", "precision": "well_attested", "description": "Yi Seung-hun volta batizado de Pequim e uma igreja coreana nasce sem padre, sustentada por leigos e livros, antes das perseguições do século XIX.", "references": [], "ranges": [], "sources": ["Dallet, Histoire de l'Église de Corée (1874, fonte posterior); registros da corte Joseon; escritos de Yi Byeok."]},
  {"id": "abolition-society-1787", "era_id": "pos_reforma", "order": 1035, "title": "Abolicionismo organizado: Wilberforce, Clarkson e Equiano", "year": 1787, "date_label": "1787 d.C.; tráfico abolido no Império Britânico em 1807", "precision": "well_attested", "description": "Quakers e evangélicos fundam a sociedade contra o tráfico de escravos. Equiano conta a própria história e o Parlamento britânico vira campo de batalha moral.", "references": [], "ranges": [], "sources": ["Equiano, The Interesting Narrative (1789); Clarkson, Essay (1786); Wesley, Thoughts upon Slavery (1774)."]},
  {"id": "french-revolution-church", "era_id": "pos_reforma", "order": 1040, "title": "Revolução Francesa e a Igreja", "year": 1789, "date_label": "1789–1794 d.C.; Concordata em 1801", "precision": "well_attested", "description": "A revolução nacionaliza bens da Igreja, impõe a Constituição Civil do Clero, racha o catolicismo francês e tenta descristianizar o país, com mártires e violência.", "references": [], "ranges": [], "sources": ["Constituição Civil do Clero (1790); Declaração dos Direitos do Homem (1789); Pio VI, Charitas (1791)."]},
  {"id": "paine-age-of-reason", "era_id": "pos_reforma", "order": 1050, "title": "Thomas Paine e A Era da Razão", "year": 1794, "date_label": "1794–1795 d.C.", "precision": "well_attested", "description": "O panfleto deísta de Paine ataca Bíblia, milagres e igrejas em linguagem popular e provoca uma onda de respostas cristãs e medo revolucionário.", "references": [], "ranges": [], "sources": ["Paine, A Era da Razão (1794–1795); Watson, An Apology for the Bible (1796)."]},
  {"id": "schleiermacher-on-religion", "era_id": "pos_reforma", "order": 1055, "title": "Schleiermacher, Sobre a Religião", "year": 1799, "date_label": "1799 d.C.", "precision": "well_attested", "description": "Um jovem pastor berlinense defende a religião diante dos cultos que a desprezavam, falando de sentimento e dependência absoluta. Abre caminho para a teologia moderna.", "references": [], "ranges": [], "sources": ["Schleiermacher, Sobre a Religião (1799), discurso 2; A Fé Cristã (1821–1822) como desenvolvimento posterior."]},
])

TIMELINE_SPANS: list[dict[str, Any]] = [
  {
    "id": "samuel",
    "era_id": "juizes",
    "category": "prophets",
    "kingdom": "united",
    "ministry_region": "united",
    "name": "Samuel",
    "role": "Profeta, juiz e líder de Israel; sua atuação atravessa a transição para a monarquia.",
    "start_year": -1100,
    "end_year": -1010,
    "date_label": "c. 1100–1010 a.C.; período aproximado",
    "precision": "approximate",
    "references": [
      "1 Samuel 3:19–21",
      "1 Samuel 7:15–17",
      "1 Samuel 8–16",
      "1 Samuel 25:1"
    ],
    "note": "O texto mostra Samuel atuando antes da monarquia, ungindo Saul e depois ungindo Davi enquanto Saul ainda reinava. As datas absolutas são estimativas; a sobreposição narrativa é explícita.",
    "ranges": [
      [
        "1 Samuel",
        1,
        25
      ]
    ]
  },
  {
    "id": "judge-cycles",
    "era_id": "juizes",
    "category": "other",
    "kingdom": "other",
    "name": "Ciclos dos juízes",
    "role": "Lideranças regionais sucessivas antes da monarquia; não constituíram um governo central contínuo.",
    "start_year": -1200,
    "end_year": -1050,
    "date_label": "c. 1200–1050 a.C.; cronologia e sobreposições discutidas",
    "precision": "approximate_disputed",
    "references": [
      "Juízes 2–16",
      "1 Samuel 1–7"
    ],
    "note": "A faixa representa o período literário e histórico amplo dos ciclos dos juízes. Os números bíblicos somados ultrapassam a janela cronológica frequentemente proposta entre o êxodo e a monarquia; por isso, muitos intérpretes consideram sobreposições regionais. Quais episódios se sobrepõem e em que medida são questões discutidas. As datas individuais não são fornecidas pelo texto.",
    "ranges": [
      [
        "Juízes",
        2,
        16
      ],
      [
        "1 Samuel",
        1,
        7
      ]
    ]
  },
  {
    "id": "eli",
    "era_id": "juizes",
    "category": "other",
    "kingdom": "other",
    "name": "Eli",
    "role": "Sacerdote e juiz de Israel no período final anterior à monarquia.",
    "start_year": -1100,
    "end_year": -1050,
    "date_label": "Final do período dos juízes; datação aproximada",
    "precision": "approximate_disputed",
    "references": [
      "1 Samuel 1–4"
    ],
    "note": "O texto o apresenta como sacerdote e juiz, mas não fornece datas absolutas para sua vida ou liderança.",
    "ranges": [
      [
        "1 Samuel",
        1,
        4
      ]
    ]
  },
  {
    "id": "saul",
    "era_id": "juizes",
    "category": "rulers",
    "kingdom": "united",
    "name": "Saul",
    "role": "Primeiro rei de Israel.",
    "start_year": -1050,
    "end_year": -1010,
    "date_label": "c. 1050–1010 a.C.; datas aproximadas",
    "precision": "approximate",
    "references": [
      "1 Samuel 8–31"
    ],
    "note": "Cronologia tradicional aproximada. Samuel atua durante a ascensão e o reinado de Saul.",
    "ranges": [
      [
        "1 Samuel",
        8,
        31
      ]
    ]
  },
  {
    "id": "david",
    "era_id": "juizes",
    "category": "rulers",
    "kingdom": "united",
    "name": "Davi",
    "role": "Rei de Judá e depois de todo Israel.",
    "start_year": -1010,
    "end_year": -970,
    "date_label": "c. 1010–970 a.C.; datas aproximadas",
    "precision": "approximate",
    "references": [
      "1 Samuel 16–31",
      "2 Samuel 1–24",
      "1 Crônicas 11–29"
    ],
    "note": "Davi é ungido por Samuel ainda durante o reinado de Saul; seu reinado começa depois da morte de Saul.",
    "ranges": [
      [
        "1 Samuel",
        16,
        31
      ],
      [
        "2 Samuel",
        1,
        24
      ],
      [
        "1 Crônicas",
        11,
        29
      ]
    ]
  },
  {
    "id": "solomon",
    "era_id": "juizes",
    "category": "rulers",
    "kingdom": "united",
    "name": "Salomão",
    "role": "Rei de Israel; construção do primeiro templo.",
    "start_year": -970,
    "end_year": -930,
    "date_label": "c. 970–930 a.C.; datas aproximadas",
    "precision": "approximate",
    "references": [
      "1 Reis 1–11",
      "2 Crônicas 1–9"
    ],
    "note": "A sucessão e os anos de reinado são apresentados conforme cronologias históricas aproximadas.",
    "ranges": [
      [
        "1 Reis",
        1,
        11
      ],
      [
        "2 Crônicas",
        1,
        9
      ]
    ]
  },
  {
    "id": "nathan",
    "era_id": "juizes",
    "category": "prophets",
    "kingdom": "united",
    "ministry_region": "united",
    "name": "Natã",
    "role": "Profeta ligado à corte de Davi e à sucessão de Salomão.",
    "start_year": -1000,
    "end_year": -970,
    "date_label": "Durante o reinado de Davi e a transição para Salomão",
    "precision": "approximate_disputed",
    "references": [
      "2 Samuel 7",
      "2 Samuel 12",
      "1 Reis 1"
    ],
    "note": "A faixa indica o contexto narrativo conhecido, não uma duração exata do ministério.",
    "ranges": [
      [
        "2 Samuel",
        7,
        7
      ],
      [
        "2 Samuel",
        12,
        12
      ],
      [
        "1 Reis",
        1,
        1
      ]
    ]
  },
  {
    "id": "gad",
    "era_id": "juizes",
    "category": "prophets",
    "kingdom": "united",
    "ministry_region": "united",
    "name": "Gade",
    "role": "Profeta e vidente associado a Davi.",
    "start_year": -1000,
    "end_year": -970,
    "date_label": "Durante o período de Davi; duração não especificada",
    "precision": "approximate_disputed",
    "references": [
      "1 Samuel 22:5",
      "2 Samuel 24:11–19",
      "1 Crônicas 21:9–19"
    ],
    "note": "A Bíblia o associa a episódios do período de Davi, mas não fornece datas de início e fim de seu ministério.",
    "ranges": [
      [
        "1 Samuel",
        22,
        22
      ],
      [
        "2 Samuel",
        24,
        24
      ],
      [
        "1 Crônicas",
        21,
        21
      ]
    ]
  },
  {
    "id": "ahijah",
    "era_id": "reinos",
    "category": "prophets",
    "kingdom": "north",
    "ministry_region": "north",
    "name": "Aías, o silonita",
    "role": "Profeta nos primeiros anos da divisão do reino.",
    "start_year": -931,
    "end_year": -900,
    "date_label": "Final do século X e início do século IX a.C.; aproximado",
    "precision": "approximate_disputed",
    "references": [
      "1 Reis 11:29–39",
      "1 Reis 14:1–18"
    ],
    "note": "Os episódios são situados no contexto de Jeroboão I; a duração completa do ministério não é informada.",
    "ranges": [
      [
        "1 Reis",
        11,
        14
      ]
    ]
  },
  {
    "id": "jeroboam-ii",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "north",
    "name": "Jeroboão II",
    "role": "Rei de Israel do Norte.",
    "start_year": -793,
    "end_year": -753,
    "date_label": "c. 793–753 a.C.; corregências e sincronismos discutidos",
    "precision": "approximate_disputed",
    "references": [
      "2 Reis 14:23–29",
      "Amós 1:1",
      "Oseias 1:1"
    ],
    "note": "Na reconstrução de Thiele, Jeroboão II começa a exercer autoridade ainda durante a vida de seu pai, Jeoás, por volta de 793 a.C.; a corregência duraria cerca de 12 anos, até c. 782 a.C., quando começa seu reinado exclusivo. Assim, os 41 anos mencionados em 2 Reis 14:23 incluem a corregência e o reinado exclusivo. É uma solução para os sincronismos de 2 Reis 13:10; 14:23 e 15:8, não uma corregência explicitamente narrada. Outras reconstruções cronológicas divergem.",
    "sources": ["Edwin R. Thiele, “Coregencies and Overlapping Reigns Among the Hebrew Kings”, Journal of Biblical Literature 93, no. 2 (1974), pp. 174–200; August H. Konkel, commentary on 2 Kings, The Gospel Coalition, appendix “Chronology of Israel and Judah”.", "Kyle H. Heimer and George A. Pierce (eds.), The Ancient Israelite World (Routledge, 2023), chapter “Competing Chronologies, Competing Histories”."],
    "ranges": [
      [
        "2 Reis",
        14,
        14
      ],
      [
        "Amós",
        1,
        1
      ],
      [
        "Oseias",
        1,
        1
      ]
    ]
  },
  {
    "id": "uzziah",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "south",
    "name": "Uzias (Azarias)",
    "role": "Rei de Judá.",
    "start_year": -792,
    "end_year": -740,
    "date_label": "c. 792–740 a.C.; cronologia aproximada",
    "precision": "approximate_disputed",
    "references": [
      "2 Reis 15:1–7",
      "2 Crônicas 26",
      "Amós 1:1",
      "Oseias 1:1",
      "Isaías 1:1"
    ],
    "note": "Na reconstrução de Thiele, o nome de Uzias aparece no trono desde c. 792 a.C., quando tinha 16 anos, enquanto Amazias ainda vivia; seu reinado exclusivo começa por volta de 767 a.C. Thiele não considera os 24 anos anteriores uma corregência formal: Amazias estava cativo após a campanha de Jeoás, e Uzias foi colocado no trono pelo povo (2 Reis 14:13–21; 15:1–2; 2 Crônicas 25:23–26:3). Mais tarde, 2 Reis 15:5 relata que Jotão administrava a casa real durante a enfermidade de Uzias — um caso diferente de exercício compartilhado de autoridade. Os cabeçalhos de Amós, Oseias e Isaías o usam como referência cronológica, mas não implicam que todos os textos desses livros tenham sido pronunciados durante todo o reinado.",
    "sources": ["Edwin R. Thiele, “Coregencies and Overlapping Reigns Among the Hebrew Kings”, Journal of Biblical Literature 93, no. 2 (1974), pp. 174–200; August H. Konkel, commentary on 2 Kings, The Gospel Coalition, appendix “Chronology of Israel and Judah”.", "Kyle H. Heimer and George A. Pierce (eds.), The Ancient Israelite World (Routledge, 2023), chapter “Competing Chronologies, Competing Histories”."],
    "ranges": [
      [
        "2 Reis",
        15,
        15
      ],
      [
        "2 Crônicas",
        26,
        26
      ],
      [
        "Amós",
        1,
        1
      ],
      [
        "Oseias",
        1,
        1
      ],
      [
        "Isaías",
        1,
        1
      ]
    ]
  },
  {
    "id": "amos",
    "era_id": "reinos",
    "category": "prophets",
    "kingdom": "north",
    "ministry_region": "north",
    "origin_region": "south",
    "name": "Amós",
    "role": "Natural de Tecoa, em Judá, mas enviado para profetizar no Reino do Norte; o cabeçalho o situa nos dias de Uzias e Jeroboão II.",
    "start_year": -760,
    "end_year": -750,
    "date_label": "Século VIII a.C.; período aproximado",
    "precision": "approximate_disputed",
    "references": [
      "Amós 1:1"
    ],
    "note": "O cabeçalho fornece sincronismo com dois reis, mas não datas exatas para cada oráculo.",
    "ranges": [
      [
        "Amós",
        1,
        9
      ]
    ]
  },
  {
    "id": "hosea",
    "era_id": "reinos",
    "category": "prophets",
    "kingdom": "north",
    "ministry_region": "north",
    "name": "Oseias",
    "role": "Profeta cujo cabeçalho menciona vários reis de Judá e Jeroboão II, de Israel.",
    "start_year": -750,
    "end_year": -715,
    "date_label": "c. 750–715 a.C.; moldura ampla e reconstrução aproximada",
    "precision": "approximate_disputed",
    "references": [
      "Oseias 1:1",
      "2 Reis 14–17"
    ],
    "note": "A faixa representa a moldura ampla do livro e não afirma que todos os capítulos foram pronunciados imediatamente antes da queda de Samaria.",
    "ranges": [
      [
        "Oseias",
        1,
        14
      ]
    ]
  },
  {
    "id": "isaiah",
    "era_id": "reinos",
    "category": "prophets",
    "kingdom": "south",
    "ministry_region": "south",
    "name": "Isaías",
    "role": "Profeta cujo cabeçalho menciona Uzias, Jotão, Acaz e Ezequias.",
    "start_year": -740,
    "end_year": -680,
    "date_label": "Final do século VIII e início do século VII a.C.; aproximado",
    "precision": "approximate_disputed",
    "references": [
      "Isaías 1:1",
      "Isaías 6",
      "Isaías 36–39"
    ],
    "note": "O cabeçalho situa o ministério em vários reinados. A extensão e a organização histórica de diferentes blocos do livro exigem cuidado.",
    "ranges": [
      [
        "Isaías",
        1,
        39
      ]
    ]
  },
  {
    "id": "micah",
    "era_id": "reinos",
    "category": "prophets",
    "kingdom": "south",
    "ministry_region": "both",
    "name": "Miqueias",
    "role": "Profeta nos dias de Jotão, Acaz e Ezequias.",
    "start_year": -735,
    "end_year": -700,
    "date_label": "Século VIII a.C.; aproximado",
    "precision": "approximate_disputed",
    "references": [
      "Miqueias 1:1"
    ],
    "note": "O cabeçalho fornece os reinados de referência, mas não a duração exata de cada etapa do ministério.",
    "ranges": [
      [
        "Miqueias",
        1,
        7
      ]
    ]
  },
  {
    "id": "hezekiah",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "south",
    "name": "Ezequias",
    "role": "Rei de Judá; reformas e crise assíria.",
    "start_year": -715,
    "end_year": -686,
    "date_label": "c. 715–686 a.C.; corregências debatidas",
    "precision": "approximate_disputed",
    "references": [
      "2 Reis 18–20",
      "2 Crônicas 29–32",
      "Isaías 36–39"
    ],
    "note": "As datas dependem da reconstrução das corregências com Acaz e dos sincronismos assírios.",
    "ranges": [
      [
        "2 Reis",
        18,
        20
      ],
      [
        "2 Crônicas",
        29,
        32
      ],
      [
        "Isaías",
        36,
        39
      ]
    ]
  },
  {
    "id": "zephaniah",
    "era_id": "reinos",
    "category": "prophets",
    "kingdom": "south",
    "ministry_region": "south",
    "name": "Sofonias",
    "role": "Profeta cujo cabeçalho situa sua atividade nos dias de Josias.",
    "start_year": -640,
    "end_year": -609,
    "date_label": "Reinado de Josias, c. 640–609 a.C.; intervalo amplo",
    "precision": "approximate_disputed",
    "references": [
      "Sofonias 1:1"
    ],
    "note": "O cabeçalho fornece o reinado de referência, mas não a duração exata do ministério nem a data de cada oráculo.",
    "ranges": [
      [
        "Sofonias",
        1,
        3
      ]
    ]
  },
  {
    "id": "jeremiah",
    "era_id": "reinos",
    "category": "prophets",
    "kingdom": "south",
    "ministry_region": "south",
    "name": "Jeremias",
    "role": "Profeta chamado no reinado de Josias; atravessou os reinados finais de Judá e a queda de Jerusalém.",
    "start_year": -627,
    "end_year": -586,
    "date_label": "A partir de c. 627 a.C. até a queda de Jerusalém em 586/587 a.C.; atividade posterior também narrada",
    "precision": "approximate_disputed",
    "references": [
      "Jeremias 1:1–3",
      "Jeremias 22",
      "Jeremias 24",
      "Jeremias 27–29",
      "Jeremias 37–44",
      "Jeremias 52"
    ],
    "note": "Jeremias 1:2 situa o chamado no décimo terceiro ano de Josias. O livro acompanha episódios nos reinados de Josias, Jeoaquim, Joaquim e Zedequias, além de acontecimentos depois da queda. A faixa não pretende datar o fim da vida do profeta.",
    "ranges": [
      [
        "Jeremias",
        1,
        52
      ]
    ]
  },
  {
    "id": "josiah",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "south",
    "name": "Josias",
    "role": "Rei de Judá associado às reformas religiosas.",
    "start_year": -640,
    "end_year": -609,
    "date_label": "c. 640–609 a.C.",
    "precision": "approximate",
    "references": [
      "2 Reis 22–23",
      "2 Crônicas 34–35",
      "Jeremias 1:1–3",
      "Sofonias 1:1"
    ],
    "note": "Jeremias situa seu chamado no décimo terceiro ano de Josias; Sofonias também situa seu ministério nesse reinado.",
    "ranges": [
      [
        "2 Reis",
        22,
        23
      ],
      [
        "2 Crônicas",
        34,
        35
      ],
      [
        "Jeremias",
        1,
        1
      ],
      [
        "Sofonias",
        1,
        1
      ]
    ]
  },
  {
    "id": "jehoiakim",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "south",
    "name": "Jeoaquim",
    "role": "Rei de Judá durante a pressão babilônica.",
    "start_year": -609,
    "end_year": -598,
    "date_label": "c. 609–598 a.C.",
    "precision": "approximate",
    "references": [
      "2 Reis 23:34–24:7",
      "2 Crônicas 36:4–8",
      "Jeremias 22:18–19",
      "Jeremias 25–26",
      "Jeremias 36"
    ],
    "note": "Jeremias registra confrontos e mensagens durante seu reinado.",
    "ranges": [
      [
        "2 Reis",
        23,
        24
      ],
      [
        "Jeremias",
        22,
        22
      ],
      [
        "Jeremias",
        25,
        26
      ],
      [
        "Jeremias",
        36,
        36
      ]
    ]
  },
  {
    "id": "jehoiachin",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "south",
    "name": "Joaquim (Jeconias)",
    "role": "Rei de Judá deportado para a Babilônia.",
    "start_year": -598,
    "end_year": -597,
    "date_label": "597 a.C.; reinado breve",
    "precision": "well_attested",
    "references": [
      "2 Reis 24:8–17",
      "2 Crônicas 36:9–10",
      "Jeremias 24",
      "Jeremias 29:1–2"
    ],
    "note": "A deportação de Joaquim é um marco cronológico importante para Jeremias e Ezequiel.",
    "ranges": [
      [
        "2 Reis",
        24,
        24
      ],
      [
        "Jeremias",
        24,
        24
      ],
      [
        "Jeremias",
        29,
        29
      ]
    ]
  },
  {
    "id": "zedekiah",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "south",
    "name": "Zedequias",
    "role": "Último rei de Judá antes da queda de Jerusalém.",
    "start_year": -597,
    "end_year": -586,
    "date_label": "597–586/587 a.C.",
    "precision": "well_attested",
    "references": [
      "2 Reis 24:17–25:7",
      "Jeremias 21",
      "Jeremias 27–29",
      "Jeremias 32",
      "Jeremias 34",
      "Jeremias 37–39",
      "Jeremias 52"
    ],
    "note": "Jeremias atuou durante esse reinado; a queda de Jerusalém encerra a monarquia em Judá.",
    "ranges": [
      [
        "2 Reis",
        24,
        25
      ],
      [
        "Jeremias",
        21,
        21
      ],
      [
        "Jeremias",
        27,
        29
      ],
      [
        "Jeremias",
        32,
        32
      ],
      [
        "Jeremias",
        34,
        34
      ],
      [
        "Jeremias",
        37,
        39
      ],
      [
        "Jeremias",
        52,
        52
      ]
    ]
  },
  {
    "id": "ahab",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "north",
    "name": "Acabe",
    "role": "Rei de Israel do Norte; seu reinado é o cenário principal dos ciclos de Elias e Micaías.",
    "start_year": -874,
    "end_year": -853,
    "date_label": "c. 874–853 a.C.; cronologia aproximada",
    "precision": "approximate_disputed",
    "references": ["1 Reis 16:29–22:40", "2 Crônicas 18"],
    "note": "A faixa representa a cronologia aproximada do reinado de Acabe. Elias e Micaías aparecem em episódios situados nesse reinado; isso não determina a duração exata de seus ministérios.",
    "ranges": [["1 Reis", 16, 22], ["2 Crônicas", 18, 18]]
  },
  {
    "id": "elijah",
    "era_id": "reinos",
    "category": "prophets",
    "kingdom": "north",
    "ministry_region": "north",
    "name": "Elias",
    "role": "Profeta durante os reinados de Acabe e Acazias, em Israel.",
    "start_year": -875,
    "end_year": -850,
    "date_label": "Século IX a.C.; período aproximado",
    "precision": "approximate_disputed",
    "references": [
      "1 Reis 17–22",
      "2 Reis 1–2"
    ],
    "note": "A cronologia é reconstruída a partir dos reinados e da sequência narrativa; não há datas absolutas para cada episódio.",
    "ranges": [
      [
        "1 Reis",
        17,
        22
      ],
      [
        "2 Reis",
        1,
        2
      ]
    ]
  },
  {
    "id": "elisha",
    "era_id": "reinos",
    "category": "prophets",
    "kingdom": "north",
    "ministry_region": "north",
    "name": "Eliseu",
    "role": "Profeta que sucede Elias e atua durante vários reinados de Israel.",
    "start_year": -850,
    "end_year": -800,
    "date_label": "Século IX a.C.; período aproximado",
    "precision": "approximate_disputed",
    "references": [
      "2 Reis 2–13"
    ],
    "note": "Seu ciclo atravessa mais de um reinado. A duração exata do ministério não é fornecida.",
    "ranges": [
      [
        "2 Reis",
        2,
        13
      ]
    ]
  },
  {
    "id": "ezekiel",
    "era_id": "reinos",
    "category": "prophets",
    "kingdom": "exile",
    "ministry_region": "exile",
    "name": "Ezequiel",
    "role": "Profeta entre os deportados na Babilônia; suas visões são datadas por anos do exílio.",
    "start_year": -593,
    "end_year": -571,
    "date_label": "c. 593–571 a.C.; datas internas do livro",
    "precision": "approximate",
    "references": [
      "Ezequiel 1:1–3",
      "Ezequiel 8:1",
      "Ezequiel 29:17",
      "Ezequiel 40:1"
    ],
    "note": "O livro fornece datas relativas ao exílio de Joaquim e ao reinado de Nabucodonosor. A faixa resume os marcos datados preservados, não necessariamente o fim da vida do profeta.",
    "ranges": [
      [
        "Ezequiel",
        1,
        48
      ]
    ]
  },
  {
    "id": "huldah",
    "era_id": "reinos",
    "category": "prophets",
    "kingdom": "south",
    "ministry_region": "south",
    "name": "Hulda",
    "role": "Profetisa consultada durante as reformas de Josias.",
    "start_year": -640,
    "end_year": -609,
    "date_label": "Reinado de Josias; período aproximado",
    "precision": "approximate",
    "references": [
      "2 Reis 22:14–20",
      "2 Crônicas 34:22–28"
    ],
    "note": "O texto registra sua atuação em um episódio específico, não a duração completa de sua vida ou ministério.",
    "ranges": [
      [
        "2 Reis",
        22,
        22
      ],
      [
        "2 Crônicas",
        34,
        34
      ]
    ]
  },
  {
    "id": "assyria",
    "era_id": "reinos",
    "category": "empires",
    "kingdom": "empire",
    "name": "Império Neoassírio",
    "role": "Potência imperial que dominou o Levante e conquistou Samaria.",
    "start_year": -911,
    "end_year": -609,
    "date_label": "c. 911–609 a.C.",
    "precision": "approximate",
    "references": [
      "2 Reis 15–19",
      "2 Reis 17"
    ],
    "note": "Faixa ampla do império; a relação com cada reino local variou ao longo do período.",
    "ranges": [
      [
        "2 Reis",
        15,
        19
      ],
      [
        "2 Reis",
        17,
        19
      ],
      [
        "Isaías",
        7,
        7
      ],
      [
        "Isaías",
        36,
        37
      ]
    ]
  },
  {
    "id": "babylon",
    "era_id": "reinos",
    "category": "empires",
    "kingdom": "empire",
    "name": "Império Neobabilônico",
    "role": "Potência que deportou grupos de Judá e destruiu Jerusalém.",
    "start_year": -626,
    "end_year": -539,
    "date_label": "c. 626–539 a.C.",
    "precision": "approximate",
    "references": [
      "2 Reis 24–25",
      "2 Crônicas 36",
      "Jeremias 25",
      "Jeremias 39",
      "Jeremias 52"
    ],
    "note": "A ascensão babilônica antecede a queda de Jerusalém; as deportações ocorreram em etapas distintas.",
    "ranges": [
      [
        "2 Reis",
        24,
        25
      ],
      [
        "Jeremias",
        25,
        25
      ],
      [
        "Jeremias",
        39,
        39
      ],
      [
        "Jeremias",
        52,
        52
      ]
    ]
  },
  {
    "id": "jonah",
    "era_id": "reinos",
    "category": "prophets",
    "kingdom": "north",
    "ministry_region": "foreign",
    "name": "Jonas, filho de Amitai",
    "role": "Profeta mencionado em 2 Reis durante o reinado de Jeroboão II.",
    "start_year": -793,
    "end_year": -753,
    "date_label": "Atuação atestada dentro do reinado de Jeroboão II (c. 793–753 a.C.); duração desconhecida",
    "precision": "approximate_disputed",
    "references": [
      "2 Reis 14:23–29",
      "2 Reis 14:25",
      "Jonas 1–4"
    ],
    "note": "A barra representa a janela do reinado em que 2 Reis 14:25 situa Jonas. A associação da missão narrada em Jonas 1–4 a esse período é uma reconstrução contextual plausível, não uma data informada pelo próprio livro. Não significa que seu ministério durou todo o reinado.",
    "ranges": [
      [
        "2 Reis",
        14,
        14
      ],
      [
        "Jonas",
        1,
        4
      ]
    ]
  },
  {
    "id": "michaiah",
    "era_id": "reinos",
    "category": "prophets",
    "kingdom": "north",
    "ministry_region": "north",
    "name": "Micaías, filho de Inlá",
    "role": "Profeta que confronta Acabe e anuncia a derrota na campanha contra Ramote-Gileade.",
    "start_year": -874,
    "end_year": -853,
    "date_label": "Episódio situado no reinado de Acabe; duração do ministério desconhecida",
    "precision": "approximate_disputed",
    "references": [
      "1 Reis 22:1–28",
      "2 Crônicas 18"
    ],
    "note": "A faixa indica somente a janela do reinado de Acabe na qual o episódio é narrado; não afirma que o ministério de Micaías durou todo esse período.",
    "ranges": [
      [
        "1 Reis",
        22,
        22
      ],
      [
        "2 Crônicas",
        18,
        18
      ]
    ]
  },
  {
    "id": "jeroboam-i",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "north",
    "name": "Jeroboão I",
    "role": "Jeroboão I — rei do Reino do Norte (Israel); cronologia aproximada.",
    "start_year": -931,
    "end_year": -910,
    "date_label": "c. 931–910 a.C.",
    "precision": "approximate_disputed",
    "references": ["1 Reis 11:26–14:20", "2 Crônicas 10–13"],
    "note": "Primeiro rei do Reino do Norte após a divisão. A cronologia segue uma reconstrução comum baseada em sincronismos; outras propostas deslocam alguns anos. A referência de datas segue uma reconstrução cronológica baseada nos sincronismos bíblicos; outras tabelas acadêmicas deslocam alguns reinados em anos ou ajustam corregências.",
    "ranges": [["1 Reis",11,14],["2 Crônicas",10,13]]
  },
  {
    "id": "nadab",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "north",
    "name": "Nadabe",
    "role": "Nadabe — rei do Reino do Norte (Israel); cronologia aproximada.",
    "start_year": -910,
    "end_year": -909,
    "date_label": "c. 910–909 a.C.",
    "precision": "approximate_disputed",
    "references": ["1 Reis 15:25–31"],
    "note": "Filho e sucessor de Jeroboão I; reinado breve, encerrado por Baasa. A referência de datas segue uma reconstrução cronológica baseada nos sincronismos bíblicos; outras tabelas acadêmicas deslocam alguns reinados em anos ou ajustam corregências.",
    "ranges": [["1 Reis",15,15]]
  },
  {
    "id": "baasha",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "north",
    "name": "Baasa",
    "role": "Baasa — rei do Reino do Norte (Israel); cronologia aproximada.",
    "start_year": -909,
    "end_year": -886,
    "date_label": "c. 909–886 a.C.",
    "precision": "approximate_disputed",
    "references": ["1 Reis 15:27–16:7", "2 Crônicas 16:1–6"],
    "note": "Fundou uma nova dinastia. As datas dependem dos sincronismos entre os calendários de Israel e Judá. A referência de datas segue uma reconstrução cronológica baseada nos sincronismos bíblicos; outras tabelas acadêmicas deslocam alguns reinados em anos ou ajustam corregências.",
    "ranges": [["1 Reis",15,16],["2 Crônicas",16,16]]
  },
  {
    "id": "elah",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "north",
    "name": "Elá",
    "role": "Elá — rei do Reino do Norte (Israel); cronologia aproximada.",
    "start_year": -886,
    "end_year": -885,
    "date_label": "c. 886–885 a.C.",
    "precision": "approximate_disputed",
    "references": ["1 Reis 16:6–14"],
    "note": "Filho de Baasa; foi assassinado por Zinri. A referência de datas segue uma reconstrução cronológica baseada nos sincronismos bíblicos; outras tabelas acadêmicas deslocam alguns reinados em anos ou ajustam corregências.",
    "ranges": [["1 Reis",16,16]]
  },
  {
    "id": "zimri",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "north",
    "name": "Zinri",
    "role": "Zinri — rei do Reino do Norte (Israel); cronologia aproximada.",
    "start_year": -885,
    "end_year": -884,
    "date_label": "885 a.C.; reinado de sete dias",
    "precision": "approximate_disputed",
    "references": ["1 Reis 16:9–20"],
    "note": "O texto informa sete dias de reinado. A barra usa apenas um intervalo anual para permitir a visualização; não representa um ano completo. A referência de datas segue uma reconstrução cronológica baseada nos sincronismos bíblicos; outras tabelas acadêmicas deslocam alguns reinados em anos ou ajustam corregências.",
    "ranges": [["1 Reis",16,16]]
  },
  {
    "id": "tibni",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "north",
    "name": "Tibni",
    "role": "Tibni — rei do Reino do Norte (Israel); cronologia aproximada.",
    "start_year": -885,
    "end_year": -880,
    "date_label": "c. 885–880 a.C.; pretendente rival",
    "precision": "approximate_disputed",
    "references": ["1 Reis 16:21–22"],
    "note": "Disputou o trono com Onri. Incluído como pretendente rival, não como sucessor cuja posição e duração sejam aceitas igualmente em todas as reconstruções. A referência de datas segue uma reconstrução cronológica baseada nos sincronismos bíblicos; outras tabelas acadêmicas deslocam alguns reinados em anos ou ajustam corregências.",
    "ranges": [["1 Reis",16,16]]
  },
  {
    "id": "omri",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "north",
    "name": "Onri",
    "role": "Onri — rei do Reino do Norte (Israel); cronologia aproximada.",
    "start_year": -885,
    "end_year": -874,
    "date_label": "c. 885–874 a.C.; sobreposição com Tibni",
    "precision": "approximate_disputed",
    "references": ["1 Reis 16:15–28", "Miqueias 6:16"],
    "note": "A cronologia considera o período de disputa com Tibni e o reinado consolidado de Onri. A duração exata da sobreposição varia conforme a reconstrução. A referência de datas segue uma reconstrução cronológica baseada nos sincronismos bíblicos; outras tabelas acadêmicas deslocam alguns reinados em anos ou ajustam corregências.",
    "ranges": [["1 Reis",16,16],["Miqueias",6,6]]
  },
  {
    "id": "ahaziah-israel",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "north",
    "name": "Acazias (Israel)",
    "role": "Acazias (Israel) — rei do Reino do Norte (Israel); cronologia aproximada.",
    "start_year": -853,
    "end_year": -852,
    "date_label": "c. 853–852 a.C.",
    "precision": "approximate_disputed",
    "references": ["1 Reis 22:51–53", "2 Reis 1"],
    "note": "Filho de Acabe; não confundir com Acazias, rei de Judá. A referência de datas segue uma reconstrução cronológica baseada nos sincronismos bíblicos; outras tabelas acadêmicas deslocam alguns reinados em anos ou ajustam corregências.",
    "ranges": [["1 Reis",22,22],["2 Reis",1,1]]
  },
  {
    "id": "joram-israel",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "north",
    "name": "Jorão (Israel)",
    "role": "Jorão (Israel) — rei do Reino do Norte (Israel); cronologia aproximada.",
    "start_year": -852,
    "end_year": -841,
    "date_label": "c. 852–841 a.C.",
    "precision": "approximate_disputed",
    "references": ["2 Reis 3:1–3", "8:25–29", "9:14–26"],
    "note": "Também chamado Jeorão. Filho de Acabe e irmão de Acazias; não confundir com Jeorão de Judá. A referência de datas segue uma reconstrução cronológica baseada nos sincronismos bíblicos; outras tabelas acadêmicas deslocam alguns reinados em anos ou ajustam corregências.",
    "ranges": [["2 Reis",3,3],["2 Reis",8,9]]
  },
  {
    "id": "jehu",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "north",
    "name": "Jeú",
    "role": "Jeú — rei do Reino do Norte (Israel); cronologia aproximada.",
    "start_year": -841,
    "end_year": -814,
    "date_label": "c. 841–814 a.C.",
    "precision": "approximate_disputed",
    "references": ["2 Reis 9–10", "2 Reis 15:12"],
    "note": "Sua revolta encerra a dinastia de Onri. Datas aproximadas, com possíveis diferenças de contagem dos anos de reinado. A referência de datas segue uma reconstrução cronológica baseada nos sincronismos bíblicos; outras tabelas acadêmicas deslocam alguns reinados em anos ou ajustam corregências.",
    "ranges": [["2 Reis",9,10],["2 Reis",15,15]]
  },
  {
    "id": "jehoahaz-israel",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "north",
    "name": "Jeoacaz (Israel)",
    "role": "Jeoacaz (Israel) — rei do Reino do Norte (Israel); cronologia aproximada.",
    "start_year": -814,
    "end_year": -798,
    "date_label": "c. 814–798 a.C.",
    "precision": "approximate_disputed",
    "references": ["2 Reis 13:1–9"],
    "note": "Filho de Jeú; seu reinado ocorre sob forte pressão arameia. A referência de datas segue uma reconstrução cronológica baseada nos sincronismos bíblicos; outras tabelas acadêmicas deslocam alguns reinados em anos ou ajustam corregências.",
    "ranges": [["2 Reis",13,13]]
  },
  {
    "id": "jehoash-israel",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "north",
    "name": "Jeoás (Israel)",
    "role": "Jeoás (Israel) — rei do Reino do Norte (Israel); cronologia aproximada.",
    "start_year": -798,
    "end_year": -782,
    "date_label": "c. 798–782 a.C.",
    "precision": "approximate_disputed",
    "references": ["2 Reis 13:10–25", "14:8–16", "2 Crônicas 25:17–24"],
    "note": "Também chamado Joás. Não confundir com Joás de Judá. Na reconstrução de Thiele, Jeroboão II exerceu corregência com seu pai Jeoás por cerca de 12 anos (c. 793–782 a.C.); o reinado exclusivo de Jeroboão II começa após a morte do pai. Essa leitura harmoniza 2 Reis 13:10 (Jeoás no 37º ano de Joás de Judá) com 2 Reis 14:23 (Jeroboão II no 15º ano de Amazias). A corregência é uma reconstrução dos sincronismos, não uma frase explícita do texto. Outras cronologias propõem ajustes diferentes.",
    "sources": ["Edwin R. Thiele, “Coregencies and Overlapping Reigns Among the Hebrew Kings”, Journal of Biblical Literature 93, no. 2 (1974), pp. 174–200; August H. Konkel, commentary on 2 Kings, The Gospel Coalition, appendix “Chronology of Israel and Judah”.", "Kyle H. Heimer and George A. Pierce (eds.), The Ancient Israelite World (Routledge, 2023), chapter “Competing Chronologies, Competing Histories”."],
    "ranges": [["2 Reis",13,14],["2 Crônicas",25,25]]
  },
  {
    "id": "zechariah-israel",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "north",
    "name": "Zacarias (Israel)",
    "role": "Zacarias (Israel) — rei do Reino do Norte (Israel); cronologia aproximada.",
    "start_year": -753,
    "end_year": -752,
    "date_label": "c. 753–752 a.C.; seis meses",
    "precision": "approximate_disputed",
    "references": ["2 Reis 15:8–12"],
    "note": "Último rei da dinastia de Jeú; o texto informa seis meses de reinado. A referência de datas segue uma reconstrução cronológica baseada nos sincronismos bíblicos; outras tabelas acadêmicas deslocam alguns reinados em anos ou ajustam corregências.",
    "ranges": [["2 Reis",15,15]]
  },
  {
    "id": "shallum",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "north",
    "name": "Salum",
    "role": "Salum — rei do Reino do Norte (Israel); cronologia aproximada.",
    "start_year": -752,
    "end_year": -751,
    "date_label": "c. 752 a.C.; um mês",
    "precision": "approximate_disputed",
    "references": ["2 Reis 15:13–15"],
    "note": "Assassinou Zacarias e reinou apenas um mês, segundo o texto. A referência de datas segue uma reconstrução cronológica baseada nos sincronismos bíblicos; outras tabelas acadêmicas deslocam alguns reinados em anos ou ajustam corregências.",
    "ranges": [["2 Reis",15,15]]
  },
  {
    "id": "menahem",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "north",
    "name": "Menaém",
    "role": "Menaém — rei do Reino do Norte (Israel); cronologia aproximada.",
    "start_year": -752,
    "end_year": -742,
    "date_label": "c. 752–742 a.C.",
    "precision": "approximate_disputed",
    "references": ["2 Reis 15:14–22"],
    "note": "Seu período se sobrepõe às reivindicações de Peca em algumas reconstruções cronológicas. A referência de datas segue uma reconstrução cronológica baseada nos sincronismos bíblicos; outras tabelas acadêmicas deslocam alguns reinados em anos ou ajustam corregências.",
    "ranges": [["2 Reis",15,15]]
  },
  {
    "id": "pekahiah",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "north",
    "name": "Pecaías",
    "role": "Pecaías — rei do Reino do Norte (Israel); cronologia aproximada.",
    "start_year": -742,
    "end_year": -740,
    "date_label": "c. 742–740 a.C.",
    "precision": "approximate_disputed",
    "references": ["2 Reis 15:22–26"],
    "note": "Filho e sucessor de Menaém; foi assassinado por Peca. A referência de datas segue uma reconstrução cronológica baseada nos sincronismos bíblicos; outras tabelas acadêmicas deslocam alguns reinados em anos ou ajustam corregências.",
    "ranges": [["2 Reis",15,15]]
  },
  {
    "id": "pekah",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "north",
    "name": "Peca",
    "role": "Peca — rei do Reino do Norte (Israel); cronologia aproximada.",
    "start_year": -752,
    "end_year": -732,
    "date_label": "c. 752–732 a.C.; rivalidades e corregências discutidas",
    "precision": "approximate_disputed",
    "references": ["2 Reis 15:25–31", "Isaías 7:1–9"],
    "note": "As datas de Peca são especialmente debatidas: algumas reconstruções consideram um período rival na Transjordânia e sobreposição com Menaém/Pecaías. A referência de datas segue uma reconstrução cronológica baseada nos sincronismos bíblicos; outras tabelas acadêmicas deslocam alguns reinados em anos ou ajustam corregências.",
    "ranges": [["2 Reis",15,15],["Isaías",7,7]]
  },
  {
    "id": "hoshea",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "north",
    "name": "Oseias (rei de Israel)",
    "role": "Oseias (rei de Israel) — rei do Reino do Norte (Israel); cronologia aproximada.",
    "start_year": -732,
    "end_year": -722,
    "date_label": "c. 732–722 a.C.",
    "precision": "approximate_disputed",
    "references": ["2 Reis 15:30", "17:1–6", "18:9–12"],
    "note": "Último rei do Reino do Norte; Samaria caiu durante seu reinado. Não confundir com o profeta Oseias. A referência de datas segue uma reconstrução cronológica baseada nos sincronismos bíblicos; outras tabelas acadêmicas deslocam alguns reinados em anos ou ajustam corregências.",
    "ranges": [["2 Reis",15,15],["2 Reis",17,18]]
  },
  {
    "id": "rehoboam",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "south",
    "name": "Roboão",
    "role": "Roboão — governante do Reino do Sul (Judá); cronologia aproximada.",
    "start_year": -931,
    "end_year": -913,
    "date_label": "c. 931–913 a.C.",
    "precision": "approximate_disputed",
    "references": ["1 Reis 12:1–24", "14:21–31", "2 Crônicas 10–12"],
    "note": "Filho de Salomão; seu reinado marca a divisão da monarquia. A referência de datas segue uma reconstrução cronológica baseada nos sincronismos bíblicos; outras tabelas acadêmicas deslocam alguns reinados em anos ou ajustam corregências.",
    "ranges": [["1 Reis",12,12],["1 Reis",14,14],["2 Crônicas",10,12]]
  },
  {
    "id": "abijah",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "south",
    "name": "Abias (Abião)",
    "role": "Abias (Abião) — governante do Reino do Sul (Judá); cronologia aproximada.",
    "start_year": -913,
    "end_year": -911,
    "date_label": "c. 913–911 a.C.",
    "precision": "approximate_disputed",
    "references": ["1 Reis 15:1–8", "2 Crônicas 13"],
    "note": "Também chamado Abião em algumas traduções de 1 Reis. A referência de datas segue uma reconstrução cronológica baseada nos sincronismos bíblicos; outras tabelas acadêmicas deslocam alguns reinados em anos ou ajustam corregências.",
    "ranges": [["1 Reis",15,15],["2 Crônicas",13,13]]
  },
  {
    "id": "asa",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "south",
    "name": "Asa",
    "role": "Asa — governante do Reino do Sul (Judá); cronologia aproximada.",
    "start_year": -911,
    "end_year": -870,
    "date_label": "c. 911–870 a.C.",
    "precision": "approximate_disputed",
    "references": ["1 Reis 15:9–24", "2 Crônicas 14–16"],
    "note": "Seu longo reinado atravessa parte dos reinados de Baasa e outros reis do Norte; os sincronismos apresentam dificuldades de cálculo. A referência de datas segue uma reconstrução cronológica baseada nos sincronismos bíblicos; outras tabelas acadêmicas deslocam alguns reinados em anos ou ajustam corregências.",
    "ranges": [["1 Reis",15,15],["2 Crônicas",14,16]]
  },
  {
    "id": "jehoshaphat",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "south",
    "name": "Josafá",
    "role": "Josafá — governante do Reino do Sul (Judá); cronologia aproximada.",
    "start_year": -872,
    "end_year": -848,
    "date_label": "c. 872–848 a.C.; corregência anterior possível",
    "precision": "approximate_disputed",
    "references": ["1 Reis 22:41–50", "2 Crônicas 17–20"],
    "note": "A cronologia costuma considerar uma sobreposição com Asa e relações políticas com Acabe e seus sucessores. A referência de datas segue uma reconstrução cronológica baseada nos sincronismos bíblicos; outras tabelas acadêmicas deslocam alguns reinados em anos ou ajustam corregências.",
    "ranges": [["1 Reis",22,22],["2 Crônicas",17,20]]
  },
  {
    "id": "jehoram-judah",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "south",
    "name": "Jeorão (Judá)",
    "role": "Jeorão (Judá) — governante do Reino do Sul (Judá); cronologia aproximada.",
    "start_year": -853,
    "end_year": -841,
    "date_label": "c. 853–841 a.C.; corregência possível",
    "precision": "approximate_disputed",
    "references": ["2 Reis 8:16–24", "2 Crônicas 21"],
    "note": "Também chamado Jorão. A cronologia inclui uma possível corregência com Josafá; não confundir com Jorão de Israel. A referência de datas segue uma reconstrução cronológica baseada nos sincronismos bíblicos; outras tabelas acadêmicas deslocam alguns reinados em anos ou ajustam corregências.",
    "ranges": [["2 Reis",8,8],["2 Crônicas",21,21]]
  },
  {
    "id": "ahaziah-judah",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "south",
    "name": "Acazias (Judá)",
    "role": "Acazias (Judá) — governante do Reino do Sul (Judá); cronologia aproximada.",
    "start_year": -841,
    "end_year": -840,
    "date_label": "c. 841 a.C.; reinado breve",
    "precision": "approximate_disputed",
    "references": ["2 Reis 8:25–29", "9:27–29", "2 Crônicas 22:1–9"],
    "note": "Rei de Judá, ligado por parentesco à casa de Acabe. Não confundir com Acazias de Israel. A referência de datas segue uma reconstrução cronológica baseada nos sincronismos bíblicos; outras tabelas acadêmicas deslocam alguns reinados em anos ou ajustam corregências.",
    "ranges": [["2 Reis",8,9],["2 Crônicas",22,22]]
  },
  {
    "id": "athaliah",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "south",
    "name": "Atalia",
    "role": "Atalia — governante do Reino do Sul (Judá); cronologia aproximada.",
    "start_year": -841,
    "end_year": -835,
    "date_label": "c. 841–835 a.C.",
    "precision": "approximate_disputed",
    "references": ["2 Reis 11", "2 Crônicas 22:10–23:21"],
    "note": "Governante mulher que tomou o poder em Judá. Incluída para representar a sucessão narrada, embora sua legitimidade régia seja avaliada de formas diferentes. A referência de datas segue uma reconstrução cronológica baseada nos sincronismos bíblicos; outras tabelas acadêmicas deslocam alguns reinados em anos ou ajustam corregências.",
    "ranges": [["2 Reis",11,11],["2 Crônicas",22,23]]
  },
  {
    "id": "joash-judah",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "south",
    "name": "Joás (Judá)",
    "role": "Joás (Judá) — governante do Reino do Sul (Judá); cronologia aproximada.",
    "start_year": -835,
    "end_year": -796,
    "date_label": "c. 835–796 a.C.",
    "precision": "approximate_disputed",
    "references": ["2 Reis 11:21–12:21", "2 Crônicas 24"],
    "note": "Também chamado Jeoás. Reinou após a queda de Atalia; não confundir com Jeoás de Israel. A referência de datas segue uma reconstrução cronológica baseada nos sincronismos bíblicos; outras tabelas acadêmicas deslocam alguns reinados em anos ou ajustam corregências.",
    "ranges": [["2 Reis",11,12],["2 Crônicas",24,24]]
  },
  {
    "id": "amaziah",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "south",
    "name": "Amazias",
    "role": "Amazias — governante do Reino do Sul (Judá); cronologia aproximada.",
    "start_year": -796,
    "end_year": -767,
    "date_label": "c. 796–767 a.C.",
    "precision": "approximate_disputed",
    "references": ["2 Reis 14:1–20", "2 Crônicas 25"],
    "note": "Na reconstrução de Thiele, os reinados de Amazias e Uzias se sobrepõem por cerca de 24 anos (c. 792–767 a.C.), mas Thiele ressalva que isso não seria uma corregência formal: após Amazias ser capturado por Jeoás de Israel, o povo colocou Uzias, então com 16 anos, no trono (2 Reis 14:13–21; 2 Crônicas 25:23–26:3). Amazias teria permanecido vivo, inicialmente cativo, e depois retornado a Judá; 2 Reis 14:17 e 2 Crônicas 25:25 dizem que viveu mais quinze anos após a morte de Jeoás. Assim, dois nomes aparecem no mesmo intervalo, mas não necessariamente como dois reis governando conjuntamente. Esta é a reconstrução de Thiele; outras cronologias diferem.",
    "sources": ["Edwin R. Thiele, “Coregencies and Overlapping Reigns Among the Hebrew Kings”, Journal of Biblical Literature 93, no. 2 (1974), pp. 174–200; August H. Konkel, commentary on 2 Kings, The Gospel Coalition, appendix “Chronology of Israel and Judah”.", "Kyle H. Heimer and George A. Pierce (eds.), The Ancient Israelite World (Routledge, 2023), chapter “Competing Chronologies, Competing Histories”."],
    "ranges": [["2 Reis",14,14],["2 Crônicas",25,25]]
  },
  {
    "id": "jotham",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "south",
    "name": "Jotão",
    "role": "Jotão — governante do Reino do Sul (Judá); cronologia aproximada.",
    "start_year": -750,
    "end_year": -732,
    "date_label": "c. 750–732 a.C.; corregência com Uzias",
    "precision": "approximate_disputed",
    "references": ["2 Reis 15:32–38", "2 Crônicas 27", "Isaías 1:1"],
    "note": "A data inicial pode refletir corregência enquanto Uzias ainda vivia; os anos oficiais são reconstruídos de maneiras diferentes. A referência de datas segue uma reconstrução cronológica baseada nos sincronismos bíblicos; outras tabelas acadêmicas deslocam alguns reinados em anos ou ajustam corregências.",
    "ranges": [["2 Reis",15,15],["2 Crônicas",27,27],["Isaías",1,1]]
  },
  {
    "id": "ahaz",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "south",
    "name": "Acaz",
    "role": "Acaz — governante do Reino do Sul (Judá); cronologia aproximada.",
    "start_year": -735,
    "end_year": -715,
    "date_label": "c. 735–715 a.C.; corregência e sincronismos debatidos",
    "precision": "approximate_disputed",
    "references": ["2 Reis 16", "2 Crônicas 28", "Isaías 7–8"],
    "note": "Seu reinado está ligado à crise siro-efraimita e à intervenção assíria. As datas variam conforme a reconstrução das corregências. A referência de datas segue uma reconstrução cronológica baseada nos sincronismos bíblicos; outras tabelas acadêmicas deslocam alguns reinados em anos ou ajustam corregências.",
    "ranges": [["2 Reis",16,16],["2 Crônicas",28,28],["Isaías",7,8]]
  },
  {
    "id": "manasseh",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "south",
    "name": "Manassés",
    "role": "Manassés — governante do Reino do Sul (Judá); cronologia aproximada.",
    "start_year": -697,
    "end_year": -642,
    "date_label": "c. 697–642 a.C.; corregência inicial possível",
    "precision": "approximate_disputed",
    "references": ["2 Reis 21:1–18", "2 Crônicas 33:1–20"],
    "note": "O início pode incluir corregência com Ezequias; a duração é uma das mais longas atribuídas a um rei de Judá. A referência de datas segue uma reconstrução cronológica baseada nos sincronismos bíblicos; outras tabelas acadêmicas deslocam alguns reinados em anos ou ajustam corregências.",
    "ranges": [["2 Reis",21,21],["2 Crônicas",33,33]]
  },
  {
    "id": "amon",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "south",
    "name": "Amom",
    "role": "Amom — governante do Reino do Sul (Judá); cronologia aproximada.",
    "start_year": -642,
    "end_year": -640,
    "date_label": "c. 642–640 a.C.",
    "precision": "approximate_disputed",
    "references": ["2 Reis 21:19–26", "2 Crônicas 33:21–25"],
    "note": "Filho e sucessor de Manassés; foi assassinado após dois anos. A referência de datas segue uma reconstrução cronológica baseada nos sincronismos bíblicos; outras tabelas acadêmicas deslocam alguns reinados em anos ou ajustam corregências.",
    "ranges": [["2 Reis",21,21],["2 Crônicas",33,33]]
  },
  {
    "id": "jehoahaz-judah",
    "era_id": "reinos",
    "category": "rulers",
    "kingdom": "south",
    "name": "Jeoacaz (Judá)",
    "role": "Jeoacaz (Judá) — governante do Reino do Sul (Judá); cronologia aproximada.",
    "start_year": -609,
    "end_year": -608,
    "date_label": "609 a.C.; três meses",
    "precision": "approximate_disputed",
    "references": ["2 Reis 23:30–34", "2 Crônicas 36:1–4"],
    "note": "Reinado de três meses; foi deposto por Faraó Neco. Não confundir com Jeoacaz de Israel. A referência de datas segue uma reconstrução cronológica baseada nos sincronismos bíblicos; outras tabelas acadêmicas deslocam alguns reinados em anos ou ajustam corregências.",
    "ranges": [["2 Reis",23,23],["2 Crônicas",36,36]]
  },
  {"id":"adam-eve","era_id":"origens","category":"other","name":"Adão e Eva","role":"Primeiro casal na narrativa de Gênesis; personagens centrais da criação e da queda.","sequence_start":10,"sequence_end":20,"date_label":"Narrativa primeva; sem data histórica absoluta","precision":"undated","references":["Gênesis 1–3"],"note":"A posição indica a ordem da narrativa, não a duração da vida nem uma data de calendário.","ranges":[["Gênesis",1,3]]},
  {"id":"cain-abel-figures","era_id":"origens","category":"other","name":"Caim e Abel","role":"Filhos de Adão e Eva; o conflito entre os irmãos é narrado em Gênesis 4.","sequence_start":30,"sequence_end":30,"date_label":"Primeiras gerações narradas em Gênesis","precision":"undated","references":["Gênesis 4"],"note":"O texto não fornece datas absolutas para esses personagens.","ranges":[["Gênesis",4,4]]},
  {"id":"seth","era_id":"origens","category":"other","name":"Sete e sua linhagem","role":"Linha genealógica apresentada após a morte de Abel.","sequence_start":35,"sequence_end":40,"date_label":"Genealogia de Gênesis 4–5; sem data absoluta","precision":"undated","references":["Gênesis 4:25–5:32"],"note":"A sequência genealógica não deve ser convertida automaticamente em cronologia histórica consensual.","ranges":[["Gênesis",4,5]]},
  {"id":"enoch","era_id":"origens","category":"other","name":"Enoque","role":"Descendente de Sete cuja caminhada com Deus recebe destaque na genealogia.","sequence_start":40,"sequence_end":40,"date_label":"Antes do dilúvio na sequência genealógica","precision":"undated","references":["Gênesis 5:18–24"],"note":"A posição é genealógica e narrativa, não uma data absoluta.","ranges":[["Gênesis",5,5]]},
  {"id":"noah","era_id":"origens","category":"other","name":"Noé","role":"Personagem central do relato do dilúvio e da aliança posterior.","sequence_start":50,"sequence_end":60,"date_label":"Ciclo de Noé; datação histórica discutida","precision":"undated","references":["Gênesis 5:28–9:29"],"note":"A barra indica o bloco narrativo em que Noé aparece, não uma estimativa da vida em anos de calendário.","ranges":[["Gênesis",5,9]]},
  {"id":"noahs-sons","era_id":"origens","category":"other","name":"Sem, Cam e Jafé","role":"Filhos de Noé, associados à narrativa do dilúvio e às genealogias das nações.","sequence_start":55,"sequence_end":70,"date_label":"Ciclo do dilúvio e genealogias posteriores","precision":"undated","references":["Gênesis 5:32","Gênesis 6–10"],"note":"A ordem representa a sequência textual, sem resolver questões cronológicas das genealogias.","ranges":[["Gênesis",5,10]]},
  {"id":"abraham","era_id":"patriarcas","category":"other","name":"Abraão","role":"Patriarca chamado por Deus; a narrativa acompanha sua jornada, alianças e família.","start_year":-2000,"end_year":-1900,"date_label":"Proposta ampla para o início do segundo milênio a.C.; discutida","precision":"approximate_disputed","references":["Gênesis 12–25"],"note":"A Bíblia não fornece datas de calendário para Abraão. A barra é uma aproximação historiográfica ampla, não uma datação consensual.","ranges":[["Gênesis",12,25]]},
  {"id":"sarah","era_id":"patriarcas","category":"other","name":"Sara","role":"Esposa de Abraão e mãe de Isaque; participa de episódios centrais da promessa e da família patriarcal.","start_year":-2000,"end_year":-1900,"date_label":"Período patriarcal; cronologia absoluta discutida","precision":"approximate_disputed","references":["Gênesis 11:29–23:20"],"note":"O texto informa idades em episódios específicos, mas não permite fixar um ano histórico consensual.","ranges":[["Gênesis",11,23]]},
  {"id":"lot","era_id":"patriarcas","category":"other","name":"Ló","role":"Parente de Abraão; sua trajetória se relaciona aos episódios de Sodoma e Gomorra.","start_year":-2000,"end_year":-1900,"date_label":"Período patriarcal; cronologia absoluta discutida","precision":"approximate_disputed","references":["Gênesis 11–14","Gênesis 18–19"],"note":"Intervalo contextual aproximado, não duração biográfica documentada.","ranges":[["Gênesis",11,14],["Gênesis",18,19]]},
  {"id":"isaac-figure","era_id":"patriarcas","category":"other","name":"Isaque","role":"Filho de Abraão e Sara; herdeiro da promessa na narrativa patriarcal.","start_year":-1950,"end_year":-1800,"date_label":"Período patriarcal; cronologia absoluta discutida","precision":"approximate_disputed","references":["Gênesis 21–28"],"note":"A barra contextualiza o ciclo narrativo e não afirma precisão cronológica.","ranges":[["Gênesis",21,28]]},
  {"id":"jacob-figure","era_id":"patriarcas","category":"other","name":"Jacó (Israel)","role":"Filho de Isaque; pai dos filhos associados à formação das tribos de Israel.","start_year":-1900,"end_year":-1750,"date_label":"Período patriarcal; cronologia absoluta discutida","precision":"approximate_disputed","references":["Gênesis 25–50"],"note":"A conversão das idades e genealogias em calendário histórico depende de reconstruções discutidas.","ranges":[["Gênesis",25,50]]},
  {"id":"esau","era_id":"patriarcas","category":"other","name":"Esaú","role":"Irmão de Jacó; sua história acompanha conflitos familiares e a formação dos povos vizinhos de Israel.","start_year":-1900,"end_year":-1800,"date_label":"Período patriarcal; cronologia absoluta discutida","precision":"approximate_disputed","references":["Gênesis 25–36"],"note":"Intervalo contextual do ciclo narrativo.","ranges":[["Gênesis",25,36]]},
  {"id":"joseph","era_id":"patriarcas","category":"other","name":"José","role":"Filho de Jacó; vendido pelos irmãos e elevado a uma posição de autoridade no Egito.","start_year":-1850,"end_year":-1750,"date_label":"Final do ciclo patriarcal; cronologia absoluta discutida","precision":"approximate_disputed","references":["Gênesis 37–50"],"note":"A identificação do faraó e a data absoluta da narrativa permanecem discutidas.","ranges":[["Gênesis",37,50]]},
  {"id":"moses","era_id":"egito","category":"other","name":"Moisés","role":"Líder chamado para confrontar Faraó, conduzir Israel para fora do Egito e mediar a aliança no Sinai.","sequence_start":20,"sequence_end":60,"date_label":"Ciclo de Moisés em Êxodo; sem data absoluta consensual","precision":"undated","references":["Êxodo 2–40","Atos 7:20–44"],"note":"A sequência pode ser reconstruída a partir do texto. As idades e os períodos de quarenta anos em Atos 7 não determinam, por si sós, o ano do calendário egípcio.","ranges":[["Êxodo",2,40],["Atos",7,20]]},
  {"id":"aaron","era_id":"egito","category":"other","name":"Arão","role":"Irmão de Moisés e porta-voz diante de Faraó; posteriormente exerce o sacerdócio.","sequence_start":35,"sequence_end":60,"date_label":"Ciclo de Moisés e do êxodo","precision":"undated","references":["Êxodo 4–40"],"note":"A posição representa sua participação na sequência narrativa, não uma duração de vida calculada.","ranges":[["Êxodo",4,40]]},
  {"id":"miriam","era_id":"egito","category":"other","name":"Miriã","role":"Irmã de Moisés e Arão; aparece na preservação de Moisés e no cântico após a travessia do mar.","sequence_start":20,"sequence_end":50,"date_label":"Narrativas de Êxodo; sem data absoluta","precision":"undated","references":["Êxodo 2:4–8","Êxodo 15:20–21","Números 12"],"note":"O texto não fornece uma cronologia biográfica completa.","ranges":[["Êxodo",2,2],["Êxodo",15,15],["Números",12,12]]},
  {"id":"pharaoh-exodus","era_id":"egito","category":"other","name":"Faraó do Êxodo (não identificado)","role":"Governante egípcio confrontado por Moisés na narrativa da libertação.","sequence_start":10,"sequence_end":50,"date_label":"Identidade e data discutidas","precision":"disputed","references":["Êxodo 1–14"],"note":"Êxodo não fornece o nome desse faraó. Não o identificamos automaticamente com um governante específico.","ranges":[["Êxodo",1,14]]},
  {"id":"joshua-exodus","era_id":"exodo","category":"other","name":"Josué","role":"Assistente de Moisés e sucessor na liderança de Israel durante a entrada em Canaã.","sequence_start":30,"sequence_end":60,"date_label":"Da jornada no deserto à entrada em Canaã","precision":"undated","references":["Êxodo 17:8–16","Números 13–14","Deuteronômio 31–34","Josué 1–5"],"note":"A sequência narrativa é clara; a data absoluta depende da hipótese cronológica adotada para o êxodo.","ranges":[["Êxodo",17,17],["Números",13,14],["Deuteronômio",31,34],["Josué",1,5]]},
  {"id":"caleb","era_id":"exodo","category":"other","name":"Calebe","role":"Um dos espias que confiam na promessa e figura importante na distribuição da terra.","sequence_start":35,"sequence_end":60,"date_label":"Deserto e distribuição da terra","precision":"undated","references":["Números 13–14","Josué 14"],"note":"A posição acompanha os episódios narrados, sem atribuir um ano de calendário.","ranges":[["Números",13,14],["Josué",14,14]]},
  {"id":"eleazar","era_id":"exodo","category":"other","name":"Eleazar","role":"Filho de Arão e sacerdote durante a transição para a geração que entra em Canaã.","sequence_start":35,"sequence_end":60,"date_label":"Jornada no deserto e entrada em Canaã","precision":"undated","references":["Números 20:22–29","Josué 14:1","Josué 19:51"],"note":"A faixa acompanha episódios do texto, não uma biografia datada.","ranges":[["Números",20,20],["Josué",14,14],["Josué",19,19]]},
  {"id":"deborah","era_id":"juizes","category":"other","name":"Débora","role":"Profetisa e juíza que lidera Israel no contexto da opressão de Jabim e Sísera.","start_year":-1200,"end_year":-1100,"date_label":"Período dos juízes; cronologia aproximada e discutida","precision":"approximate_disputed","references":["Juízes 4–5"],"note":"O texto não fornece ano absoluto; a faixa situa o ciclo em uma reconstrução ampla do período dos juízes.","ranges":[["Juízes",4,5]]},
  {"id":"gideon","era_id":"juizes","category":"other","name":"Gideão","role":"Juiz chamado durante a opressão midianita.","start_year":-1150,"end_year":-1100,"date_label":"Período dos juízes; cronologia aproximada","precision":"approximate_disputed","references":["Juízes 6–8"],"note":"Os ciclos dos juízes podem ter ocorrido em regiões e períodos parcialmente sobrepostos.","ranges":[["Juízes",6,8]]},
  {"id":"jephthah","era_id":"juizes","category":"other","name":"Jefté","role":"Líder de Gileade durante conflito com os amonitas.","start_year":-1100,"end_year":-1050,"date_label":"Período dos juízes; cronologia aproximada","precision":"approximate_disputed","references":["Juízes 10:6–12:7"],"note":"A duração e a posição exata do ciclo são discutidas.","ranges":[["Juízes",10,12]]},
  {"id":"samson","era_id":"juizes","category":"other","name":"Sansão","role":"Juiz associado aos conflitos com os filisteus.","start_year":-1100,"end_year":-1050,"date_label":"Final do período dos juízes; cronologia aproximada","precision":"approximate_disputed","references":["Juízes 13–16"],"note":"A barra indica contexto aproximado, não um reinado ou ministério contínuo documentado.","ranges":[["Juízes",13,16]]},
  {"id":"boaz-ruth","era_id":"juizes","category":"other","name":"Rute e Boaz","role":"Personagens do período dos juízes; a narrativa acompanha a família que antecede a linhagem de Davi.","start_year":-1150,"end_year":-1050,"date_label":"Durante o período dos juízes; datação aproximada","precision":"approximate_disputed","references":["Rute 1–4"],"note":"O livro não fornece um ano específico nem sincronismo explícito com um juiz nomeado.","ranges":[["Rute",1,4]]},
  {"id":"cyrus","era_id":"persa","category":"other","name":"Ciro, rei da Pérsia","role":"Governante persa associado à conquista da Babilônia e ao decreto que permitiu o retorno de grupos judaítas.","start_year":-559,"end_year":-530,"date_label":"559 a.C.–530 a.C.; intervalo aproximado","precision":"approximate_disputed","references":["Esdras 1:1–4; 2 Crônicas 36:22–23"],"note":"A faixa oferece orientação cronológica aproximada. Não implica que a pessoa tenha exercido sua atividade pública durante todo o intervalo nem substitui a consulta às fontes.","ranges":[["Esdras",1,1],["2 Crônicas",36,36],["Isaías",44,45]]},
  {"id":"darius-persia","era_id":"persa","category":"other","name":"Dario I","role":"Rei persa durante a retomada e conclusão da reconstrução do templo em Jerusalém.","start_year":-522,"end_year":-486,"date_label":"522 a.C.–486 a.C.; intervalo aproximado","precision":"approximate_disputed","references":["Esdras 4–6; Ageu 1:1; Zacarias 1:1"],"note":"A faixa oferece orientação cronológica aproximada. Não implica que a pessoa tenha exercido sua atividade pública durante todo o intervalo nem substitui a consulta às fontes.","ranges":[["Esdras",4,6],["Ageu",1,2],["Zacarias",1,8]]},
  {"id":"zerubbabel","era_id":"persa","category":"other","name":"Zorobabel","role":"Líder da comunidade que retorna do exílio e figura central na reconstrução do templo.","start_year":-538,"end_year":-515,"date_label":"538 a.C.–515 a.C.; intervalo aproximado","precision":"approximate_disputed","references":["Esdras 2–5; Ageu 1–2; Zacarias 4"],"note":"A faixa oferece orientação cronológica aproximada. Não implica que a pessoa tenha exercido sua atividade pública durante todo o intervalo nem substitui a consulta às fontes.","ranges":[["Esdras",2,5],["Ageu",1,2],["Zacarias",4,4]]},
  {"id":"ezra","era_id":"persa","category":"other","name":"Esdras","role":"Escriba e sacerdote associado ao ensino da Lei e à reorganização da comunidade em Jerusalém.","start_year":-458,"end_year":-430,"date_label":"458 a.C.–430 a.C.; intervalo aproximado","precision":"approximate_disputed","references":["Esdras 7–10; Neemias 8"],"note":"A faixa oferece orientação cronológica aproximada. Não implica que a pessoa tenha exercido sua atividade pública durante todo o intervalo nem substitui a consulta às fontes.","ranges":[["Esdras",7,10],["Neemias",8,8]]},
  {"id":"nehemiah","era_id":"persa","category":"other","name":"Neemias","role":"Governador associado à reconstrução das muralhas de Jerusalém e à reorganização da comunidade.","start_year":-445,"end_year":-430,"date_label":"445 a.C.–430 a.C.; intervalo aproximado","precision":"approximate_disputed","references":["Neemias 1–13"],"note":"A faixa oferece orientação cronológica aproximada. Não implica que a pessoa tenha exercido sua atividade pública durante todo o intervalo nem substitui a consulta às fontes.","ranges":[["Neemias",1,13]]},
  {"id":"alexander","era_id":"helenistico","category":"other","name":"Alexandre, o Grande","role":"Rei da Macedônia cuja conquista encerra o domínio persa e inaugura a era helenística.","start_year":-336,"end_year":-323,"date_label":"336 a.C.–323 a.C.; intervalo aproximado","precision":"approximate_disputed","references":["Daniel 8 (interpretação histórica comum); contexto helenístico"],"note":"A faixa oferece orientação cronológica aproximada. Não implica que a pessoa tenha exercido sua atividade pública durante todo o intervalo nem substitui a consulta às fontes.","ranges":[["Daniel",8,11]]},
  {"id":"antiochus-iv","era_id":"helenistico","category":"other","name":"Antíoco IV Epifânio","role":"Rei selêucida associado à crise religiosa que antecede a revolta dos Macabeus.","start_year":-175,"end_year":-164,"date_label":"175 a.C.–164 a.C.; intervalo aproximado","precision":"approximate_disputed","references":["Daniel 11; 1 Macabeus 1 (fonte histórica deuterocanônica)"],"note":"A faixa oferece orientação cronológica aproximada. Não implica que a pessoa tenha exercido sua atividade pública durante todo o intervalo nem substitui a consulta às fontes.","ranges":[["Daniel",11,11]]},
  {"id":"judas-maccabeus","era_id":"helenistico","category":"other","name":"Judas Macabeu","role":"Líder da revolta dos Macabeus e da retomada do culto no templo.","start_year":-167,"end_year":-160,"date_label":"167 a.C.–160 a.C.; intervalo aproximado","precision":"approximate_disputed","references":["1 Macabeus 3–4; 2 Macabeus 8–10"],"note":"A faixa oferece orientação cronológica aproximada. Não implica que a pessoa tenha exercido sua atividade pública durante todo o intervalo nem substitui a consulta às fontes.","ranges":[]},
  {"id":"herod","era_id":"romano","category":"other","name":"Herodes, o Grande","role":"Rei cliente de Roma na Judeia durante o contexto do nascimento de Jesus; a datação do nascimento de Jesus é discutida.","start_year":-37,"end_year":-4,"date_label":"37 a.C.–4 a.C.; intervalo aproximado","precision":"approximate_disputed","references":["Mateus 2; Lucas 1:5"],"note":"A faixa oferece orientação cronológica aproximada. Não implica que a pessoa tenha exercido sua atividade pública durante todo o intervalo nem substitui a consulta às fontes.","ranges":[["Mateus",2,2],["Lucas",1,1]]},
  {"id":"augustus","era_id":"romano","category":"other","name":"Augusto","role":"Imperador romano durante o contexto do nascimento de Jesus segundo Lucas.","start_year":-27,"end_year":14,"date_label":"27 a.C.–14 d.C.; intervalo aproximado","precision":"approximate_disputed","references":["Lucas 2:1"],"note":"A faixa oferece orientação cronológica aproximada. Não implica que a pessoa tenha exercido sua atividade pública durante todo o intervalo nem substitui a consulta às fontes.","ranges":[["Lucas",2,2]]},
  {"id":"tiberius","era_id":"romano","category":"other","name":"Tibério","role":"Imperador romano durante parte do ministério de João Batista e de Jesus.","start_year":14,"end_year":37,"date_label":"14 d.C.–37 d.C.; intervalo aproximado","precision":"approximate_disputed","references":["Lucas 3:1"],"note":"A faixa oferece orientação cronológica aproximada. Não implica que a pessoa tenha exercido sua atividade pública durante todo o intervalo nem substitui a consulta às fontes.","ranges":[["Lucas",3,3]]},
  {"id":"john-baptist","era_id":"romano","category":"other","name":"João Batista","role":"Profeta que prepara o caminho e batiza Jesus; as datas de vida são aproximadas.","start_year":-5,"end_year":30,"date_label":"5 a.C.–30 d.C.; intervalo aproximado","precision":"approximate_disputed","references":["Mateus 3; Marcos 1; Lucas 1–3; João 1"],"note":"A faixa oferece orientação cronológica aproximada. Não implica que a pessoa tenha exercido sua atividade pública durante todo o intervalo nem substitui a consulta às fontes.","ranges":[["Mateus",3,3],["Marcos",1,1],["Lucas",1,3],["João",1,1]]},
  {"id":"jesus","era_id":"romano","category":"other","name":"Jesus de Nazaré","role":"Figura central dos Evangelhos; a faixa representa uma reconstrução aproximada da vida pública e não resolve todas as questões cronológicas.","start_year":-4,"end_year":30,"date_label":"4 a.C.–30 d.C.; intervalo aproximado","precision":"approximate_disputed","references":["Evangelhos; Lucas 1–3; João 2:20"],"note":"A faixa oferece orientação cronológica aproximada. Não implica que a pessoa tenha exercido sua atividade pública durante todo o intervalo nem substitui a consulta às fontes.","ranges":[["Mateus",1,28],["Marcos",1,16],["Lucas",1,24],["João",1,21]]},
  {"id":"peter","era_id":"romano","category":"other","name":"Pedro","role":"Apóstolo e liderança da igreja primitiva; o fim de sua vida é tradicionalmente situado em Roma, mas a data exata é incerta.","start_year":30,"end_year":64,"date_label":"30 d.C.–64 d.C.; intervalo aproximado","precision":"approximate_disputed","references":["Atos 1–12; Gálatas 1–2; 1 Pedro"],"note":"A faixa oferece orientação cronológica aproximada. Não implica que a pessoa tenha exercido sua atividade pública durante todo o intervalo nem substitui a consulta às fontes.","ranges":[["Atos",1,12],["Gálatas",1,2],["1 Pedro",1,5]]},
  {"id":"paul","era_id":"romano","category":"other","name":"Paulo","role":"Apóstolo cuja atividade missionária e cartas atravessam boa parte do período apostólico; datas aproximadas.","start_year":33,"end_year":67,"date_label":"33 d.C.–67 d.C.; intervalo aproximado","precision":"approximate_disputed","references":["Atos 9–28; cartas paulinas"],"note":"A faixa oferece orientação cronológica aproximada. Não implica que a pessoa tenha exercido sua atividade pública durante todo o intervalo nem substitui a consulta às fontes.","ranges":[["Atos",9,28],["Romanos",1,16],["1 Coríntios",1,16],["2 Coríntios",1,13],["Gálatas",1,6],["Efésios",1,6],["Filipenses",1,4],["Colossenses",1,4],["1 Tessalonicenses",1,5],["2 Tessalonicenses",1,3],["1 Timóteo",1,6],["2 Timóteo",1,4],["Tito",1,3],["Filemom",1,1]]},
  {"id":"ignatius","era_id":"igreja_antiga","category":"other","name":"Inácio de Antioquia","role":"Bispo e autor cristão antigo; sua correspondência é fonte importante para a história das comunidades do início do século II.","start_year":35,"end_year":110,"date_label":"35 d.C.–110 d.C.; intervalo aproximado","precision":"approximate_disputed","references":["Cartas de Inácio; Eusébio, História Eclesiástica"],"note":"A faixa oferece orientação cronológica aproximada. Não implica que a pessoa tenha exercido sua atividade pública durante todo o intervalo nem substitui a consulta às fontes.","ranges":[]},
  {"id":"polycarp","era_id":"igreja_antiga","category":"other","name":"Policarpo de Esmirna","role":"Bispo de Esmirna associado à geração posterior aos apóstolos.","start_year":69,"end_year":155,"date_label":"69 d.C.–155 d.C.; intervalo aproximado","precision":"approximate_disputed","references":["Carta aos Filipenses; Martírio de Policarpo; Eusébio"],"note":"A faixa oferece orientação cronológica aproximada. Não implica que a pessoa tenha exercido sua atividade pública durante todo o intervalo nem substitui a consulta às fontes.","ranges":[]},
  {"id":"justin","era_id":"igreja_antiga","category":"other","name":"Justino Mártir","role":"Apologista cristão do século II, conhecido por suas obras de defesa da fé.","start_year":100,"end_year":165,"date_label":"100 d.C.–165 d.C.; intervalo aproximado","precision":"approximate_disputed","references":["Primeira Apologia; Diálogo com Trifão"],"note":"A faixa oferece orientação cronológica aproximada. Não implica que a pessoa tenha exercido sua atividade pública durante todo o intervalo nem substitui a consulta às fontes.","ranges":[]},
  {"id":"origen","era_id":"igreja_antiga","category":"other","name":"Orígenes","role":"Teólogo e exegeta da Igreja antiga, influente na interpretação bíblica.","start_year":185,"end_year":253,"date_label":"185 d.C.–253 d.C.; intervalo aproximado","precision":"approximate_disputed","references":["De principiis; Contra Celso; comentários bíblicos"],"note":"A faixa oferece orientação cronológica aproximada. Não implica que a pessoa tenha exercido sua atividade pública durante todo o intervalo nem substitui a consulta às fontes.","ranges":[]},
  {"id":"athanasius","era_id":"igreja_antiga","category":"other","name":"Atanásio de Alexandria","role":"Bispo e teólogo central nas controvérsias cristológicas do século IV.","start_year":296,"end_year":373,"date_label":"296 d.C.–373 d.C.; intervalo aproximado","precision":"approximate_disputed","references":["Discursos contra os arianos; Cartas festais"],"note":"A faixa oferece orientação cronológica aproximada. Não implica que a pessoa tenha exercido sua atividade pública durante todo o intervalo nem substitui a consulta às fontes.","ranges":[]},
  {"id":"augustine","era_id":"igreja_antiga","category":"other","name":"Agostinho de Hipona","role":"Bispo e teólogo cuja produção influenciou profundamente a tradição cristã ocidental.","start_year":354,"end_year":430,"date_label":"354 d.C.–430 d.C.; intervalo aproximado","precision":"approximate_disputed","references":["Confissões; A Cidade de Deus; obras exegéticas"],"note":"A faixa oferece orientação cronológica aproximada. Não implica que a pessoa tenha exercido sua atividade pública durante todo o intervalo nem substitui a consulta às fontes.","ranges":[]},
  {"id":"irenaeus-lyons","era_id":"igreja_antiga","category":"other","name":"Irineu de Lião","role":"Bispo e escritor cristão; sua obra Contra as heresias é fonte central para o estudo das controvérsias e comunidades cristãs do século II.","start_year":130,"end_year":202,"date_label":"c. 130–202 d.C.; datas aproximadas","precision":"approximate_disputed","references":["Contra as heresias; Eusébio, História Eclesiástica 5.20–24"],"note":"As datas de vida são aproximadas e não indicam que toda a atividade pública tenha ocorrido durante o intervalo completo.","ranges":[]},
{"id":"clement-alexandria","era_id":"igreja_antiga","category":"other","name":"Clemente de Alexandria","role":"Mestre cristão e autor que dialogou com a filosofia grega e a tradição bíblica; associado à escola catequética de Alexandria.","start_year":150,"end_year":215,"date_label":"c. 150–215 d.C.; datas aproximadas","precision":"approximate_disputed","references":["Exortação aos gregos; O Pedagogo; Stromata"],"note":"As datas de vida e a relação institucional exata com a chamada escola de Alexandria são debatidas.","ranges":[]},
{"id":"tertullian","era_id":"igreja_antiga","category":"other","name":"Tertuliano","role":"Autor cristão de Cartago, um dos primeiros grandes escritores cristãos em língua latina; escreveu apologias e tratados teológicos.","start_year":155,"end_year":220,"date_label":"c. 155–220 d.C.; datas aproximadas","precision":"approximate_disputed","references":["Apologético; Contra Marcião; Sobre a prescrição contra os hereges"],"note":"As datas são aproximadas; sua relação posterior com o movimento montanista deve ser contextualizada e não reduzida a um rótulo simples.","ranges":[]},
{"id":"cyprian-carthage","era_id":"igreja_antiga","category":"other","name":"Cipriano de Cartago","role":"Bispo e escritor cristão do Norte da África; tratou da unidade da Igreja e da readmissão dos que haviam cedido durante perseguições.","start_year":210,"end_year":258,"date_label":"c. 210–258 d.C.; datas aproximadas","precision":"approximate_disputed","references":["Sobre a unidade da Igreja; Sobre os caídos; Cartas; Atas do martírio"],"note":"A cronologia biográfica é aproximada; sua execução em 258 é mais bem atestada que o ano de nascimento.","ranges":[]},
{"id":"ephrem-syrian","era_id":"igreja_antiga","category":"other","name":"Efrém, o Sírio","role":"Poeta, exegeta e teólogo de língua siríaca, conhecido por hinos e comentários bíblicos.","start_year":306,"end_year":373,"date_label":"c. 306–373 d.C.; datas aproximadas","precision":"approximate_disputed","references":["Hinos sobre a fé; Hinos sobre o Paraíso; comentários bíblicos"],"note":"As datas de nascimento são aproximadas; a produção de Efrém é importante para tradições cristãs siríacas e não deve ser reduzida à história latina ou grega.","ranges":[]},
{"id":"eusebius-caesarea","era_id":"igreja_antiga","category":"other","name":"Eusébio de Cesareia","role":"Bispo e historiador cristão cuja História Eclesiástica preserva documentos e narrativas fundamentais, embora exija crítica histórica de suas fontes e escolhas.","start_year":260,"end_year":339,"date_label":"c. 260–339 d.C.; datas aproximadas","precision":"approximate_disputed","references":["História Eclesiástica; Vida de Constantino; Preparação Evangélica"],"note":"As datas biográficas são aproximadas. Sua obra é fonte indispensável, mas não neutra: deve ser lida considerando seu contexto e propósito.","ranges":[]},
{"id":"macrina-younger","era_id":"igreja_antiga","category":"other","name":"Macrina, a Jovem","role":"Asceta cristã e figura intelectual cuja vida e influência aparecem nos escritos de Gregório de Nissa; teve papel importante na formação de sua família e comunidade.","start_year":327,"end_year":379,"date_label":"c. 327–379 d.C.; datas aproximadas","precision":"approximate_disputed","references":["Gregório de Nissa, Vida de Macrina; Sobre a alma e a ressurreição"],"note":"As datas são aproximadas e as informações biográficas dependem em grande parte dos relatos de Gregório, seu irmão.","ranges":[]},
{"id":"basil-caesarea","era_id":"igreja_antiga","category":"other","name":"Basílio de Cesareia","role":"Bispo e teólogo capadócio, importante nas controvérsias trinitárias e na organização da vida monástica.","start_year":330,"end_year":379,"date_label":"c. 330–379 d.C.; datas aproximadas","precision":"approximate_disputed","references":["Sobre o Espírito Santo; Regras monásticas; Contra Eunômio"],"note":"As datas seguem cronologias acadêmicas aproximadas.","ranges":[]},
{"id":"gregory-nazianzus","era_id":"igreja_antiga","category":"other","name":"Gregório de Nazianzo","role":"Teólogo e bispo capadócio, conhecido por seus discursos teológicos sobre a Trindade e por sua participação no contexto do Concílio de Constantinopla.","start_year":329,"end_year":390,"date_label":"c. 329–390 d.C.; datas aproximadas","precision":"approximate_disputed","references":["Discursos teológicos; Orações; Cartas"],"note":"As datas são aproximadas e a trajetória eclesiástica de Gregório incluiu mudanças de posição e conflitos que não cabem em uma narrativa linear.","ranges":[]},
{"id":"gregory-nyssa","era_id":"igreja_antiga","category":"other","name":"Gregório de Nissa","role":"Bispo e teólogo capadócio, autor de obras exegéticas, filosóficas e trinitárias.","start_year":335,"end_year":395,"date_label":"c. 335–395 d.C.; datas aproximadas","precision":"approximate_disputed","references":["A vida de Moisés; Grande Catequese; Contra Eunômio"],"note":"As datas são aproximadas; a cronologia de algumas obras é discutida.","ranges":[]},
{"id":"ambrose-milan","era_id":"igreja_antiga","category":"other","name":"Ambrósio de Milão","role":"Bispo e autor latino, influente na relação entre autoridade episcopal e poder imperial e na formação teológica de Agostinho.","start_year":339,"end_year":397,"date_label":"c. 339–397 d.C.; datas aproximadas","precision":"approximate_disputed","references":["Sobre os deveres dos ministros; Sobre o Espírito Santo; cartas e sermões"],"note":"As datas de vida são aproximadas; sua atuação como bispo começa em 374.","ranges":[]},
{"id":"jerome","era_id":"igreja_antiga","category":"other","name":"Jerônimo","role":"Exegeta, tradutor e polemista cristão; traduziu grande parte do Antigo Testamento para o latim a partir do hebraico e revisou textos latinos.","start_year":347,"end_year":420,"date_label":"c. 347–420 d.C.; datas aproximadas","precision":"approximate_disputed","references":["Cartas; prefácios bíblicos; comentários; Vulgata"],"note":"As datas são aproximadas. A Vulgata é resultado de um processo textual gradual e não de uma tradução integral feita em um único momento.","ranges":[]},
{"id":"john-chrysostom","era_id":"igreja_antiga","category":"other","name":"João Crisóstomo","role":"Pregador, exegeta e bispo de Constantinopla, conhecido por homilias bíblicas e críticas a abusos sociais e eclesiásticos.","start_year":347,"end_year":407,"date_label":"c. 347–407 d.C.; datas aproximadas","precision":"approximate_disputed","references":["Homilias sobre Mateus; Homilias sobre João; Sobre o sacerdócio"],"note":"As datas de vida são aproximadas; seu episcopado em Constantinopla e o exílio final devem ser tratados como acontecimentos próprios.","ranges":[]},
{"id":"cyril-alexandria","era_id":"igreja_antiga","category":"other","name":"Cirilo de Alexandria","role":"Bispo e teólogo envolvido nas controvérsias cristológicas que antecederam o Concílio de Éfeso.","start_year":376,"end_year":444,"date_label":"c. 376–444 d.C.; datas aproximadas","precision":"approximate_disputed","references":["Cartas cristológicas; Sobre a unidade de Cristo; comentários bíblicos"],"note":"As datas são aproximadas; a controvérsia com Nestório precisa ser apresentada com os argumentos e o contexto de ambos os lados.","ranges":[]},
{"id":"leo-great","era_id":"igreja_antiga","category":"other","name":"Leão Magno","role":"Bispo de Roma e autor de cartas e sermões importantes nas controvérsias cristológicas do século V; seu Tomo a Flaviano foi recebido no contexto de Calcedônia.","start_year":400,"end_year":461,"date_label":"c. 400–461 d.C.; datas aproximadas","precision":"approximate_disputed","references":["Tomo a Flaviano; Sermões; Cartas"],"note":"As datas de nascimento são aproximadas; sua atuação como bispo de Roma ocorreu a partir de 440.","ranges":[]},
{"id":"gregory","era_id":"medieval","category":"other","name":"Gregório Magno","role":"Bispo de Roma e autor influente na transição para o cristianismo medieval.","start_year":540,"end_year":604,"date_label":"540 d.C.–604 d.C.; intervalo aproximado","precision":"approximate_disputed","references":["Regra Pastoral; Moralia in Job"],"note":"A faixa oferece orientação cronológica aproximada. Não implica que a pessoa tenha exercido sua atividade pública durante todo o intervalo nem substitui a consulta às fontes.","ranges":[]},
  {"id":"anselm","era_id":"medieval","category":"other","name":"Anselmo de Cantuária","role":"Teólogo medieval conhecido por suas obras sobre fé, razão e cristologia.","start_year":1033,"end_year":1109,"date_label":"1033 d.C.–1109 d.C.; intervalo aproximado","precision":"approximate_disputed","references":["Proslogion; Cur Deus Homo"],"note":"A faixa oferece orientação cronológica aproximada. Não implica que a pessoa tenha exercido sua atividade pública durante todo o intervalo nem substitui a consulta às fontes.","ranges":[]},
  {"id":"thomas-aquinas","era_id":"medieval","category":"other","name":"Tomás de Aquino","role":"Teólogo medieval cuja síntese influenciou a escolástica e a tradição católica.","start_year":1225,"end_year":1274,"date_label":"1225 d.C.–1274 d.C.; intervalo aproximado","precision":"approximate_disputed","references":["Suma Teológica; comentários bíblicos"],"note":"A faixa oferece orientação cronológica aproximada. Não implica que a pessoa tenha exercido sua atividade pública durante todo o intervalo nem substitui a consulta às fontes.","ranges":[]},
  {"id":"bede","era_id":"medieval","category":"other","name":"Beda, o Venerável","role":"Monge e historiador de Wearmouth-Jarrow, autor da História Eclesiástica do Povo Inglês e de comentários bíblicos.","start_year":672,"end_year":735,"date_label":"c. 672–735 d.C.; datas de vida aproximadas","precision":"approximate_disputed","references":["História Eclesiástica do Povo Inglês; comentários bíblicos"],"note":"A faixa indica vida/atuação aproximada e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.","ranges":[]},
  {"id":"john-damascus","era_id":"medieval","category":"other","name":"João Damasceno","role":"Teólogo de língua grega sob governo omíada, defensor dos ícones e autor de síntese da fé ortodoxa.","start_year":675,"end_year":749,"date_label":"c. 675–749 d.C.; datas de vida aproximadas","precision":"approximate_disputed","references":["Exposição da Fé Ortodoxa; Discursos contra os que caluniam as imagens"],"note":"A faixa indica vida/atuação aproximada e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.","ranges":[]},
  {"id":"photius","era_id":"medieval","category":"other","name":"Fócio de Constantinopla","role":"Patriarca e erudito bizantino, central na controvérsia com Roma, na missão eslava e na teologia do Espírito Santo.","start_year":810,"end_year":893,"date_label":"c. 810–893 d.C.; datas de vida aproximadas","precision":"approximate_disputed","references":["Mistagogia do Espírito Santo; Biblioteca; cartas"],"note":"A faixa indica vida/atuação aproximada e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.","ranges":[]},
  {"id":"hildegard-bingen","era_id":"medieval","category":"other","name":"Hildegarda de Bingen","role":"Abadessa, visionária, compositora e autora de obras teológicas, naturais e musicais no Reno medieval.","start_year":1098,"end_year":1179,"date_label":"c. 1098–1179 d.C.; datas de vida aproximadas","precision":"approximate_disputed","references":["Scivias; Livro das Obras Divinas; sinfonia celeste"],"note":"A faixa indica vida/atuação aproximada e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.","ranges":[]},
  {"id":"francis-assisi","era_id":"medieval","category":"other","name":"Francisco de Assis","role":"Fundador dos franciscanos, associado à pobreza apostólica, pregação itinerante e cuidado com a criação.","start_year":1181,"end_year":1226,"date_label":"c. 1181–1226 d.C.; datas de vida aproximadas","precision":"approximate_disputed","references":["Regra Bulada; Cântico das Criaturas; Testamento"],"note":"A faixa indica vida/atuação aproximada e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.","ranges":[]},
  {"id":"dominic-guzman","era_id":"medieval","category":"other","name":"Domingos de Gusmão","role":"Fundador dos dominicanos, ordem de pregadores voltada ao estudo, pregação e combate à dissidência.","start_year":1170,"end_year":1221,"date_label":"c. 1170–1221 d.C.; datas de vida aproximadas","precision":"approximate_disputed","references":["Constituições dominicanas; Jordão da Saxônia, Libellus"],"note":"A faixa indica vida/atuação aproximada e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.","ranges":[]},
  {"id":"catherine-siena","era_id":"medieval","category":"other","name":"Catarina de Sena","role":"Mística e conselheira política que pressionou pelo retorno papal de Avignon a Roma.","start_year":1347,"end_year":1380,"date_label":"c. 1347–1380 d.C.; datas de vida aproximadas","precision":"approximate_disputed","references":["Diálogo da Divina Providência; cartas"],"note":"A faixa indica vida/atuação aproximada e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.","ranges":[]},
  {"id":"john-wycliffe","era_id":"medieval","category":"other","name":"John Wycliffe","role":"Teólogo de Oxford, crítico da riqueza eclesiástica e associado à tradução inglesa da Bíblia por seus seguidores.","start_year":1328,"end_year":1384,"date_label":"c. 1328–1384 d.C.; datas de vida aproximadas","precision":"approximate_disputed","references":["De Ecclesia; De Dominio Divino; sermões"],"note":"A faixa indica vida/atuação aproximada e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.","ranges":[]},
  {"id":"jan-hus","era_id":"medieval","category":"other","name":"Jan Hus","role":"Pregador boêmio executado em Constança; sua crítica à igreja e defesa da comunhão sob as duas espécies inspiraram os hussitas.","start_year":1369,"end_year":1415,"date_label":"c. 1369–1415 d.C.; datas de vida aproximadas","precision":"approximate_disputed","references":["De Ecclesia; cartas da prisão"],"note":"A faixa indica vida/atuação aproximada e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.","ranges":[]},
  {"id":"erasmus","era_id":"medieval","category":"other","name":"Erasmo de Roterdã","role":"Humanista católico, editor do Novo Testamento grego e crítico de abusos eclesiásticos e escolásticos.","start_year":1466,"end_year":1536,"date_label":"c. 1466–1536 d.C.; datas de vida aproximadas","precision":"approximate_disputed","references":["Novum Instrumentum (1516); Elogio da Loucura; Enchiridion"],"note":"A faixa indica vida/atuação aproximada e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.","ranges":[]},
  {"id":"luther","era_id":"reforma","category":"other","name":"Martinho Lutero","role":"Reformador alemão associado à Reforma do século XVI e à tradução da Bíblia para o alemão.","start_year":1483,"end_year":1546,"date_label":"1483 d.C.–1546 d.C.; intervalo aproximado","precision":"approximate_disputed","references":["Prefácios bíblicos; escritos da Reforma"],"note":"A faixa oferece orientação cronológica aproximada. Não implica que a pessoa tenha exercido sua atividade pública durante todo o intervalo nem substitui a consulta às fontes.","ranges":[]},
  {"id":"zwingli","era_id":"reforma","category":"other","name":"Ulrico Zuínglio","role":"Reformador suíço ligado ao movimento de reforma em Zurique.","start_year":1484,"end_year":1531,"date_label":"1484 d.C.–1531 d.C.; intervalo aproximado","precision":"approximate_disputed","references":["Comentários e escritos de reforma"],"note":"A faixa oferece orientação cronológica aproximada. Não implica que a pessoa tenha exercido sua atividade pública durante todo o intervalo nem substitui a consulta às fontes.","ranges":[]},
  {"id":"calvin","era_id":"reforma","category":"other","name":"João Calvino","role":"Reformador e exegeta conhecido pelas Institutas e por comentários bíblicos.","start_year":1509,"end_year":1564,"date_label":"1509 d.C.–1564 d.C.; intervalo aproximado","precision":"approximate_disputed","references":["Institutas; comentários bíblicos"],"note":"A faixa oferece orientação cronológica aproximada. Não implica que a pessoa tenha exercido sua atividade pública durante todo o intervalo nem substitui a consulta às fontes.","ranges":[]},
  {"id":"menno","era_id":"reforma","category":"other","name":"Menno Simons","role":"Líder anabatista associado à formação das comunidades menonitas.","start_year":1496,"end_year":1561,"date_label":"1496 d.C.–1561 d.C.; intervalo aproximado","precision":"approximate_disputed","references":["Fundamentos da doutrina cristã; escritos anabatistas"],"note":"A faixa oferece orientação cronológica aproximada. Não implica que a pessoa tenha exercido sua atividade pública durante todo o intervalo nem substitui a consulta às fontes.","ranges":[]},
  {"id":"wesley","era_id":"pos_reforma","category":"other","name":"John Wesley","role":"Pregador e teólogo ligado ao movimento metodista; sua atuação atravessa a transição para o período moderno.","start_year":1703,"end_year":1791,"date_label":"1703 d.C.–1791 d.C.; intervalo aproximado","precision":"approximate_disputed","references":["Sermões; Notas explicativas do Novo Testamento"],"note":"A faixa oferece orientação cronológica aproximada. Não implica que a pessoa tenha exercido sua atividade pública durante todo o intervalo nem substitui a consulta às fontes.","ranges":[]},
  {"id":"carey","era_id":"pos_reforma","category":"other","name":"William Carey","role":"Missionário e tradutor bíblico associado ao movimento missionário protestante moderno.","start_year":1761,"end_year":1834,"date_label":"1761 d.C.–1834 d.C.; intervalo aproximado","precision":"approximate_disputed","references":["Correspondência e relatos missionários"],"note":"A faixa oferece orientação cronológica aproximada. Não implica que a pessoa tenha exercido sua atividade pública durante todo o intervalo nem substitui a consulta às fontes.","ranges":[]},
  {"id":"spurgeon","era_id":"moderna","category":"other","name":"Charles Spurgeon","role":"Pastor e pregador batista inglês, conhecido por sermões e escritos pastorais.","start_year":1834,"end_year":1892,"date_label":"1834 d.C.–1892 d.C.; intervalo aproximado","precision":"approximate_disputed","references":["Sermões; comentários devocionais"],"note":"A faixa oferece orientação cronológica aproximada. Não implica que a pessoa tenha exercido sua atividade pública durante todo o intervalo nem substitui a consulta às fontes.","ranges":[]},
  {"id":"barth","era_id":"contemporanea","category":"other","name":"Karl Barth","role":"Teólogo reformado do século XX, conhecido pela Dogmática Eclesiástica.","start_year":1886,"end_year":1968,"date_label":"1886 d.C.–1968 d.C.; intervalo aproximado","precision":"approximate_disputed","references":["Dogmática Eclesiástica"],"note":"A faixa oferece orientação cronológica aproximada. Não implica que a pessoa tenha exercido sua atividade pública durante todo o intervalo nem substitui a consulta às fontes.","ranges":[]},
  {"id":"bonhoeffer","era_id":"contemporanea","category":"other","name":"Dietrich Bonhoeffer","role":"Teólogo luterano alemão cuja obra trata de discipulado, igreja e ética sob o nazismo.","start_year":1906,"end_year":1945,"date_label":"1906 d.C.–1945 d.C.; intervalo aproximado","precision":"approximate_disputed","references":["Discipulado; Ética; Vida em Comunhão"],"note":"A faixa oferece orientação cronológica aproximada. Não implica que a pessoa tenha exercido sua atividade pública durante todo o intervalo nem substitui a consulta às fontes.","ranges":[]},
  {"id":"graham","era_id":"contemporanea","category":"other","name":"Billy Graham","role":"Evangelista batista norte-americano de grande influência no evangelismo do século XX.","start_year":1918,"end_year":2018,"date_label":"1918 d.C.–2018 d.C.; intervalo aproximado","precision":"approximate_disputed","references":["Sermões e registros de cruzadas evangelísticas"],"note":"A faixa oferece orientação cronológica aproximada. Não implica que a pessoa tenha exercido sua atividade pública durante todo o intervalo nem substitui a consulta às fontes.","ranges":[]}]


# Pessoas da Reforma e Contrarreforma (2026-12-27).
TIMELINE_SPANS.extend([
  {"id": "william-tyndale", "era_id": "reforma", "category": "other", "name": "William Tyndale", "role": "Tradutor do Novo Testamento para o inglês a partir do grego; executado em 1536.", "start_year": 1494, "end_year": 1536, "date_label": "c. 1494–1536 d.C.; datas de vida aproximadas", "precision": "approximate_disputed", "references": ["Novo Testamento inglês (1526); A obediência do cristão"], "note": "A faixa indica vida/atuação aproximada e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
  {"id": "philip-melanchthon", "era_id": "reforma", "category": "other", "name": "Filipe Melanchthon", "role": "Teólogo e humanista, autor da Confissão de Augsburgo e parceiro de Lutero.", "start_year": 1497, "end_year": 1560, "date_label": "c. 1497–1560 d.C.; datas de vida aproximadas", "precision": "approximate_disputed", "references": ["Confissão de Augsburgo (1530); Loci Communes"], "note": "A faixa indica vida/atuação aproximada e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
  {"id": "martin-bucer", "era_id": "reforma", "category": "other", "name": "Martinho Bucer", "role": "Reformador de Estrasburgo, mediador entre luteranos, reformados e anglicanos.", "start_year": 1491, "end_year": 1551, "date_label": "c. 1491–1551 d.C.; datas de vida aproximadas", "precision": "approximate_disputed", "references": ["Obras sobre a ceia e a disciplina; De Regno Christi"], "note": "A faixa indica vida/atuação aproximada e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
  {"id": "heinrich-bullinger", "era_id": "reforma", "category": "other", "name": "Heinrich Bullinger", "role": "Sucessor de Zuínglio em Zurique, autor da Segunda Confissão Helvética.", "start_year": 1504, "end_year": 1575, "date_label": "c. 1504–1575 d.C.; datas de vida aproximadas", "precision": "approximate_disputed", "references": ["Segunda Confissão Helvética (1566); Décadas"], "note": "A faixa indica vida/atuação aproximada e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
  {"id": "thomas-cranmer", "era_id": "reforma", "category": "other", "name": "Thomas Cranmer", "role": "Arcebispo de Cantuária, autor do Livro de Oração Comum; executado sob Maria I.", "start_year": 1489, "end_year": 1556, "date_label": "c. 1489–1556 d.C.; datas de vida aproximadas", "precision": "approximate_disputed", "references": ["Livro de Oração Comum (1549/1552); 39 Artigos"], "note": "A faixa indica vida/atuação aproximada e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
  {"id": "john-knox", "era_id": "reforma", "category": "other", "name": "John Knox", "role": "Reformador escocês, pregador e historiador da Reforma na Escócia.", "start_year": 1514, "end_year": 1572, "date_label": "c. 1514–1572 d.C.; datas de vida aproximadas", "precision": "approximate_disputed", "references": ["História da Reforma na Escócia; Confissão Escocesa"], "note": "A faixa indica vida/atuação aproximada e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
  {"id": "ignatius-loyola", "era_id": "reforma", "category": "other", "name": "Inácio de Loyola", "role": "Fundador da Companhia de Jesus e autor dos Exercícios Espirituais.", "start_year": 1491, "end_year": 1556, "date_label": "c. 1491–1556 d.C.; datas de vida aproximadas", "precision": "approximate_disputed", "references": ["Exercícios Espirituais; Constituições da Companhia"], "note": "A faixa indica vida/atuação aproximada e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
  {"id": "francis-xavier", "era_id": "reforma", "category": "other", "name": "Francisco Xavier", "role": "Missionário jesuíta na Índia, no Sudeste Asiático e no Japão.", "start_year": 1506, "end_year": 1552, "date_label": "c. 1506–1552 d.C.; datas de vida aproximadas", "precision": "approximate_disputed", "references": ["Cartas do Oriente"], "note": "A faixa indica vida/atuação aproximada e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
  {"id": "bartolome-de-las-casas", "era_id": "reforma", "category": "other", "name": "Bartolomeu de Las Casas", "role": "Dominicano defensor dos povos indígenas contra a violência colonial espanhola.", "start_year": 1484, "end_year": 1566, "date_label": "c. 1484–1566 d.C.; datas de vida aproximadas", "precision": "approximate_disputed", "references": ["Brevíssima relação da destruição das Índias (1552)"], "note": "A faixa indica vida/atuação aproximada e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
  {"id": "teresa-avila", "era_id": "reforma", "category": "other", "name": "Teresa de Ávila", "role": "Reformadora do Carmelo, mística e escritora em castelhano.", "start_year": 1515, "end_year": 1582, "date_label": "c. 1515–1582 d.C.; datas de vida aproximadas", "precision": "approximate_disputed", "references": ["Livro da Vida; Castelo Interior"], "note": "A faixa indica vida/atuação aproximada e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
  {"id": "balthasar-hubmaier", "era_id": "reforma", "category": "other", "name": "Baltasar Hubmaier", "role": "Teólogo anabatista, defensor do batismo de crentes e da liberdade religiosa.", "start_year": 1480, "end_year": 1528, "date_label": "c. 1480–1528 d.C.; datas de vida aproximadas", "precision": "approximate_disputed", "references": ["Sobre os hereges e os que os queimam (1524)"], "note": "A faixa indica vida/atuação aproximada e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
  {"id": "thomas-muntzer", "era_id": "reforma", "category": "other", "name": "Thomas Müntzer", "role": "Pregador radical da Guerra dos Camponeses, executado em 1525.", "start_year": 1489, "end_year": 1525, "date_label": "c. 1489–1525 d.C.; datas de vida aproximadas", "precision": "approximate_disputed", "references": ["Sermão aos príncipes (1524); cartas"], "note": "A faixa indica vida/atuação aproximada e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
  {"id": "jacob-arminius", "era_id": "reforma", "category": "other", "name": "Jacó Armínio", "role": "Teólogo holandês cuja leitura da eleição gerou a controvérsia remonstrante.", "start_year": 1560, "end_year": 1609, "date_label": "c. 1560–1609 d.C.; datas de vida aproximadas", "precision": "approximate_disputed", "references": ["Declaração de Sentimentos (1608); Disputações"], "note": "A faixa indica vida/atuação aproximada e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
  {"id": "marie-dentiere", "era_id": "reforma", "category": "other", "name": "Marie Dentière", "role": "Escritora reformada de Genebra, defensora da participação das mulheres na fé.", "start_year": 1495, "end_year": 1561, "date_label": "c. 1495–1561 d.C.; datas de vida aproximadas", "precision": "approximate_disputed", "references": ["Epístola muito útil (1539)"], "note": "A faixa indica vida/atuação aproximada e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
])

# Pessoas de ortodoxia, pietismo e avivamentos (2026-12-29).
TIMELINE_SPANS.extend([
  {"id": "margaret-fell", "era_id": "pos_reforma", "category": "other", "name": "Margaret Fell", "role": "Quaker inglesa, defensora da pregação das mulheres e organizadora do movimento com George Fox.", "start_year": 1614, "end_year": 1702, "date_label": "1614–1702 d.C.; datas de vida", "precision": "well_attested", "references": ["Womens Speaking Justified (1666)"], "note": "A faixa indica vida/atuação e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
  {"id": "george-fox", "era_id": "pos_reforma", "category": "other", "name": "George Fox", "role": "Fundador dos quakers; pregou a luz interior de Cristo e sofreu prisões repetidas.", "start_year": 1624, "end_year": 1691, "date_label": "1624–1691 d.C.; datas de vida", "precision": "well_attested", "references": ["Journal; cartas"], "note": "A faixa indica vida/atuação e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
  {"id": "blaise-pascal", "era_id": "pos_reforma", "category": "other", "name": "Blaise Pascal", "role": "Matemático e pensador católico ligado a Port-Royal; autor das Cartas Provinciais e dos Pensamentos.", "start_year": 1623, "end_year": 1662, "date_label": "1623–1662 d.C.; datas de vida", "precision": "well_attested", "references": ["Cartas Provinciais (1656–1657); Pensamentos (póstumo, 1670)"], "note": "A faixa indica vida/atuação e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
  {"id": "john-bunyan", "era_id": "pos_reforma", "category": "other", "name": "John Bunyan", "role": "Pregador batista inglês preso por pregar sem licença; autor de O Peregrino.", "start_year": 1628, "end_year": 1688, "date_label": "1628–1688 d.C.; datas de vida", "precision": "well_attested", "references": ["O Peregrino (1678); Grace Abounding (1666)"], "note": "A faixa indica vida/atuação e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
  {"id": "philip-jakob-spener", "era_id": "pos_reforma", "category": "other", "name": "Philipp Jakob Spener", "role": "Pastor luterano alemão, pai do pietismo; autor de Pia Desideria.", "start_year": 1635, "end_year": 1705, "date_label": "1635–1705 d.C.; datas de vida", "precision": "well_attested", "references": ["Pia Desideria (1675)"], "note": "A faixa indica vida/atuação e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
  {"id": "dositheus-jerusalem", "era_id": "pos_reforma", "category": "other", "name": "Dositeu de Jerusalém", "role": "Patriarca ortodoxo de Jerusalém; sua confissão de 1672 definiu fronteiras da ortodoxia.", "start_year": 1641, "end_year": 1707, "date_label": "1641–1707 d.C.; datas de vida", "precision": "well_attested", "references": ["Confissão de Dositeu (1672)"], "note": "A faixa indica vida/atuação e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
  {"id": "william-penn", "era_id": "pos_reforma", "category": "other", "name": "William Penn", "role": "Quaker inglês, fundador da Pensilvânia e defensor da liberdade de consciência.", "start_year": 1644, "end_year": 1718, "date_label": "1644–1718 d.C.; datas de vida", "precision": "well_attested", "references": ["Frame of Government (1682); Some Fruits of Solitude (1693)"], "note": "A faixa indica vida/atuação e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
  {"id": "august-hermann-francke", "era_id": "pos_reforma", "category": "other", "name": "August Hermann Francke", "role": "Pietista de Halle; fundou orfanato, escolas e imprensa bíblica.", "start_year": 1663, "end_year": 1727, "date_label": "1663–1727 d.C.; datas de vida", "precision": "well_attested", "references": ["Pietas Hallensis (1701)"], "note": "A faixa indica vida/atuação e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
  {"id": "zumbi-dos-palmares", "era_id": "pos_reforma", "category": "other", "name": "Zumbi dos Palmares", "role": "Líder do quilombo de Palmares; símbolo de resistência negra no Brasil.", "start_year": 1655, "end_year": 1695, "date_label": "c. 1655–1695 d.C.; datas de vida", "precision": "approximate_disputed", "references": ["Relatos coloniais sobre Palmares (fontes hostis)"], "note": "A faixa indica vida/atuação e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
  {"id": "kimpa-vita", "era_id": "pos_reforma", "category": "other", "name": "Beatriz Kimpa Vita", "role": "Profetisa congolesa do movimento antoniano; queimada como herege em 1706.", "start_year": 1684, "end_year": 1706, "date_label": "c. 1684–1706 d.C.; datas de vida", "precision": "approximate_disputed", "references": ["Relatos capuchinhos contemporâneos (fontes hostis)"], "note": "A faixa indica vida/atuação e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
  {"id": "bartholomaeus-ziegenbalg", "era_id": "pos_reforma", "category": "other", "name": "Bartholomäus Ziegenbalg", "role": "Missionário pietista em Tranquebar; traduziu o Novo Testamento para o tâmil.", "start_year": 1682, "end_year": 1719, "date_label": "1682–1719 d.C.; datas de vida", "precision": "well_attested", "references": ["Cartas e relatórios a Halle; Novo Testamento tâmil (1714)"], "note": "A faixa indica vida/atuação e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
  {"id": "isaac-watts", "era_id": "pos_reforma", "category": "other", "name": "Isaac Watts", "role": "Pastor dissidente inglês e hinista; mudou o canto congregacional evangélico.", "start_year": 1674, "end_year": 1748, "date_label": "1674–1748 d.C.; datas de vida", "precision": "well_attested", "references": ["Hymns and Spiritual Songs (1707)"], "note": "A faixa indica vida/atuação e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
  {"id": "nikolaus-zinzendorf", "era_id": "pos_reforma", "category": "other", "name": "Nikolaus von Zinzendorf", "role": "Conde alemão que acolheu os morávios em Herrnhut e impulsionou missões globais.", "start_year": 1700, "end_year": 1760, "date_label": "1700–1760 d.C.; datas de vida", "precision": "well_attested", "references": ["Discursos e hinos; relatos de Herrnhut"], "note": "A faixa indica vida/atuação e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
  {"id": "jonathan-edwards", "era_id": "pos_reforma", "category": "other", "name": "Jonathan Edwards", "role": "Pastor e teólogo da Nova Inglaterra, figura central do Primeiro Grande Despertamento.", "start_year": 1703, "end_year": 1758, "date_label": "1703–1758 d.C.; datas de vida", "precision": "well_attested", "references": ["A Faithful Narrative (1737); Religious Affections (1746)"], "note": "A faixa indica vida/atuação e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
  {"id": "susanna-wesley", "era_id": "pos_reforma", "category": "other", "name": "Susanna Wesley", "role": "Mãe de John e Charles Wesley; educadora e referência espiritual do metodismo nascente.", "start_year": 1669, "end_year": 1742, "date_label": "1669–1742 d.C.; datas de vida", "precision": "well_attested", "references": ["Cartas a John Wesley"], "note": "A faixa indica vida/atuação e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
  {"id": "george-whitefield", "era_id": "pos_reforma", "category": "other", "name": "George Whitefield", "role": "Pregador evangelístico atlântico da pregação ao ar livre; calvinista e defensor da escravidão na Geórgia.", "start_year": 1714, "end_year": 1770, "date_label": "1714–1770 d.C.; datas de vida", "precision": "well_attested", "references": ["Diário; sermões; cartas"], "note": "A faixa indica vida/atuação e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
  {"id": "david-brainerd", "era_id": "pos_reforma", "category": "other", "name": "David Brainerd", "role": "Missionário entre povos indígenas da América do Norte; seu diário moldou a piedade missionária.", "start_year": 1718, "end_year": 1747, "date_label": "1718–1747 d.C.; datas de vida", "precision": "well_attested", "references": ["Diário (edição de Edwards, 1749)"], "note": "A faixa indica vida/atuação e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
  {"id": "olaudah-equiano", "era_id": "pos_reforma", "category": "other", "name": "Olaudah Equiano", "role": "Africano escravizado que comprou a liberdade e escreveu a narrativa abolicionista mais lida do século.", "start_year": 1745, "end_year": 1797, "date_label": "c. 1745–1797 d.C.; datas de vida", "precision": "approximate_disputed", "references": ["The Interesting Narrative (1789)"], "note": "A faixa indica vida/atuação e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
  {"id": "william-wilberforce", "era_id": "pos_reforma", "category": "other", "name": "William Wilberforce", "role": "Parlamentar evangélico britânico, rosto político da abolição do tráfico de escravos.", "start_year": 1759, "end_year": 1833, "date_label": "1759–1833 d.C.; datas de vida", "precision": "well_attested", "references": ["Discurso de 1789; A Practical View (1797)"], "note": "A faixa indica vida/atuação e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
  {"id": "yi-seung-hun", "era_id": "pos_reforma", "category": "other", "name": "Yi Seung-hun", "role": "Leigo coreano batizado em Pequim em 1784; um dos fundadores da igreja católica na Coreia.", "start_year": 1756, "end_year": 1801, "date_label": "1756–1801 d.C.; datas de vida", "precision": "well_attested", "references": ["Relatos posteriores da igreja coreana"], "note": "A faixa indica vida/atuação e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
  {"id": "friedrich-schleiermacher", "era_id": "pos_reforma", "category": "other", "name": "Friedrich Schleiermacher", "role": "Teólogo berlinense; Sobre a Religião (1799) abriu caminho para a teologia moderna.", "start_year": 1768, "end_year": 1834, "date_label": "1768–1834 d.C.; datas de vida", "precision": "well_attested", "references": ["Sobre a Religião (1799); A Fé Cristã (1821–1822)"], "note": "A faixa indica vida/atuação e não substitui a consulta às fontes nem implica atividade pública durante todo o intervalo.", "ranges": []},
])

# Personagens e lideranças que completam lacunas do exílio, retorno,
# período hasmoneu e igreja apostólica. Datas são intervalos de atuação,
# não necessariamente datas biográficas completas.
TIMELINE_SPANS.extend([
  {"id":"daniel","era_id":"reinos","category":"prophets","kingdom":"exile","ministry_region":"exile","name":"Daniel","role":"Judeu levado ao exílio babilônico, servidor nas cortes babilônica e persa e personagem central do livro que leva seu nome.","start_year":-605,"end_year":-536,"date_label":"c. 605–536 a.C.; período de atuação reconstruído a partir dos marcos narrativos","precision":"approximate_disputed","references":["Daniel 1:1–7","Daniel 2:1","Daniel 5:30–31","Daniel 6:28","Daniel 9:1–2","Daniel 10:1"],"note":"O livro situa Daniel desde a deportação associada ao início do domínio de Nabucodonosor até o terceiro ano de Ciro. A faixa representa os marcos narrativos, não uma biografia com nascimento e morte conhecidos. A relação entre os episódios e a cronologia dos reis exige atenção às diferentes propostas de datação e interpretação do livro.","ranges":[["Daniel",1,12]]},
  {"id":"hananiah-mishael-azariah","era_id":"reinos","category":"other","kingdom":"exile","name":"Hananias, Misael e Azarias (Sadraque, Mesaque e Abede-Nego)","role":"Companheiros de Daniel levados ao ambiente da corte babilônica; recusam a adoração da imagem e permanecem fiéis diante da ameaça da fornalha.","start_year":-605,"end_year":-580,"date_label":"Período neobabilônico; datas individuais não informadas","precision":"approximate_disputed","references":["Daniel 1:6–7","Daniel 2:17–18","Daniel 3"],"note":"Os nomes hebraicos são Hananias, Misael e Azarias; Sadraque, Mesaque e Abede-Nego são os nomes babilônicos recebidos na corte. O texto não informa suas idades, datas de nascimento ou morte; a barra indica apenas o contexto narrativo.","ranges":[["Daniel",1,3]]},
  {"id":"haggai","era_id":"persa","category":"prophets","kingdom":"south","ministry_region":"south","name":"Ageu","role":"Profeta que exorta Zorobabel, Josué e a comunidade a retomar a reconstrução do templo em Jerusalém.","start_year":-520,"end_year":-518,"date_label":"520–518 a.C.; mensagens datadas no reinado de Dario I","precision":"well_attested","references":["Ageu 1:1","Ageu 2:1","Ageu 2:10","Ageu 2:20"],"note":"As mensagens são datadas por mês e ano do reinado de Dario I. A faixa representa o período documentado de sua atividade profética, não sua vida inteira.","ranges":[["Ageu",1,2]]},
  {"id":"zechariah-postexilic","era_id":"persa","category":"prophets","kingdom":"south","ministry_region":"south","name":"Zacarias (profeta pós-exílico)","role":"Profeta contemporâneo de Ageu, associado à retomada da reconstrução do templo e a visões de restauração.","start_year":-520,"end_year":-518,"date_label":"A partir de 520 a.C.; primeira fase datada no reinado de Dario I","precision":"approximate","references":["Zacarias 1:1","Zacarias 1:7","Esdras 5:1–2"],"note":"Zacarias 1–8 contém datas explícitas no reinado de Dario I. A datação e a composição de Zacarias 9–14 são debatidas; a barra indica somente a fase inicial datada, sem pressupor que todo o livro tenha sido escrito nesse período.","ranges":[["Zacarias",1,8]]},
  {"id":"malachi","era_id":"persa","category":"prophets","kingdom":"south","ministry_region":"south","name":"Malaquias","role":"Profeta que confronta a negligência do culto, a injustiça social e a infidelidade da comunidade no período do segundo templo.","start_year":-450,"end_year":-400,"date_label":"Provavelmente século V a.C.; propostas aproximadas entre 450 e 400 a.C.","precision":"approximate_disputed","references":["Malaquias 1:1–14","Malaquias 2:1–16","Malaquias 3:1–12"],"note":"O livro não fornece uma data de calendário. A referência ao templo em funcionamento e às práticas sacerdotais situa o contexto no período persa, mas a posição exata dentro do século V é discutida.","ranges":[["Malaquias",1,4]]},
  {"id":"esther","era_id":"persa","category":"other","kingdom":"persia","name":"Ester (Hadassa)","role":"Judia que se torna rainha na corte de Assuero e atua, junto de Mardoqueu, na reversão da ameaça contra seu povo.","start_year":-479,"end_year":-474,"date_label":"Contexto tradicionalmente associado a Xerxes I; episódios situados aproximadamente entre 479 e 474 a.C.","precision":"approximate_disputed","references":["Ester 2:5–7","Ester 2:16–18","Ester 4–9"],"note":"A identificação de Assuero com Xerxes I é comum, mas a historicidade e a reconstrução cronológica do livro são debatidas. A faixa representa os episódios narrados, não uma data biográfica completa.","ranges":[["Ester",2,9]]},
  {"id":"mordecai","era_id":"persa","category":"other","kingdom":"persia","name":"Mardoqueu","role":"Judeu da comunidade da diáspora persa, parente e responsável pela criação de Ester; denuncia uma conspiração e participa da preservação de seu povo.","start_year":-479,"end_year":-474,"date_label":"Contexto tradicionalmente associado ao reinado de Xerxes I","precision":"approximate_disputed","references":["Ester 2:5–7","Ester 2:21–23","Ester 4–10"],"note":"A faixa acompanha os episódios do livro de Ester. A identificação de Assuero com Xerxes I é usual, mas não elimina as discussões sobre a historicidade e a cronologia da narrativa.","ranges":[["Ester",2,10]]},
  {"id":"xerxes-i","era_id":"persa","category":"other","kingdom":"persia","name":"Xerxes I (Assuero, identificação usual)","role":"Rei persa cujo reinado fornece o contexto político do livro de Ester.","start_year":-486,"end_year":-465,"date_label":"486–465 a.C.; reinado historicamente atestado","precision":"well_attested","references":["Ester 1:1–3","Ester 2:16–18","Ester 3:7"],"note":"A identificação do Assuero de Ester com Xerxes I é a proposta mais comum, mas deve ser apresentada como identificação histórica provável, não como dado explicitado pelo próprio livro.","ranges":[["Ester",1,10]]},
  {"id":"artaxerxes-i","era_id":"persa","category":"other","kingdom":"persia","name":"Artaxerxes I","role":"Rei persa durante as missões de Esdras e Neemias a Jerusalém.","start_year":-465,"end_year":-424,"date_label":"465–424 a.C.; reinado historicamente atestado","precision":"well_attested","references":["Esdras 7:1–8","Neemias 2:1–8","Neemias 5:14","Neemias 13:6"],"note":"As datas do reinado são historicamente estabelecidas; a identificação dos anos de Esdras e a sequência de suas missões em relação a Neemias são debatidas entre reconstruções cronológicas.","ranges":[["Esdras",7,10],["Neemias",2,13]]},
  {"id":"jonathan-maccabeus","era_id":"helenistico","category":"other","kingdom":"hasmonean","name":"Jônatas Macabeu","role":"Irmão de Judas Macabeu; lidera a resistência e é reconhecido como sumo sacerdote em meio às disputas entre os sucessores selêucidas.","start_year":-160,"end_year":-143,"date_label":"c. 160–143 a.C.; liderança e sumo sacerdócio em datas aproximadas","precision":"approximate_disputed","references":["1 Macabeus 9:23–73","1 Macabeus 10:18–21","1 Macabeus 12"],"note":"A cronologia segue principalmente 1 Macabeus. O período representa sua liderança pública, não uma biografia completa.","ranges":[]},
  {"id":"simon-maccabeus","era_id":"helenistico","category":"other","kingdom":"hasmonean","name":"Simão Macabeu","role":"Líder hasmoneu e sumo sacerdote que consolida a autonomia política da Judeia antes de seu assassinato.","start_year":-143,"end_year":-134,"date_label":"143/142–135/134 a.C.; cronologia aproximada","precision":"approximate_disputed","references":["1 Macabeus 13:1–42","1 Macabeus 14:1–49","1 Macabeus 16"],"note":"A datação dos marcos de sua liderança varia ligeiramente entre cronologias. A faixa termina com seu assassinato e a sucessão de João Hircano.","ranges":[]},
  {"id":"john-hyrcanus","era_id":"helenistico","category":"other","kingdom":"hasmonean","name":"João Hircano I","role":"Filho e sucessor de Simão; amplia a autonomia e o poder territorial hasmoneu como governante e sumo sacerdote.","start_year":-134,"end_year":-104,"date_label":"134/135–104 a.C.; reinado aproximado","precision":"approximate_disputed","references":["1 Macabeus 16:11–24","Josefo, Antiguidades Judaicas 13"],"note":"A cronologia é reconstruída a partir de 1 Macabeus e de Flávio Josefo; pequenas diferenças de um ano aparecem nas propostas modernas.","ranges":[]},
  {"id":"james-jerusalem","era_id":"romano","category":"other","kingdom":"early_church","name":"Tiago, irmão do Senhor e líder da igreja de Jerusalém","role":"Figura central da comunidade de Jerusalém; participa da deliberação sobre os gentios e aparece como referência para a igreja judaico-cristã.","start_year":30,"end_year":62,"date_label":"c. 30–62 d.C.; atuação apostólica e morte em data aproximada","precision":"approximate_disputed","references":["Atos 12:17","Atos 15:13–21","Atos 21:18","Gálatas 1:19","Gálatas 2:9","Josefo, Antiguidades Judaicas 20.200"],"note":"É importante distingui-lo de Tiago, filho de Zebedeu. Josefo relata a execução de Tiago, irmão de Jesus, geralmente situada em 62 d.C.; a identificação e os detalhes são discutidos em estudos históricos.","ranges":[["Atos",12,15],["Atos",21,21],["Gálatas",1,2]]},
  {"id":"john-apostle","era_id":"romano","category":"other","kingdom":"early_church","name":"João, apóstolo","role":"Um dos Doze e testemunha central na tradição joanina; associado ao círculo de liderança da igreja primitiva.","start_year":30,"end_year":95,"date_label":"Atuação desde c. 30 d.C.; fim da vida e tradições posteriores incertos","precision":"approximate_disputed","references":["Marcos 1:19–20","Marcos 3:17","Atos 3–8","Gálatas 2:9"],"note":"A associação tradicional de João, filho de Zebedeu, com o Evangelho, as cartas e o Apocalipse não é aceita de forma uniforme pela pesquisa acadêmica. A barra indica a atuação apostólica atestada e não afirma autoria literária de todos os escritos joaninos.","ranges":[["Marcos",1,3],["Atos",3,8],["Gálatas",2,2]]},
  {"id":"stephen","era_id":"romano","category":"other","kingdom":"early_church","name":"Estêvão","role":"Um dos sete escolhidos para o serviço da comunidade; seu testemunho e morte marcam um momento decisivo da perseguição em Jerusalém.","start_year":30,"end_year":36,"date_label":"Primeiros anos da igreja; morte em data aproximada, antes da conversão de Paulo","precision":"approximate_disputed","references":["Atos 6:1–15","Atos 7:1–60","Atos 8:1–3"],"note":"Atos não fornece ano exato para sua morte. A faixa é uma reconstrução aproximada a partir da sequência narrativa.","ranges":[["Atos",6,8]]},
  {"id":"barnabas","era_id":"romano","category":"other","kingdom":"early_church","name":"Barnabé","role":"Líder da igreja de Jerusalém e companheiro de Paulo nas primeiras viagens missionárias; atua como ponte entre comunidades judaicas e gentílicas.","start_year":30,"end_year":50,"date_label":"c. 30–50 d.C.; período de atuação narrado em Atos","precision":"approximate_disputed","references":["Atos 4:36–37","Atos 9:26–27","Atos 11:22–30","Atos 13–15","Gálatas 2:1–13"],"note":"A faixa acompanha sua atuação conhecida em Atos e Gálatas. O texto não informa nascimento ou morte.","ranges":[["Atos",4,15],["Gálatas",2,2]]},
  {"id":"timothy","era_id":"romano","category":"other","kingdom":"early_church","name":"Timóteo","role":"Cooperador de Paulo e destinatário das cartas pastorais; participa de viagens e do cuidado de comunidades cristãs.","start_year":48,"end_year":67,"date_label":"c. 48–67 d.C.; período de atuação aproximado","precision":"approximate_disputed","references":["Atos 16:1–5","Atos 17:14–15","Atos 20:4","1 Coríntios 4:17","Filipenses 2:19–23","1–2 Timóteo"],"note":"A faixa é uma reconstrução da atividade conhecida, não uma data biográfica completa. A autoria e a datação das cartas pastorais são debatidas; isso não deve ser confundido com a existência de Timóteo como colaborador de Paulo.","ranges":[["Atos",16,20],["1 Timóteo",1,6],["2 Timóteo",1,4]]},
  {"id":"luke-evangelist","era_id":"romano","category":"other","kingdom":"early_church","name":"Lucas, tradicionalmente associado ao terceiro Evangelho e a Atos","role":"Autor anônimo do terceiro Evangelho e de Atos segundo a identificação tradicional; companheiro de Paulo em algumas seções narradas na primeira pessoa do plural.","start_year":50,"end_year":90,"date_label":"Atuação literária proposta entre a segunda metade do século I; datas debatidas","precision":"approximate_disputed","references":["Lucas 1:1–4","Atos 1:1–2","Atos 16:10–17","Atos 20:5–15","Atos 27–28"],"note":"Os livros não nomeiam seu autor. A identificação com Lucas, médico e colaborador de Paulo mencionado em Colossenses 4:14, Filemom 24 e 2 Timóteo 4:11, é uma tradição antiga, mas a autoria e a datação são discutidas. A barra indica a janela proposta para a atividade literária, não a vida do autor.","ranges":[["Lucas",1,24],["Atos",1,28]]}
]);


TIMELINE_SPANS.extend([
  {"id":"nahum","era_id":"reinos","category":"prophets","kingdom":"south","ministry_region":"south","name":"Naum","role":"Profeta cujo livro anuncia a queda de Nínive e interpreta o fim do poder assírio como juízo contra a violência imperial.","start_year":-663,"end_year":-612,"date_label":"Entre a queda de Tebas (663 a.C.) e a queda de Nínive (612 a.C.)","precision":"approximate_disputed","references":["Naum 1:1","Naum 3:8–10"],"note":"Naum 3:8–10 pressupõe a queda de Tebas, em 663 a.C., enquanto o anúncio da queda de Nínive aponta para 612 a.C. A janela é inferida pelo conteúdo do livro, não uma data biográfica.","ranges":[["Naum",1,3]]},
  {"id":"habakkuk","era_id":"reinos","category":"prophets","kingdom":"south","ministry_region":"south","name":"Habacuque","role":"Profeta que questiona a justiça divina diante da violência em Judá e da ascensão dos caldeus/babilônios.","start_year":-620,"end_year":-605,"date_label":"Final do século VII a.C.; frequentemente situado antes da ascensão babilônica em 605 a.C.","precision":"approximate_disputed","references":["Habacuque 1:5–6","Habacuque 1:12"],"note":"A referência aos caldeus como potência em ascensão costuma situar o livro no final do século VII a.C. A data exata e a relação de suas camadas literárias com os acontecimentos são debatidas.","ranges":[["Habacuque",1,3]]},
  {"id":"obadiah","era_id":"reinos","category":"prophets","kingdom":"south","ministry_region":"south","name":"Obadias","role":"Profeta que anuncia juízo contra Edom por sua postura diante da calamidade de Jerusalém.","start_year":-586,"end_year":-550,"date_label":"Uma proposta situa o livro após a queda de Jerusalém em 586 a.C.; datação muito debatida","precision":"approximate_disputed","references":["Obadias 1:10–14","Obadias 1:20"],"note":"A datação de Obadias é uma das mais discutidas entre os profetas menores. A barra representa a proposta pós-586 a.C., baseada na descrição da violência contra Jerusalém; há propostas que o situam vários séculos antes. Não deve ser lida como consenso.","ranges":[["Obadias",1,1]]},
  {"id":"joel","era_id":"persa","category":"prophets","kingdom":"south","ministry_region":"south","name":"Joel","role":"Profeta que interpreta uma devastação agrícola como chamado ao arrependimento e anuncia o derramamento do Espírito e o Dia do Senhor.","start_year":-500,"end_year":-400,"date_label":"Uma proposta situa o livro no período persa; datação amplamente debatida","precision":"approximate_disputed","references":["Joel 1:1–20","Joel 2:12–32","Joel 3:1–21"],"note":"O livro não nomeia um rei nem oferece data absoluta. Há propostas pré-exílicas e pós-exílicas; a barra mostra apenas uma hipótese tardia, não uma conclusão estabelecida.","ranges":[["Joel",1,3]]}
]);

TIMELINE_SPANS.extend([{"id":"gen-adam","era_id":"genealogias","category":"other","kingdom":"other","genealogical_group":"antediluvian","name":"Adão","role":"Idade de geração inicial; viveu 930 anos.","start_year":0,"end_year":930,"date_label":"Ano 0–930 desde a criação; cálculo relativo no texto massorético","precision":"textual_calculation","references":["Gênesis 5:3–5"],"note":"Idade de geração inicial; viveu 930 anos. Não há cálculo anterior: o ano 0 é apenas a origem convencional desta escala relativa.","ranges":[["Gênesis",5,5]],"birth_year_relative":0,"end_year_relative":930,"lifespan_years":930,"chronology_basis":"Não há cálculo anterior: o ano 0 é apenas a origem convencional desta escala relativa.","end_kind":"death"},{"id":"gen-seth","era_id":"genealogias","category":"other","kingdom":"other","genealogical_group":"antediluvian","name":"Sete","role":"Adão tinha 130 anos quando gerou Sete; Sete viveu 912 anos.","start_year":130,"end_year":1042,"date_label":"Ano 130–1042 desde a criação; cálculo relativo no texto massorético","precision":"textual_calculation","references":["Gênesis 5:3–8"],"note":"Adão tinha 130 anos quando gerou Sete; Sete viveu 912 anos. 130 anos após o ano relativo 0; morte calculada em 130 + 912.","ranges":[["Gênesis",5,5]],"birth_year_relative":130,"end_year_relative":1042,"lifespan_years":912,"chronology_basis":"130 anos após o ano relativo 0; morte calculada em 130 + 912.","end_kind":"death"},{"id":"gen-enos","era_id":"genealogias","category":"other","kingdom":"other","genealogical_group":"antediluvian","name":"Enos","role":"Sete tinha 105 anos quando gerou Enos; Enos viveu 905 anos.","start_year":235,"end_year":1140,"date_label":"Ano 235–1140 desde a criação; cálculo relativo no texto massorético","precision":"textual_calculation","references":["Gênesis 5:6–11"],"note":"Sete tinha 105 anos quando gerou Enos; Enos viveu 905 anos. Nascimento: 130 + 105; morte: 235 + 905.","ranges":[["Gênesis",5,5]],"birth_year_relative":235,"end_year_relative":1140,"lifespan_years":905,"chronology_basis":"Nascimento: 130 + 105; morte: 235 + 905.","end_kind":"death"},{"id":"gen-kenan","era_id":"genealogias","category":"other","kingdom":"other","genealogical_group":"antediluvian","name":"Quenã","role":"Enos tinha 90 anos quando gerou Quenã; Quenã viveu 910 anos.","start_year":325,"end_year":1235,"date_label":"Ano 325–1235 desde a criação; cálculo relativo no texto massorético","precision":"textual_calculation","references":["Gênesis 5:9–14"],"note":"Enos tinha 90 anos quando gerou Quenã; Quenã viveu 910 anos. Nascimento: 235 + 90; morte: 325 + 910.","ranges":[["Gênesis",5,5]],"birth_year_relative":325,"end_year_relative":1235,"lifespan_years":910,"chronology_basis":"Nascimento: 235 + 90; morte: 325 + 910.","end_kind":"death"},{"id":"gen-mahalalel","era_id":"genealogias","category":"other","kingdom":"other","genealogical_group":"antediluvian","name":"Maalalel","role":"Quenã tinha 70 anos quando gerou Maalalel; viveu 895 anos.","start_year":395,"end_year":1290,"date_label":"Ano 395–1290 desde a criação; cálculo relativo no texto massorético","precision":"textual_calculation","references":["Gênesis 5:12–17"],"note":"Quenã tinha 70 anos quando gerou Maalalel; viveu 895 anos. Nascimento: 325 + 70; morte: 395 + 895.","ranges":[["Gênesis",5,5]],"birth_year_relative":395,"end_year_relative":1290,"lifespan_years":895,"chronology_basis":"Nascimento: 325 + 70; morte: 395 + 895.","end_kind":"death"},{"id":"gen-jared","era_id":"genealogias","category":"other","kingdom":"other","genealogical_group":"antediluvian","name":"Jarede","role":"Maalalel tinha 65 anos quando gerou Jarede; viveu 962 anos.","start_year":460,"end_year":1422,"date_label":"Ano 460–1422 desde a criação; cálculo relativo no texto massorético","precision":"textual_calculation","references":["Gênesis 5:15–20"],"note":"Maalalel tinha 65 anos quando gerou Jarede; viveu 962 anos. Nascimento: 395 + 65; morte: 460 + 962.","ranges":[["Gênesis",5,5]],"birth_year_relative":460,"end_year_relative":1422,"lifespan_years":962,"chronology_basis":"Nascimento: 395 + 65; morte: 460 + 962.","end_kind":"death"},{"id":"gen-enoch","era_id":"genealogias","category":"other","kingdom":"other","genealogical_group":"antediluvian","name":"Enoque","role":"Jarede tinha 162 anos quando gerou Enoque. Enoque viveu 365 anos e foi tomado por Deus; o texto não relata sua morte.","start_year":622,"end_year":987,"date_label":"Ano 622–987 desde a criação; cálculo relativo no texto massorético","precision":"textual_calculation","references":["Gênesis 5:18–24"],"note":"Jarede tinha 162 anos quando gerou Enoque. Enoque viveu 365 anos e foi tomado por Deus; o texto não relata sua morte. Nascimento: 460 + 162; o fim da barra marca o traslado aos 365 anos, não uma morte.","ranges":[["Gênesis",5,5]],"birth_year_relative":622,"end_year_relative":987,"lifespan_years":365,"chronology_basis":"Nascimento: 460 + 162; o fim da barra marca o traslado aos 365 anos, não uma morte.","end_kind":"translation"},{"id":"gen-methuselah","era_id":"genealogias","category":"other","kingdom":"other","genealogical_group":"antediluvian","name":"Matusalém","role":"Enoque tinha 65 anos quando gerou Matusalém; Matusalém viveu 969 anos, a maior idade registrada na genealogia.","start_year":687,"end_year":1656,"date_label":"Ano 687–1656 desde a criação; cálculo relativo no texto massorético","precision":"textual_calculation","references":["Gênesis 5:21–27"],"note":"Enoque tinha 65 anos quando gerou Matusalém; Matusalém viveu 969 anos, a maior idade registrada na genealogia. Nascimento: 622 + 65; morte calculada em 687 + 969, no ano relativo do dilúvio. O texto não afirma que morreu nas águas.","ranges":[["Gênesis",5,5]],"birth_year_relative":687,"end_year_relative":1656,"lifespan_years":969,"chronology_basis":"Nascimento: 622 + 65; morte calculada em 687 + 969, no ano relativo do dilúvio. O texto não afirma que morreu nas águas.","end_kind":"death"},{"id":"gen-lamech","era_id":"genealogias","category":"other","kingdom":"other","genealogical_group":"antediluvian","name":"Lameque","role":"Matusalém tinha 187 anos quando gerou Lameque; Lameque viveu 777 anos.","start_year":874,"end_year":1651,"date_label":"Ano 874–1651 desde a criação; cálculo relativo no texto massorético","precision":"textual_calculation","references":["Gênesis 5:25–31"],"note":"Matusalém tinha 187 anos quando gerou Lameque; Lameque viveu 777 anos. Nascimento: 687 + 187; morte: 874 + 777, cinco anos antes do ano calculado para o dilúvio.","ranges":[["Gênesis",5,5]],"birth_year_relative":874,"end_year_relative":1651,"lifespan_years":777,"chronology_basis":"Nascimento: 687 + 187; morte: 874 + 777, cinco anos antes do ano calculado para o dilúvio.","end_kind":"death"},{"id":"gen-noah","era_id":"genealogias","category":"other","kingdom":"other","genealogical_group":"antediluvian","name":"Noé","role":"Lameque tinha 182 anos quando gerou Noé. Noé tinha 600 anos no início do dilúvio e viveu 950 anos.","start_year":1056,"end_year":2006,"date_label":"Ano 1056–2006 desde a criação; cálculo relativo no texto massorético","precision":"textual_calculation","references":["Gênesis 5:28–32; 7:6; 9:28–29"],"note":"Lameque tinha 182 anos quando gerou Noé. Noé tinha 600 anos no início do dilúvio e viveu 950 anos. Nascimento: 874 + 182; dilúvio quando Noé tinha 600 (ano 1656); morte: 1056 + 950.","ranges":[["Gênesis",5,5],["Gênesis",7,7],["Gênesis",9,9]],"birth_year_relative":1056,"end_year_relative":2006,"lifespan_years":950,"chronology_basis":"Nascimento: 874 + 182; dilúvio quando Noé tinha 600 (ano 1656); morte: 1056 + 950.","end_kind":"death"},{"id":"gen-shem","era_id":"genealogias","category":"other","kingdom":"other","genealogical_group":"postdiluvian","name":"Sem","role":"A posição exata de Sem entre os filhos de Noé não é inequívoca. O nascimento é retrocalculado a partir de sua idade de 100 anos quando gerou Arfaxade, dois anos após o dilúvio.","start_year":1558,"end_year":2158,"date_label":"Ano 1558–2158 desde a criação; cálculo relativo no texto massorético","precision":"textual_calculation","references":["Gênesis 5:32; 7:6; 11:10–11"],"note":"A posição exata de Sem entre os filhos de Noé não é inequívoca. O nascimento é retrocalculado a partir de sua idade de 100 anos quando gerou Arfaxade, dois anos após o dilúvio. Arfaxade nasce no ano relativo 1658; Sem tinha 100 anos, logo nascimento calculado em 1558. Não se presume que Sem fosse o filho mais velho de Noé.","ranges":[["Gênesis",11,11]],"birth_year_relative":1558,"end_year_relative":2158,"lifespan_years":600,"chronology_basis":"Arfaxade nasce no ano relativo 1658; Sem tinha 100 anos, logo nascimento calculado em 1558. Não se presume que Sem fosse o filho mais velho de Noé.","end_kind":"death"},{"id":"gen-arpachshad","era_id":"genealogias","category":"other","kingdom":"other","genealogical_group":"postdiluvian","name":"Arfaxade","role":"Sem tinha 100 anos dois anos após o dilúvio quando gerou Arfaxade; Arfaxade viveu 438 anos.","start_year":1658,"end_year":2096,"date_label":"Ano 1658–2096 desde a criação; cálculo relativo no texto massorético","precision":"textual_calculation","references":["Gênesis 11:10–13"],"note":"Sem tinha 100 anos dois anos após o dilúvio quando gerou Arfaxade; Arfaxade viveu 438 anos. Dilúvio no ano 1656; dois anos depois: 1658. Morte: 1658 + 438.","ranges":[["Gênesis",11,11]],"birth_year_relative":1658,"end_year_relative":2096,"lifespan_years":438,"chronology_basis":"Dilúvio no ano 1656; dois anos depois: 1658. Morte: 1658 + 438.","end_kind":"death"},{"id":"gen-shelah","era_id":"genealogias","category":"other","kingdom":"other","genealogical_group":"postdiluvian","name":"Selá","role":"Arfaxade tinha 35 anos quando gerou Selá; Selá viveu 433 anos.","start_year":1693,"end_year":2126,"date_label":"Ano 1693–2126 desde a criação; cálculo relativo no texto massorético","precision":"textual_calculation","references":["Gênesis 11:12–15"],"note":"Arfaxade tinha 35 anos quando gerou Selá; Selá viveu 433 anos. Nascimento: 1658 + 35; morte: 1693 + 433.","ranges":[["Gênesis",11,11]],"birth_year_relative":1693,"end_year_relative":2126,"lifespan_years":433,"chronology_basis":"Nascimento: 1658 + 35; morte: 1693 + 433.","end_kind":"death"},{"id":"gen-eber","era_id":"genealogias","category":"other","kingdom":"other","genealogical_group":"postdiluvian","name":"Éber","role":"Selá tinha 30 anos quando gerou Éber; Éber viveu 464 anos.","start_year":1723,"end_year":2187,"date_label":"Ano 1723–2187 desde a criação; cálculo relativo no texto massorético","precision":"textual_calculation","references":["Gênesis 11:14–17"],"note":"Selá tinha 30 anos quando gerou Éber; Éber viveu 464 anos. Nascimento: 1693 + 30; morte: 1723 + 464.","ranges":[["Gênesis",11,11]],"birth_year_relative":1723,"end_year_relative":2187,"lifespan_years":464,"chronology_basis":"Nascimento: 1693 + 30; morte: 1723 + 464.","end_kind":"death"},{"id":"gen-peleg","era_id":"genealogias","category":"other","kingdom":"other","genealogical_group":"postdiluvian","name":"Pelegue","role":"Éber tinha 34 anos quando gerou Pelegue; Pelegue viveu 239 anos.","start_year":1757,"end_year":1996,"date_label":"Ano 1757–1996 desde a criação; cálculo relativo no texto massorético","precision":"textual_calculation","references":["Gênesis 11:16–19"],"note":"Éber tinha 34 anos quando gerou Pelegue; Pelegue viveu 239 anos. Nascimento: 1723 + 34; morte: 1757 + 239.","ranges":[["Gênesis",11,11]],"birth_year_relative":1757,"end_year_relative":1996,"lifespan_years":239,"chronology_basis":"Nascimento: 1723 + 34; morte: 1757 + 239.","end_kind":"death"},{"id":"gen-reu","era_id":"genealogias","category":"other","kingdom":"other","genealogical_group":"postdiluvian","name":"Reú","role":"Pelegue tinha 30 anos quando gerou Reú; Reú viveu 239 anos.","start_year":1787,"end_year":2026,"date_label":"Ano 1787–2026 desde a criação; cálculo relativo no texto massorético","precision":"textual_calculation","references":["Gênesis 11:18–21"],"note":"Pelegue tinha 30 anos quando gerou Reú; Reú viveu 239 anos. Nascimento: 1757 + 30; morte: 1787 + 239.","ranges":[["Gênesis",11,11]],"birth_year_relative":1787,"end_year_relative":2026,"lifespan_years":239,"chronology_basis":"Nascimento: 1757 + 30; morte: 1787 + 239.","end_kind":"death"},{"id":"gen-serug","era_id":"genealogias","category":"other","kingdom":"other","genealogical_group":"postdiluvian","name":"Serugue","role":"Reú tinha 32 anos quando gerou Serugue; Serugue viveu 230 anos.","start_year":1819,"end_year":2049,"date_label":"Ano 1819–2049 desde a criação; cálculo relativo no texto massorético","precision":"textual_calculation","references":["Gênesis 11:20–23"],"note":"Reú tinha 32 anos quando gerou Serugue; Serugue viveu 230 anos. Nascimento: 1787 + 32; morte: 1819 + 230.","ranges":[["Gênesis",11,11]],"birth_year_relative":1819,"end_year_relative":2049,"lifespan_years":230,"chronology_basis":"Nascimento: 1787 + 32; morte: 1819 + 230.","end_kind":"death"},{"id":"gen-nahor","era_id":"genealogias","category":"other","kingdom":"other","genealogical_group":"postdiluvian","name":"Naor","role":"Serugue tinha 30 anos quando gerou Naor; Naor viveu 148 anos.","start_year":1849,"end_year":1997,"date_label":"Ano 1849–1997 desde a criação; cálculo relativo no texto massorético","precision":"textual_calculation","references":["Gênesis 11:22–25"],"note":"Serugue tinha 30 anos quando gerou Naor; Naor viveu 148 anos. Nascimento: 1819 + 30; morte: 1849 + 148.","ranges":[["Gênesis",11,11]],"birth_year_relative":1849,"end_year_relative":1997,"lifespan_years":148,"chronology_basis":"Nascimento: 1819 + 30; morte: 1849 + 148.","end_kind":"death"},{"id":"gen-terah","era_id":"genealogias","category":"other","kingdom":"other","genealogical_group":"postdiluvian","name":"Terá","role":"Naor tinha 29 anos quando gerou Terá; Terá viveu 205 anos.","start_year":1878,"end_year":2083,"date_label":"Ano 1878–2083 desde a criação; cálculo relativo no texto massorético","precision":"textual_calculation","references":["Gênesis 11:24–32"],"note":"Naor tinha 29 anos quando gerou Terá; Terá viveu 205 anos. Nascimento: 1849 + 29; morte: 1878 + 205.","ranges":[["Gênesis",11,11]],"birth_year_relative":1878,"end_year_relative":2083,"lifespan_years":205,"chronology_basis":"Nascimento: 1849 + 29; morte: 1878 + 205.","end_kind":"death"},{"id":"gen-abraham","era_id":"genealogias","category":"other","kingdom":"other","genealogical_group":"postdiluvian","name":"Abraão","role":"Nesta harmonização, Abraão nasceu quando Terá tinha 130 anos: Terá morreu aos 205; Atos 7:4 situa a partida de Abraão depois da morte do pai; Gênesis 12:4 informa que Abraão tinha 75 anos ao sair de Harã. Abraão viveu 175 anos.","start_year":2008,"end_year":2183,"date_label":"Ano 2008–2183 desde a criação; cálculo relativo no texto massorético","precision":"textual_calculation","references":["Gênesis 11:26–32; 25:7; Atos 7:4"],"note":"Nesta harmonização, Abraão nasceu quando Terá tinha 130 anos: Terá morreu aos 205; Atos 7:4 situa a partida de Abraão depois da morte do pai; Gênesis 12:4 informa que Abraão tinha 75 anos ao sair de Harã. Abraão viveu 175 anos. Terá nasce em 1878 e morre em 2083; a partida de Abraão aos 75 é situada após essa morte, resultando em nascimento calculado em 2008. Gênesis 11:26 não diz que Abraão era o primogênito. Leitura alternativa que o faz nascer quando Terá tinha 70 anos produziria ano 1948 e sobreposição com Noé, mas não se harmoniza com a sequência de Atos 7:4 e Gênesis 12:4 sem outra explicação.","ranges":[["Gênesis",11,11],["Gênesis",25,25],["Atos",7,7]],"birth_year_relative":2008,"end_year_relative":2183,"lifespan_years":175,"chronology_basis":"Terá nasce em 1878 e morre em 2083; a partida de Abraão aos 75 é situada após essa morte, resultando em nascimento calculado em 2008. Gênesis 11:26 não diz que Abraão era o primogênito. Leitura alternativa que o faz nascer quando Terá tinha 70 anos produziria ano 1948 e sobreposição com Noé, mas não se harmoniza com a sequência de Atos 7:4 e Gênesis 12:4 sem outra explicação.","end_kind":"death"}])

ALIASES = {
"genesis":["genesis","gn"],"exodo":["exodo","ex"],"levitico":["levitico","lv"],"numeros":["numeros","nm"],"deuteronomio":["deuteronomio","dt"],
"josue":["josue"],"juizes":["juizes","jz"],"rute":["rute","rt"],"1 samuel":["1 samuel","i samuel","1sm"],"2 samuel":["2 samuel","ii samuel","2sm"],"1 reis":["1 reis","i reis","1rs"],"2 reis":["2 reis","ii reis","2rs"],
"1 cronicas":["1 cronicas","i cronicas","1cr"],"2 cronicas":["2 cronicas","ii cronicas","2cr"],"esdras":["esdras","ed"],"neemias":["neemias","ne"],"ester":["ester","et"],"jo":["jo"],"salmos":["salmos","sl"],"proverbios":["proverbios","pv"],"eclesiastes":["eclesiastes","ec"],"canticos":["canticos","cantares","ct"],
"isaias":["isaias","is"],"jeremias":["jeremias","jr"],"lamentacoes":["lamentacoes","lm"],"ezequiel":["ezequiel","ez"],"daniel":["daniel","dn"],"oseias":["oseias","os"],"joel":["joel","jl"],"amos":["amos","am"],"obadias":["obadias","ob"],"jonas":["jonas","jn"],"miqueias":["miqueias","mq"],"naum":["naum","na"],"habacuque":["habacuque","hc"],"sofonias":["sofonias","sf"],"ageu":["ageu","ag"],"zacarias":["zacarias","zc"],"malaquias":["malaquias","ml"],
"mateus":["mateus","mt"],"marcos":["marcos","mc"],"lucas":["lucas","lc"],"joao":["joao"],"atos":["atos"],"romanos":["romanos","rm"],"1 corintios":["1 corintios","i corintios","1co"],"2 corintios":["2 corintios","ii corintios","2co"],"galatas":["galatas","gl"],"efesios":["efesios","ef"],"filipenses":["filipenses","fp"],"colossenses":["colossenses","cl"],"1 tessalonicenses":["1 tessalonicenses","i tessalonicenses","1ts"],"2 tessalonicenses":["2 tessalonicenses","ii tessalonicenses","2ts"],"1 timoteo":["1 timoteo","i timoteo","1tm"],"2 timoteo":["2 timoteo","ii timoteo","2tm"],"tito":["tito","tt"],"filemom":["filemom","fm"],"hebreus":["hebreus","hb"],"tiago":["tiago","tg"],"1 pedro":["1 pedro","i pedro","1pe"],"2 pedro":["2 pedro","ii pedro","2pe"],"1 joao":["1 joao","i joao","1jo"],"2 joao":["2 joao","ii joao","2jo"],"3 joao":["3 joao","iii joao","3jo"],"judas":["judas","jd"],"apocalipse":["apocalipse","ap"]
}
def norm(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD",s.casefold()) if not unicodedata.combining(c))
def extract_books(label: str | None):
    if not label: return []
    value=norm(label); found=[]
    for canonical, aliases in ALIASES.items():
        for alias in aliases:
            m=re.search(r"(?<![a-z0-9])"+re.escape(norm(alias))+r"\s*(\d{1,3})?(?![a-z])",value)
            if m:
                found.append((canonical,int(m.group(1)) if m.group(1) else None)); break
    return found
# Nota curta por época para a linha do tempo DENTRO do estudo: 2-3 frases do
# período da passagem. A metodologia completa (dating_note) mora uma vez só na
# cronologia geral; repeti-la em cada estudo duplicava um texto enorme na tela.
ERA_DATING_NOTES = {
    "origens": "Aqui a linha mostra a sequência da narrativa de Gênesis 1–11, não uma escala de anos. Não trate as posições como datas históricas absolutas.",
    "genealogias": "Os anos são relativos, calculados das idades de Gênesis 5 e 11 no texto massorético. Se houver gerações omitidas, a soma não é uma cronologia completa; a Septuaginta e o Pentateuco Samaritano trazem números diferentes.",
    "patriarcas": "As posições são reconstruções aproximadas: o texto dá idades e sequência, não datas de calendário. Outras propostas deslocam Abraão, Isaque, Jacó e José em séculos.",
    "egito": "A sequência é a do relato, sem data absoluta fixada para a chegada de Jacó ou para o chamado de Moisés. A duração da permanência é debatida entre as leituras do texto.",
    "exodo": "Êxodo, deserto e conquista aparecem em sequência narrativa. A data do êxodo é debatida (propostas nos séculos XV e XIII a.C.) e a ocupação de Canaã foi um processo, não um único momento.",
    "juizes": "Os números de opressão e descanso em Juízes não se somam como sucessão nacional simples: ciclos regionais podem se sobrepor. Os marcadores são posições ilustrativas no período, não datas absolutas, e Rute 1:1 não identifica qual juiz governava.",
    "reinos": "As barras dos reis seguem uma reconstrução baseada em Thiele, arredondada para anos; outras cronologias deslocam reinados e leem corregências de modo diferente. Sobreposição de barras pode ser corregência ou disputa pelo trono, não erro automático.",
    "persa": "Retornos, templo e Neemias são datados pelos reinados persas, com reconstruções debatidas, inclusive a ordem entre Esdras e Neemias. Datas marcadas como aproximadas não são consenso fechado.",
    "helenistico": "As transições políticas têm datas bem ancoradas, mas a datação de escritos e episódios judaicos do período varia entre propostas. Confira o selo de cada registro.",
    "romano": "Jesus, os apóstolos e as cartas se situam por referências romanas e internas, em geral aproximadas. A composição dos livros do Novo Testamento é apresentada em intervalos prováveis, não em anos exatos.",
    "igreja_antiga": "Concílios e controvérsias têm datas documentadas, mas a cronologia de autores e escritos antigos frequentemente é reconstruída. Registros aproximados vêm marcados.",
    "medieval": "As datas seguem a historiografia comum do período; tradições sobre fundações e autores medievais nem sempre têm fonte contemporânea. Confira as fontes de cada registro.",
    "reforma": "Marcos como 1517, Trento e Vestfália são bem datados; já a adesão de regiões inteiras, a confessionalização e as missões globais foram processos graduais e violentos, não eventos de um dia. Números de mortos em guerras e massacres são estimativas debatidas.",
    "pos_reforma": "Datas de tratados, livros e fundações são em geral precisas; já avivamentos, tolerância e cristianização foram processos desiguais por região. Números de mortos, refugiados e escravizados são estimativas debatidas e as fontes coloniais têm viés declarado nos registros.",
    "moderna": "Datas modernas são em geral precisas, mas o alcance e o significado de cada movimento são interpretados de formas diferentes. As fontes de cada registro indicam a base usada.",
    "contemporanea": "Registros recentes têm data precisa; o que se debate é a interpretação e o alcance de cada acontecimento, não o ano em que ocorreu.",
}

def get_global_timeline(passage_label: str | None = None):
    era_order = {era["id"]: index for index, era in enumerate(ERAS)}
    # Conteúdo completo de eventos históricos (piloto Niceia) mora no
    # próprio evento: anexado aqui, sem estudo duplicado em outro lugar.
    events = attach_event_details(
        sorted(EVENTS, key=lambda event: (era_order[event["era_id"]], event["order"])))
    books=extract_books(passage_label); highlighted=[]
    for event in events:
        for book, chapter in books:
            for ref in event["ranges"]:
                if norm(ref[0]) == book and (chapter is None or ref[1] <= chapter <= ref[2]):
                    highlighted.append(event["id"]); break
            if event["id"] in highlighted: break
    highlighted_spans=[]
    for span in TIMELINE_SPANS:
        for book, chapter in books:
            for ref in span.get("ranges", []):
                if norm(ref[0]) == book and (chapter is None or ref[1] <= chapter <= ref[2]):
                    highlighted_spans.append(span["id"])
                    break
            if span["id"] in highlighted_spans: break
    return {"version":"3.8","era_dating_notes":ERA_DATING_NOTES,"eras":ERAS,"events":events,"spans":attach_people_details(TIMELINE_SPANS),"highlighted_event_ids":highlighted,"highlighted_span_ids":highlighted_spans,"passage_label":passage_label,
    "dating_note":"A cronologia prioriza a sequência dos acontecimentos e seu contexto. Para os reis de Israel e Judá, as barras usam como referência uma reconstrução baseada no sistema de Edwin R. Thiele, arredondada para anos; outras cronologias acadêmicas deslocam alguns reinados e interpretam corregências e reinados rivais de modo diferente. Sobreposições não são erros automáticos: podem representar corregências ou disputas pelo trono. Exemplo: na proposta de Thiele, Jeoás de Israel e Jeroboão II compartilham o governo c. 793–782 a.C.; Amazias e Uzias, em Judá, c. 792–767 a.C., têm reinados sobrepostos, mas Thiele não chama esse caso de corregência formal: Uzias foi colocado no trono pelo povo enquanto Amazias estava cativo após a campanha de Jeoás (2 Reis 14:13–21; 15:1–2; 2 Crônicas 25:23–26:3). Já a sobreposição de Jeoás e Jeroboão II é interpretada por Thiele como corregência de cerca de 12 anos (2 Reis 13:10; 14:23; 15:8). Portanto, dois nomes podem aparecer no mesmo intervalo por razões diferentes. Os textos fornecem sincronismos e durações; a reconstrução das relações entre os reinados é discutida e não deve ser apresentada como consenso absoluto. Thiele defende a reconstrução; estudos posteriores apresentam cronologias alternativas e diferentes soluções para os mesmos dados. Zinri, Salum, Zacarias e Jeoacaz de Judá tiveram reinados muito breves; suas barras anuais são apenas recursos gráficos e as notas preservam a duração informada no texto. Na camada “Genealogias e contemporâneos”, os anos são relativos e seguem inicialmente os números do texto massorético em Gênesis 5 e 11; o cálculo supõe que as gerações listadas correspondem a relações pai-filho consecutivas. Se houver genealogias telescopadas, a soma não pode ser tratada como cronologia completa. A Septuaginta e o Pentateuco Samaritano preservam diferenças numéricas e/ou genealógicas relevantes, ainda não exibidas como uma segunda linha independente. A harmonização de Abraão com Atos 7:4 é explicitada no próprio personagem. Idades e durações são apresentadas com suas referências bíblicas; estimativas de calendário aparecem como possibilidades condicionais, não como datas definitivas. No período dos juízes, os números de opressão e descanso registrados em Juízes não devem ser somados como uma sucessão nacional simples: a soma de algumas tabelas chega a cerca de 410 anos, enquanto a janela entre o êxodo e a monarquia é reconstruída de formas diferentes. A possibilidade de sobreposições regionais é amplamente considerada, mas os episódios específicos que teriam ocorrido simultaneamente permanecem debatidos. Por isso, os marcadores individuais de Otniel, Eúde, Débora, Gideão, Jefté, Sansão e outros são posições ilustrativas dentro do período, não datas absolutas bíblicas. O epílogo de Juízes 17–21 é temático e pode narrar acontecimentos anteriores aos capítulos 13–16; a presença de Fineias, filho de Eleazar, é um indício usado por intérpretes para propor uma data antiga, mas não é uma datação conclusiva. Rute 1:1 situa a história no período dos juízes, mas não identifica qual juiz governava."}
