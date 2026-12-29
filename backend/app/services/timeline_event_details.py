"""Conteúdo completo de eventos da linha do tempo, no próprio evento.

Piloto (2026-12-25, decisão do Lucas): eventos pós-bíblicos ganham conteúdo
completo onde já estão — selecionar o evento mostra mapa filtrado e, ali
mesmo, assuntos debatidos, fontes primárias e decisão — sem criar um estudo
duplicado em outro lugar. Uma fonte só: título, data e descrição continuam
no evento (``timeline_data.EVENTS``); aqui mora só o aprofundamento.

Estrutura reutilizável para os demais eventos históricos. Régua editorial do
Bereia: primeira camada simples e devocional; tradição da maioria como
leitura principal; debate acadêmico e confessional nomeado como
aprofundamento, sem esconder divergência nem vender consenso. Cada afirmação
ancora numa fonte primária com obra e trecho verificável; síntese é marcada
como síntese, nunca disfarçada de citação.
"""

EVENT_DETAILS: dict[str, dict] = {
    "nicaea": {
        "headline": "Quem é Jesus: Deus de verdade ou a maior das criaturas?",
        "first_layer": {
            "title": "O que aconteceu, em linguagem simples",
            "paragraphs": [
                "Em 325, poucos anos depois de o cristianismo deixar de ser perseguido no Império Romano, o imperador Constantino reuniu bispos de todo o império em Niceia, na Bitínia (hoje İznik, na Turquia). A igreja estava dividida por uma pergunta que não era detalhe: Jesus é Deus de verdade, eterno como o Pai, ou é a primeira e maior criatura de Deus?",
                "A pergunta tinha começado em Alexandria, no Egito, entre o bispo Alexandre e um presbítero chamado Ário. Ário ensinava que o Filho teve um começo: antes de ser gerado, ele não existia. Para Alexandre e a maioria dos bispos, isso colocava Jesus do lado das criaturas, e uma criatura não pode salvar ninguém — só Deus salva.",
                "O concílio respondeu com um credo curto e uma palavra decisiva em grego, homoousios: o Filho é \"da mesma essência\" que o Pai, \"gerado, não criado\", \"Deus de Deus, Luz da Luz, Deus verdadeiro de Deus verdadeiro\". Quem dissesse \"houve um tempo em que ele não era\" estava fora dessa confissão.",
            ],
            "key_point": "Niceia não inventou a divindade de Jesus; ela fechou a porta para a leitura que fazia dele uma criatura, por mais exaltada que fosse.",
            "reflection": "A fé cristã não adora um intermediário criado, por maior que seja. Se Jesus é Deus de verdade, então na cruz é o próprio Deus que se entrega por nós — e é isso que torna a salvação segura, não o esforço de uma criatura perfeita.",
        },
        "debated_topics": [
            {
                "title": "O Filho teve um começo?",
                "question": "Se o Filho é \"gerado\" pelo Pai, ele começou a existir em algum momento?",
                "positions": [
                    {
                        "label": "Ário e seus apoiadores",
                        "stance": "O Filho foi gerado/criado antes dos tempos, mas houve um \"quando\" em que ele não era; só o Pai é sem começo (anarchos). O Filho é a primeira e maior obra de Deus, por meio de quem tudo o mais foi feito, e é chamado Deus por participação e graça, não por natureza.",
                        "source_ref": "Carta de Ário a Eusébio de Nicomédia; fragmentos da Thalia",
                    },
                    {
                        "label": "Alexandre de Alexandria e a maioria dos bispos",
                        "stance": "O Filho é gerado eternamente do Pai, sem começo: \"sempre Pai, sempre Filho\". Gerado não quer dizer criado; o Filho é Deus por natureza, da mesma essência que o Pai.",
                        "source_ref": "Credo de Niceia (325); Atanásio, De Decretis 19–20",
                    },
                ],
                "note": "Ário não se via como herege: ele dizia defender a unicidade de Deus e acusava Alexandre de confundir Pai e Filho (sabelianismo). Quase tudo o que temos da voz dele sobrevive citado pelos adversários — as cartas e os fragmentos da Thalia foram preservados por quem o refutava, o que pede leitura cuidadosa.",
            },
            {
                "title": "Por que uma palavra que não está na Bíblia?",
                "question": "Homoousios (\"da mesma essência\") não é um termo bíblico. Por que o concílio o impôs?",
                "positions": [
                    {
                        "label": "Defensores do termo (Atanásio, depois)",
                        "stance": "Toda expressão bíblica proposta — \"imagem de Deus\", \"primogênito\", \"poder de Deus\" — os arianos conseguiam assinar dando a ela um sentido criatural. Era preciso uma palavra que fechasse essa saída e dissesse, sem rodeio, o que a Escritura afirma do Filho.",
                        "source_ref": "Atanásio, De Decretis 19–20",
                    },
                    {
                        "label": "Receio de muitos bispos do Oriente",
                        "stance": "O termo tinha histórico suspeito (fora associado a Paulo de Samósata no século anterior) e podia soar como se Pai e Filho fossem uma coisa só, sem distinção. Eusébio de Cesareia assinou explicando aos seus fiéis que homoousios não significa divisão nem pedaço do Pai.",
                        "source_ref": "Carta de Eusébio de Cesareia à sua igreja, §§7–12",
                    },
                ],
                "note": "Segundo a carta de Eusébio de Cesareia — o relato mais próximo do próprio ano do concílio — foi Constantino quem sugeriu inserir a palavra, provavelmente aconselhado por Ósio de Córdova. O papel exato do imperador é debatido: ele convocou, financiou e pressionou por unidade; a formulação teológica foi obra dos bispos.",
            },
            {
                "title": "Quem estava lá e quantos eram?",
                "question": "A tradição fala em 318 bispos. É número histórico ou símbolo?",
                "positions": [
                    {
                        "label": "Tradição da maioria",
                        "stance": "318 padres, número guardado pela tradição oriental e ligado aos 318 servos de Abraão em Gênesis 14,14.",
                        "source_ref": "Atanásio e historiadores eclesiásticos posteriores",
                    },
                    {
                        "label": "Historiografia",
                        "stance": "Eusébio, que estava presente, fala em mais de 250 bispos; as listas de assinaturas que sobreviveram são incompletas e divergentes. A estimativa comum fica entre cerca de 250 e 300, quase todos do Oriente grego; Roma enviou dois presbíteros como legados e o bispo Silvestre não compareceu.",
                        "source_ref": "Eusébio, Vida de Constantino 3.8; listas de assinantes",
                    },
                ],
                "note": "Atanásio estava presente como diácono e secretário de Alexandre — ainda não era bispo (assumiu Alexandria em 328) e não assinou o credo. A imagem dele debatendo de igual para igual no concílio é posterior; a defesa de Niceia foi o trabalho da vida dele depois.",
            },
        ],
        "primary_sources": [
            {
                "author": "Concílio de Niceia",
                "work": "Credo de 325, com os anátemas",
                "locator": "Texto transmitido na carta de Eusébio de Cesareia e nas histórias eclesiásticas de Sócrates (1.8) e Teodoreto",
                "summary": "Confessa o Filho \"gerado do Pai, unigênito, isto é, da essência do Pai; Deus de Deus, Luz da Luz, Deus verdadeiro de Deus verdadeiro; gerado, não criado; da mesma essência (homoousion) que o Pai\". Fecha com anátemas contra as fórmulas arianas: \"houve um tempo em que ele não era\", \"antes de ser gerado, ele não era\", \"feito do nada\", \"de outra essência\", \"criatura\", \"mutável\". Do Espírito Santo diz apenas: \"E [cremos] no Espírito Santo\".",
                "what_it_shows": "A decisão em si, nas palavras do concílio — inclusive o que ele ainda não desenvolveu (o Espírito Santo só ganha artigo completo em Constantinopla, 381). Este credo de 325 é mais curto que o credo recitado hoje nas igrejas, que é o de 381.",
            },
            {
                "author": "Ário",
                "work": "Carta a Eusébio de Nicomédia",
                "locator": "Preservada em Teodoreto, História Eclesiástica 1.5 (numeração varia por edição)",
                "summary": "\"Antes de ser gerado, ou criado, ou estabelecido, ele não era. Somos perseguidos porque dizemos que o Filho tem um começo, mas Deus não tem começo.\" Ário rejeita as fórmulas \"sempre Pai, sempre Filho\" e afirma que o Filho subsiste pela vontade do Pai, antes dos tempos e dos séculos.",
                "what_it_shows": "A posição de Ário na voz dele, não no resumo dos adversários — ainda assim, transmitida por um historiador posterior que o condenava.",
            },
            {
                "author": "Ário",
                "work": "Thalia (\"Banquete\"), fragmentos",
                "locator": "Citados por Atanásio, De Synodis 15 e Discursos contra os Arianos 1.5–6",
                "summary": "Obra em verso para divulgação popular. Nos fragmentos preservados, o Filho aparece como obra perfeita do Pai, mas não igual nem da mesma essência: \"ele não é igual, nem um em essência com ele\".",
                "what_it_shows": "Por que a controvérsia se espalhou tão rápido: a teologia de Ário cabia em versos cantáveis. E o limite da fonte: só conhecemos a Thalia pelos trechos que Atanásio escolheu citar para refutar.",
            },
            {
                "author": "Eusébio de Cesareia",
                "work": "Carta à igreja de Cesareia sobre o concílio",
                "locator": "Preservada em Sócrates, História Eclesiástica 1.8, e anexada por Atanásio ao De Decretis",
                "summary": "Eusébio apresenta o credo da sua igreja, conta que Constantino o aprovou sugerindo acrescentar homoousios, transcreve o credo adotado e explica por que pôde assiná-lo: \"da mesma essência\" não quer dizer que o Filho seja um pedaço dividido do Pai.",
                "what_it_shows": "O relato de um participante escrito no próprio ano de 325 — e a prova de que assinar o credo não significava entender a palavra decisiva do mesmo jeito. É daí que vem boa parte da briga das décadas seguintes.",
            },
            {
                "author": "Atanásio de Alexandria",
                "work": "De Decretis (Sobre os decretos do sínodo de Niceia)",
                "locator": "Caps. 19–20, escrito por volta de 350",
                "summary": "Atanásio explica, uma geração depois, por que os bispos recorreram a um termo não bíblico: cada expressão da Escritura era aceita pelos arianos com sentido criatural, com acenos e piscadelas entre eles, segundo o relato dele. Homoousios foi a palavra que não deixava essa saída.",
                "what_it_shows": "A defesa clássica do termo — escrita por quem passou a vida defendendo Niceia, portanto fonte primária da recepção, não ata neutra do concílio.",
            },
            {
                "author": "Concílio de Niceia",
                "work": "Carta sinodal à igreja de Alexandria; carta de Constantino sobre a Páscoa",
                "locator": "Carta sinodal em Sócrates, História Eclesiástica 1.9; carta de Constantino em Eusébio, Vida de Constantino 3.18–20",
                "summary": "O concílio comunica a condenação de Ário e decide que todas as igrejas celebrem a Páscoa no mesmo domingo, sem depender do cálculo judaico. A decisão da Páscoa não está nos cânones: está nestas cartas.",
                "what_it_shows": "Niceia não tratou só de doutrina: tratou também da vida comum das igrejas — e a unidade que Constantino buscava era religiosa e política ao mesmo tempo.",
            },
        ],
        "decision": {
            "title": "O que o concílio decidiu",
            "paragraphs": [
                "O credo de 325 confessa um só Deus Pai, criador de todas as coisas visíveis e invisíveis, e um só Senhor Jesus Cristo, Filho de Deus, gerado e não criado, da mesma essência que o Pai, por meio de quem tudo foi feito; que desceu, encarnou, sofreu, ressuscitou ao terceiro dia, subiu aos céus e virá julgar vivos e mortos. E, numa linha só, o Espírito Santo.",
                "Os anátemas finais são tão importantes quanto a confissão: eles nomeiam as frases arianas uma a uma, para ninguém assinar o credo pensando o contrário do que ele diz. Ário foi condenado e exilado; quase todos os bispos assinaram — as fontes divergem entre dois e cinco recusantes, e alguns que assinaram passaram os anos seguintes tentando desfazer o resultado.",
                "Além do credo, o concílio promulgou 20 cânones de disciplina: ordenação de bispos por pelo menos três bispos da província com confirmação do metropolita (cânone 4), costumes antigos de Alexandria, Roma e Antioquia reconhecidos (cânone 6), honra especial a Jerusalém sem prejuízo do seu metropolita (cânone 7), readmissão de cismáticos e dos que haviam caído na perseguição, proibição de usura ao clero e oração em pé aos domingos e no Pentecostes (cânone 20). E decidiu a data comum da Páscoa, registrada nas cartas do concílio e de Constantino.",
            ],
            "not_decided": "Niceia não definiu o cânone da Bíblia, não escreveu o credo longo recitado hoje (esse é o de Constantinopla, 381) e não encerrou a controvérsia: a briga sobre o sentido de homoousios durou mais de cinquenta anos, com Atanásio exilado cinco vezes.",
        },
        "open_questions": [
            {
                "title": "O que homoousios significa exatamente?",
                "summary": "A palavra fechou a porta ao arianismo, mas abriu outra discussão: \"mesma essência\" sem confundir Pai e Filho como? A distinção clara entre ousia (essência) e hypostasis (pessoa) só amadureceu com os capadócios — Basílio, Gregório de Nazianzo e Gregório de Nissa — na geração seguinte, até Constantinopla (381).",
            },
            {
                "title": "E o Espírito Santo?",
                "summary": "O credo de 325 dedica uma linha ao Espírito. Se o Filho é Deus de verdade, o Espírito também é? Essa foi a controvérsia seguinte, respondida em 381 com o artigo expandido: \"Senhor, doador da vida, que procede do Pai, adorado e glorificado com o Pai e o Filho\".",
            },
            {
                "title": "Como Deus e homem se unem em Cristo?",
                "summary": "Niceia afirmou quem o Filho é em relação ao Pai; como a divindade e a humanidade se unem na pessoa de Jesus virou a controvérsia dos séculos seguintes, com Éfeso (431) e Calcedônia (451).",
            },
            {
                "title": "O imperador decidiu a fé?",
                "summary": "Constantino convocou, pagou a viagem, abriu o concílio e exilou os condenados — uma igreja recém-saída da perseguição, agora com o imperador na sala. Se ele impôs o termo ou apenas o sugeriu aconselhado por Ósio é debatido desde Eusébio. O que as fontes mostram é pressão por unidade e formulação feita por bispos; as duas coisas juntas, sem simplificar para nenhum lado.",
            },
        ],
        "traditions": [
            {
                "label": "Leitura da maioria das tradições cristãs",
                "reading": "Católicos, ortodoxos orientais e orientais antigos, e a maioria das igrejas evangélicas recebem Niceia como confissão fiel da fé bíblica: o Filho é Deus verdadeiro, da mesma essência que o Pai. Para católicos e ortodoxos, é o primeiro concílio ecumênico, com autoridade doutrinária própria; para evangélicos, em geral, o credo vale como resumo fiel, subordinado à Escritura, não acima dela.",
            },
            {
                "label": "Quem não recebe a decisão",
                "reading": "Tradições unitarianas e as Testemunhas de Jeová rejeitam homoousios e leem o Filho como criatura exaltada ou como Deus em sentido derivado — posição que o próprio concílio anatematizou. Registramos a divergência como ela é, sem caricatura: é a mesma pergunta de 325, respondida do outro lado.",
            },
            {
                "label": "Historiografia atual",
                "reading": "A pesquisa não trata \"arianismo\" como bloco único: havia partidos vários entre Ário e Atanásio, e muitos bispos assinaram sem o sentido que Atanásio depois defendeu. Niceia aparece menos como ponto final e mais como o começo de meio século de disputa sobre o que a palavra decisiva queria dizer.",
            },
        ],
        "sources_note": "Síntese editorial a partir das fontes primárias citadas em cada seção, em traduções de domínio público (Nicene and Post-Nicene Fathers, séries 1 e 2). Trechos entre aspas são traduções resumidas do grego, não citações de uma edição portuguesa específica; confira obra e trecho indicados. Sem fonte verificável, nenhuma opinião é atribuída a autor nenhum.",
    },
    'clement-corinth-letter': {'debated_topics': [{'note': 'Os dois lados concordam num fato: Roma interveio e Corinto guardou a '
                                 'carta com respeito por muito tempo. A divergência é sobre o que essa '
                                 'intervenção significa para a estrutura da igreja.',
                         'positions': [{'label': 'Leitura tradicional católica',
                                        'source_ref': '1 Clemente, saudação inicial e capítulos 63-65; '
                                                      'Irineu, Contra as Heresias 3.3.3; Eusébio, '
                                                      'História Eclesiástica 3.15-16',
                                        'stance': 'Clemente, como bispo de Roma, exerce uma '
                                                  'responsabilidade real de cuidado e correção sobre '
                                                  'outra igreja, o que antecipa a primazia romana '
                                                  'posterior, ainda que em forma inicial e pastoral.'},
                                       {'label': 'Leitura histórica crítica e de muitas igrejas '
                                                 'evangélicas e ortodoxas',
                                        'source_ref': '1 Clemente, saudação inicial: a igreja de Roma '
                                                      'à igreja de Corinto; capítulos 1 e 63',
                                        'stance': 'A carta fala no plural, em nome da igreja romana, '
                                                  'sem reivindicar jurisdição universal nem usar '
                                                  'linguagem de decreto. É uma intervenção fraterna de '
                                                  'grande prestígio, não prova de um papado já formado '
                                                  'no século I.'}],
                         'question': 'A carta é de Clemente pessoalmente, da igreja de Roma como '
                                     'corpo, e isso já significa uma primazia romana sobre as outras '
                                     'igrejas?',
                         'title': 'Quem escreveu, e com que autoridade?'},
                        {'note': 'A maioria dos estudiosos fica em torno de 95-97 d.C., mas a carta '
                                 'não traz data explícita. É honesto apresentar a data como '
                                 'aproximada.',
                         'positions': [{'label': 'Datação majoritária, cerca de 96 d.C.',
                                        'source_ref': '1 Clemente 1.1; 5.1-7; Eusébio, História '
                                                      'Eclesiástica 3.15',
                                        'stance': 'As referências iniciais a desgraças e calamidades '
                                                  'repentinas combinam com o fim do reinado de '
                                                  'Domiciano, e a carta trataria Pedro e Paulo como '
                                                  'memória ainda viva, mas já de uma geração '
                                                  'anterior.'},
                                       {'label': 'Datação um pouco mais tardia',
                                        'source_ref': '1 Clemente 42-44; 47.6',
                                        'stance': 'A linguagem sobre os apóstolos e sobre os '
                                                  'presbíteros nomeados por eles pode indicar uma '
                                                  'distância maior, talvez início do século II. As '
                                                  'calamidades citadas não são descritas com detalhe '
                                                  'suficiente para fechar a data.'}],
                         'question': 'A carta foi escrita por volta de 96 d.C., depois da perseguição '
                                     'de Domiciano, ou um pouco depois, já no tempo de Nerva ou '
                                     'Trajano?',
                         'title': 'Data e contexto da perseguição mencionada'}],
     'decision': {'not_decided': 'A carta não definiu um sistema completo de governo da igreja, não '
                                 'usou a linguagem posterior de papado universal e não resolveu como '
                                 'exatamente bispos, presbíteros e diáconos se relacionam em todas as '
                                 'cidades. Nela, os termos bispo e presbítero ainda aparecem de forma '
                                 'bem próxima.',
                  'paragraphs': ['A decisão prática pedida pela carta era clara: os responsáveis pela '
                                 'divisão deviam se humilhar, submeter-se aos presbíteros e buscar '
                                 'reconciliação, e a comunidade devia restaurar a paz e a ordem. No '
                                 'capítulo 63, Roma pede que os coríntios obedeçam ao que foi escrito '
                                 'e enviem de volta, com boas notícias, os mensageiros que levaram a '
                                 'carta. Não há registro de uma sentença imposta por força externa; o '
                                 'instrumento é exortação, argumento bíblico e pressão moral fraterna.',
                                 'Ao mesmo tempo, a carta firmou um princípio que atravessaria os '
                                 'séculos: ministério recebido e exercido com fidelidade não pode ser '
                                 'tratado como cargo descartável conforme o humor de uma facção. Esse '
                                 'princípio seria lido depois de formas diferentes por católicos, '
                                 'ortodoxos e protestantes, mas a preocupação original era pastoral e '
                                 'concreta: acabar com uma divisão específica em Corinto.'],
                  'title': 'O que a carta pediu — e o que ela não decidiu'},
     'first_layer': {'key_point': 'A carta defende que ministério não é prêmio de disputa interna: '
                                  'quem foi aprovado e serve bem não deve ser removido por ciúme ou '
                                  'facção.',
                     'paragraphs': ['Por volta do fim do século I, a igreja de Corinto depôs alguns '
                                    'presbíteros que, segundo a carta que conhecemos como 1 Clemente, '
                                    'serviam de forma irrepreensível. A notícia chegou a Roma, e a '
                                    'igreja romana escreveu uma longa carta aos coríntios pedindo '
                                    'humildade, arrependimento e a restauração da ordem. O texto não '
                                    'traz o nome de um autor individual no corpo da carta: ele fala em '
                                    'nome da igreja de Roma. A tradição antiga, registrada por autores '
                                    'como Irineu e Eusébio, atribuiu a carta a Clemente, um dos '
                                    'primeiros líderes romanos depois dos apóstolos.',
                                    'A carta mistura exortação pastoral e argumento teológico. Ela '
                                    'lembra exemplos do Antigo Testamento, fala da ressurreição, usa '
                                    'até a imagem lendária da fênix como ilustração e insiste que Deus '
                                    'é Deus de ordem, não de confusão. Nos capítulos 42 a 44, ela '
                                    'apresenta uma cadeia: Deus enviou Cristo, Cristo enviou os '
                                    'apóstolos, e os apóstolos nomearam bispos e diáconos e deixaram '
                                    'instruções para que, quando morressem, outros homens aprovados '
                                    'assumissem o ministério. Por isso, depor presbíteros sem causa '
                                    'justa seria romper essa ordem recebida.',
                                    '1 Clemente é um dos textos cristãos mais antigos fora do Novo '
                                    'Testamento. Ele mostra uma igreja ainda muito próxima dos '
                                    'apóstolos, mas já enfrentando um problema bem concreto: quem tem '
                                    'autoridade para corrigir uma comunidade local, e como evitar que '
                                    'ambição e ciúme destruam a comunhão?'],
                     'reflection': 'Quando há conflito na igreja hoje, a primeira pergunta costuma ser '
                                   'quem vence. 1 Clemente faz outra: o que restaura a paz sem '
                                   'sacrificar a verdade e sem humilhar pessoas que serviram '
                                   'fielmente?',
                     'title': 'Uma carta de reconciliação, não um decreto'},
     'headline': 'Roma escreve a Corinto para restaurar a paz — e a ordem — numa igreja dividida',
     'open_questions': [{'summary': 'A carta não dá nomes nem detalha a acusação contra eles. Sabemos '
                                    'o efeito do conflito, mas não temos a versão do grupo que '
                                    'promoveu a deposição.',
                         'title': 'Quem eram os presbíteros depostos?'},
                        {'summary': 'Não temos a resposta coríntia. O fato de a carta ter sido '
                                    'preservada e lida depois sugere recepção respeitosa, mas não '
                                    'prova uma reconciliação rápida e completa.',
                         'title': 'Corinto obedeceu de imediato?'},
                        {'summary': 'O texto conhecido como 2 Clemente é um sermão posterior, de outro '
                                    'autor, que circulou junto com 1 Clemente em manuscritos antigos. '
                                    'Não é uma segunda carta do mesmo remetente.',
                         'title': 'Qual a relação com a chamada 2 Clemente?'}],
     'primary_sources': [{'author': 'Igreja de Roma, tradicionalmente Clemente',
                          'locator': 'Capítulos 1-3 e 47',
                          'summary': 'A carta lamenta a sedição em Corinto, lembra a antiga reputação '
                                     'de fé e hospitalidade dos coríntios e diz que a deposição de '
                                     'presbíteros trouxe vergonha até diante de pessoas de fora.',
                          'what_it_shows': 'O problema não era uma heresia nova, mas divisão interna e '
                                           'quebra de confiança na liderança.',
                          'work': '1 Clemente'},
                         {'author': 'Igreja de Roma, tradicionalmente Clemente',
                          'locator': 'Capítulos 42-44',
                          'summary': 'Apresenta a nomeação de bispos e diáconos pelos apóstolos e a '
                                     'previsão de sucessores aprovados, argumentando que quem serve '
                                     'bem não deve ser afastado do ministério.',
                          'what_it_shows': 'É uma das passagens mais antigas sobre sucessão '
                                           'ministerial e ordem na igreja pós-apostólica.',
                          'work': '1 Clemente'},
                         {'author': 'Igreja de Roma, tradicionalmente Clemente',
                          'locator': 'Capítulos 24-26',
                          'summary': 'Defende a ressurreição futura com imagens da natureza, como a '
                                     'semente que morre e renasce e a história da fênix contada no '
                                     'Oriente.',
                          'what_it_shows': 'Mostra como um autor cristão do século I podia usar uma '
                                           'imagem conhecida da cultura ao redor como ilustração, sem '
                                           'tratá-la como Escritura.',
                          'work': '1 Clemente'},
                         {'author': 'Eusébio de Cesareia',
                          'locator': 'Livro 3, capítulos 15-16 e 38; Livro 4, capítulo 23',
                          'summary': 'Eusébio identifica Clemente como terceiro bispo de Roma, atribui '
                                     'a ele a carta aos coríntios e registra, citando Dionísio de '
                                     'Corinto, que a carta ainda era lida publicamente em Corinto no '
                                     'século II.',
                          'what_it_shows': 'A carta teve autoridade prática duradoura, a ponto de ser '
                                           'lida na assembleia, mesmo sem entrar no cânon do Novo '
                                           'Testamento.',
                          'work': 'História Eclesiástica'}],
     'sources_note': 'Fontes primárias: 1 Clemente, capítulos citados; Irineu, Contra as Heresias '
                     '3.3.3; Eusébio, História Eclesiástica 3.15-16, 3.38 e 4.23. As citações aqui são '
                     'paráfrases fiéis aos trechos indicados, sem reprodução literal longa. Data de '
                     'cerca de 96 d.C. é a estimativa majoritária, não uma data escrita na carta.',
     'traditions': [{'label': 'Leitura da maioria — católica romana',
                     'reading': 'Vê em Clemente um bispo de Roma exercendo cuidado real por outra '
                                'igreja e lê os capítulos 42-44 como testemunho antigo da sucessão '
                                'apostólica. Reconhece, ao mesmo tempo, que a forma dessa primazia se '
                                'desenvolveu ao longo dos séculos.'},
                    {'label': 'Ortodoxa oriental',
                     'reading': 'Valoriza a carta como testemunho da ordem, da sucessão e da comunhão '
                                'entre igrejas locais, lendo a intervenção romana como primazia de '
                                'honra e serviço fraterno, não como jurisdição universal sobre as '
                                'demais igrejas.'},
                    {'label': 'Evangélica e protestante',
                     'reading': 'Costuma valorizar a carta como documento histórico e pastoral '
                                'precioso, sem tratá-la como Escritura. Muitas leituras evangélicas '
                                'destacam que a autoridade exercida é de exortação bíblica entre '
                                'igrejas, e que bispo e presbítero ainda não aparecem como cargos '
                                'totalmente separados.'}]},
    'didache': {'debated_topics': [{'note': 'Quase ninguém hoje defende que os Doze Apóstolos escreveram '
                                 'pessoalmente o documento como o temos. O debate real é sobre a idade '
                                 'das tradições que ele preserva.',
                         'positions': [{'label': 'Documento antigo com camadas',
                                        'source_ref': 'Didaquê, título e capítulos 1-16; Eusébio, '
                                                      'História Eclesiástica 3.25',
                                        'stance': 'A maior parte do material seria do fim do século I '
                                                  'ou início do II, reunindo tradições orais e '
                                                  'escritas anteriores. O título atribui o ensino aos '
                                                  'Doze Apóstolos como autoridade recebida, não como '
                                                  'autoria literal de cada linha.'},
                                       {'label': 'Compilação mais tardia de fontes antigas',
                                        'source_ref': 'Didaquê 11-13, sobre profetas itinerantes; '
                                                      'Didaquê 15, sobre bispos e diáconos',
                                        'stance': 'O texto final pode ter sido organizado mais tarde a '
                                                  'partir de fontes de épocas distintas, o que '
                                                  'explicaria tensões internas, como profetas '
                                                  'itinerantes convivendo com bispos e diáconos locais '
                                                  'já estabelecidos.'}],
                         'question': 'A Didaquê é um documento do século I, próximo dos apóstolos, ou '
                                     'uma compilação posterior de materiais de idades diferentes?',
                         'title': 'Data, lugar e autoria'},
                        {'note': 'O texto mostra uma transição: carisma itinerante e ministério local '
                                 'coexistem, e a comunidade precisa de critérios para não ser '
                                 'explorada por falsos profetas.',
                         'positions': [{'label': 'Leitura litúrgica tradicional',
                                        'source_ref': 'Didaquê 9-10; Didaquê 10.7',
                                        'stance': 'As orações sobre cálice e pão são orações '
                                                  'eucarísticas antigas, e a permissão para profetas '
                                                  'darem graças livremente mostra uma liturgia ainda '
                                                  'flexível, antes das formas fixas posteriores.'},
                                       {'label': 'Leitura que distingue refeição e ceia',
                                        'source_ref': 'Didaquê 9-10; comparação com 1 Coríntios '
                                                      '11.23-26',
                                        'stance': 'Alguns estudiosos veem nos capítulos 9 e 10 uma '
                                                  'refeição comunitária de ação de graças, relacionada '
                                                  'à ceia mas não idêntica à celebração descrita em 1 '
                                                  'Coríntios 11, pois faltam as palavras da '
                                                  'instituição sobre corpo e sangue.'}],
                         'question': 'As orações dos capítulos 9 e 10 descrevem a Ceia do Senhor no '
                                     'mesmo sentido das cartas de Paulo, e quem preside a comunidade: '
                                     'profetas ou bispos locais?',
                         'title': 'Ceia, ministério e autoridade'}],
     'decision': {'not_decided': 'A Didaquê não definiu um cânon, não fixou uma liturgia única para '
                                 'todas as igrejas e não resolveu de forma definitiva a relação entre '
                                 'profetas itinerantes e bispos locais. Também não explica, com '
                                 'linguagem teológica posterior, como entender a presença de Cristo na '
                                 'ceia.',
                  'paragraphs': ['A Didaquê não foi uma decisão de concílio; foi um manual que '
                                 'organizou decisões práticas de uma ou mais comunidades: como batizar '
                                 'quando não há água corrente, como jejuar sem imitar os hipócritas, '
                                 'como orar, como dar graças na refeição sagrada, como receber quem '
                                 'chega de fora e como sustentar quem serve. No capítulo 14, ela manda '
                                 'reunir-se no Dia do Senhor, partir o pão e dar graças depois de '
                                 'confessar as faltas, para que a oferta seja pura, e reconciliar-se '
                                 'antes com quem houver desentendimento.',
                                 'Essas instruções ajudaram comunidades pequenas a manter identidade '
                                 'comum sem depender apenas da memória oral. Ao mesmo tempo, o manual '
                                 'mostra que práticas como dias de jejum, forma das orações da ceia e '
                                 'papel dos profetas ainda estavam em formação e podiam variar de '
                                 'lugar para lugar.'],
                  'title': 'O que a Didaquê organizou na prática'},
     'first_layer': {'key_point': 'Antes de haver manuais oficiais em toda parte, comunidades cristãs '
                                  'já ensinavam fé, moral, batismo, ceia e discernimento de líderes '
                                  'com instruções simples e práticas.',
                     'paragraphs': ['A Didaquê, cujo título completo é Ensino do Senhor por meio dos '
                                    'Doze Apóstolos às Nações, é um manual curto de instrução cristã, '
                                    'provavelmente do fim do século I ou início do século II, ligado '
                                    'por muitos estudiosos à Síria ou a regiões próximas. Ela não é '
                                    'uma carta nem um evangelho: é um roteiro de formação e de vida em '
                                    'comunidade, para ensinar novos convertidos e organizar a prática '
                                    'da igreja.',
                                    'O texto começa com os Dois Caminhos, o caminho da vida e o '
                                    'caminho da morte, com mandamentos morais muito próximos do Sermão '
                                    'do Monte. Depois trata do batismo em água corrente, se possível, '
                                    'do jejum às quartas e sextas, da oração do Pai Nosso três vezes '
                                    'ao dia, das orações de ação de graças sobre o cálice e o pão, do '
                                    'acolhimento e do teste de apóstolos e profetas itinerantes, da '
                                    'reunião no Dia do Senhor e da escolha de bispos e diáconos '
                                    'locais.',
                                    'A Didaquê foi conhecida na Antiguidade, citada por autores '
                                    'antigos, mas o texto completo ficou perdido por séculos até ser '
                                    'redescoberto em 1873 por Filoteu Bryennios num manuscrito em '
                                    'Constantinopla e publicado em 1883. Hoje ela é uma janela rara '
                                    'para a vida cotidiana de cristãos comuns, não só para as ideias '
                                    'dos grandes teólogos.'],
                     'reflection': 'A Didaquê junta coisas que hoje costumamos separar: moral diária, '
                                   'oração, generosidade, ceia e teste de quem fala em nome de Deus. '
                                   'Para ela, vida cristã não é só crer certo; é andar por um caminho.',
                     'title': 'O ensino prático de uma comunidade antiga'},
     'headline': 'Um manual de vida cristã dos primeiros tempos: dois caminhos, batismo, ceia e '
                 'cuidado com falsos profetas',
     'open_questions': [{'summary': 'Síria é a hipótese mais comum, mas não há assinatura nem cidade '
                                    'nomeada. O ambiente parece judaico-cristão, com forte '
                                    'conhecimento das Escrituras e contato com gentios convertidos.',
                         'title': 'De qual comunidade exatamente ela veio?'},
                        {'summary': 'Há paralelos fortes com o Sermão do Monte. Não é claro se a '
                                    'Didaquê usou Mateus escrito, tradições comuns anteriores ou uma '
                                    'combinação dos dois.',
                         'title': 'Qual a relação com o Evangelho de Mateus?'},
                        {'summary': 'Com o cânon se fechando e manuais posteriores surgindo, o texto '
                                    'foi sendo menos copiado no Ocidente. Ele sobreviveu porque foi '
                                    'incorporado a coleções antigas e reapareceu num manuscrito '
                                    'medieval.',
                         'title': 'Por que ela saiu de circulação?'}],
     'primary_sources': [{'author': 'Autor desconhecido, tradição dos Doze Apóstolos',
                          'locator': 'Capítulos 1-6',
                          'summary': 'Apresenta os Dois Caminhos: amar a Deus e ao próximo, não matar, '
                                     'não roubar, não mentir, ser generoso e fugir da hipocrisia, em '
                                     'contraste com o caminho da morte marcado por violência, cobiça e '
                                     'idolatria.',
                          'what_it_shows': 'A formação moral dos novos convertidos era parte central '
                                           'do ensino cristão mais antigo.',
                          'work': 'Didaquê'},
                         {'author': 'Autor desconhecido, tradição dos Doze Apóstolos',
                          'locator': 'Capítulos 7-10',
                          'summary': 'Instrui sobre batismo em nome do Pai, do Filho e do Espírito '
                                     'Santo, jejum antes do batismo, jejuns semanais, Pai Nosso e '
                                     'orações de ação de graças sobre o cálice e o pão partido, '
                                     'reservadas aos batizados.',
                          'what_it_shows': 'Revela práticas concretas de oração e ceia numa comunidade '
                                           'do período pós-apostólico.',
                          'work': 'Didaquê'},
                         {'author': 'Autor desconhecido, tradição dos Doze Apóstolos',
                          'locator': 'Capítulos 11-15',
                          'summary': 'Manda acolher apóstolos e profetas verdadeiros, mas testar seu '
                                     'comportamento: quem fica mais de dois ou três dias sem motivo, '
                                     'pede dinheiro para si ou ensina uma coisa e vive outra não deve '
                                     'ser ouvido. Também manda escolher bispos e diáconos dignos e '
                                     'mansos.',
                          'what_it_shows': 'Discernimento prático contra abuso espiritual já era '
                                           'preocupação explícita das primeiras igrejas.',
                          'work': 'Didaquê'},
                         {'author': 'Eusébio de Cesareia',
                          'locator': 'Livro 3, capítulo 25',
                          'summary': 'Ao listar escritos reconhecidos, disputados e rejeitados, '
                                     'Eusébio coloca o chamado Ensino dos Apóstolos entre os livros '
                                     'disputados, conhecidos mas não aceitos por todos como Escritura.',
                          'what_it_shows': 'A Didaquê foi respeitada na Antiguidade, mas não entrou no '
                                           'cânon do Novo Testamento.',
                          'work': 'História Eclesiástica'}],
     'sources_note': 'Fontes primárias: Didaquê, capítulos 1-16; Eusébio, História Eclesiástica 3.25. '
                     'A redescoberta do manuscrito por Filoteu Bryennios em 1873 e a publicação em '
                     '1883 são fatos documentados da história moderna do texto. Data e lugar de origem '
                     'são estimativas debatidas, apresentadas aqui como tal.',
     'traditions': [{'label': 'Leitura da maioria — católica romana e ortodoxa oriental',
                     'reading': 'Valorizam a Didaquê como testemunho antiquíssimo da vida sacramental '
                                'e moral da igreja, sem tratá-la como Escritura canônica. As orações '
                                'eucarísticas e a reunião dominical são lidas como raízes da liturgia '
                                'posterior.'},
                    {'label': 'Evangélica e protestante',
                     'reading': 'Costumam estudá-la como fonte histórica valiosa sobre a igreja '
                                'primitiva, destacando o ensino moral, o batismo de crentes instruídos '
                                'e o teste de falsos profetas. Não a usam como regra de fé acima da '
                                'Bíblia.'},
                    {'label': 'Leitura acadêmica histórica',
                     'reading': 'Trata a Didaquê como documento em camadas, essencial para entender '
                                'diversidade regional no cristianismo antigo e a transição entre '
                                'carisma itinerante e ministério local estável.'}]},
    'ignatius-letters-martyrdom': {'debated_topics': [{'note': 'O fato sólido é que, no início do século II, um bispo respeitado já '
                                 'ensinava esse modelo com força. O debate é sobre quanto ele já era '
                                 'universal.',
                         'positions': [{'label': 'Leitura tradicional católica e ortodoxa',
                                        'source_ref': 'Inácio, Aos Magnésios 6-7; Aos Tralianos 2-3; '
                                                      'Aos Esmirnenses 8',
                                        'stance': 'Inácio testemunha uma estrutura já recebida: um '
                                                  'bispo por igreja local, com presbíteros e diáconos, '
                                                  'como forma apostólica de guardar unidade e fé. Roma '
                                                  'e outras igrejas desenvolveriam isso em ritmos '
                                                  'diferentes.'},
                                       {'label': 'Leitura histórica crítica e de muitas igrejas '
                                                 'evangélicas',
                                        'source_ref': 'Inácio, Aos Filadélfios 3-4; comparação com 1 '
                                                      'Clemente 42-44',
                                        'stance': 'Inácio é um defensor vigoroso de um modelo ainda em '
                                                  'consolidação, sobretudo na Ásia Menor e na Síria. '
                                                  'Em outros lugares, como Roma na época de 1 '
                                                  'Clemente, a liderança parecia mais colegiada, com '
                                                  'bispos e presbíteros em termos próximos.'}],
                         'question': 'Quando Inácio manda nada fazer sem o bispo, ele descreve a '
                                     'estrutura normal de todas as igrejas ou defende um modelo que '
                                     'ainda estava se firmando?',
                         'title': 'O bispo monárquico já era regra geral?'},
                        {'note': 'Hoje, citar Inácio com responsabilidade é citar as sete cartas da '
                                 'recensão média e desconfiar de acréscimos das versões expandidas.',
                         'positions': [{'label': 'Consenso acadêmico majoritário',
                                        'source_ref': 'Eusébio, História Eclesiástica 3.36, lista as '
                                                      'sete cartas; Policarpo, Aos Filipenses 13',
                                        'stance': 'As sete cartas na chamada recensão média são '
                                                  'autênticas de Inácio. As versões longas são '
                                                  'expansões posteriores, e cartas extras atribuídas a '
                                                  'ele são pseudepígrafas, escritas séculos depois.'},
                                       {'label': 'Ceticismo antigo e minoritário',
                                        'source_ref': 'História da transmissão textual das cartas de '
                                                      'Inácio, recensões curta, média e longa',
                                        'stance': 'Em séculos passados, alguns estudiosos duvidaram '
                                                  'até das sete cartas por causa das interpolações nas '
                                                  'versões longas. O estudo dos manuscritos resolveu a '
                                                  'maior parte dessa dúvida em favor da recensão '
                                                  'média.'}],
                         'question': 'As sete cartas são autênticas, e o que fazer com versões mais '
                                     'longas e cartas adicionais que circularam depois?',
                         'title': 'Autenticidade e versões das cartas'}],
     'decision': {'not_decided': 'Inácio não definiu um sistema universal de governo com primazia '
                                 'romana detalhada, nem resolveu todas as questões sobre a ceia com '
                                 'linguagem teológica posterior. Ele também não deixou um relato '
                                 'próprio da execução; o que sabemos do fim da viagem vem de tradições '
                                 'e relatos posteriores.',
                  'paragraphs': ['A decisão mais marcante nas cartas não foi tomada por um concílio, '
                                 'mas pelo próprio Inácio: ele decidiu não aceitar uma intervenção que '
                                 'o livrasse da execução e pediu explicitamente que Roma não tentasse '
                                 'salvá-lo. Ele também decidiu usar a viagem como ocasião pastoral, '
                                 'escrevendo às igrejas do caminho para reforçar unidade, fidelidade '
                                 'ao bispo e rejeição de ensinos que negavam a encarnação.',
                                 'Essa postura virou referência para a espiritualidade do martírio nos '
                                 'séculos seguintes. Ao mesmo tempo, a igreja posterior precisou '
                                 'discernir: nem toda busca voluntária da morte é fidelidade. Autores '
                                 'posteriores, como Clemente de Alexandria e a própria prática '
                                 'pastoral, passaram a distinguir martírio aceito com coragem de '
                                 'provocação imprudente às autoridades.'],
                  'title': 'A decisão de Inácio: não fugir do martírio'},
     'first_layer': {'key_point': 'Para Inácio, unidade não era ideia abstrata: ela se via na '
                                  'assembleia reunida com seu bispo, confessando Jesus vindo em carne '
                                  'e participando de uma só ceia.',
                     'paragraphs': ['Inácio, bispo de Antioquia, foi preso e levado sob escolta '
                                    'militar para Roma, onde seria executado, provavelmente lançado às '
                                    'feras, por volta de 107 a 110 d.C., no tempo do imperador '
                                    'Trajano. No caminho, ele escreveu sete cartas que sobreviveram: '
                                    'às igrejas de Éfeso, Magnésia, Trales, Roma, Filadélfia e '
                                    'Esmirna, e a Policarpo, bispo de Esmirna. São textos curtos, '
                                    'intensos e escritos por alguém que sabia que ia morrer.',
                                    'Nas cartas, Inácio insiste na unidade em torno do bispo, dos '
                                    'presbíteros e dos diáconos, e adverte contra dois desvios: os que '
                                    'negavam que Jesus veio verdadeiramente em carne, os chamados '
                                    'docetas, e os que queriam impor práticas judaicas aos cristãos '
                                    'gentios. Para ele, separar-se da assembleia e da ceia comum era '
                                    'separar-se da unidade. Na carta aos Romanos, ele pede algo '
                                    'surpreendente: que os cristãos de Roma não tentem impedir sua '
                                    'execução, pois ele queria ser, nas imagens que usa, trigo de Deus '
                                    'moído pelos dentes das feras.',
                                    'Inácio é uma das vozes mais antigas e mais fortes sobre o '
                                    'episcopado como centro visível de unidade local. Justamente por '
                                    'isso, suas cartas são amadas, citadas e debatidas até hoje por '
                                    'católicos, ortodoxos e evangélicos.'],
                     'reflection': 'Inácio não buscava a morte por vaidade; ele temia que um resgate '
                                   'bem-intencionado o separasse do testemunho que acreditava dever '
                                   'dar. A pergunta que ele deixa é dura: o que vale mais, preservar a '
                                   'própria vida a qualquer custo ou permanecer fiel até o fim?',
                     'title': 'Cartas de um prisioneiro que não quis ser resgatado'},
     'headline': 'A caminho da morte em Roma, Inácio escreve cartas que moldariam a ideia de bispo, '
                 'unidade e ceia',
     'open_questions': [{'summary': 'As cartas não reproduzem o processo. Provavelmente foi condenado '
                                    'como cristão que se recusava a sacrificar aos deuses ou ao '
                                    'imperador, mas os detalhes jurídicos não sobreviveram.',
                         'title': 'Qual foi exatamente a acusação contra ele?'},
                        {'summary': 'É o que ele espera e o que a tradição registra. Não temos um '
                                    'relato contemporâneo independente da execução; os Atos do '
                                    'martírio de Inácio são textos posteriores e lendários em vários '
                                    'detalhes.',
                         'title': 'Ele foi mesmo lançado às feras em Roma?'},
                        {'summary': 'Inácio pede orações pela igreja da Síria, que ficaria sem pastor. '
                                    'Listas posteriores de bispos de Antioquia existem, mas os '
                                    'detalhes imediatos da sucessão são incertos.',
                         'title': 'Quem o sucedeu em Antioquia?'}],
     'primary_sources': [{'author': 'Inácio de Antioquia',
                          'locator': 'Capítulos 4-6',
                          'summary': 'Inácio pede aos romanos que não impeçam seu martírio, usa a '
                                     'imagem do trigo moído pelas feras para se tornar pão puro de '
                                     'Cristo e afirma preferir morrer em Cristo a reinar sobre os '
                                     'confins da terra.',
                          'what_it_shows': 'Revela a teologia do martírio como testemunho e imitação '
                                           'de Cristo, não como busca de glória pessoal.',
                          'work': 'Carta aos Romanos'},
                         {'author': 'Inácio de Antioquia',
                          'locator': 'Capítulos 6-8',
                          'summary': 'Adverte contra os que negam a carne e o sofrimento real de '
                                     'Cristo e se afastam da ceia, e manda seguir o bispo como Cristo '
                                     'segue o Pai, considerando válida a ceia celebrada sob o bispo ou '
                                     'quem ele designar.',
                          'what_it_shows': 'Liga cristologia, ceia e unidade eclesial num mesmo '
                                           'argumento.',
                          'work': 'Carta aos Esmirnenses'},
                         {'author': 'Inácio de Antioquia',
                          'locator': 'Capítulos 6-10',
                          'summary': 'Exorta a nada fazer sem o bispo e os presbíteros, a não viver '
                                     'mais segundo o judaísmo e a reunir-se na mesma fé, apresentando '
                                     'Cristo como centro da unidade.',
                          'what_it_shows': 'Mostra os dois adversários principais de Inácio: docetismo '
                                           'e judaização.',
                          'work': 'Carta aos Magnésios'},
                         {'author': 'Policarpo de Esmirna',
                          'locator': 'Capítulo 13',
                          'summary': 'Policarpo diz ter enviado aos filipenses, a pedido deles, as '
                                     'cartas de Inácio que tinha consigo, e pede notícias de Inácio e '
                                     'de seus companheiros.',
                          'what_it_shows': 'É evidência contemporânea de que as cartas circulavam e '
                                           'eram colecionadas logo depois de escritas.',
                          'work': 'Carta aos Filipenses'}],
     'sources_note': 'Fontes primárias: as sete cartas de Inácio na recensão média, trechos citados; '
                     'Policarpo, Aos Filipenses 13; Eusébio, História Eclesiástica 3.36. Data de cerca '
                     'de 107-110 d.C. é estimativa ligada ao reinado de Trajano. Relatos posteriores '
                     'do martírio não são tratados aqui como fonte contemporânea.',
     'traditions': [{'label': 'Leitura da maioria — católica romana',
                     'reading': 'Vê em Inácio um mártir e testemunha antigo do episcopado, da '
                                'eucaristia como carne de Cristo e da unidade visível da igreja. É '
                                'venerado como santo, com memória litúrgica própria.'},
                    {'label': 'Ortodoxa oriental',
                     'reading': 'Também o venera como santo e mártir e lê suas cartas como defesa da '
                                'encarnação real, da ceia e do bispo como centro de unidade da igreja '
                                'local, em comunhão com as demais igrejas.'},
                    {'label': 'Evangélica e protestante',
                     'reading': 'Valoriza seu testemunho de coragem e sua defesa de Jesus vindo em '
                                'carne, mas muitas igrejas leem o modelo episcopal dele como '
                                'desenvolvimento histórico respeitável, não como mandamento bíblico '
                                'obrigatório para todas as igrejas. A linguagem forte sobre a ceia é '
                                'interpretada de formas variadas.'}]},
    'pliny-trajan-christians': {'debated_topics': [{'note': 'As duas leituras concordam no resultado prático para o acusado que '
                                 'confessava e não sacrificava: risco real de morte, mesmo sem crime '
                                 'comum provado.',
                         'positions': [{'label': 'O nome bastava na prática',
                                        'source_ref': 'Plínio, Cartas 10.96.2-3; Trajano a Plínio, '
                                                      'Cartas 10.97',
                                        'stance': 'Na prática de Plínio, confessar o nome e persistir '
                                                  'depois de advertido levava à execução. A resposta '
                                                  'de Trajano mantém a punição de quem é denunciado e '
                                                  'condenado, sem exigir outro crime.'},
                                       {'label': 'Crime era a desobediência e a superstição ilícita',
                                        'source_ref': 'Plínio, Cartas 10.96.3 e 10.96.7-8; comparação '
                                                      'com processos de mártires dos séculos II e III',
                                        'stance': 'Outros historiadores destacam que Roma punia a '
                                                  'recusa ao sacrifício, a associação não autorizada e '
                                                  'a contumácia diante do magistrado. O cristianismo '
                                                  'funcionava como superstição ilícita, mas o gatilho '
                                                  'jurídico era a desobediência pública.'}],
                         'question': 'Ser cristão já era, por si só, crime punível no Império Romano, '
                                     'ou era preciso provar um delito associado?',
                         'title': 'O nome ou os crimes?'},
                        {'note': 'Mesmo com cautela, o hino a Cristo como a um deus, dito por um '
                                 'governador pagão sem intenção de elogiar, é um dado histórico de '
                                 'peso.',
                         'positions': [{'label': 'Fonte externa valiosa',
                                        'source_ref': 'Plínio, Cartas 10.96.7',
                                        'stance': 'É um dos relatos não cristãos mais antigos sobre '
                                                  'culto cristão: reunião ao amanhecer, hino a Cristo '
                                                  'como a um deus, compromisso moral e refeição comum. '
                                                  'Confirma, de fora, elementos que as fontes cristãs '
                                                  'também descrevem.'},
                                       {'label': 'Fonte que exige cautela',
                                        'source_ref': 'Plínio, Cartas 10.96.6-8',
                                        'stance': 'Plínio ouviu sobretudo ex-cristãos e pessoas sob '
                                                  'pressão, inclusive tortura. Ele pode ter '
                                                  'simplificado práticas, confundido refeição e ceia e '
                                                  'registrado o que os interrogados acharam seguro '
                                                  'dizer.'}],
                         'question': 'A descrição de Plínio é um retrato confiável do culto cristão ou '
                                     'um relatório distorcido por interrogatórios e medo?',
                         'title': 'Quanto a carta de Plínio revela sobre a vida cristã?'}],
     'decision': {'not_decided': 'Trajano não legalizou o cristianismo, não reconheceu a igreja como '
                                 'associação lícita e não resolveu a questão de fundo: um cristão '
                                 'podia ser cidadão leal sem participar do culto oficial? Essa tensão '
                                 'só mudaria com o Édito de Milão, em 313 d.C.',
                  'paragraphs': ['Trajano decidiu não criar uma caça oficial aos cristãos nem aceitar '
                                 'listas anônimas de acusação, o que limitou abusos e deu alguma '
                                 'previsibilidade jurídica. Mas manteve o ponto decisivo: denunciado '
                                 'formalmente, o cristão que confessasse e não sacrificasse seria '
                                 'punido. Na prática, a segurança de uma comunidade dependia de '
                                 'ninguém denunciá-la e de governadores locais não quererem um caso '
                                 'exemplar.',
                                 'Essa fórmula foi citada e aplicada, com altos e baixos, por cerca de '
                                 'um século e meio. Ela explica um padrão estranho da perseguição '
                                 'antiga: longos períodos de tolerância prática interrompidos por '
                                 'processos locais, denúncias de vizinhos, pressão popular e mártires '
                                 'que se recusavam a fazer um gesto pequeno de sacrifício que, para '
                                 'Roma, era prova de lealdade e, para eles, era negação de Cristo.'],
                  'title': 'A decisão de Trajano e seu efeito de longo prazo'},
     'first_layer': {'key_point': 'Para Roma, o problema jurídico não era um crime comum comprovado, '
                                  'mas a recusa pública de sacrificar e a lealdade a Cristo acima do '
                                  'culto oficial.',
                     'paragraphs': ['Por volta de 112 d.C., Plínio, o Jovem, governador da província '
                                    'da Bitínia e Ponto, escreveu ao imperador Trajano pedindo '
                                    'orientação. Ele nunca tinha participado de julgamentos de '
                                    'cristãos e não sabia se devia punir o simples nome de cristão ou '
                                    'apenas crimes ligados a esse nome, nem se a idade fazia '
                                    'diferença, nem se quem se arrependesse devia ser perdoado. Plínio '
                                    'conta que interrogava os acusados, ameaçava com pena capital e '
                                    'executava os que persistiam, pois, mesmo sem crime comprovado, a '
                                    'obstinação inflexível merecia punição aos olhos de um magistrado '
                                    'romano.',
                                    'Plínio também investigou o que os cristãos faziam. Segundo os '
                                    'depoimentos que ele recolheu, inclusive sob tortura de duas '
                                    'escravas chamadas diaconisas, eles se reuniam antes do amanhecer, '
                                    'cantavam um hino a Cristo como a um deus, faziam um juramento de '
                                    'não roubar, não adulterar, não faltar à palavra e não negar '
                                    'depósito, e depois se reuniam para uma refeição comum e inocente. '
                                    'Ele não encontrou os crimes monstruosos que o boato popular '
                                    'atribuía aos cristãos.',
                                    'Trajano respondeu com uma regra breve que marcaria a política '
                                    'romana por muito tempo: os cristãos não devem ser procurados; se '
                                    'forem denunciados e condenados, devem ser punidos; quem negar ser '
                                    'cristão e provar isso sacrificando aos deuses deve ser perdoado; '
                                    'e denúncias anônimas não devem ser aceitas, pois isso seria mau '
                                    'exemplo e indigno da época. Era uma proteção parcial e, ao mesmo '
                                    'tempo, uma condenação potencial para quem confessasse o nome.'],
                     'reflection': 'Plínio não achou crime, mas executou mesmo assim quem não recuava. '
                                   'Isso mostra como uma fé pode ser considerada perigosa não pelo mal '
                                   'que faz, mas pela lealdade que não entrega a outro senhor.',
                     'title': 'Não procurar, não aceitar denúncia anônima, punir a obstinação'},
     'headline': 'Um governador romano pergunta ao imperador o que fazer com os cristãos — e a '
                 'resposta vira regra por séculos',
     'open_questions': [{'summary': 'Plínio fala de muitos de todas as idades, classes e sexos, e de '
                                    'templos esvaziados. São impressões de um governador alarmado, não '
                                    'um censo; não dá para transformar isso em número exato.',
                         'title': 'Quantos cristãos havia na Bitínia?'},
                        {'summary': 'Plínio fala de comida comum e inocente depois da reunião da '
                                    'manhã. Pode ter relação com a ceia ou com uma refeição '
                                    'comunitária separada; ex-cristãos interrogados tinham motivo para '
                                    'minimizar qualquer aspecto suspeito.',
                         'title': 'A refeição descrita era a Ceia do Senhor?'},
                        {'summary': 'Plínio suspendeu investigações à espera da resposta. Não sabemos '
                                    'o destino individual dos acusados mencionados, nem quantos '
                                    'abandonaram a fé diante do teste do sacrifício.',
                         'title': 'O que aconteceu com os casos pendentes?'}],
     'primary_sources': [{'author': 'Plínio, o Jovem',
                          'locator': 'Livro 10, carta 96',
                          'summary': 'Plínio relata a Trajano seus interrogatórios, a execução dos que '
                                     'persistiam, o teste do sacrifício diante da imagem do imperador, '
                                     'os depoimentos sobre reuniões e refeições e a tortura de duas '
                                     'diaconisas, sem encontrar crimes além de uma superstição que ele '
                                     'considera depravada e excessiva.',
                          'what_it_shows': 'É a fonte principal sobre como um magistrado romano lidava '
                                           'com acusações contra cristãos no início do século II.',
                          'work': 'Cartas'},
                         {'author': 'Imperador Trajano',
                          'locator': 'Livro 10, carta 97',
                          'summary': 'Trajano aprova o procedimento de Plínio, manda não procurar '
                                     'cristãos, punir os denunciados e condenados, perdoar quem negar '
                                     'e sacrificar, e rejeitar denúncias anônimas.',
                          'what_it_shows': 'Estabelece a linha oficial romana que vigoraria, com '
                                           'variações, até o século III.',
                          'work': 'Resposta a Plínio, nas Cartas de Plínio'},
                         {'author': 'Tácito',
                          'locator': 'Livro 15, capítulo 44',
                          'summary': 'Tácito relata que Nero culpou os cristãos pelo incêndio de Roma '
                                     'em 64 d.C. e os submeteu a mortes cruéis, chamando o '
                                     'cristianismo de superstição perniciosa originada na Judeia e '
                                     'ligada a Cristo, executado sob Pôncio Pilatos.',
                          'what_it_shows': 'Mostra o precedente de violência estatal e o preconceito '
                                           'romano anterior a Plínio.',
                          'work': 'Anais'},
                         {'author': 'Suetônio',
                          'locator': 'Nero, capítulo 16',
                          'summary': 'Suetônio menciona, entre medidas de Nero, punições contra '
                                     'cristãos, descritos como seguidores de uma superstição nova e '
                                     'maléfica.',
                          'what_it_shows': 'Confirma, por outra fonte pagã, que os cristãos já eram '
                                           'alvo de repressão no século I.',
                          'work': 'Vida dos Doze Césares, Nero'}],
     'sources_note': 'Fontes primárias: Plínio, Cartas 10.96-97; Tácito, Anais 15.44; Suetônio, Nero '
                     '16. As paráfrases seguem esses trechos. A data de cerca de 112 d.C. corresponde '
                     'ao governo de Plínio na Bitínia e Ponto sob Trajano.',
     'traditions': [{'label': 'Leitura da maioria — católica romana e ortodoxa oriental',
                     'reading': 'Leem o episódio como parte da era dos mártires e da tensão entre '
                                'lealdade a Cristo e culto ao imperador. As diaconisas mencionadas por '
                                'Plínio são lembradas também na história do ministério feminino '
                                'antigo, com interpretações variadas sobre sua função exata.'},
                    {'label': 'Evangélica e protestante',
                     'reading': 'Destacam o testemunho externo de que cristãos cantavam a Cristo como '
                                'a um deus e se comprometiam moralmente, e a lição de que confessar o '
                                'nome de Cristo podia custar a vida mesmo sem crime comum.'},
                    {'label': 'Leitura acadêmica histórica',
                     'reading': 'Trata as cartas 10.96 e 10.97 como documento-chave de direito e '
                                'religião no Império, debatendo se o delito era o nome, a '
                                'desobediência ou a associação ilícita, sem negar a violência real do '
                                'processo.'}]},
    'marcion-controversy': {'debated_topics': [{'note': 'As duas coisas podem ser verdadeiras: já havia escritos recebidos, e '
                                 'Marcion tornou urgente explicitar critérios e limites.',
                         'positions': [{'label': 'Marcion como catalisador',
                                        'source_ref': 'Irineu, Contra as Heresias 3.11.7-9; '
                                                      'Tertuliano, Contra Marcion 4.2-5',
                                        'stance': 'Ao apresentar uma coleção fechada e editada, '
                                                  'Marcion acelerou a necessidade de dizer quais '
                                                  'evangelhos e cartas eram recebidos e com que texto. '
                                                  'A defesa dos quatro evangelhos em Irineu é parte '
                                                  'dessa resposta.'},
                                       {'label': 'Processo mais amplo e gradual',
                                        'source_ref': 'Justino Mártir, Primeira Apologia 67, sobre a '
                                                      'leitura dos evangelhos e profetas; Eusébio, '
                                                      'História Eclesiástica 3.25',
                                        'stance': 'O uso de evangelhos e cartas apostólicas já era '
                                                  'amplo antes de Marcion, e o cânon se formou por uso '
                                                  'litúrgico, antiguidade e apostolicidade ao longo de '
                                                  'séculos, não apenas como reação a um homem.'}],
                         'question': 'A lista fechada de Marcion forçou a igreja a definir o próprio '
                                     'cânon do Novo Testamento, ou esse processo já estava em '
                                     'andamento?',
                         'title': 'Marcion foi o primeiro a montar um cânon?'},
                        {'note': 'O quadro geral, dois deuses, evangelho editado e rejeição do Antigo '
                                 'Testamento, é confirmado por várias fontes independentes. Detalhes '
                                 'finos exigem mais cautela.',
                         'positions': [{'label': 'Reconstrução possível com cautela',
                                        'source_ref': 'Tertuliano, Contra Marcion, livros 4 e 5; '
                                                      'Irineu, Contra as Heresias 1.27',
                                        'stance': 'Tertuliano cita extensamente o evangelho e o '
                                                  'apóstolo de Marcion para refutá-los, permitindo '
                                                  'reconstruir boa parte do texto e das teses. '
                                                  'Adversários nem sempre inventam; às vezes preservam '
                                                  'o que querem combater.'},
                                       {'label': 'Risco real de distorção',
                                        'source_ref': 'Justino Mártir, Primeira Apologia 26 e 58; '
                                                      'Eusébio, História Eclesiástica 4.11',
                                        'stance': 'Sem as Antíteses, não temos a voz de Marcion em '
                                                  'contexto próprio. Motivações, nuances e a '
                                                  'experiência religiosa de seus seguidores chegam '
                                                  'filtradas por quem os considerava hereges '
                                                  'perigosos.'}],
                         'question': 'As obras de Marcion se perderam. Quanto do que sabemos vem de '
                                     'adversários que podem ter caricaturado suas ideias?',
                         'title': 'Como reconstruir o ensino de Marcion sem suas obras?'}],
     'decision': {'not_decided': 'A controvérsia não fechou de uma vez a lista exata de todos os '
                                 'livros do Novo Testamento, processo que levaria séculos, nem '
                                 'resolveu todas as perguntas sobre como lei e evangelho se '
                                 'relacionam. Também não eliminou o marcionismo de imediato: '
                                 'comunidades marcionitas existiram por muito tempo, sobretudo no '
                                 'Oriente.',
                  'paragraphs': ['A decisão de fundo, tomada em Roma com a expulsão de Marcion e '
                                 'confirmada em igrejas de várias regiões, foi recusar a divisão entre '
                                 'criador e Pai. Jesus não veio salvar os humanos de Deus, mas revelar '
                                 'o mesmo Deus de Abraão, Isaque e Jacó como Pai. Com isso, o Antigo '
                                 'Testamento permaneceu como Escritura cristã, lido à luz de Cristo, e '
                                 'os evangelhos foram recebidos sem os cortes de Marcion.',
                                 'Essa decisão moldou tudo o que veio depois: o cânon com quatro '
                                 'evangelhos e cartas apostólicas, as regras de fé que começam crendo '
                                 'em Deus Pai todo-poderoso, criador do céu e da terra, e a leitura '
                                 'cristã das profecias. Também deixou uma lição permanente sobre '
                                 'edição de textos sagrados: cortar a Escritura para caber numa '
                                 'teologia é um caminho que a igreja antiga conheceu e rejeitou.'],
                  'title': 'A decisão da igreja antiga: um só Deus, os dois Testamentos'},
     'first_layer': {'key_point': 'Marcion obrigou a igreja a responder com clareza: o Deus de Abraão '
                                  'é o Pai de Jesus? A Bíblia cristã inclui o Antigo Testamento? E '
                                  'quem decide quais escritos são Escritura?',
                     'paragraphs': ['Marcion era um rico armador de Sinope, no Mar Negro, que chegou a '
                                    'Roma por volta de 140 d.C. e, depois de um conflito com a igreja '
                                    'romana, foi expulso da comunhão por volta de 144. Ele ensinava '
                                    'que o Deus criador do Antigo Testamento, justo, severo e ligado à '
                                    'lei e à matéria, não era o Pai de Jesus. O Pai seria um Deus bom, '
                                    'antes desconhecido, que enviou Jesus para libertar os humanos do '
                                    'criador. Nessa leitura, Antigo e Novo Testamento não contam uma '
                                    'só história: são de deuses diferentes.',
                                    'Para sustentar isso, Marcion montou sua própria coleção de '
                                    'escritos sagrados: uma versão editada do Evangelho de Lucas, sem '
                                    'nascimento, sem genealogia e sem trechos que ligassem Jesus às '
                                    'profecias e ao Deus de Israel, e dez cartas de Paulo, também '
                                    'editadas. Ele escreveu ainda as Antíteses, obra perdida, '
                                    'contrastando lei e evangelho, justiça e graça, criador e Pai. Sua '
                                    'igreja se espalhou rápido, com bispos, culto e mártires próprios, '
                                    'e rivalizou com as igrejas que depois seriam chamadas católicas, '
                                    'isto é, universais.',
                                    'A resposta da igreja antiga foi longa e decisiva: afirmar um só '
                                    'Deus, criador e Pai de Jesus; manter Antigo e Novo Testamento '
                                    'juntos; reconhecer quatro evangelhos, não um só editado; e '
                                    'formular resumos da fé, as regras de fé, que antecedem os credos. '
                                    'Autores como Justino, Irineu e Tertuliano escreveram contra '
                                    'Marcion, e Tertuliano dedicou a ele sua obra mais extensa, Contra '
                                    'Marcion, em cinco livros.'],
                     'reflection': 'A tentação de Marcion continua atual: ficar só com as partes da '
                                   'Bíblia que combinam com a imagem de Deus que preferimos. A '
                                   'resposta antiga foi mais difícil e mais honesta: ler a história '
                                   'inteira, com lei e graça, juízo e misericórdia, sem cortar o que '
                                   'incomoda.',
                     'title': 'Um evangelho cortado e um Deus dividido'},
     'headline': 'Marcion tenta separar Jesus do Deus do Antigo Testamento — e a igreja responde '
                 'definindo Escritura e fé',
     'open_questions': [{'summary': 'A obra se perdeu. Conhecemos seu propósito e alguns contrastes '
                                    'citados por adversários, mas não seu texto completo nem sua ordem '
                                    'de argumentos.',
                         'title': 'O que exatamente diziam as Antíteses?'},
                        {'summary': 'A maioria dos estudiosos conclui que ele editou um texto próximo '
                                    'ao Lucas canônico. Uma minoria debate se ele conheceu uma forma '
                                    'mais curta e anterior do evangelho. As citações de Tertuliano '
                                    'pesam a favor da edição deliberada.',
                         'title': 'Marcion editou Lucas ou usou uma forma anterior?'},
                        {'summary': 'Simplicidade da mensagem, rigor moral, organização e a resposta '
                                    'que ele oferecia ao sofrimento e às passagens duras do Antigo '
                                    'Testamento provavelmente ajudaram. Não temos estatísticas nem '
                                    'relatos internos suficientes para medir cada fator.',
                         'title': 'Por que sua igreja cresceu tanto?'}],
     'primary_sources': [{'author': 'Irineu de Lião',
                          'locator': 'Livro 1, capítulo 27; Livro 3, capítulo 11',
                          'summary': 'Irineu resume o ensino de Marcion sobre o Deus criador e o Pai '
                                     'de Jesus, sua mutilação de Lucas e das cartas de Paulo e sua '
                                     'rejeição dos profetas, e defende que a igreja recebeu quatro '
                                     'evangelhos, nem mais nem menos.',
                          'what_it_shows': 'Mostra a resposta teológica e canônica que se tornaria '
                                           'clássica.',
                          'work': 'Contra as Heresias'},
                         {'author': 'Tertuliano',
                          'locator': 'Livro 1, capítulos 2 e 19-21; Livros 4 e 5',
                          'summary': 'Tertuliano conta a chegada e a expulsão de Marcion em Roma e '
                                     'refuta, trecho a trecho, o evangelho e as cartas editadas por '
                                     'ele, argumentando que mesmo o texto cortado testemunha contra '
                                     'seu editor.',
                          'what_it_shows': 'É a fonte mais extensa para reconstruir a Bíblia de '
                                           'Marcion e seus argumentos.',
                          'work': 'Contra Marcion'},
                         {'author': 'Justino Mártir',
                          'locator': 'Capítulos 26 e 58',
                          'summary': 'Justino menciona Marcion do Ponto como alguém que ensinava outro '
                                     'deus maior que o criador e arrastou muitos, e diz ter escrito um '
                                     'tratado contra todas as heresias, hoje perdido.',
                          'what_it_shows': 'Um contemporâneo já via Marcion como ameaça ampla, não '
                                           'como disputa local pequena.',
                          'work': 'Primeira Apologia'},
                         {'author': 'Eusébio de Cesareia',
                          'locator': 'Livro 4, capítulo 11; Livro 5, capítulo 13',
                          'summary': 'Eusébio situa Marcion no tempo de Antonino Pio, registra sua '
                                     'expulsão e preserva notícias de escritos antimarcionitas e de '
                                     'debates posteriores com seus seguidores.',
                          'what_it_shows': 'Ajuda a datar o conflito e mostra sua duração por '
                                           'gerações.',
                          'work': 'História Eclesiástica'}],
     'sources_note': 'Fontes primárias: Irineu, Contra as Heresias 1.27 e 3.11; Tertuliano, Contra '
                     'Marcion; Justino, Primeira Apologia 26 e 58; Eusébio, História Eclesiástica 4.11 '
                     'e 5.13. As obras do próprio Marcion se perderam; o que se afirma sobre ele vem '
                     'dessas fontes, e isso é dito abertamente no texto.',
     'traditions': [{'label': 'Leitura da maioria — católica romana, ortodoxa e evangélica, em consenso amplo',
                     'reading': 'As grandes tradições cristãs concordam em rejeitar Marcion: um só '
                                'Deus, criador e Pai de Jesus, Antigo e Novo Testamento como uma só '
                                'Escritura e quatro evangelhos recebidos. Divergências posteriores '
                                'sobre cânon e interpretação não reabrem a tese marcionita.'},
                    {'label': 'Leitura acadêmica histórica',
                     'reading': 'Estuda Marcion como figura séria e influente, não como caricatura, '
                                'reconhecendo sua força intelectual e o papel dele na formação do '
                                'cânon e dos credos, sem adotar sua teologia.'},
                    {'label': 'Releituras modernas ocasionais',
                     'reading': 'De tempos em tempos, autores modernos elogiam Marcion como precursor '
                                'de uma fé só de graça ou de crítica ao Antigo Testamento. As igrejas '
                                'históricas respondem que isso repete o corte que a igreja antiga '
                                'recusou, separando Jesus de Israel e da criação.'}]},
    'polycarp-martyrdom': {'debated_topics': [{'note': 'A data exata não muda o conteúdo do relato, mas afeta como '
                                 'encaixamos Policarpo na linha do tempo. Apresentar cerca de 156, com '
                                 'ressalva, é o mais honesto.',
                         'positions': [{'label': 'Cerca de 155-156 d.C.',
                                        'source_ref': 'Martírio de Policarpo 21; Irineu, carta a '
                                                      'Florino preservada em Eusébio, História '
                                                      'Eclesiástica 5.20',
                                        'stance': 'A maioria dos estudiosos atuais prefere esta data, '
                                                  'com base em referências do relato, na cronologia de '
                                                  'Irineu e na visita de Policarpo a Roma no tempo de '
                                                  'Aniceto.'},
                                       {'label': 'Cerca de 167 d.C.',
                                        'source_ref': 'Eusébio, História Eclesiástica 4.15; Martírio '
                                                      'de Policarpo 21, apêndice cronológico',
                                        'stance': 'Uma tradição cronológica antiga, ligada a Eusébio e '
                                                  'a um apêndice do relato que menciona o procônsul '
                                                  'Quadrato, levou muitos a datar o martírio mais '
                                                  'tarde, já sob Marco Aurélio.'}],
                         'question': 'Policarpo morreu sob Antonino Pio, por volta de 155-156, ou sob '
                                     'Marco Aurélio, por volta de 167?',
                         'title': 'Data do martírio: 155-156 ou 167 d.C.?'},
                        {'note': 'Ler o relato com respeito e com crítica não são coisas opostas: ele '
                                 'é, ao mesmo tempo, documento histórico e confissão de fé de uma '
                                 'igreja enlutada.',
                         'positions': [{'label': 'Núcleo histórico com interpretação da comunidade',
                                        'source_ref': 'Martírio de Policarpo 1-3 e 15-18',
                                        'stance': 'O relato foi escrito pela igreja de Esmirna para '
                                                  'outras igrejas, com detalhes concretos de processo, '
                                                  'nomes e lugares. Os sinais extraordinários '
                                                  'expressam como a comunidade entendeu a morte de seu '
                                                  'bispo à luz da paixão de Cristo.'},
                                       {'label': 'Texto com camadas e acréscimos',
                                        'source_ref': 'Martírio de Policarpo 5-7 e 21-22, análise '
                                                      'textual',
                                        'stance': 'Estudiosos identificam possíveis interpolações '
                                                  'posteriores, inclusive trechos que aproximam demais '
                                                  'Policarpo do modelo de Cristo e o apêndice '
                                                  'cronológico. O núcleo antigo precisa ser '
                                                  'distinguido de retoques.'}],
                         'question': 'Elementos como a chama que forma uma abóbada e o perfume '
                                     'percebido pelas testemunhas são memória, interpretação teológica '
                                     'ou acréscimo posterior?',
                         'title': 'Relato histórico, moldado pela fé, ou os dois?'}],
     'decision': {'not_decided': 'A morte de Policarpo não resolveu a questão da data da Páscoa, que '
                                 'explodiria décadas depois, nem definiu regras universais sobre '
                                 'veneração de relíquias. O relato registra uma prática local de '
                                 'Esmirna que depois se espalharia e seria debatida.',
                  'paragraphs': ['Antes do martírio, Policarpo tomou uma decisão que a igreja '
                                 'lembraria por muito tempo: em Roma, ele e Aniceto não conseguiram '
                                 'convencer um ao outro sobre o dia de celebrar a Páscoa, pois cada um '
                                 'seguia a tradição recebida de seus antecessores, mas mantiveram a '
                                 'paz e a comunhão, e Aniceto o honrou na celebração. Diferença de '
                                 'prática antiga não precisava virar ruptura, lição que seria '
                                 'esquecida em debates posteriores sobre o mesmo tema.',
                                 'No estádio, a decisão foi pessoal e final: não jurar por César, não '
                                 'amaldiçoar Cristo e não fugir mais. O relato também critica um '
                                 'cristão chamado Quinto, que se apresentou voluntariamente e depois '
                                 'recuou, ensinando que a igreja não elogiava buscar o martírio por '
                                 'conta própria. Coragem, sim; provocação imprudente, não.'],
                  'title': 'Duas decisões: manter a comunhão e não negar Cristo'},
     'first_layer': {'key_point': 'Policarpo não morreu por teimosia política, mas por não trocar, no '
                                  'fim de uma vida inteira, a lealdade a Cristo por um juramento de '
                                  'conveniência.',
                     'paragraphs': ['Policarpo era bispo de Esmirna, na Ásia Menor, respeitado como '
                                    'discípulo dos apóstolos. Irineu, que o ouviu quando jovem, conta '
                                    'que Policarpo tinha sido instruído por João e por outros que '
                                    'viram o Senhor. Ele escreveu uma carta aos filipenses, viajou a '
                                    'Roma para conversar com o bispo Aniceto sobre a data da Páscoa e, '
                                    'mesmo discordando, os dois mantiveram a comunhão. Era uma ponte '
                                    'viva entre a geração apostólica e o século II.',
                                    'Durante uma perseguição em Esmirna, depois de outros cristãos '
                                    'serem mortos, a multidão pediu Policarpo. Ele se retirou para uma '
                                    'fazenda, orou, foi encontrado e levado ao estádio. O procônsul '
                                    'tentou persuadi-lo a jurar pela fortuna de César e amaldiçoar '
                                    'Cristo. Segundo o relato do Martírio de Policarpo, escrito pela '
                                    'igreja de Esmirna, ele respondeu que servia a Cristo havia '
                                    'oitenta e seis anos e que Cristo nunca lhe fizera mal; como '
                                    'poderia blasfemar contra seu Rei e Salvador? Condenado a ser '
                                    'queimado, ele orou em voz alta, foi amarrado à fogueira e, como '
                                    'as chamas não o consumiam segundo o relato, foi morto com uma '
                                    'adaga.',
                                    'A igreja de Esmirna recolheu seus ossos, que o relato chama de '
                                    'mais preciosos que pedras preciosas, e passou a celebrar o dia de '
                                    'sua morte como aniversário de seu nascimento para a vida eterna. '
                                    'O Martírio de Policarpo é um dos relatos de martírio mais antigos '
                                    'que temos e moldou a forma como cristãos contariam histórias de '
                                    'mártires por séculos.'],
                     'reflection': 'Oitenta e seis anos resumidos numa frase simples diante do '
                                   'procônsul. Fidelidade longa, construída em dias comuns, é o que '
                                   'sustenta uma resposta firme no dia da prova.',
                     'title': 'Oitenta e seis anos de serviço e uma última resposta'},
     'headline': 'Aos 86 anos, Policarpo se recusa a amaldiçoar Cristo e morre em Esmirna diante da '
                 'multidão',
     'open_questions': [{'summary': 'A frase famosa pode significar idade ou tempo de serviço a '
                                    'Cristo. Nas duas leituras, ele era um homem muito idoso e de '
                                    'longa fidelidade; o texto grego permite o debate.',
                         'title': 'Ele tinha 86 anos de idade ou 86 anos de serviço?'},
                        {'summary': 'O relato mostra pressão popular, inclusive de judeus e pagãos de '
                                    'Esmirna segundo o texto, e um procônsul que tenta persuadir antes '
                                    'de condenar. Separar fato, memória e polêmica antiga exige '
                                    'cuidado para não transformar o relato em acusação contra um povo '
                                    'inteiro.',
                         'title': 'Qual o papel exato da multidão e das autoridades locais?'},
                        {'summary': 'O relato diz que foram recolhidos e guardados em lugar '
                                    'apropriado. Tradições posteriores sobre relíquias dele não podem '
                                    'ser verificadas com a mesma segurança do relato original.',
                         'title': 'Onde foram parar os ossos de Policarpo?'}],
     'primary_sources': [{'author': 'Igreja de Esmirna',
                          'locator': 'Capítulos 8-12',
                          'summary': 'Narra a prisão, a entrada no estádio, o diálogo com o procônsul, '
                                     'a recusa de jurar por César e amaldiçoar Cristo e a confissão '
                                     'pública de Policarpo como cristão.',
                          'what_it_shows': 'É a fonte principal do episódio e um modelo antigo de '
                                           'relato de martírio.',
                          'work': 'Martírio de Policarpo'},
                         {'author': 'Igreja de Esmirna',
                          'locator': 'Capítulos 13-18',
                          'summary': 'Descreve a fogueira, a oração final de Policarpo, sua morte, a '
                                     'disputa sobre o corpo e o recolhimento dos ossos pela comunidade '
                                     'para celebrar sua memória.',
                          'what_it_shows': 'Mostra as raízes antigas da veneração dos mártires e da '
                                           'celebração do dia de sua morte.',
                          'work': 'Martírio de Policarpo'},
                         {'author': 'Policarpo de Esmirna',
                          'locator': 'Capítulos 1-3 e 13',
                          'summary': 'Policarpo exorta os filipenses à fé, à justiça e à paciência, '
                                     'cita amplamente escritos apostólicos e menciona o envio das '
                                     'cartas de Inácio.',
                          'what_it_shows': 'Revela o ensino pastoral do próprio Policarpo, não só sua '
                                           'morte.',
                          'work': 'Carta aos Filipenses'},
                         {'author': 'Irineu de Lião, preservado por Eusébio',
                          'locator': 'Eusébio, História Eclesiástica 5.20; também 4.14',
                          'summary': 'Irineu lembra ter ouvido Policarpo quando jovem, descreve suas '
                                     'conversas sobre João e os que viram o Senhor e conta a visita a '
                                     'Roma e o acordo de paz com Aniceto apesar da diferença sobre a '
                                     'Páscoa.',
                          'what_it_shows': 'Liga Policarpo diretamente à memória apostólica e mostra '
                                           'comunhão mantida mesmo com prática diferente.',
                          'work': 'Carta a Florino, em História Eclesiástica'}],
     'sources_note': 'Fontes primárias: Martírio de Policarpo, capítulos citados; Policarpo, Aos '
                     'Filipenses; Irineu preservado em Eusébio, História Eclesiástica 4.14-15 e 5.20. '
                     'A data de cerca de 156 d.C. é a estimativa majoritária atual, com alternativa '
                     'antiga em torno de 167 registrada no debate.',
     'traditions': [{'label': 'Leitura da maioria — católica romana e ortodoxa oriental',
                     'reading': 'Veneram Policarpo como santo, bispo e mártir, elo com os apóstolos, e '
                                'leem o recolhimento de seus ossos e a celebração de seu dia como '
                                'raízes da veneração dos santos e das relíquias.'},
                    {'label': 'Evangélica e protestante',
                     'reading': 'Honram Policarpo como exemplo de fidelidade e coragem e valorizam sua '
                                'carta aos filipenses. Muitas igrejas evangélicas não praticam '
                                'veneração de relíquias e leem essa parte do relato como '
                                'desenvolvimento histórico, sem diminuir o testemunho do mártir.'},
                    {'label': 'Leitura acadêmica histórica',
                     'reading': 'Trata o Martírio de Policarpo como documento fundamental do gênero '
                                'martírio, com núcleo antigo e possíveis camadas posteriores, '
                                'essencial para entender perseguição local, memória cristã e culto dos '
                                'mártires.'}]},
    'justin-martyrdom': {'debated_topics': [{'note': 'Quase todos concordam que Justino é anterior a Niceia e não deve ser '
                                 'julgado como se já conhecesse o credo niceno. O debate é sobre '
                                 'quanto sua ponte com a filosofia ajudou ou confundiu.',
                         'positions': [{'label': 'Leitura tradicional católica e ortodoxa',
                                        'source_ref': 'Justino, Primeira Apologia 46; Segunda Apologia '
                                                      '10 e 13',
                                        'stance': 'Justino é um pioneiro legítimo do diálogo entre fé '
                                                  'e razão. O Logos é o próprio Cristo, e reconhecer '
                                                  'verdade parcial fora da igreja prepara o caminho '
                                                  'para a verdade plena nele.'},
                                       {'label': 'Leitura crítica de parte da tradição evangélica e '
                                                 'acadêmica',
                                        'source_ref': 'Justino, Diálogo com Trifão 61 e 128; Primeira '
                                                      'Apologia 13',
                                        'stance': 'A linguagem do Logos e a subordinação aparente do '
                                                  'Filho ao Pai em alguns trechos mostram uma teologia '
                                                  'ainda em formação, anterior às definições de '
                                                  'Niceia. É preciso lê-lo em seu tempo, sem projetar '
                                                  'nele fórmulas posteriores nem condená-lo por não '
                                                  'tê-las.'}],
                         'question': 'Ao falar do Logos e ver sementes da verdade em filósofos pagãos, '
                                     'Justino traduzia o evangelho para o mundo grego ou misturava '
                                     'cristianismo com filosofia estranha?',
                         'title': 'Filosofia grega: ponte ou contaminação?'},
                        {'note': 'A morte de Justino em Roma sob Marco Aurélio é bem atestada. '
                                 'Detalhes de bastidores, como o denunciante, são menos seguros.',
                         'positions': [{'label': 'Denúncia ligada a Crescente',
                                        'source_ref': 'Justino, Segunda Apologia 3; Eusébio, História '
                                                      'Eclesiástica 4.16',
                                        'stance': 'O próprio Justino temia ser denunciado por '
                                                  'Crescente, a quem acusava de atacar cristãos sem '
                                                  'conhecê-los. Tradições posteriores ligam a denúncia '
                                                  'a ele, embora sem prova documental direta.'},
                                       {'label': 'Atos com núcleo histórico e forma literária',
                                        'source_ref': 'Atos de Justino e companheiros, recensões A, B '
                                                      'e C; Eusébio, História Eclesiástica 4.16',
                                        'stance': 'Os Atos de Justino existem em recensões diferentes '
                                                  'e seguem o formato de atas de julgamento. O núcleo, '
                                                  'confissão, recusa de sacrificar e decapitação sob '
                                                  'Rústico, é considerado histórico; diálogos exatos '
                                                  'podem ter sido moldados na transmissão.'}],
                         'question': 'Justino foi denunciado pelo filósofo cínico Crescente, seu '
                                     'adversário em debates, e o relato do julgamento registra '
                                     'palavras reais?',
                         'title': 'Quem denunciou Justino, e os Atos são confiáveis?'}],
     'decision': {'not_decided': 'Justino não resolveu as questões trinitárias que Niceia enfrentaria '
                                 'mais de um século e meio depois, nem a relação final entre filosofia '
                                 'e teologia. Também não conseguiu, em vida, o julgamento justo pelo '
                                 'nome que pediu aos imperadores; isso só viria com a legalização no '
                                 'século IV.',
                  'paragraphs': ['Diante de Rústico, Justino teve a saída que Trajano tinha previsto '
                                 'meio século antes: sacrificar aos deuses e ser liberado. Ele '
                                 'recusou, confessou a fé com os companheiros e aceitou a sentença. '
                                 'Segundo os Atos, quando ameaçado de tormentos, ele respondeu que '
                                 'esperava sofrer por Cristo e ser salvo, e que ninguém em sã '
                                 'consciência troca a piedade pela impiedade. A decisão foi coletiva: '
                                 'os companheiros, interrogados, confessaram também.',
                                 'A morte de Justino não mudou a lei romana de imediato, mas selou sua '
                                 'apologia com a própria vida e deu à igreja um modelo de intelectual '
                                 'cristão mártir. Seus escritos continuaram sendo lidos, citados por '
                                 'Irineu, Eusébio e outros, e sua descrição do culto dominical se '
                                 'tornaria referência para estudar a liturgia antiga.'],
                  'title': 'A decisão de Justino: confessar e não sacrificar'},
     'first_layer': {'key_point': 'Justino uniu fé e razão pública: pediu que o cristianismo fosse '
                                  'examinado com justiça e mostrou, na prática, uma descrição aberta '
                                  'do culto cristão a quem quisesse ouvir.',
                     'paragraphs': ['Justino nasceu em Flávia Neápolis, na Palestina, buscou a verdade '
                                    'em várias escolas filosóficas e se converteu ao cristianismo, '
                                    'segundo seu relato, depois de conversar com um ancião à beira-mar '
                                    'e de ver a coragem dos cristãos diante da morte. Ele se '
                                    'estabeleceu em Roma como mestre, vestindo ainda o manto de '
                                    'filósofo, e escreveu obras de defesa da fé: a Primeira Apologia, '
                                    'dirigida ao imperador Antonino Pio, a Segunda Apologia e o '
                                    'Diálogo com Trifão, uma longa conversa com um judeu sobre Jesus '
                                    'como Messias e a leitura cristã das Escrituras.',
                                    'Nas apologias, Justino pedia algo simples e ousado: que os '
                                    'cristãos fossem julgados por crimes comprovados, não pelo nome, e '
                                    'que a razão fosse ouvida antes da condenação. Ele descreveu com '
                                    'detalhe o batismo e a reunião de domingo, com leitura dos '
                                    'evangelhos e dos profetas, exortação, orações, ceia e coleta para '
                                    'necessitados, uma das descrições mais antigas do culto cristão. '
                                    'Também desenvolveu a ideia do Logos, a Palavra de Deus, cuja '
                                    'semente de verdade ele via até em filósofos pagãos como Sócrates '
                                    'e Heráclito.',
                                    'Por volta de 165 d.C., Justino e seis companheiros foram levados '
                                    'diante de Júnio Rústico, prefeito de Roma e antigo mestre do '
                                    'imperador Marco Aurélio. Segundo os Atos de Justino, ele '
                                    'confessou ser cristão, recusou sacrificar aos deuses e foi '
                                    'condenado à flagelação e decapitação. O defensor que pedia '
                                    'julgamento justo morreu pelo mesmo nome que defendia, e por isso '
                                    'a tradição o chama Justino Mártir.'],
                     'reflection': 'Justino não escondeu a fé para parecer respeitável nem abandonou a '
                                   'razão para parecer espiritual. Ele pensou, escreveu, ensinou e, '
                                   'quando a conta chegou, permaneceu.',
                     'title': 'Da filosofia a Cristo, da apologia ao tribunal'},
     'headline': 'O filósofo que defendeu os cristãos diante do imperador é condenado em Roma por não '
                 'sacrificar',
     'open_questions': [{'summary': 'Eusébio lista vários escritos, incluindo um tratado contra todas '
                                    'as heresias e um contra Marcion, que não sobreviveram. Conhecemos '
                                    'bem as duas apologias e o Diálogo, mas não tudo o que ele '
                                    'escreveu.',
                         'title': 'Quantas obras de Justino se perderam?'},
                        {'summary': 'O Diálogo pode refletir conversas reais com judeus, talvez com o '
                                    'rabino Tarfon, mas a forma literária é de Justino. Não temos a '
                                    'versão de Trifão nem ata independente da conversa.',
                         'title': 'Trifão foi uma pessoa real?'},
                        {'summary': 'Cerca de 165 d.C. é a estimativa comum, ligada ao cargo de '
                                    'Rústico como prefeito de Roma. O ano exato não é registrado com '
                                    'segurança nas fontes antigas.',
                         'title': 'Qual a data exata da execução?'}],
     'primary_sources': [{'author': 'Justino Mártir',
                          'locator': 'Capítulos 61-67',
                          'summary': 'Justino descreve o batismo dos que creem e se arrependem, a ceia '
                                     'reservada aos batizados que vivem segundo Cristo e a reunião de '
                                     'domingo com leituras, exortação, orações, distribuição dos '
                                     'elementos e coleta para órfãos, viúvas e necessitados.',
                          'what_it_shows': 'É uma das descrições mais completas e antigas do culto '
                                           'cristão, escrita para leitores de fora.',
                          'work': 'Primeira Apologia'},
                         {'author': 'Justino Mártir',
                          'locator': 'Capítulos 4-12 e 46',
                          'summary': 'Pede que cristãos não sejam condenados pelo nome sem exame de '
                                     'crimes, afirma lealdade civil e pagamento de impostos e ensina '
                                     'que Cristo, o Logos, foi conhecido parcialmente até por '
                                     'filósofos que viveram segundo a razão.',
                          'what_it_shows': 'Mostra a estratégia apologética: justiça no tribunal e '
                                           'verdade reconhecível pela razão.',
                          'work': 'Primeira Apologia'},
                         {'author': 'Justino Mártir',
                          'locator': 'Capítulos 2-8 e 61',
                          'summary': 'Justino narra sua busca filosófica, o encontro com o ancião, sua '
                                     'conversão e depois argumenta com Trifão que Jesus é o Messias '
                                     'prometido, usando extensamente o Antigo Testamento.',
                          'what_it_shows': 'Revela como um cristão do século II lia as Escrituras de '
                                           'Israel e debatia com um interlocutor judeu.',
                          'work': 'Diálogo com Trifão'},
                         {'author': 'Autor desconhecido',
                          'locator': 'Capítulos 2-6, recensão B',
                          'summary': 'Registra o interrogatório diante de Rústico, a confissão de '
                                     'Justino e dos companheiros, a ordem de sacrificar, a recusa e a '
                                     'sentença de flagelação e decapitação, seguida do recolhimento '
                                     'dos corpos pelos cristãos.',
                          'what_it_shows': 'É a fonte principal do julgamento e da execução, com as '
                                           'cautelas próprias de atas transmitidas pela comunidade.',
                          'work': 'Atos de Justino e companheiros'}],
     'sources_note': 'Fontes primárias: Justino, Primeira Apologia, Segunda Apologia e Diálogo com '
                     'Trifão, trechos citados; Atos de Justino e companheiros; Eusébio, História '
                     'Eclesiástica 4.16-18. Data de cerca de 165 d.C. é estimativa ligada ao prefeito '
                     'Júnio Rústico sob Marco Aurélio.',
     'traditions': [{'label': 'Leitura da maioria — católica romana e ortodoxa oriental',
                     'reading': 'Veneram Justino como santo e mártir e o leem como pioneiro da '
                                'apologética, da teologia do Logos e da descrição da eucaristia '
                                'dominical. Sua memória é celebrada no calendário litúrgico.'},
                    {'label': 'Evangélica e protestante',
                     'reading': 'Valorizam sua coragem, sua defesa pública da fé e sua descrição do '
                                'culto com leitura bíblica, oração, ceia e generosidade. Leituras '
                                'evangélicas variam sobre o Logos e sobre detalhes eucarísticos, '
                                'lendo-o como testemunha antiga, não como regra acima da Escritura.'},
                    {'label': 'Leitura acadêmica histórica',
                     'reading': 'Estuda Justino como filósofo cristão em Roma, fonte central para '
                                'culto, apologética, relações com judaísmo e filosofia e para a '
                                'formação da teologia antes de Niceia.'}]},
    'lyons-vienne-persecution': {'headline': 'Em Lião e Vienne, em 177, cristãos comuns — inclusive a escrava Blandina — '
                 'sustentaram a confissão diante da multidão, da prisão e da arena.',
     'first_layer': {'title': 'A fé de gente comum sob pressão da multidão',
                     'paragraphs': ['Em 177, nas cidades de Lião (Lugdunum) e Vienne, na Gália romana, '
                                    'cristãos foram primeiro excluídos dos espaços públicos, '
                                    'insultados e agredidos, depois presos e levados diante das '
                                    'autoridades. A carta que as próprias igrejas da região enviaram a '
                                    'irmãos da Ásia e da Frígia, preservada por Eusébio, conta que '
                                    'alguns negaram a fé sob tortura, enquanto outros confessaram até '
                                    'a morte. Entre eles estava Potino, bispo idoso de Lião, e '
                                    'Blandina, uma jovem escrava cuja firmeza impressionou até os '
                                    'relatos mais sóbrios.',
                                    'O relato não esconde a fragilidade: houve quem caísse, quem '
                                    'voltasse atrás arrependido e quem fosse fortalecido pela oração '
                                    'dos outros. Também não transforma os mártires em heróis sem medo; '
                                    'a carta fala de corpos quebrados, prisões sufocantes e da '
                                    'preocupação pastoral com os que tinham negado. A igreja ali não '
                                    'venceu por força política, mas permaneceu unida, cuidando dos '
                                    'fracos e recusando responder ao ódio com ódio.',
                                    'Depois da perseguição, Irineu — que conhecia aquela igreja e '
                                    'sucedeu Potino como bispo de Lião — tornou-se uma das vozes mais '
                                    'importantes do cristianismo do século II. A memória de Lião e '
                                    'Vienne ficou como testemunho de que a fé cristã já tinha raízes '
                                    'na Gália e de que, desde cedo, confessar Cristo podia custar a '
                                    'vida, sem que isso fosse buscado como espetáculo.'],
                     'key_point': 'A carta de Lião e Vienne mostra uma igreja perseguida que confessou '
                                  'Cristo, chorou os que caíram e cuidou pastoralmente deles, sem '
                                  'buscar o martírio como vaidade.',
                     'reflection': 'Quando a pressão vem — da multidão, do trabalho ou da família —, o '
                                   'que sustenta a confissão não é coragem solitária, mas uma '
                                   'comunidade que ora, acolhe quem tropeçou e não abandona os '
                                   'fracos.'},
     'debated_topics': [{'title': 'Quem mandou perseguir: o imperador ou a cidade?',
                         'question': 'A violência de 177 resultou de uma ordem imperial de Marco '
                                     'Aurélio ou de hostilidade local autorizada pelas autoridades da '
                                     'província?',
                         'positions': [{'label': 'Hostilidade local com aval provincial',
                                        'stance': 'A carta descreve primeiro exclusão social e '
                                                  'agressões da multidão, depois prisões e julgamento '
                                                  'pelo governador; a consulta ao imperador aparece '
                                                  'para decidir o destino dos presos, o que sugere '
                                                  'iniciativa local mais do que um edito geral contra '
                                                  'os cristãos.',
                                        'source_ref': 'Eusébio, História Eclesiástica 5.1.5-14 e '
                                                      '5.1.44-47, citando a carta das igrejas de Lião '
                                                      'e Vienne'},
                                       {'label': 'Endurecimento sob Marco Aurélio',
                                        'stance': 'Outros leem o episódio dentro de um clima mais duro '
                                                  'do reinado de Marco Aurélio, no qual acusações '
                                                  'contra cristãos encontravam ouvidos oficiais; nessa '
                                                  'leitura, mesmo sem edito universal conhecido, a '
                                                  'resposta imperial sobre os cidadãos romanos presos '
                                                  'legitimou as execuções.',
                                        'source_ref': 'Eusébio, História Eclesiástica 5.1.47 (resposta '
                                                      'imperial relatada na carta); debate moderno '
                                                      'sobre a política de Marco Aurélio'}],
                         'note': 'Não se conhece um edito de Marco Aurélio ordenando perseguição '
                                 'geral. O que a fonte primária mostra é violência local, processo '
                                 'provincial e uma decisão imperial sobre parte dos presos.'},
                        {'title': 'Quantos detalhes do relato são memória e quantos são edificação?',
                         'question': 'A carta preservada por Eusébio é um relatório confiável dos '
                                     'fatos ou uma narrativa moldada para edificar outras igrejas?',
                         'positions': [{'label': 'Fonte contemporânea valiosa',
                                        'stance': 'A carta foi escrita pouco depois dos fatos pelas '
                                                  'igrejas atingidas, nomeia pessoas, distingue quem '
                                                  'confessou, quem negou e quem se arrependeu, e '
                                                  'admite fraquezas — sinais de memória próxima, não '
                                                  'de lenda tardia.',
                                        'source_ref': 'Eusébio, História Eclesiástica 5.1.1-3 '
                                                      '(apresentação da carta) e 5.2.1-8 (cuidado com '
                                                      'os que caíram)'},
                                       {'label': 'Narrativa pastoral seletiva',
                                        'stance': 'Mesmo contemporânea, a carta foi escrita para '
                                                  'consolar e instruir igrejas irmãs; ela seleciona '
                                                  'cenas exemplares, interpreta os sofrimentos à luz '
                                                  'das Escrituras e não é uma ata judicial completa, '
                                                  'de modo que números e falas devem ser lidos com '
                                                  'cautela.',
                                        'source_ref': 'Eusébio, História Eclesiástica 5.1.4 e 5.2 '
                                                      '(intenção e tom pastoral da carta)'}],
                         'note': 'As duas leituras não se excluem: é a fonte mais próxima que temos e, '
                                 'ao mesmo tempo, um texto pastoral, não um processo verbal neutro.'}],
     'primary_sources': [{'author': 'Igrejas de Lião e Vienne (carta preservada por Eusébio de '
                                    'Cesareia)',
                          'work': 'História Eclesiástica',
                          'locator': '5.1.1-63',
                          'summary': 'Carta às igrejas da Ásia e da Frígia narrando a exclusão social, '
                                     'as prisões, os interrogatórios, as torturas, as negações, os '
                                     'arrependimentos e as mortes, incluindo Potino e Blandina.',
                          'what_it_shows': 'É a fonte principal e mais próxima do episódio; mostra '
                                           'tanto a violência quanto a preocupação pastoral com os que '
                                           'caíram.'},
                         {'author': 'Igrejas de Lião e Vienne (carta preservada por Eusébio de '
                                    'Cesareia)',
                          'work': 'História Eclesiástica',
                          'locator': '5.2.1-8',
                          'summary': 'Continuação da correspondência: os mártires presos intercedem '
                                     'pelos que tinham negado e pedem que a igreja os receba com '
                                     'misericórdia, sem orgulho de quem permaneceu firme.',
                          'what_it_shows': 'Mostra que, já no século II, a questão dos que caíam sob '
                                           'perseguição era tratada com disciplina e misericórdia, não '
                                           'só com condenação.'},
                         {'author': 'Irineu de Lião (carta citada por Eusébio)',
                          'work': 'História Eclesiástica',
                          'locator': '5.3.1-4',
                          'summary': 'Eusébio registra que os mártires e a igreja enviaram cartas '
                                     'sobre os profetas da Frígia (o movimento montanista) e que '
                                     'Irineu, então presbítero, foi enviado a Roma com uma carta ao '
                                     'bispo Eleutério.',
                          'what_it_shows': 'Liga Lião às grandes discussões da época e mostra Irineu '
                                           'emergindo daquela comunidade perseguida.'},
                         {'author': 'Eusébio de Cesareia',
                          'work': 'História Eclesiástica',
                          'locator': '5.5.8-9',
                          'summary': 'Eusébio situa Irineu como sucessor de Potino no episcopado de '
                                     'Lião após o martírio deste.',
                          'what_it_shows': 'Confirma a continuidade da igreja de Lião depois de 177 e '
                                           'a passagem de liderança para Irineu.'}],
     'decision': {'title': 'O que ficou decidido na prática',
                  'paragraphs': ['Não houve concílio nem decreto da igreja: o que se decidiu, na '
                                 'prática, foi o modo de tratar os que tinham negado a fé sob tortura '
                                 'e depois se arrependeram. A carta dos mártires pede acolhimento '
                                 'misericordioso, recusando tanto o desprezo pelos fracos quanto a '
                                 'ideia de que sofrer desse a alguém o direito de julgar os outros.',
                                 'Também ficou uma memória fundadora para o cristianismo na Gália: '
                                 'Lião não desapareceu com a perseguição. Com Irineu, a comunidade se '
                                 'reorganizou e passou a participar das grandes conversas sobre a fé '
                                 'apostólica, a unidade da igreja e os movimentos proféticos da '
                                 'época.'],
                  'not_decided': 'Não se decidiu uma regra universal e definitiva sobre a readmissão '
                                 'dos que negam a fé sob perseguição; essa questão voltaria com força '
                                 'maior no século III, depois de Décio.'},
     'open_questions': [{'title': 'O número exato de mortos',
                         'summary': 'A carta nomeia vários mártires e fala de outros, mas não oferece '
                                    'uma contagem completa e verificável; estimativas modernas variam '
                                    'e não devem ser apresentadas como número fechado.'},
                        {'title': 'A relação com o montanismo',
                         'summary': 'As cartas enviadas a partir de Lião trataram dos profetas '
                                    'frígios, mas o conteúdo completo desse juízo não sobreviveu; '
                                    'sabe-se que houve preocupação e correspondência, não todos os '
                                    'termos da posição adotada.'},
                        {'title': 'A origem da comunidade de Lião',
                         'summary': 'A igreja já tinha bispo, presbíteros e membros de origem asiática '
                                    'em 177, mas como e quando exatamente o cristianismo chegou a Lião '
                                    'e Vienne continua reconstrução a partir de indícios.'}],
     'traditions': [{'label': 'Maioria das tradições cristãs históricas',
                     'reading': 'Lê Lião e Vienne como testemunho de fidelidade sob perseguição e de '
                                'misericórdia com os que caíram, sem transformar o martírio em busca '
                                'de glória.'},
                    {'label': 'Católica e ortodoxa',
                     'reading': 'Veneram Potino, Blandina e os companheiros como santos mártires, com '
                                'memória litúrgica própria; a devoção destaca a intercessão e o '
                                'exemplo dos mártires.'},
                    {'label': 'Evangélica brasileira contemporânea',
                     'reading': 'Costuma destacar a perseverança, a firmeza de Blandina e o cuidado '
                                'com os fracos como exemplo pastoral, sem veneração dos mártires, e lê '
                                'o episódio como encorajamento para confessar Cristo sob pressão '
                                'social.'}],
     'sources_note': 'Quase tudo o que sabemos vem da carta das igrejas de Lião e Vienne preservada '
                     'por Eusébio (História Eclesiástica 5.1-5.3), escrita pouco depois dos fatos. Não '
                     'há ata judicial romana nem edito imperial conhecido para o episódio; por isso, '
                     'causas e números devem ser afirmados com cautela.'},
    'muratorian-fragment': {'headline': 'Uma lista antiga de livros reconhecidos — o Fragmento Muratoriano — mostra o núcleo '
                 'do Novo Testamento já reconhecido, mas com fronteiras ainda em discussão.',
     'first_layer': {'title': 'Quais livros a igreja lia como Escritura?',
                     'paragraphs': ['O Fragmento Muratoriano é uma lista, em latim precário e com o '
                                    'começo perdido, dos livros que uma comunidade cristã antiga '
                                    'reconhecia como autoridade. Ela menciona Lucas e João entre os '
                                    'evangelhos (os dois primeiros, Mateus e Marcos, estavam na parte '
                                    'perdida), Atos, as cartas de Paulo, Judas, cartas de João e o '
                                    'Apocalipse. Ao mesmo tempo, discute livros que não deveriam ser '
                                    'lidos publicamente na igreja e rejeita escritos de grupos '
                                    'considerados heréticos.',
                                    'O valor do fragmento está em mostrar um processo, não um momento '
                                    'único: já havia um núcleo firme — quatro evangelhos, Atos, Paulo '
                                    '— e bordas em debate, como o Pastor de Hermas, que podia ser lido '
                                    'em particular, mas não como Escritura pública, segundo a lista. '
                                    'Também chama atenção a presença da Sabedoria de Salomão e a '
                                    'ausência, no texto que sobreviveu, de livros que hoje estão no '
                                    'Novo Testamento, como Hebreus e Tiago.',
                                    'Para o leitor de hoje, o fragmento ajuda a entender que o cânon '
                                    'não caiu pronto do céu nem foi inventado num concílio tardio: ele '
                                    'foi reconhecido ao longo do tempo, à medida que as igrejas liam, '
                                    'copiavam e distinguiam os escritos apostólicos dos demais.'],
                     'key_point': 'O Fragmento Muratoriano testemunha um núcleo já reconhecido do Novo '
                                  'Testamento e fronteiras ainda discutidas, séculos antes de listas '
                                  'fechadas e universais.',
                     'reflection': 'A igreja aprendeu a reconhecer a voz apostólica com paciência e '
                                   'discernimento; nem tudo que edifica é Escritura, e nem toda dúvida '
                                   'antiga era falta de fé.'},
     'debated_topics': [{'title': 'Data e origem: século II em Roma ou século IV no Oriente?',
                         'question': 'O fragmento é uma lista romana de cerca de 170-200, como se '
                                     'pensou por muito tempo, ou um texto oriental do século IV?',
                         'positions': [{'label': 'Século II, ambiente romano (leitura tradicional)',
                                        'stance': 'A referência ao Pastor de Hermas como escrito '
                                                  'recente, no tempo do bispo Pio de Roma, e o tom de '
                                                  'polêmica contra Marcião e outros grupos do século '
                                                  'II sustentam a datação antiga, ainda defendida por '
                                                  'muitos estudiosos.',
                                        'source_ref': 'Fragmento Muratoriano, linhas sobre o Pastor de '
                                                      "Hermas (escrito 'muito recentemente, em nossos "
                                                      "tempos', sob Pio)"},
                                       {'label': 'Século IV, ambiente oriental (revisão crítica)',
                                        'stance': 'Desde os estudos de Albert Sundberg e Geoffrey '
                                                  'Hahneman, argumenta-se que a lista combina melhor '
                                                  'com debates do século IV e com listas orientais, e '
                                                  'que a referência a Pio pode ser reconstrução '
                                                  'posterior; nessa leitura, o fragmento não prova um '
                                                  'cânon fechado no século II.',
                                        'source_ref': 'Debate moderno a partir do Fragmento '
                                                      'Muratoriano e de listas como a de Eusébio, '
                                                      'História Eclesiástica 3.25'}],
                         'note': 'A datação continua disputada entre especialistas. Em qualquer das '
                                 'hipóteses, o fragmento mostra reconhecimento de um núcleo e debate '
                                 'nas bordas; o que muda é o quanto ele prova sobre o século II '
                                 'especificamente.'},
                        {'title': 'Lista fechada ou retrato de um processo?',
                         'question': 'O fragmento representa um cânon já fechado ou uma etapa de '
                                     'reconhecimento ainda em andamento?',
                         'positions': [{'label': 'Núcleo reconhecido, bordas abertas',
                                        'stance': 'A lista afirma com segurança evangelhos, Atos e '
                                                  'Paulo, mas hesita sobre o Apocalipse de Pedro, '
                                                  'limita o Pastor de Hermas à leitura privada e não '
                                                  'menciona, no texto sobrevivente, alguns livros hoje '
                                                  'canônicos — sinal de processo, não de fechamento.',
                                        'source_ref': 'Fragmento Muratoriano, trechos sobre Apocalipse '
                                                      'de Pedro e Pastor de Hermas'},
                                       {'label': 'Cânon praticamente definido',
                                        'stance': 'Outros enfatizam que a maior parte do Novo '
                                                  'Testamento atual já está presente e que as '
                                                  'exclusões são deliberadas e argumentadas, o que '
                                                  'indicaria uma consciência de cânon bem formada na '
                                                  'comunidade da lista.',
                                        'source_ref': 'Fragmento Muratoriano, conjunto da lista e '
                                                      'rejeições nomeadas (Arsinoíto, Valentino, '
                                                      'Milcíades, Marcião)'}],
                         'note': 'Como o início do manuscrito se perdeu, ausências precisam de '
                                 'cautela: não sabemos tudo o que estava nas linhas faltantes.'}],
     'primary_sources': [{'author': 'Autor desconhecido',
                          'work': 'Fragmento Muratoriano',
                          'locator': 'linhas 1-85 (manuscrito latino, início perdido)',
                          'summary': 'Lista de livros reconhecidos e rejeitados: Lucas, João, Atos, '
                                     'cartas paulinas, Judas, cartas joaninas, Apocalipse de João e, '
                                     'com ressalva, o de Pedro; inclui a Sabedoria; limita o Pastor de '
                                     'Hermas e rejeita escritos marcionitas e gnósticos.',
                          'what_it_shows': 'É a fonte direta do evento: mostra critérios de '
                                           'apostolicidade, antiguidade e uso público na igreja.'},
                         {'author': 'Irineu de Lião',
                          'work': 'Contra as Heresias',
                          'locator': '3.11.8',
                          'summary': 'Irineu defende que os evangelhos são quatro — nem mais, nem '
                                     'menos — ligando-os à estrutura da criação e à tradição '
                                     'apostólica.',
                          'what_it_shows': 'Mostra que, no fim do século II, o evangelho quádruplo já '
                                           'era defendido como dado recebido, não como novidade.'},
                         {'author': 'Eusébio de Cesareia',
                          'work': 'História Eclesiástica',
                          'locator': '3.25.1-7',
                          'summary': 'Eusébio classifica os escritos em reconhecidos, disputados e '
                                     'rejeitados, colocando entre os disputados livros como Tiago, '
                                     'Judas, 2 Pedro e 2-3 João.',
                          'what_it_shows': 'Mostra, no século IV, que o núcleo era estável e que '
                                           'certas bordas ainda eram discutidas abertamente.'},
                         {'author': 'Atanásio de Alexandria',
                          'work': 'Carta Festal 39',
                          'locator': 'ano 367, trecho da lista dos livros',
                          'summary': 'Atanásio apresenta a lista dos 27 livros do Novo Testamento como '
                                     'os reconhecidos e distingue deles livros úteis para leitura, mas '
                                     'não canônicos.',
                          'what_it_shows': 'É a primeira lista sobrevivente idêntica ao Novo '
                                           'Testamento atual; serve de contraste para medir o quanto o '
                                           'fragmento ainda era uma etapa anterior ou paralela.'}],
     'decision': {'title': 'O que a lista decidiu — e o que não era uma decisão oficial',
                  'paragraphs': ['O fragmento não é ata de concílio nem decreto de bispo: é o registro '
                                 'de um reconhecimento. Nele, uma comunidade diz quais livros lê '
                                 'publicamente como Escritura, quais lê só em particular e quais '
                                 'rejeita. A decisão prática era litúrgica e pastoral: o que podia ser '
                                 'lido na assembleia como palavra apostólica.',
                                 'O critério que aparece é a ligação com os apóstolos e com a fé '
                                 'recebida: escritos recentes, mesmo edificantes como o Pastor de '
                                 'Hermas, não entravam no mesmo nível dos evangelhos e das cartas '
                                 'apostólicas. Esse discernimento, repetido em muitas igrejas, é o '
                                 'caminho pelo qual o cânon foi se firmando.'],
                  'not_decided': 'Não se decidiu ali um cânon universal e fechado para todas as '
                                 'igrejas; listas regionais continuaram variando por séculos, e livros '
                                 'como Hebreus e o Apocalipse tiveram recepção diferente no Oriente e '
                                 'no Ocidente.'},
     'open_questions': [{'title': 'Data, lugar e autor',
                         'summary': 'Não sabemos com certeza quem escreveu a lista, onde e quando; as '
                                    'hipóteses vão de Roma no fim do século II ao Oriente no século '
                                    'IV, e a resposta muda o peso histórico do documento.'},
                        {'title': 'O que havia no início perdido',
                         'summary': 'As primeiras linhas se perderam; presume-se que tratavam de '
                                    'Mateus e Marcos, mas não sabemos se mencionavam outros livros nem '
                                    'com que comentários.'},
                        {'title': 'Por que a Sabedoria está na lista',
                         'summary': 'A inclusão da Sabedoria de Salomão entre os livros reconhecidos '
                                    'intriga os estudiosos e pode indicar uso litúrgico local ou uma '
                                    'compreensão mais ampla de Escritura naquela comunidade.'}],
     'traditions': [{'label': 'Maioria das tradições cristãs históricas',
                     'reading': 'Reconhece no fragmento um testemunho antigo do reconhecimento gradual '
                                'do cânon, com núcleo apostólico firme e bordas discernidas ao longo '
                                'do tempo.'},
                    {'label': 'Católica e ortodoxa',
                     'reading': 'Leem o processo do cânon dentro da vida e da autoridade da igreja, '
                                'incluindo os livros deuterocanônicos do Antigo Testamento; a presença '
                                'da Sabedoria na lista é notada nesse horizonte.'},
                    {'label': 'Evangélica brasileira contemporânea',
                     'reading': 'Costuma usar o fragmento para mostrar que o Novo Testamento não foi '
                                'inventado tardiamente, enfatizando o núcleo já reconhecido no século '
                                'II, e distingue Escritura de literatura edificante, como o Pastor de '
                                'Hermas.'}],
     'sources_note': 'O fragmento sobrevive num manuscrito latino medieval (descoberto e publicado por '
                     'Ludovico Muratori no século XVIII), com o início perdido e latim de tradução '
                     'difícil. Data e origem são debatidas; por isso o conteúdo da lista é afirmado '
                     'com segurança, mas seu contexto exato, não.'},
    'severan-persecution': {'headline': 'Sob Septímio Severo, por volta de 202-203, perseguições atingiram Alexandria e '
                 'Cartago; em Cartago, Perpétua e Felicidade confessaram Cristo até a arena.',
     'first_layer': {'title': 'Perpétua, Felicidade e os catecúmenos de Cartago',
                     'paragraphs': ['No início do século III, comunidades cristãs de Alexandria, no '
                                    'Egito, e de Cartago, no norte da África, sofreram prisões e '
                                    'execuções. Em Alexandria, o pai do jovem Orígenes, Leônidas, foi '
                                    'martirizado, e o próprio Orígenes, ainda adolescente, quis '
                                    'entregar-se e foi impedido pela mãe. Em Cartago, um grupo de '
                                    'catecúmenos — cristãos em preparação para o batismo — foi preso, '
                                    'entre eles Perpétua, jovem mãe de família nobre, e Felicidade, '
                                    'escrava grávida.',
                                    'A Paixão de Perpétua e Felicidade preserva, segundo o próprio '
                                    'texto, o diário de prisão de Perpétua: a conversa com o pai que '
                                    'tentava fazê-la renunciar, a preocupação com o filho bebê, os '
                                    'sonhos e a decisão de não sacrificar. O relato mostra que a '
                                    'perseguição não atingia só líderes: atingia recém-convertidos, '
                                    'mulheres, escravos e famílias inteiras, e colocava a fé acima dos '
                                    'laços mais fortes da cultura romana, inclusive a autoridade do '
                                    'pai.',
                                    'Não foi uma perseguição uniforme em todo o império, e períodos de '
                                    'tolerância se seguiram. Mas o episódio deixou uma marca: a igreja '
                                    'africana guardou a memória de Perpétua e Felicidade como '
                                    'testemunho de que confessar Cristo era para todos, não só para '
                                    'bispos e mestres.'],
                     'key_point': 'As perseguições severanas mostram cristãos comuns — catecúmenos, '
                                  'uma jovem mãe e uma escrava — sustentando a confissão, enquanto a '
                                  'repressão variava de lugar para lugar.',
                     'reflection': 'A fé de Perpétua não era teórica: custou a aprovação do pai e a '
                                   'segurança do filho. Confessar Cristo continua pedindo, em escalas '
                                   'diferentes, colocar a verdade acima da aprovação de quem mais '
                                   'amamos.'},
     'debated_topics': [{'title': 'Houve um edito de Severo contra os cristãos?',
                         'question': 'Septímio Severo proibiu oficialmente a conversão ao cristianismo '
                                     'em 202, ou as perseguições foram ações locais sem lei geral?',
                         'positions': [{'label': 'Houve medida imperial contra conversões',
                                        'stance': 'A História Augusta afirma que Severo proibiu, sob '
                                                  'pena grave, que alguém se tornasse judeu ou '
                                                  'cristão; a concentração de casos em Alexandria e '
                                                  'Cartago por volta de 202-203 combinaria com uma '
                                                  'medida voltada a novos convertidos e catecúmenos.',
                                        'source_ref': 'História Augusta, Vida de Septímio Severo 17.1; '
                                                      'Eusébio, História Eclesiástica 6.1-2'},
                                       {'label': 'Sem edito comprovado; repressão local',
                                        'stance': 'A História Augusta é tardia e pouco confiável, e '
                                                  'nenhuma fonte cristã contemporânea cita o texto de '
                                                  'um edito; Tertuliano, escrevendo na África, fala de '
                                                  'perseguições e de autoridades locais, o que pode '
                                                  'indicar iniciativas provinciais dentro do quadro '
                                                  'jurídico já existente contra os cristãos.',
                                        'source_ref': 'Tertuliano, A Escápula 4; Paixão de Perpétua e '
                                                      'Felicidade 1-6 (processo local em Cartago)'}],
                         'note': 'O fato das perseguições em Alexandria e Cartago é bem atestado; a '
                                 'existência e o alcance de um edito imperial de 202 continuam '
                                 'debatidos.'},
                        {'title': 'O diário de Perpétua é dela mesma?',
                         'question': 'As páginas atribuídas a Perpétua são um diário autêntico de '
                                     'prisão ou uma composição posterior da comunidade?',
                         'positions': [{'label': 'Núcleo autêntico de Perpétua',
                                        'stance': 'O texto apresenta as páginas como escritas pela '
                                                  'própria mão de Perpétua, com detalhes íntimos e '
                                                  'estilo distinto do editor; muitos estudiosos '
                                                  'aceitam um núcleo autêntico, depois emoldurado pela '
                                                  'comunidade.',
                                        'source_ref': 'Paixão de Perpétua e Felicidade 2 e 3-10 '
                                                      '(apresentação e diário)'},
                                       {'label': 'Composição editada com intenção teológica',
                                        'stance': 'Outros sublinham a moldura editorial, os sonhos com '
                                                  'forte simbolismo e a ligação com círculos que '
                                                  'valorizavam profecia e novas revelações; mesmo com '
                                                  'núcleo real, o texto que temos é literatura de '
                                                  'martírio trabalhada para edificar.',
                                        'source_ref': 'Paixão de Perpétua e Felicidade 1 e 11-21 '
                                                      '(prólogo, visão de Saturo e desfecho '
                                                      'editorial)'}],
                         'note': 'Autenticidade total e invenção total são extremos pouco defendidos; '
                                 'o debate é sobre quanto é diário, quanto é edição comunitária.'}],
     'primary_sources': [{'author': 'Perpétua e editor anônimo (atribuição do próprio texto)',
                          'work': 'Paixão de Perpétua e Felicidade',
                          'locator': '1-21, esp. 3-10 (diário) e 18-21 (arena)',
                          'summary': 'Relato da prisão, do julgamento e da execução dos catecúmenos de '
                                     'Cartago em 203, com o diário de Perpétua, a visão de Saturo e a '
                                     'morte de Felicidade, Perpétua e companheiros.',
                          'what_it_shows': 'É a fonte mais viva do episódio africano e um dos textos '
                                           'cristãos mais antigos escritos a partir da experiência de '
                                           'uma mulher.'},
                         {'author': 'Eusébio de Cesareia',
                          'work': 'História Eclesiástica',
                          'locator': '6.1.1-6.2.14',
                          'summary': 'Eusébio situa uma perseguição sob Severo, com mártires em '
                                     'Alexandria, a morte de Leônidas, pai de Orígenes, e o desejo do '
                                     'jovem Orígenes de se entregar.',
                          'what_it_shows': 'Atesta o episódio egípcio e liga a perseguição à formação '
                                           'de Orígenes.'},
                         {'author': 'Tertuliano',
                          'work': 'A Escápula (Ad Scapulam)',
                          'locator': '4',
                          'summary': 'Carta ao governador da África protestando contra perseguições e '
                                     'lembrando casos em que autoridades agiram contra cristãos; '
                                     'Tertuliano argumenta que a fé não deve ser forçada.',
                          'what_it_shows': 'Mostra, de dentro da África romana, como a repressão '
                                           'dependia muito de governadores e de pressão local.'},
                         {'author': 'Autor da História Augusta (atribuída a Élio Esparciano)',
                          'work': 'Vida de Septímio Severo',
                          'locator': '17.1',
                          'summary': 'Afirma que Severo proibiu conversões ao judaísmo e ao '
                                     'cristianismo sob pena grave durante sua passagem pelo Oriente.',
                          'what_it_shows': 'É a única fonte que fala de proibição imperial de '
                                           'conversões; por ser tardia e de confiabilidade discutida, '
                                           'deve ser usada com cautela.'}],
     'decision': {'title': 'O que ficou decidido na prática',
                  'paragraphs': ['Não houve decisão conciliar da igreja nem, que se possa provar, uma '
                                 'lei imperial duradoura e uniforme. Na prática, ficou claro que '
                                 'catecúmenos e novos convertidos eram especialmente vulneráveis, e '
                                 'que a preparação para o batismo passou a incluir, de forma muito '
                                 'concreta, a possibilidade de confessar a fé diante de um juiz.',
                                 'Também se firmou uma memória: Cartago guardou Perpétua e Felicidade '
                                 'como mártires exemplares, e Alexandria guardou Leônidas. Essas '
                                 'memórias formaram gerações seguintes, inclusive quando perseguições '
                                 'maiores vieram, meio século depois.'],
                  'not_decided': 'Não se decidiu o estatuto jurídico definitivo dos cristãos no '
                                 'império, que continuou oscilando entre tolerância prática e '
                                 'repressão local até meados do século III.'},
     'open_questions': [{'title': 'O alcance geográfico real',
                         'summary': 'Alexandria e Cartago são bem documentadas; quanto a repressão '
                                    'atingiu outras províncias nos mesmos anos é incerto, e não se '
                                    'deve falar de perseguição uniforme em todo o império.'},
                        {'title': 'A ligação com o montanismo',
                         'summary': 'O prólogo da Paixão valoriza visões e profecia, o que aproxima o '
                                    'texto de sensibilidades montanistas, mas se Perpétua e seu grupo '
                                    'eram montanistas é debatido e não deve ser afirmado sem '
                                    'ressalva.'},
                        {'title': 'A data exata da execução em Cartago',
                         'summary': 'A tradição situa a morte de Perpétua e Felicidade em 7 de março '
                                    'de 203; a data é plausível e antiga, mas depende de reconstrução '
                                    'a partir do texto e de calendários posteriores.'}],
     'traditions': [{'label': 'Maioria das tradições cristãs históricas',
                     'reading': 'Lê Perpétua e Felicidade como testemunho de fidelidade de cristãos '
                                'comuns e de que a confissão de Cristo não depende de posição social.'},
                    {'label': 'Católica e ortodoxa',
                     'reading': 'Veneram Perpétua e Felicidade como santas mártires, com festa '
                                'própria; Perpétua é nomeada inclusive no cânon romano da missa.'},
                    {'label': 'Evangélica brasileira contemporânea',
                     'reading': 'Destaca a firmeza diante da pressão familiar e a fé de catecúmenos '
                                'recém-convertidos como exemplo de perseverança, sem veneração das '
                                'mártires.'}],
     'sources_note': 'As fontes principais são a Paixão de Perpétua e Felicidade, Eusébio (História '
                     'Eclesiástica 6.1-2) e Tertuliano. A afirmação de um edito de Severo contra '
                     'conversões vem só da História Augusta, fonte tardia e discutida; por isso ela é '
                     'apresentada como hipótese, não como fato fechado.'},
    'origen-caesarea': {'headline': 'Expulso do ensino em Alexandria, Orígenes recomeçou em Cesareia da Palestina, onde '
                 'sua escola e sua biblioteca formaram gerações de leitores da Bíblia.',
     'first_layer': {'title': 'Uma escola para ler a Bíblia com profundidade',
                     'paragraphs': ['Orígenes (cerca de 185-254) foi o maior estudioso cristão de sua '
                                    'época. Em Alexandria, ensinou catecúmenos e escreveu comentários, '
                                    'tratados e a Hexapla, uma obra monumental que colocava lado a '
                                    'lado o texto hebraico do Antigo Testamento e várias traduções '
                                    'gregas, para comparar palavra por palavra. Depois de um conflito '
                                    'com Demétrio, bispo de Alexandria — ligado à sua ordenação como '
                                    'presbítero em Cesareia sem autorização do bispo de origem —, '
                                    'Orígenes deixou Alexandria por volta de 231-232 e se estabeleceu '
                                    'em Cesareia da Palestina.',
                                    'Em Cesareia, ele abriu uma escola que atraía alunos de longe. '
                                    'Gregório, depois chamado Taumaturgo, contou que o currículo '
                                    'começava por lógica, física, geometria e filosofia, sempre com '
                                    'liberdade para perguntar, e só então chegava ao estudo profundo '
                                    'das Escrituras. A biblioteca reunida ali, com copistas e '
                                    'taquígrafos pagos por seu patrono Ambrósio, fez de Cesareia um '
                                    'centro de estudo bíblico que duraria séculos e alimentaria o '
                                    'trabalho de Eusébio.',
                                    'Orígenes também pagou preço pela fé: preso e torturado na '
                                    'perseguição de Décio, morreu pouco depois, por volta de 254, em '
                                    'consequência dos maus-tratos. Sua obra foi imensa e influente, '
                                    'mas também controversa: séculos depois, algumas ideias atribuídas '
                                    'a ele foram condenadas, e grande parte de seus escritos se '
                                    'perdeu. Lido com discernimento, ele continua um exemplo de amor '
                                    'ao estudo da Escritura unido a vida de oração e coragem.'],
                     'key_point': 'Em Cesareia, Orígenes uniu estudo rigoroso da Bíblia, formação '
                                  'ampla e vida de oração, criando uma escola e uma biblioteca que '
                                  'marcaram a igreja por séculos.',
                     'reflection': 'Estudar a Bíblia com profundidade não é frieza acadêmica: em '
                                   'Orígenes, o estudo nascia da oração e terminava em coragem. '
                                   'Perguntar bem também é uma forma de reverência.'},
     'debated_topics': [{'title': 'Por que Orígenes saiu de Alexandria?',
                         'question': 'A saída foi principalmente um conflito de autoridade com o bispo '
                                     'Demétrio ou também uma disputa sobre o ensino de Orígenes?',
                         'positions': [{'label': 'Conflito de autoridade e ordenação',
                                        'stance': 'Eusébio e Jerônimo ligam a crise à ordenação de '
                                                  'Orígenes como presbítero em Cesareia, sem '
                                                  'consentimento de Demétrio, e a cartas e sínodos que '
                                                  'o depuseram do ensino em Alexandria; seria, antes '
                                                  'de tudo, uma questão de jurisdição e disciplina.',
                                        'source_ref': 'Eusébio, História Eclesiástica 6.23.3-4 e 6.26; '
                                                      'Jerônimo, Sobre os Homens Ilustres 54'},
                                       {'label': 'Também tensão sobre doutrina e prestígio',
                                        'stance': 'Outros observam que a fama de Orígenes, suas '
                                                  'especulações teológicas e sua escola atraíam alunos '
                                                  'e autoridades, criando tensão com o bispo; a '
                                                  'ordenação teria sido o estopim de um conflito mais '
                                                  'amplo sobre quem ensinava em nome da igreja.',
                                        'source_ref': 'Eusébio, História Eclesiástica 6.19.16-19 '
                                                      '(cartas e defesas ligadas ao caso)'}],
                         'note': 'As fontes antigas já divergem nos detalhes e nos juízos sobre '
                                 'Demétrio; o fato da ruptura e da mudança para Cesareia é seguro, os '
                                 'motivos completos não.'},
                        {'title': 'Orígenes: mestre da igreja ou fonte de erros?',
                         'question': 'Como avaliar um autor cuja obra formou a exegese cristã, mas '
                                     'cujas ideias foram depois condenadas em parte?',
                         'positions': [{'label': 'Mestre a ser lido com gratidão e discernimento',
                                        'stance': 'Gregório Taumaturgo, Atanásio e os capadócios '
                                                  'aprenderam com Orígenes; sua defesa da fé contra '
                                                  'Celso, seu trabalho textual e sua leitura '
                                                  'espiritual da Escritura são patrimônio da igreja, '
                                                  'mesmo onde ele especulou além do que depois se '
                                                  'aceitou.',
                                        'source_ref': 'Gregório Taumaturgo, Discurso de Agradecimento '
                                                      'a Orígenes 6-15; Orígenes, Contra Celso, '
                                                      'prefácio'},
                                       {'label': 'Especulações que precisaram de correção',
                                        'stance': 'Ideias associadas a Orígenes — como a preexistência '
                                                  'das almas e a restauração final de todos — foram '
                                                  'rejeitadas por grande parte da tradição e '
                                                  'condenadas no século VI; nessa leitura, lê-lo exige '
                                                  'separar o exegeta e apologista do especulador.',
                                        'source_ref': 'Orígenes, Dos Princípios, prefácio e livros 1-2 '
                                                      '(hipóteses apresentadas como investigação); '
                                                      'condenações posteriores registradas nas atas do '
                                                      'século VI'}],
                         'note': 'Boa parte da obra se perdeu ou sobreviveu em tradução latina de '
                                 'Rufino, que admitia suavizar trechos; por isso, atribuir a Orígenes '
                                 "cada frase posterior do 'origenismo' é historicamente injusto e "
                                 'impreciso.'}],
     'primary_sources': [{'author': 'Eusébio de Cesareia',
                          'work': 'História Eclesiástica',
                          'locator': '6.23.1-6.27.1',
                          'summary': 'Narra a ordenação de Orígenes em Cesareia, o conflito com '
                                     'Demétrio, a mudança definitiva para Cesareia, o ensino ali e a '
                                     'visita de alunos e autoridades.',
                          'what_it_shows': 'É a narrativa antiga principal da transição '
                                           'Alexandria-Cesareia, escrita a partir da biblioteca que o '
                                           'próprio Orígenes fundou.'},
                         {'author': 'Gregório Taumaturgo',
                          'work': 'Discurso de Agradecimento a Orígenes',
                          'locator': '6-15',
                          'summary': 'Discurso de despedida de um aluno, descrevendo o método de '
                                     'Orígenes: formação em lógica, ciências e filosofia, liberdade de '
                                     'investigação e, como coroamento, o estudo das Escrituras.',
                          'what_it_shows': 'Mostra por dentro como funcionava a escola de Cesareia e o '
                                           'ideal de formação integral de Orígenes.'},
                         {'author': 'Orígenes',
                          'work': 'Dos Princípios (De Principiis)',
                          'locator': 'prefácio',
                          'summary': 'Orígenes distingue o que a pregação apostólica transmitiu com '
                                     'clareza daquilo que deixou para investigação dos estudiosos, e '
                                     'se propõe a examinar essas questões.',
                          'what_it_shows': 'Mostra o método e os limites que o próprio Orígenes '
                                           'reconhecia: fé recebida primeiro, investigação depois.'},
                         {'author': 'Jerônimo',
                          'work': 'Carta 33 (a Paula) e Sobre os Homens Ilustres 54',
                          'locator': 'Carta 33; De viris illustribus 54',
                          'summary': 'Jerônimo lista a produção imensa de Orígenes e resume sua vida, '
                                     'incluindo o conflito alexandrino e a morte após a perseguição de '
                                     'Décio.',
                          'what_it_shows': 'Atesta a escala da obra e como, já no século IV, Orígenes '
                                           'era ao mesmo tempo admirado e discutido.'}],
     'decision': {'title': 'O que a mudança para Cesareia decidiu',
                  'paragraphs': ['A decisão prática foi a criação de um novo centro de estudo fora de '
                                 'Alexandria: escola, biblioteca e equipe de copistas em Cesareia, sob '
                                 'a proteção dos bispos da Palestina. Isso descentralizou a teologia '
                                 'cristã e fez da Palestina um polo intelectual, não só um lugar de '
                                 'memória bíblica.',
                                 'Também ficou decidido, na prática, que o ensino teológico de alto '
                                 'nível precisava de relação clara com a autoridade da igreja — a '
                                 'crise com Demétrio mostrou o custo quando essa relação se rompe. A '
                                 'escola de Cesareia funcionou com apoio episcopal local, e Orígenes '
                                 'pregou e ensinou ali por cerca de vinte anos.'],
                  'not_decided': 'Não se decidiu, na época, o juízo final sobre as especulações de '
                                 'Orígenes; as condenações vieram séculos depois e atingiram em parte '
                                 'sistemas construídos a partir dele, o que mantém o debate aberto até '
                                 'hoje.'},
     'open_questions': [{'title': 'A data exata da mudança',
                         'summary': 'A transferência definitiva para Cesareia é situada por volta de '
                                    '231-232, mas a cronologia fina das viagens, da ordenação e dos '
                                    'sínodos alexandrinos é reconstruída com margens de incerteza.'},
                        {'title': 'Quanto da obra sobreviveu fielmente',
                         'summary': 'Muitos escritos se perderam; outros só existem na tradução latina '
                                    'de Rufino, que declarou ajustar passagens que considerava '
                                    'adulteradas. Separar Orígenes de seus tradutores e seguidores '
                                    'continua trabalho especializado.'},
                        {'title': 'O relato sobre a automutilação',
                         'summary': 'Eusébio conta que Orígenes, jovem, se castrou por leitura literal '
                                    'de Mateus 19.12; o relato é antigo, mas sua veracidade e seu '
                                    'papel no conflito com Demétrio são debatidos pelos '
                                    'historiadores.'}],
     'traditions': [{'label': 'Maioria das tradições cristãs históricas',
                     'reading': 'Reconhece Orígenes como um dos maiores mestres da igreja antiga no '
                                'estudo da Bíblia, a ser lido com gratidão e discernimento, sem '
                                'aceitar todas as suas especulações.'},
                    {'label': 'Ortodoxa e católica',
                     'reading': 'Valorizam profundamente sua exegese e espiritualidade — os capadócios '
                                'compilaram a Filocalia de seus textos —, mas não o veneram como santo '
                                'canonizado, por causa das condenações posteriores de teses '
                                'origenistas.'},
                    {'label': 'Evangélica brasileira contemporânea',
                     'reading': 'Costuma destacar o amor ao estudo, a Hexapla e a coragem sob '
                                'perseguição, com cautela diante da alegoria excessiva e das '
                                'especulações sobre preexistência e restauração universal.'}],
     'sources_note': 'As fontes principais são Eusébio (História Eclesiástica 6), o Discurso de '
                     'Gregório Taumaturgo e os próprios escritos de Orígenes. Como parte da obra se '
                     "perdeu ou sobreviveu em tradução, afirmações sobre 'o que Orígenes ensinou' "
                     'devem indicar a obra e o trecho, não só o nome.'},
    'decian-persecution': {'headline': 'Em 250, Décio exigiu sacrifício público de todo o império; muitos cristãos caíram, e '
                 'a igreja teve de decidir como acolher quem se arrependeu.',
     'first_layer': {'title': 'Quando todos foram chamados a sacrificar',
                     'paragraphs': ['No fim de 249, o imperador Décio ordenou que os habitantes do '
                                    'império oferecessem sacrifício diante de comissões locais e '
                                    'recebessem um certificado, o libellus, provando o cumprimento. '
                                    'Para os cristãos, sacrificar aos deuses e ao gênio do imperador '
                                    'era negar Cristo; recusar podia significar prisão, tortura, '
                                    'confisco e morte. Bispos foram atingidos: Fabiano de Roma morreu '
                                    'na prisão, Cipriano de Cartago se retirou para governar a igreja '
                                    'por cartas, e Dionísio de Alexandria escapou depois de preso.',
                                    'O resultado mais doloroso não foi só o número de mártires, mas o '
                                    'número de caídos: os lapsi. Houve quem sacrificasse, quem '
                                    'queimasse incenso e quem comprasse certificado sem sacrificar. '
                                    'Quando a perseguição afrouxou, com a morte de Décio em 251, a '
                                    'pergunta que dividiu igrejas foi pastoral: quem caiu pode voltar? '
                                    'Com que penitência? E quem decide — o bispo, os confessores que '
                                    'sofreram, ou ninguém, porque a queda seria imperdoável?',
                                    'Cipriano defendeu um caminho de penitência séria e readmissão '
                                    'decidida pela igreja reunida, contra tanto a pressa de readmitir '
                                    'sem arrependimento quanto o rigor de Novaciano em Roma, que '
                                    'negava a readmissão e provocou um cisma. A crise de Décio ensinou '
                                    'a igreja a pensar, de forma duradoura, sobre arrependimento, '
                                    'disciplina e misericórdia depois da queda.'],
                     'key_point': 'A perseguição de Décio foi a primeira de alcance imperial por '
                                  'sacrifício universal; seu fruto mais duradouro foi a decisão '
                                  'pastoral de readmitir os caídos arrependidos com penitência, sem '
                                  'banalizar a queda.',
                     'reflection': 'A igreja de Cipriano recusou dois atalhos: fingir que nada '
                                   'aconteceu e fechar a porta para sempre. Arrependimento verdadeiro '
                                   'leva tempo, verdade e comunidade — e a porta da misericórdia '
                                   'continua aberta.'},
     'debated_topics': [{'title': 'Décio queria perseguir cristãos ou restaurar a religião romana?',
                         'question': 'O edito de sacrifício foi dirigido contra os cristãos ou era uma '
                                     'medida geral de lealdade e restauração religiosa que os atingiu '
                                     'em cheio?',
                         'positions': [{'label': 'Medida geral de lealdade com efeito anticristão',
                                        'stance': 'O edito exigia sacrifício de todos, e certificados '
                                                  'sobreviventes no Egito mostram pessoas comuns '
                                                  'cumprindo o rito; o objetivo declarado seria '
                                                  'restaurar os costumes e a unidade do império, '
                                                  'sabendo-se que cristãos e judeus teriam problema '
                                                  'com isso.',
                                        'source_ref': 'Libelli egípcios preservados em papiro '
                                                      '(certificados de sacrifício de 250); Cipriano, '
                                                      'Sobre os Caídos 7-9'},
                                       {'label': 'Perseguição pensada contra a igreja',
                                        'stance': 'A rapidez com que bispos foram presos e a pressão '
                                                  'específica sobre cristãos conhecidos indicam que a '
                                                  'liderança imperial sabia quem seria atingido e '
                                                  'desejava quebrar a igreja, mesmo usando uma fórmula '
                                                  'geral.',
                                        'source_ref': 'Eusébio, História Eclesiástica 6.39-42 (cartas '
                                                      'de Dionísio de Alexandria); Cipriano, Cartas 8 '
                                                      'e 20'}],
                         'note': 'O texto do edito não sobreviveu. O que se sabe: sacrifício universal '
                                 'exigido, certificados emitidos e cristãos atingidos em todo o '
                                 'império, com intensidade variável por região.'},
                        {'title': 'Os caídos podem ser readmitidos?',
                         'question': 'Quem sacrificou ou comprou certificado sob perseguição pode '
                                     'voltar à comunhão da igreja?',
                         'positions': [{'label': 'Readmissão com penitência (Cipriano e a maioria)',
                                        'stance': 'Cipriano e os concílios africanos decidiram '
                                                  'readmitir os caídos após penitência proporcional à '
                                                  'queda, distinguindo quem sacrificou, quem queimou '
                                                  'incenso e quem só obteve certificado; negar perdão '
                                                  'ao arrependido seria usurpar o juízo de Deus.',
                                        'source_ref': 'Cipriano, Sobre os Caídos 13-36; Cartas 55 e 57 '
                                                      '(decisões sobre os lapsi)'},
                                       {'label': 'Sem readmissão nesta vida (Novaciano)',
                                        'stance': 'Novaciano e seus seguidores sustentaram que a '
                                                  'igreja não podia readmitir quem negou Cristo '
                                                  'sacrificando; podiam exortar ao arrependimento, mas '
                                                  'a reconciliação ficaria só para Deus, preservando a '
                                                  'pureza da igreja.',
                                        'source_ref': 'Eusébio, História Eclesiástica 6.43 (carta de '
                                                      'Cornélio sobre Novaciano); Cipriano, Carta 55'}],
                         'note': 'A posição de Cipriano prevaleceu na maioria das igrejas, mas o cisma '
                                 'novaciano durou séculos em algumas regiões — sinal de que a pergunta '
                                 'era sentida como questão de vida ou morte espiritual.'}],
     'primary_sources': [{'author': 'Cipriano de Cartago',
                          'work': 'Sobre os Caídos (De Lapsis)',
                          'locator': '1-36, esp. 7-13 e 28-36',
                          'summary': 'Tratado pastoral escrito após a perseguição: lamenta as quedas, '
                                     'critica a pressa em readmitir sem penitência e defende '
                                     'arrependimento sério com esperança de reconciliação.',
                          'what_it_shows': 'É a fonte central para entender as categorias de caídos e '
                                           'o caminho de penitência adotado na África.'},
                         {'author': 'Cipriano de Cartago',
                          'work': 'Cartas',
                          'locator': '8, 20, 27, 55 e 57',
                          'summary': 'Correspondência do exílio e do retorno: governo da igreja por '
                                     'cartas, conflito com confessores que readmitiam por conta '
                                     'própria, e decisões conciliares sobre os lapsi.',
                          'what_it_shows': 'Mostra a crise em tempo real, incluindo a tensão entre '
                                           'autoridade episcopal e prestígio dos confessores.'},
                         {'author': 'Dionísio de Alexandria (cartas citadas por Eusébio)',
                          'work': 'História Eclesiástica',
                          'locator': '6.40.1-6.42.6',
                          'summary': 'Dionísio conta sua prisão e fuga, os mártires de Alexandria e '
                                     'casos de caídos e arrependidos, incluindo o idoso Serapião, '
                                     'readmitido à beira da morte.',
                          'what_it_shows': 'Atesta o episódio no Egito e mostra a prática pastoral de '
                                           'reconciliar moribundos arrependidos.'},
                         {'author': 'Comissões locais do Egito (documentos em papiro)',
                          'work': 'Libelli (certificados de sacrifício)',
                          'locator': 'certificados datados de 250, preservados em papiros egípcios',
                          'summary': 'Certificados padronizados em que o declarante afirma ter '
                                     'sacrificado e provado das oferendas diante da comissão, com '
                                     'testemunhas e data.',
                          'what_it_shows': 'Prova documental, fora das fontes cristãs, de como o edito '
                                           'funcionava na prática administrativa.'}],
     'decision': {'title': 'O que a igreja decidiu depois de Décio',
                  'paragraphs': ['Em Cartago e em Roma, a decisão majoritária foi readmitir os caídos '
                                 'arrependidos após penitência pública proporcional à gravidade da '
                                 'queda, com atenção especial aos moribundos. Quem tinha apenas obtido '
                                 'certificado era tratado com menos rigor do que quem sacrificou; a '
                                 'reconciliação era ato da igreja, não iniciativa individual de '
                                 'confessores.',
                                 'Essa decisão desenhou um caminho entre rigor sem misericórdia e '
                                 'misericórdia sem verdade. Ela também fortaleceu o papel dos '
                                 'concílios regionais e do bispo na disciplina, e serviu de referência '
                                 'nas crises seguintes, inclusive depois da Grande Perseguição.'],
                  'not_decided': 'Não se decidiu de forma universal e definitiva o tratamento de todos '
                                 'os casos — por exemplo, a validade do batismo administrado por '
                                 'cismáticos, disputa que explodiria logo depois entre Cipriano e '
                                 'Estêvão de Roma.'},
     'open_questions': [{'title': 'Quantos caíram e quantos morreram',
                         'summary': 'As fontes falam de muitos caídos e de mártires nomeados, mas não '
                                    'há contagem imperial confiável; números redondos em relatos '
                                    'posteriores devem ser tratados como retórica, não estatística.'},
                        {'title': 'O texto exato do edito',
                         'summary': 'O edito de Décio não sobreviveu; seu conteúdo é reconstruído a '
                                    'partir dos libelli, de Cipriano e de Dionísio, e detalhes como '
                                    'prazos e exceções continuam incertos.'},
                        {'title': 'A fuga de Cipriano foi legítima?',
                         'summary': 'Cipriano foi criticado por se retirar de Cartago; ele se defendeu '
                                    'dizendo que governou por cartas e evitou provocar a multidão. O '
                                    'juízo sobre fuga em perseguição continuou debatido na igreja '
                                    'antiga.'}],
     'traditions': [{'label': 'Maioria das tradições cristãs históricas',
                     'reading': 'Segue o caminho de Cipriano: queda grave pede penitência séria, e o '
                                'arrependido pode ser reconciliado; nem banalização nem porta fechada '
                                'para sempre.'},
                    {'label': 'Católica e ortodoxa',
                     'reading': 'Veem na crise dos lapsi uma raiz antiga da disciplina penitencial e '
                                'da reconciliação administrada pela igreja, com distinção de '
                                'gravidades e cuidado com os moribundos.'},
                    {'label': 'Evangélica brasileira contemporânea',
                     'reading': 'Destaca o arrependimento verdadeiro e a restauração do caído pela '
                                'comunidade, geralmente sem o sistema penitencial formal, e lê '
                                'Novaciano como alerta contra um rigor que não restaura.'}],
     'sources_note': 'As fontes principais são Cipriano (Sobre os Caídos e Cartas), Dionísio de '
                     'Alexandria citado por Eusébio e os libelli em papiro do Egito. O edito de Décio '
                     'não sobreviveu, e números de mártires e caídos não são contáveis com precisão.'},
    'valerian-persecution': {'headline': 'Valeriano mirou primeiro os líderes e depois todos os cristãos; Cipriano de Cartago '
                 'e Sisto II de Roma foram executados em 258.',
     'first_layer': {'title': 'Quando o império mirou a liderança da igreja',
                     'paragraphs': ['Depois de alguns anos de respiro, o imperador Valeriano voltou-se '
                                    'contra os cristãos em duas etapas. Em 257, um primeiro edito '
                                    'atingiu bispos, presbíteros e diáconos: deviam sacrificar, eram '
                                    'proibidos de reunir-se e de entrar nos cemitérios, sob pena de '
                                    'exílio ou morte. Cipriano de Cartago foi exilado para Curubis; '
                                    'Dionísio de Alexandria, também exilado, contou em cartas como '
                                    'respondeu ao prefeito do Egito recusando sacrificar.',
                                    'Em 258, um segundo edito, mais duro, ordenou a execução imediata '
                                    'do clero que persistisse, a perda de bens e de posição de '
                                    'senadores e cavaleiros cristãos, o exílio de mulheres de família '
                                    'nobre e trabalhos forçados para funcionários imperiais cristãos. '
                                    'Sisto II, bispo de Roma, foi executado em agosto de 258, e o '
                                    'diácono Lourenço poucos dias depois, segundo a tradição romana. '
                                    'Cipriano, trazido de volta a Cartago, recusou sacrificar diante '
                                    'do procônsul e foi decapitado em 14 de setembro de 258, diante da '
                                    'multidão.',
                                    'A perseguição terminou de forma abrupta quando Valeriano foi '
                                    'capturado pelos persas em 260 — uma humilhação sem precedentes '
                                    'para um imperador romano. Seu filho Galieno suspendeu as medidas '
                                    'e devolveu lugares de culto e cemitérios. Seguiram-se cerca de '
                                    'quarenta anos de paz, nos quais a igreja cresceu, construiu e se '
                                    'organizou como nunca antes.'],
                     'key_point': 'Valeriano tentou decapitar a igreja atingindo sua liderança e seus '
                                  'membros de posição; a resposta de Cipriano e de outros bispos foi '
                                  'confessar sem fugir do custo, e a paz de Galieno abriu uma geração '
                                  'de crescimento.',
                     'reflection': 'Liderança cristã, em tempos difíceis, não é proteção contra o '
                                   'sofrimento, mas disposição de ir na frente. Cipriano ensinou com '
                                   'cartas no exílio e com a própria morte na volta.'},
     'debated_topics': [{'title': 'Qual foi o motivo de Valeriano?',
                         'question': 'A perseguição nasceu de convicção religiosa, de cálculo político '
                                     'e fiscal, ou de pressão de conselheiros?',
                         'positions': [{'label': 'Restauração religiosa e lealdade imperial',
                                        'stance': 'Num império em crise, com invasões e peste, exigir '
                                                  'sacrifício da liderança cristã seria uma tentativa '
                                                  'de restaurar a unidade religiosa e a lealdade, '
                                                  'tratando a igreja como corpo estranho e organizado '
                                                  'à parte.',
                                        'source_ref': 'Cipriano, Carta 80 (resumo do edito de 258); '
                                                      'Eusébio, História Eclesiástica 7.10.3-9'},
                                       {'label': 'Interesse fiscal e político',
                                        'stance': 'O edito de 258 previa confisco de bens de cristãos '
                                                  'de posição e atingia funcionários da casa imperial; '
                                                  'alguns historiadores veem também interesse em '
                                                  'recursos e em quebrar uma rede de influência '
                                                  'crescente, inclusive com o conselheiro Macriano '
                                                  'como incentivador, segundo Dionísio.',
                                        'source_ref': 'Eusébio, História Eclesiástica 7.10.4-9 '
                                                      '(acusação de Dionísio contra Macriano); '
                                                      'Cipriano, Carta 80.1'}],
                         'note': 'Motivos imperiais raramente são únicos; as fontes cristãs registram '
                                 'os efeitos e os textos resumidos dos editos, não as atas do conselho '
                                 'de Valeriano.'},
                        {'title': 'A paz de Galieno foi reconhecimento legal?',
                         'question': 'Depois de 260, o cristianismo tornou-se religião permitida por '
                                     'lei ou apenas tolerada na prática?',
                         'positions': [{'label': 'Tolerância prática com devolução de bens',
                                        'stance': 'Galieno ordenou por rescritos que os cristãos não '
                                                  'fossem molestados e que lugares de culto e '
                                                  'cemitérios fossem devolvidos aos bispos; isso criou '
                                                  'uma situação de fato estável, sem declarar o '
                                                  'cristianismo religião oficial ou plenamente '
                                                  'legalizada em termos gerais.',
                                        'source_ref': 'Eusébio, História Eclesiástica 7.13.1-3 '
                                                      '(rescritos de Galieno)'},
                                       {'label': 'Quase legalização de fato',
                                        'stance': 'Outros enfatizam que, com bens devolvidos, '
                                                  'cemitérios reconhecidos e igrejas construindo '
                                                  'abertamente por quatro décadas, a igreja passou a '
                                                  'existir publicamente com proteção imperial, ainda '
                                                  'que a fórmula jurídica exata seja debatida.',
                                        'source_ref': 'Eusébio, História Eclesiástica 7.13 e 8.1.1-6 '
                                                      '(crescimento e construções antes de 303)'}],
                         'note': 'A diferença importa para entender 303: a Grande Perseguição rompeu '
                                 'uma paz longa e uma existência pública já consolidada, não uma '
                                 'clandestinidade total.'}],
     'primary_sources': [{'author': 'Cipriano de Cartago',
                          'work': 'Cartas',
                          'locator': '76-82, esp. 80 (edito de 258) e 81 (despedida)',
                          'summary': 'Cartas do exílio e dos últimos dias: consolo a cristãos nas '
                                     'minas, resumo do segundo edito de Valeriano e instruções à '
                                     'igreja de Cartago diante da execução esperada.',
                          'what_it_shows': 'Permite reconstruir os dois editos e ver o cuidado '
                                           'pastoral de um bispo prestes a morrer.'},
                         {'author': 'Relato oficial cristão anônimo',
                          'work': 'Atas Proconsulares de Cipriano',
                          'locator': '1-6 (interrogatórios de 257 e 258 e execução)',
                          'summary': 'Ata dos interrogatórios de Cipriano diante do procônsul em 257, '
                                     'com exílio, e em 258, com a sentença de morte e a execução em '
                                     'Cartago.',
                          'what_it_shows': 'É um dos relatos de martírio mais sóbrios e próximos de um '
                                           'processo judicial que sobreviveram.'},
                         {'author': 'Dionísio de Alexandria (cartas citadas por Eusébio)',
                          'work': 'História Eclesiástica',
                          'locator': '7.10.1-7.13.3',
                          'summary': 'Dionísio conta seu interrogatório e exílio, atribui a '
                                     'perseguição à influência de Macriano e registra os rescritos de '
                                     'Galieno que devolveram bens e cemitérios.',
                          'what_it_shows': 'Atesta o episódio no Egito e o fim oficial da perseguição '
                                           'depois de 260.'},
                         {'author': 'Lactâncio',
                          'work': 'Sobre a Morte dos Perseguidores',
                          'locator': '5',
                          'summary': 'Lactâncio resume a perseguição de Valeriano e sua captura pelos '
                                     'persas, lendo o desfecho como juízo de Deus sobre o perseguidor.',
                          'what_it_shows': 'Mostra como a memória cristã interpretou a queda de '
                                           'Valeriano, embora seja fonte posterior e teologicamente '
                                           'interessada.'}],
     'decision': {'title': 'O que ficou decidido — pelo império e pela igreja',
                  'paragraphs': ['Do lado imperial, a decisão de mirar a liderança e os bens dos '
                                 'cristãos de posição foi revertida por Galieno: cessaram as '
                                 'execuções, e lugares de culto e cemitérios foram devolvidos. Na '
                                 'prática, o império reconheceu que a igreja existia como corpo '
                                 'organizado, com bispos capazes de receber bens em nome da '
                                 'comunidade.',
                                 'Do lado da igreja, ficou o exemplo de bispos que não sacrificaram '
                                 'nem abandonaram o rebanho: Cipriano governou por cartas no exílio e '
                                 'confessou na volta; Dionísio argumentou diante do prefeito e '
                                 'continuou escrevendo no exílio. Esse padrão de liderança confessante '
                                 'pesaria na geração seguinte.'],
                  'not_decided': 'Não se decidiu uma legalização plena e irreversível do cristianismo; '
                                 'a paz dependeu da vontade imperial e foi rompida em 303, mostrando '
                                 'que tolerância concedida podia ser retirada.'},
     'open_questions': [{'title': 'Os detalhes da morte de Lourenço',
                         'summary': 'A execução do diácono Lourenço em Roma, em agosto de 258, é '
                                    'antiga na tradição; o detalhe famoso da grelha aparece em fontes '
                                    'posteriores e é debatido pelos historiadores.'},
                        {'title': 'O papel exato de Macriano',
                         'summary': 'Dionísio culpa o conselheiro Macriano por incentivar Valeriano; '
                                    'quanto isso é análise política e quanto é busca de um culpado '
                                    'próximo ao trono continua em discussão.'},
                        {'title': 'Quantos foram atingidos',
                         'summary': 'Conhecemos nomes de bispos e grupos executados em várias '
                                    'províncias, mas não há contagem geral confiável de mortos, '
                                    'exilados e confiscos.'}],
     'traditions': [{'label': 'Maioria das tradições cristãs históricas',
                     'reading': 'Lê Cipriano, Sisto II e os companheiros como testemunho de liderança '
                                'que confessa Cristo sem buscar a morte nem fugir dela.'},
                    {'label': 'Católica e ortodoxa',
                     'reading': 'Veneram Cipriano, Sisto II e Lourenço como santos mártires, com forte '
                                'memória litúrgica, especialmente de Lourenço em Roma.'},
                    {'label': 'Evangélica brasileira contemporânea',
                     'reading': 'Destaca a firmeza pastoral de Cipriano e o governo da igreja por '
                                'cartas como exemplo de cuidado em crise, sem veneração dos '
                                'mártires.'}],
     'sources_note': 'As fontes principais são as Cartas de Cipriano, as Atas Proconsulares de '
                     'Cipriano e Dionísio de Alexandria citado por Eusébio. Os editos de Valeriano não '
                     'sobreviveram integralmente; seu conteúdo é reconstruído a partir desses resumos '
                     'contemporâneos.'},
    'great-persecution': {'headline': 'A Grande Perseguição, de 303 a 311, foi a mais longa e ampla tentativa de apagar a '
                 'igreja — e terminou com o império pedindo as orações dos cristãos.',
     'first_layer': {'title': 'A tentativa de apagar a igreja — e o seu fracasso',
                     'paragraphs': ['Em fevereiro de 303, Diocleciano e seus coimperadores lançaram a '
                                    'perseguição mais sistemática que a igreja já tinha enfrentado. Um '
                                    'primeiro edito ordenou demolir igrejas, queimar as Escrituras, '
                                    'proibir reuniões e retirar direitos civis dos cristãos. Editos '
                                    'seguintes mandaram prender o clero, forçá-lo a sacrificar e, por '
                                    'fim, em 304, exigiram sacrifício de toda a população, como nos '
                                    'tempos de Décio, mas com máquina administrativa maior e duração '
                                    'muito mais longa.',
                                    'A intensidade variou: no Ocidente, sob Constâncio e depois '
                                    'Constantino, a aplicação foi mais branda; no Oriente, sob Galério '
                                    'e Maximino Daia, foi feroz e prolongada, com martírios em massa '
                                    'na Palestina, no Egito e na Ásia Menor, contados por Eusébio, '
                                    'testemunha ocular. Houve também muitos que caíram, entregaram '
                                    'livros sagrados — os traditores — ou compraram certificados, e '
                                    'isso deixaria feridas profundas, especialmente no norte da '
                                    'África.',
                                    'Em 311, o próprio Galério, doente, publicou um edito de '
                                    'tolerância reconhecendo o fracasso: os cristãos podiam existir e '
                                    'reunir-se, desde que não perturbassem a ordem — e pedia que '
                                    'orassem pelo imperador. Em 313, o acordo de Milão, entre '
                                    'Constantino e Licínio, restaurou bens confiscados e afirmou '
                                    'liberdade de culto. A igreja que se tentou apagar saiu da '
                                    'perseguição maior, mais organizada e prestes a mudar sua relação '
                                    'com o império para sempre.'],
                     'key_point': 'A Grande Perseguição tentou destruir a igreja como instituição — '
                                  'prédios, livros, clero e culto — e terminou com o império '
                                  'reconhecendo, em 311 e 313, que não conseguira e que precisava '
                                  'conviver com os cristãos.',
                     'reflection': 'Prédios podem ser demolidos e livros queimados, mas a igreja '
                                   'sobreviveu porque sua vida não dependia do favor do império. '
                                   'Liberdade recebida depois deve ser usada para servir, não para '
                                   'vingar.'},
     'debated_topics': [{'title': 'Quem foi o motor da perseguição: Diocleciano ou Galério?',
                         'question': 'A decisão de 303 partiu principalmente de Diocleciano, do seu '
                                     'césar Galério, ou de um projeto comum de restauração religiosa?',
                         'positions': [{'label': 'Galério como principal incentivador',
                                        'stance': 'Lactâncio apresenta Galério pressionando um '
                                                  'Diocleciano inicialmente relutante, movido por ódio '
                                                  'aos cristãos e por sua mãe, devota dos deuses '
                                                  'tradicionais; a ferocidade posterior no Oriente, '
                                                  'sob Galério e Maximino, combinaria com esse '
                                                  'retrato.',
                                        'source_ref': 'Lactâncio, Sobre a Morte dos Perseguidores '
                                                      '10-11'},
                                       {'label': 'Projeto de Diocleciano de restauração do império',
                                        'stance': 'Outros historiadores veem a perseguição como parte '
                                                  'do programa de Diocleciano de restaurar ordem, '
                                                  'costumes e religião tradicional — o mesmo que, anos '
                                                  'antes, atingira os maniqueus —, com Galério como '
                                                  'executor convicto, não como único autor.',
                                        'source_ref': 'Eusébio, História Eclesiástica 8.1-2; edito '
                                                      'contra os maniqueus atribuído a Diocleciano '
                                                      '(cerca de 302, texto preservado em compilação '
                                                      'jurídica posterior)'}],
                         'note': 'Lactâncio é fonte próxima, mas polêmica; Eusébio é testemunha ocular '
                                 'no Oriente. O grau exato de iniciativa de cada imperador continua '
                                 'debatido.'},
                        {'title': 'Quão grande foi o número de mártires?',
                         'question': 'A Grande Perseguição matou multidões em todo o império ou o '
                                     'quadro variou muito por região?',
                         'positions': [{'label': 'Perseguição massiva, sobretudo no Oriente',
                                        'stance': 'Eusébio, em Os Mártires da Palestina, descreve '
                                                  'execuções em série, mutilações e trabalhos forçados '
                                                  'nas minas; no Egito e na Ásia Menor, a repressão '
                                                  'foi longa e atingiu comunidades inteiras.',
                                        'source_ref': 'Eusébio, Os Mártires da Palestina 1-13; '
                                                      'História Eclesiástica 8.6-12'},
                                       {'label': 'Variação regional forte; números incertos',
                                        'stance': 'No Ocidente de Constâncio, o primeiro edito foi '
                                                  'aplicado sobretudo a prédios, sem campanha de '
                                                  'execuções comparável; e os números totais de '
                                                  'mártires não podem ser contados a partir das '
                                                  'fontes, que nomeiam casos e falam em multidões sem '
                                                  'estatística.',
                                        'source_ref': 'Lactâncio, Sobre a Morte dos Perseguidores 15; '
                                                      'Eusébio, História Eclesiástica 8.13.12-14'}],
                         'note': 'É honesto dizer: perseguição longa, ampla e sangrenta, com pico no '
                                 'Oriente — sem apresentar um total de mortos como se fosse dado '
                                 'conhecido.'}],
     'primary_sources': [{'author': 'Eusébio de Cesareia',
                          'work': 'História Eclesiástica',
                          'locator': '8.1.1-8.13.7 e 9.1.1-9.10.15',
                          'summary': 'Narrativa da perseguição desde o primeiro edito de 303, com a '
                                     'destruição da igreja de Nicomédia, os editos seguintes, mártires '
                                     'em várias províncias e o edito de tolerância de Galério em 311.',
                          'what_it_shows': 'É a fonte narrativa principal, escrita por testemunha '
                                           'ocular dos acontecimentos no Oriente.'},
                         {'author': 'Eusébio de Cesareia',
                          'work': 'Os Mártires da Palestina',
                          'locator': '1-13',
                          'summary': 'Relato ano a ano dos mártires da Palestina entre 303 e 310, com '
                                     'nomes, processos, torturas e execuções, incluindo jovens e '
                                     'mulheres.',
                          'what_it_shows': 'Mostra a perseguição no nível local e humano, e a '
                                           'variedade de cristãos atingidos.'},
                         {'author': 'Lactâncio',
                          'work': 'Sobre a Morte dos Perseguidores',
                          'locator': '10-15 e 34',
                          'summary': 'Conta os bastidores da corte de Diocleciano e Galério, os editos '
                                     'e, no capítulo 34, reproduz o edito de tolerância de Galério de '
                                     '311.',
                          'what_it_shows': 'Oferece a versão de um autor cristão próximo à corte e o '
                                           'texto do edito que encerrou oficialmente a perseguição.'},
                         {'author': 'Constantino e Licínio (texto preservado por Eusébio e Lactâncio)',
                          'work': 'Acordo de Milão (rescritos de 313)',
                          'locator': 'Eusébio, História Eclesiástica 10.5.1-14; Lactâncio, Sobre a '
                                     'Morte dos Perseguidores 48',
                          'summary': 'Os rescritos afirmam liberdade de culto para cristãos e outros, '
                                     'ordenam a devolução de bens confiscados e reconhecem a igreja '
                                     'como corpo capaz de possuir propriedade.',
                          'what_it_shows': 'Marca a passagem da tolerância de emergência para uma nova '
                                           'relação jurídica entre igreja e império.'}],
     'decision': {'title': 'O que ficou decidido em 311 e 313',
                  'paragraphs': ['Em 311, Galério decidiu tolerar o que não conseguira destruir: os '
                                 'cristãos podiam existir, reunir-se e reconstruir, desde que '
                                 'respeitassem a ordem pública. Era um reconhecimento de fracasso, '
                                 'formulado ainda com linguagem de concessão imperial, e incluía o '
                                 'pedido de que os cristãos orassem pelo imperador e pelo Estado.',
                                 'Em 313, Constantino e Licínio foram além: liberdade de culto '
                                 'afirmada como princípio, bens devolvidos e reparação dos confiscos. '
                                 'A igreja passou de perseguida a interlocutora reconhecida do império '
                                 '— uma virada que traria proteção, recursos e também novas tentações '
                                 'de poder, que os séculos seguintes teriam de discernir.'],
                  'not_decided': 'Não se decidiu em 313 que o cristianismo seria religião oficial — '
                                 'isso só viria décadas depois — nem se resolveram as feridas internas '
                                 'sobre os que caíram e entregaram os livros sagrados, que gerariam o '
                                 'cisma donatista no norte da África.'},
     'open_questions': [{'title': 'O estopim imediato de 303',
                         'summary': 'Fontes cristãs mencionam um oráculo de Apolo consultado por '
                                    'Diocleciano e a presença de cristãos na corte e no exército como '
                                    'fatores; o peso de cada elemento na decisão final continua '
                                    'reconstrução.'},
                        {'title': 'O total de vítimas',
                         'summary': 'Não há contagem confiável de mortos, mutilados e exilados em todo '
                                    'o império; as fontes permitem falar de perseguição ampla e longa, '
                                    'não de um número fechado.'},
                        {'title': 'Até onde foi a colaboração de cristãos',
                         'summary': 'Houve traditores que entregaram Escrituras e quem sacrificou ou '
                                    'comprou certificado, mas a extensão disso por região é difícil de '
                                    'medir, e as acusações posteriores foram também arma em disputas '
                                    'internas, como a donatista.'}],
     'traditions': [{'label': 'Maioria das tradições cristãs históricas',
                     'reading': 'Lê a Grande Perseguição como prova de que a igreja não depende do '
                                'favor do Estado para existir, e 311-313 como virada histórica que '
                                'pede gratidão e vigilância.'},
                    {'label': 'Católica e ortodoxa',
                     'reading': 'Veneram os mártires desse período — como Jorge, Luzia e Inês na '
                                'tradição — com forte memória litúrgica; os detalhes de algumas '
                                'paixões tardias são lidos com a cautela que os historiadores '
                                'recomendam.'},
                    {'label': 'Evangélica brasileira contemporânea',
                     'reading': 'Destaca a perseverança sob perseguição e a liberdade de culto como '
                                'bem a defender, com atenção ao risco de a igreja, depois de protegida '
                                'pelo poder, perder o espírito de serviço.'}],
     'sources_note': 'As fontes principais são Eusébio (História Eclesiástica 8-10 e Os Mártires da '
                     'Palestina) e Lactâncio (Sobre a Morte dos Perseguidores). Ambos são autores '
                     'cristãos próximos aos fatos; números totais de vítimas e os bastidores da corte '
                     'devem ser afirmados com a cautela indicada nos debates.'},
    'galerius-toleration': {'headline': 'Em 311, Galério reconhece que a perseguição fracassou e permite que os cristãos '
                 'voltem a existir e a se reunir.',
     'first_layer': {'title': 'O perseguidor pede oração',
                     'paragraphs': ['A Grande Perseguição, iniciada em 303 sob Diocleciano e '
                                    'continuada com força no Oriente, tentou obrigar os cristãos a '
                                    'voltar aos cultos tradicionais do império. Igrejas foram '
                                    'destruídas, livros sagrados queimados, líderes presos e muitos '
                                    'fiéis mortos. Galério, um dos principais defensores dessa '
                                    'política, publicou em 30 de abril de 311 um edito de tolerância, '
                                    'afixado em Nicomédia.',
                                    'O texto não pede desculpas nem declara o cristianismo verdadeiro. '
                                    'Galério diz que muitos cristãos persistiram, a ponto de não '
                                    'adorarem nem os deuses nem o seu próprio Deus, e concede uma '
                                    'indulgência: eles podem voltar a ser cristãos e reconstruir os '
                                    'lugares de reunião, desde que não perturbem a ordem pública. Em '
                                    'troca, devem orar ao seu Deus pela segurança do imperador, do '
                                    'Estado e deles mesmos.',
                                    'Era uma tolerância limitada e revogável, não liberdade religiosa '
                                    'plena nem restituição dos bens confiscados. Mesmo assim, foi uma '
                                    'virada enorme: pela primeira vez, um edito imperial admitia por '
                                    'escrito que a coerção não tinha conseguido apagar a igreja.'],
                     'key_point': 'O edito de Galério encerra oficialmente a perseguição no papel '
                                  'porque reconhece seu fracasso, mas concede apenas permissão para '
                                  'existir e se reunir, sem devolver bens nem garantir igualdade.',
                     'reflection': 'A igreja não sobreviveu porque o império ficou bonzinho, mas '
                                   'porque muita gente comum permaneceu fiel quando obedecer custava '
                                   'caro. Isso consola quem hoje se sente pequeno diante de pressões '
                                   'maiores: Deus também sustenta a fé que não aparece nos palácios.'},
     'debated_topics': [{'title': 'Arrependimento, medo da morte ou cálculo político?',
                         'question': 'Por que Galério, defensor da perseguição, concedeu tolerância em '
                                     '311?',
                         'positions': [{'label': 'Leitura majoritária dos historiadores',
                                        'stance': 'Foi sobretudo reconhecimento pragmático do '
                                                  'fracasso, somado à doença grave de Galério e à '
                                                  'necessidade de estabilidade e das orações cristãs '
                                                  'pelo império. O próprio texto apresenta a medida '
                                                  'como indulgência imperial, não como conversão.',
                                        'source_ref': 'Lactâncio, Sobre a morte dos perseguidores 34; '
                                                      'Eusébio, História Eclesiástica 8.17'},
                                       {'label': 'Leitura das fontes cristãs antigas',
                                        'stance': 'Lactâncio e Eusébio enquadram o edito como juízo de '
                                                  'Deus sobre o perseguidor doente, que finalmente '
                                                  'cede. Essa é a interpretação teológica deles; os '
                                                  'detalhes repulsivos da doença em Lactâncio são '
                                                  'polêmica, não laudo médico.',
                                        'source_ref': 'Lactâncio, Sobre a morte dos perseguidores '
                                                      '33-35'}],
                         'note': 'As duas leituras não se excluem por completo: o documento é '
                                 'pragmático, e os cristãos da época o receberam como resposta de '
                                 'Deus. O que não há é evidência de conversão pessoal de Galério.'},
                        {'title': 'A perseguição acabou mesmo em 311?',
                         'question': 'O edito encerrou a violência contra os cristãos em todo o '
                                     'império?',
                         'positions': [{'label': 'Não de imediato no Oriente',
                                        'stance': 'Maximino Daia, que governava regiões orientais, '
                                                  'aplicou o edito de má vontade e logo retomou '
                                                  'medidas contra os cristãos, incluindo petições '
                                                  'municipais e execuções. A paz só se consolidou '
                                                  'depois da derrota dele em 313.',
                                        'source_ref': 'Eusébio, História Eclesiástica 9.1-2 e 9.9-10; '
                                                      'Lactâncio, Sobre a morte dos perseguidores '
                                                      '36-37'},
                                       {'label': 'Sim como marco jurídico',
                                        'stance': 'Como ato imperial, o edito revogou a base legal da '
                                                  'perseguição e foi assinado também em nome de '
                                                  'Constantino e Licínio. Juridicamente, é o primeiro '
                                                  'fim oficial da Grande Perseguição.',
                                        'source_ref': 'Eusébio, História Eclesiástica 8.17.1-10'}],
                         'note': 'Marco legal e experiência local foram coisas diferentes: onde o '
                                 'governante resistia, o sofrimento continuou por mais dois anos.'}],
     'primary_sources': [{'author': 'Lactâncio',
                          'work': 'Sobre a morte dos perseguidores (De mortibus persecutorum)',
                          'locator': '34',
                          'summary': 'Transcreve em latim o texto do edito: a tentativa de corrigir os '
                                     'cristãos, a persistência de muitos, a permissão para voltarem a '
                                     'existir e reconstruírem os lugares de reunião e o pedido de '
                                     'orações pelo imperador e pelo Estado.',
                          'what_it_shows': 'É a transmissão latina do documento e mostra o tom '
                                           'relutante da concessão: indulgência de quem admite que a '
                                           'coerção não funcionou.'},
                         {'author': 'Eusébio de Cesareia',
                          'work': 'História Eclesiástica',
                          'locator': '8.17.1-10',
                          'summary': 'Apresenta a versão grega do mesmo edito, emitido em nome de '
                                     'Galério, Constantino e Licínio, e narra em seguida a morte de '
                                     'Galério.',
                          'what_it_shows': 'Uma segunda linha de transmissão, em outra língua, permite '
                                           'conferir o conteúdo do edito; o enquadramento de juízo '
                                           'divino é interpretação de Eusébio.'},
                         {'author': 'Lactâncio',
                          'work': 'Sobre a morte dos perseguidores',
                          'locator': '35-37',
                          'summary': 'Conta a publicação do edito em Nicomédia, a morte de Galério '
                                     'poucos dias depois e a resistência de Maximino, que restringiu a '
                                     'liberdade recém-concedida.',
                          'what_it_shows': 'Explica por que 311 não significou paz imediata em todas '
                                           'as províncias orientais.'},
                         {'author': 'Eusébio de Cesareia',
                          'work': 'História Eclesiástica',
                          'locator': '9.1-2',
                          'summary': 'Descreve como Maximino, depois de uma breve pausa, voltou a '
                                     'pressionar os cristãos por meio de petições das cidades e de '
                                     'novas punições.',
                          'what_it_shows': 'Confirma, por outra fonte, que a aplicação do edito '
                                           'dependia da vontade de cada governante regional.'}],
     'decision': {'title': 'O que o edito decidiu',
                  'paragraphs': ['O edito decidiu que os cristãos podiam voltar a existir como grupo e '
                                 'reconstruir seus lugares de reunião, desde que respeitassem a ordem '
                                 'pública. Também pediu que orassem pelo imperador e pelo bem comum, '
                                 'recolocando a igreja dentro da vida cívica em vez de tratá-la como '
                                 'conspiração.',
                                 'Foi uma decisão de tolerância por indulgência imperial: o imperador '
                                 'concedia, e outro imperador poderia retirar. Por isso ela é o começo '
                                 'do fim da perseguição, mas ainda não é o acordo mais amplo de 313.'],
                  'not_decided': 'Não devolveu igrejas e bens confiscados, não reconheceu direitos '
                                 'iguais a todas as religiões, não libertou automaticamente todos os '
                                 'presos e exilados em cada região e não tornou o cristianismo '
                                 'religião oficial.'},
     'open_questions': [{'title': 'Qual foi o peso da doença de Galério?',
                         'summary': 'Lactâncio descreve a enfermidade com detalhes polêmicos e a liga '
                                    'ao arrependimento. Não dá para separar com segurança diagnóstico, '
                                    'medo da morte e cálculo político.'},
                        {'title': 'Como o edito foi aplicado cidade por cidade?',
                         'summary': 'Sabemos da resistência de Maximino e da alegria em algumas '
                                    'regiões, mas faltam registros locais para mapear a aplicação '
                                    'província por província.'},
                        {'title': 'Constantino e Licínio apoiaram de fato?',
                         'summary': 'Os nomes deles constam no documento, mas quanto participaram da '
                                    'decisão de Galério, e quanto apenas assinaram, continua '
                                    'incerto.'}],
     'traditions': [{'label': 'Leitura majoritária (católicos, ortodoxos e evangélicos)',
                     'reading': 'Recebem 311 como o primeiro reconhecimento imperial de que a '
                                'perseguição fracassou e como providência de Deus após anos de '
                                'martírio, sem transformar Galério em convertido nem o edito em '
                                'liberdade plena.'},
                    {'label': 'Tradição ortodoxa e católica antiga',
                     'reading': 'As histórias de Eusébio e Lactâncio moldaram a memória de Galério '
                                'como perseguidor julgado por Deus; a ênfase cai na fidelidade dos '
                                'mártires e na virada inesperada.'},
                    {'label': 'Leitura evangélica crítica ao poder',
                     'reading': 'Muitos evangélicos celebram o alívio, mas lembram que tolerância '
                                'concedida pelo Estado pode ser retirada pelo Estado; a segurança da '
                                'igreja não pode depender do humor do governante.'}],
     'sources_note': 'O texto do edito é bem atestado por duas transmissões independentes, latina em '
                     'Lactâncio 34 e grega em Eusébio, História Eclesiástica 8.17. As descrições da '
                     'doença e da morte de Galério vêm de autores cristãos hostis e devem ser lidas '
                     'como polêmica teológica, não como relato neutro. Nenhuma citação literal longa '
                     'foi reproduzida; os resumos seguem o conteúdo verificável dessas passagens.'},
    'milvian-bridge': {'headline': 'Em outubro de 312, Constantino vence Maxêncio na Ponte Mílvia, às portas de Roma, e '
                 'liga sua vitória ao sinal de Cristo.',
     'first_layer': {'title': 'Um sinal nos escudos e uma batalha por Roma',
                     'paragraphs': ['Constantino governava o Ocidente a partir da Gália e da Britânia; '
                                    'Maxêncio controlava Roma e a Itália. Em 312, Constantino '
                                    'atravessou os Alpes, venceu batalhas no norte da Itália e avançou '
                                    'sobre Roma. Em 28 de outubro, junto à Ponte Mílvia sobre o rio '
                                    'Tibre, o exército de Maxêncio foi derrotado e o próprio Maxêncio '
                                    'morreu afogado ao tentar recuar.',
                                    'As fontes cristãs contam que, antes da batalha, Constantino '
                                    'recebeu uma orientação ligada a Cristo. Lactâncio, escrevendo '
                                    'poucos anos depois, fala de um sonho na véspera: marcar nos '
                                    'escudos dos soldados o sinal celeste, um monograma de Cristo. '
                                    'Eusébio, escrevendo depois da morte de Constantino, conta uma '
                                    'visão diurna de uma cruz de luz acima do sol, vista também pelo '
                                    'exército, seguida de um sonho. Os dois relatos não são idênticos '
                                    'e não devem ser fundidos sem aviso.',
                                    'A vitória deu Roma a Constantino e abriu caminho para a política '
                                    'favorável aos cristãos que viria em 313. Não foi ainda a '
                                    'conversão de todo o império, nem o fim imediato dos cultos '
                                    'tradicionais: foi o momento em que um imperador vitorioso passou '
                                    'a apresentar Cristo como o Deus que lhe deu a vitória.'],
                     'key_point': 'A batalha é fato histórico firme; o sinal é contado de dois jeitos '
                                  'diferentes pelas fontes mais antigas, e a fé pessoal de Constantino '
                                  'foi se desdobrando ao longo do reinado, não num único instante '
                                  'comprovável.',
                     'reflection': 'Deus pode agir em momentos decisivos sem que a gente precise '
                                   'enfeitar a história. A fé madura agradece pela virada, mas também '
                                   'aprende a distinguir o que aconteceu do que foi contado depois, '
                                   'com emoção e interesse.'},
     'debated_topics': [{'title': 'Sonho, visão no céu ou os dois?',
                         'question': 'O que exatamente Constantino viu antes da batalha?',
                         'positions': [{'label': 'Relato mais antigo: o sonho',
                                        'stance': 'Lactâncio, escrevendo por volta de 313-315, '
                                                  'menciona apenas um sonho na véspera e a marcação '
                                                  'dos escudos com o monograma de Cristo. Não há cruz '
                                                  'de luz no céu nem exército como testemunha.',
                                        'source_ref': 'Lactâncio, Sobre a morte dos perseguidores '
                                                      '44.5'},
                                       {'label': 'Relato posterior: visão e sonho',
                                        'stance': 'Eusébio, na Vida de Constantino, escrita após 337, '
                                                  'diz que o próprio imperador lhe contou sob '
                                                  'juramento ter visto ao meio-dia uma cruz de luz '
                                                  'acima do sol com uma inscrição de vitória, vista '
                                                  'pelo exército, e depois Cristo em sonho.',
                                        'source_ref': 'Eusébio, Vida de Constantino 1.28-29'}],
                         'note': 'A frase famosa em latim associada ao episódio é forma posterior da '
                                 'inscrição grega relatada por Eusébio. Harmonizar os dois relatos num '
                                 'só filme é tradição popular, não leitura cuidadosa das fontes.'},
                        {'title': 'Conversão sincera ou uso político da religião?',
                         'question': 'Constantino se converteu de verdade em 312 ou apenas usou o '
                                     'cristianismo?',
                         'positions': [{'label': 'Leitura majoritária atual',
                                        'stance': 'Houve uma adesão real e crescente ao Deus cristão, '
                                                  'misturada com cálculo político e com categorias '
                                                  'religiosas romanas de vitória e favor divino. Ele '
                                                  'favoreceu a igreja por décadas, mas só foi batizado '
                                                  'perto da morte, em 337, algo comum na época por '
                                                  'causa da disciplina da penitência.',
                                        'source_ref': 'Eusébio, História Eclesiástica 9.9 e 10.5-7; '
                                                      'Vida de Constantino 4.61-64'},
                                       {'label': 'Leitura cética',
                                        'stance': 'Alguns historiadores veem sobretudo estratégia: os '
                                                  'cristãos eram minoria organizada e leal, e o sinal '
                                                  'funcionou como estandarte de vitória. Nessa '
                                                  'leitura, a linguagem cristã cresceu conforme o '
                                                  'poder se consolidava.',
                                        'source_ref': 'Zósimo, Nova História 2.15-16 (autor pagão '
                                                      'posterior e hostil); Panegírico latino de 310, '
                                                      '6.21, sobre visão de Apolo'}],
                         'note': 'Motivação interior de um governante do século IV não é diretamente '
                                 'observável. O que se pode verificar são atos: leis, doações, '
                                 'convocação de concílios e também violência política que continuou '
                                 'existindo.'}],
     'primary_sources': [{'author': 'Lactâncio',
                          'work': 'Sobre a morte dos perseguidores',
                          'locator': '44',
                          'summary': 'Narra o sonho de Constantino, a marcação dos escudos com o '
                                     'monograma de Cristo, a saída de Maxêncio de Roma, a derrota '
                                     'junto à ponte e sua morte no Tibre.',
                          'what_it_shows': 'É o relato cristão mais próximo do fato e o mais sóbrio '
                                           'sobre o sinal: sonho e escudos, sem visão pública no céu.'},
                         {'author': 'Eusébio de Cesareia',
                          'work': 'História Eclesiástica',
                          'locator': '9.9.1-12',
                          'summary': 'Conta a vitória como livramento semelhante ao Êxodo e menciona a '
                                     'estátua de Constantino em Roma segurando o sinal da cruz, com '
                                     'inscrição que atribui a vitória a esse sinal.',
                          'what_it_shows': 'Na sua obra anterior, Eusébio ainda não conta a visão '
                                           'diurna detalhada; a ênfase é a interpretação bíblica da '
                                           'vitória.'},
                         {'author': 'Eusébio de Cesareia',
                          'work': 'Vida de Constantino',
                          'locator': '1.28-32',
                          'summary': 'Relata a visão da cruz de luz acima do sol ao meio-dia, a '
                                     'inscrição de vitória, o sonho com Cristo na noite seguinte e a '
                                     'confecção do estandarte com o monograma.',
                          'what_it_shows': 'É a origem do relato mais famoso, mas foi escrito cerca de '
                                           'vinte e cinco anos depois e com intenção de elogiar o '
                                           'imperador; Eusébio atribui a história ao próprio '
                                           'Constantino.'},
                         {'author': 'Zósimo',
                          'work': 'Nova História',
                          'locator': '2.15-16',
                          'summary': 'Autor pagão do fim do século V, hostil a Constantino, descreve a '
                                     'campanha na Itália e a derrota de Maxêncio sem atribuir a '
                                     'vitória a Cristo.',
                          'what_it_shows': 'Serve como contrapeso: a batalha e a morte de Maxêncio são '
                                           'confirmadas fora da tradição cristã, enquanto o sinal '
                                           'pertence aos relatos cristãos.'}],
     'decision': {'title': 'O que a vitória decidiu',
                  'paragraphs': ['A Ponte Mílvia decidiu quem mandava em Roma e no Ocidente: '
                                 'Constantino. Com isso, a política de perseguição perdeu seu último '
                                 'defensor na capital, e o caminho ficou aberto para o acordo com '
                                 'Licínio no ano seguinte.',
                                 'Também decidiu a linguagem pública de Constantino: ele passou a '
                                 'creditar a vitória ao Deus dos cristãos e a usar o monograma de '
                                 'Cristo como sinal imperial. Isso mudou a relação entre império e '
                                 'igreja por séculos.'],
                  'not_decided': 'Não tornou o cristianismo religião oficial, não encerrou os cultos '
                                 'pagãos, não resolveu disputas internas da igreja e não prova, por si '
                                 'só, a profundidade da fé pessoal de Constantino.'},
     'open_questions': [{'title': 'Onde e quando foi a visão relatada por Eusébio?',
                         'summary': 'Eusébio não nomeia o lugar e situa a visão durante a marcha, '
                                    'antes da batalha. Tentativas de datar e localizar com precisão '
                                    'vão além do que a fonte permite.'},
                        {'title': 'Houve um fenômeno natural por trás do relato?',
                         'summary': 'Hipóteses como halo solar são especulações modernas '
                                    'interessantes, mas não podem ser confirmadas nem refutadas a '
                                    'partir dos textos antigos.'},
                        {'title': 'Quantos soldados entenderam o sinal como cristão?',
                         'summary': 'O exército era religiosamente misto. O monograma podia ser lido '
                                    'de mais de um jeito, e não sabemos como a tropa comum o '
                                    'interpretou em 312.'}],
     'traditions': [{'label': 'Leitura majoritária (católicos, ortodoxos e evangélicos)',
                     'reading': 'Reconhecem a batalha como virada providencial que encerrou a era das '
                                'perseguições no Ocidente, aceitando que os relatos do sinal diferem e '
                                'que Constantino é figura complexa, não santo sem manchas nem mero '
                                'farsante.'},
                    {'label': 'Tradição ortodoxa e católica',
                     'reading': 'Constantino é venerado como santo e igual aos apóstolos na tradição '
                                'ortodoxa, e a visão da cruz ocupa lugar central na memória litúrgica '
                                'e artística.'},
                    {'label': 'Leitura evangélica crítica',
                     'reading': 'Muitos evangélicos agradecem o fim da perseguição, mas veem na '
                                'aliança entre cruz e espada imperial o começo de uma cristandade de '
                                'poder que cobraria preço espiritual da igreja.'}],
     'sources_note': 'A batalha e a morte de Maxêncio são atestadas por fontes cristãs e não cristãs. '
                     'O sinal é relatado de forma divergente por Lactâncio 44, próximo do fato, e por '
                     'Eusébio, Vida de Constantino 1.28-32, décadas depois e em tom de elogio. '
                     'Apresentar os dois sem fundi-los é a forma honesta de contar; nenhuma citação '
                     'literal longa foi reproduzida.'},
    'edict-milan': {'headline': 'Em 313, Constantino e Licínio concedem liberdade de culto a cristãos e a todos os '
                 'outros e mandam devolver os bens confiscados da igreja.',
     'first_layer': {'title': 'Liberdade para crer e bens devolvidos',
                     'paragraphs': ['No inverno de 312 para 313, Constantino encontrou Licínio em '
                                    'Milão, selou a aliança com o casamento de Licínio com sua irmã '
                                    'Constância e combinou uma política religiosa comum. O documento '
                                    'que chegou até nós não é uma lei assinada em Milão, mas a carta '
                                    'que Licínio mandou afixar em Nicomédia em 13 de junho de 313, '
                                    'depois de derrotar Maximino no Oriente. É essa carta que a '
                                    'tradição chama de Édito de Milão.',
                                    'O conteúdo é mais generoso que a tolerância de Galério em 311. Os '
                                    'imperadores concedem aos cristãos e a todas as outras pessoas a '
                                    'liberdade de seguir a religião que cada um escolher, para que a '
                                    'divindade celeste seja favorável ao império. As restrições '
                                    'anteriores são anuladas e os lugares de reunião e demais bens '
                                    'confiscados das comunidades cristãs devem ser devolvidos sem '
                                    'pagamento, com compensação do tesouro imperial para quem os tinha '
                                    'adquirido.',
                                    'Isso não fez do cristianismo a religião oficial. Pagãos '
                                    'continuaram cultuando, templos continuaram abertos e o Estado não '
                                    'adotou um credo. O que mudou foi o estatuto jurídico: a igreja '
                                    'saiu da ilegalidade, recuperou patrimônio como corpo reconhecido '
                                    'e passou a receber favores crescentes de Constantino.'],
                     'key_point': 'Milão, em 313, é liberdade de culto para todos mais restituição dos '
                                  'bens da igreja, não cristianismo como religião de Estado, o que só '
                                  'viria em 380.',
                     'reflection': 'Liberdade para crer é um bem que a igreja recebeu quando era '
                                   'minoria perseguida. Lembrar disso ajuda a defender a mesma '
                                   'liberdade para os outros, inclusive para quem discorda da nossa '
                                   'fé.'},
     'debated_topics': [{'title': 'Houve mesmo um édito de Milão?',
                         'question': 'O documento famoso existiu na forma que os livros escolares '
                                     'contam?',
                         'positions': [{'label': 'Leitura majoritária dos especialistas',
                                        'stance': 'Houve um acordo em Milão, mas o texto preservado é '
                                                  'a carta de Licínio aos governadores do Oriente, '
                                                  'afixada em Nicomédia. Chamar de Édito de Milão é '
                                                  'convenção útil, desde que se saiba a forma real do '
                                                  'documento.',
                                        'source_ref': 'Lactâncio, Sobre a morte dos perseguidores 48; '
                                                      'Eusébio, História Eclesiástica 10.5.1-14'},
                                       {'label': 'Leitura tradicional popular',
                                        'stance': 'Muitos resumos apresentam um único édito promulgado '
                                                  'em Milão por Constantino, apagando Licínio e a '
                                                  'carta de Nicomédia. É simplificação que distorce '
                                                  'autoria e forma, embora acerte o ano e o conteúdo '
                                                  'geral.',
                                        'source_ref': 'Comparação entre Lactâncio 45 e 48 e Eusébio, '
                                                      'História Eclesiástica 10.5'}],
                         'note': 'A divergência é sobre forma e autoria, não sobre o fato central: em '
                                 '313 a liberdade e a restituição foram ordenadas em nome dos dois '
                                 'imperadores.'},
                        {'title': 'Liberdade sincera ou passo para o privilégio?',
                         'question': 'O acordo de 313 foi neutralidade religiosa ou começo da '
                                     'cristandade imperial?',
                         'positions': [{'label': 'Texto de 313: liberdade ampla',
                                        'stance': 'A carta protege cristãos e todos os outros, sem '
                                                  'impor culto. Lida isoladamente, é uma política de '
                                                  'liberdade religiosa notavelmente ampla para o mundo '
                                                  'antigo.',
                                        'source_ref': 'Lactâncio, Sobre a morte dos perseguidores '
                                                      '48.2-6'},
                                       {'label': 'Prática seguinte: favor crescente',
                                        'stance': 'Nos anos seguintes, Constantino isentou clérigos de '
                                                  'encargos, doou recursos, construiu basílicas e '
                                                  'interveio em disputas da igreja. Licínio, por sua '
                                                  'vez, voltou a restringir cristãos no Oriente antes '
                                                  'de ser derrotado em 324.',
                                        'source_ref': 'Eusébio, História Eclesiástica 10.5.15-17, '
                                                      '10.6-7 e 10.8.8-19'}],
                         'note': 'As duas coisas são verdadeiras em sequência: o texto de 313 é de '
                                 'liberdade; a trajetória posterior foi de aproximação entre trono e '
                                 'altar, com benefícios e custos.'}],
     'primary_sources': [{'author': 'Lactâncio',
                          'work': 'Sobre a morte dos perseguidores',
                          'locator': '48',
                          'summary': 'Transcreve em latim a carta afixada por Licínio em Nicomédia em '
                                     '13 de junho de 313: liberdade de religião para cristãos e todos '
                                     'os outros, anulação das restrições e restituição gratuita dos '
                                     'bens das comunidades cristãs, com compensação a terceiros.',
                          'what_it_shows': 'É o texto central do chamado Édito de Milão e prova que a '
                                           'liberdade incluía não cristãos e que houve restituição, '
                                           'não só tolerância.'},
                         {'author': 'Eusébio de Cesareia',
                          'work': 'História Eclesiástica',
                          'locator': '10.5.1-14',
                          'summary': 'Apresenta a versão grega da mesma carta imperial, com pequenas '
                                     'diferenças de redação em relação ao latim de Lactâncio.',
                          'what_it_shows': 'Confirma o conteúdo por uma segunda transmissão e mostra '
                                           'como o documento circulou nas províncias orientais.'},
                         {'author': 'Eusébio de Cesareia',
                          'work': 'História Eclesiástica',
                          'locator': '10.5.15-17 e 10.6-7',
                          'summary': 'Preserva cartas de Constantino a autoridades da África ordenando '
                                     'a restituição dos bens das igrejas, doações ao clero e isenção '
                                     'de encargos públicos para ministros cristãos.',
                          'what_it_shows': 'Mostra a implementação prática e o início dos privilégios '
                                           'que iam além da simples liberdade de culto.'},
                         {'author': 'Eusébio de Cesareia',
                          'work': 'História Eclesiástica',
                          'locator': '10.8.8-19',
                          'summary': 'Relata que Licínio, anos depois, passou a restringir reuniões '
                                     'cristãs e a pressionar fiéis em seu território, antes da guerra '
                                     'final contra Constantino.',
                          'what_it_shows': 'Lembra que a liberdade de 313 dependia dos governantes e '
                                           'pôde ser corroída onde o imperador mudou de política.'}],
     'decision': {'title': 'O que foi decidido em 313',
                  'paragraphs': ['Foi decidido que cada pessoa poderia seguir a religião que '
                                 'escolhesse, que as ordens contra os cristãos estavam anuladas e que '
                                 'os bens confiscados das comunidades seriam devolvidos sem custo, com '
                                 'o tesouro compensando quem os detinha. A igreja passou a existir '
                                 'legalmente como corpo capaz de possuir patrimônio.',
                                 'Também ficou decidido, na prática, que os imperadores tratariam a '
                                 'religião como assunto de Estado: não mais para perseguir, mas para '
                                 'garantir o favor divino ao império por meio da liberdade e, logo '
                                 'depois, do patrocínio.'],
                  'not_decided': 'Não declarou o cristianismo religião oficial, não fechou templos '
                                 'pagãos, não proibiu outros cultos, não definiu doutrina cristã e não '
                                 'impediu que um imperador posterior, como Licínio, restringisse os '
                                 'cristãos de novo.'},
     'open_questions': [{'title': 'Qual foi o texto exato do acordo de Milão?',
                         'summary': 'Sobrevive a carta de Licínio que o implementa no Oriente. Se '
                                    'houve um documento conjunto assinado em Milão, ele não chegou até '
                                    'nós.'},
                        {'title': 'A restituição foi completa?',
                         'summary': 'As cartas mostram ordens e reclamações repetidas, sinal de que '
                                    'devolver bens esbarrou em ocupantes, burocracia e disputas locais '
                                    'cujo desfecho nem sempre conhecemos.'},
                        {'title': 'Quanto Constantino já favorecia a igreja antes de 313?',
                         'summary': 'Medidas no Ocidente logo após a Ponte Mílvia sugerem favor '
                                    'imediato, mas a sequência exata das primeiras decisões ainda é '
                                    'reconstruída a partir de cartas preservadas por Eusébio.'}],
     'traditions': [{'label': 'Leitura majoritária (católicos, ortodoxos e evangélicos)',
                     'reading': 'Celebram 313 como o fim legal da perseguição e o reconhecimento '
                                'público da igreja, reconhecendo ao mesmo tempo que o nome Édito de '
                                'Milão simplifica um acordo implementado pela carta de Licínio.'},
                    {'label': 'Tradição católica e ortodoxa',
                     'reading': 'Vê em Constantino o imperador que libertou a igreja e abriu a era dos '
                                'concílios e das grandes basílicas, com gratidão histórica pela '
                                'liberdade conquistada.'},
                    {'label': 'Leitura evangélica e anabatista crítica',
                     'reading': 'Valoriza a liberdade de consciência do texto de 313, mas alerta que o '
                                'patrocínio imperial que veio em seguida misturou igreja e poder de um '
                                'jeito que o Novo Testamento não manda.'}],
     'sources_note': 'O conteúdo de 313 é bem atestado pela carta latina em Lactâncio 48 e pela versão '
                     'grega em Eusébio, História Eclesiástica 10.5. A precisão histórica pede dizer '
                     'que o texto preservado é a carta de Licínio afixada em Nicomédia, que implementa '
                     'o acordo de Milão. Nenhuma citação literal longa foi reproduzida.'},
    'pachomian-monasticism': {'headline': 'Por volta de 320, Pacômio organiza no Egito mosteiros de vida comum, com regra, '
                 'trabalho e oração partilhados, ao lado do caminho solitário dos eremitas.',
     'first_layer': {'title': 'Servir a Deus juntos, não só sozinho no deserto',
                     'paragraphs': ['Quando a perseguição acabou, muitos cristãos egípcios buscaram '
                                    'uma vida de entrega total longe das cidades. Antão, o eremita, '
                                    'virou o símbolo do monge solitário no deserto. Pacômio, nascido '
                                    'por volta de 290 no Alto Egito, de família pagã, conheceu '
                                    'cristãos quando foi recrutado para o exército e se impressionou '
                                    'com o cuidado deles com os recrutas. Depois de batizado, aprendeu '
                                    'a vida ascética com o eremita Palamão.',
                                    'Por volta de 320, em Tabenese, às margens do Nilo, Pacômio '
                                    'começou a reunir discípulos numa comunidade cercada, com casas, '
                                    'refeições, trabalho, oração e disciplina comuns. A Vida de '
                                    'Pacômio conta uma chamada divina para permanecer ali e acolher '
                                    'muitos. Nascia o monaquismo cenobítico, de vida comum, com uma '
                                    'regra prática que organizava admissão, ofícios, comida, roupa, '
                                    'cuidado dos doentes e correção fraterna.',
                                    'A rede pacomiana cresceu para vários mosteiros masculinos e '
                                    'femininos, ligados sob uma mesma direção e reunidos em '
                                    'assembleias. Para gente simples, muitos deles camponeses coptas, '
                                    'a comunidade oferecia formação, sustento e um caminho de '
                                    'santidade sem exigir o isolamento extremo do eremita.'],
                     'key_point': 'Pacômio não inventou a busca de Deus no deserto; ele deu forma '
                                  'comunitária e duradoura a ela, mostrando que disciplina partilhada '
                                  'também é caminho espiritual.',
                     'reflection': 'Nem toda fidelidade é solitária. Há um tipo de santidade que se '
                                   'aprende na mesa comum, no trabalho repetido e em aceitar correção '
                                   'de irmãos, coisas bem próximas da vida de qualquer igreja local.'},
     'debated_topics': [{'title': 'Fuga do mundo ou serviço à igreja?',
                         'question': 'O monaquismo pacomiano era escapismo depois que a igreja ficou '
                                     'confortável com o império?',
                         'positions': [{'label': 'Leitura majoritária',
                                        'stance': 'Foi ao mesmo tempo protesto contra a acomodação e '
                                                  'forma de serviço: os mosteiros acolhiam pobres, '
                                                  'formavam cristãos, produziam bens e mantinham '
                                                  'ligação com bispos e aldeias. Pacômio, segundo a '
                                                  'Vida, evitou ser ordenado, mas não rompeu com a '
                                                  'igreja.',
                                        'source_ref': 'Vida de Pacômio (Primeira Vida Grega) 12 e 27; '
                                                      'Paládio, História Lausíaca 32'},
                                       {'label': 'Leitura crítica antiga e moderna',
                                        'stance': 'Críticos, já na Antiguidade e também hoje, apontam '
                                                  'o risco de uma igreja paralela de perfeitos, '
                                                  'desprezo do casamento e da vida comum e autoridade '
                                                  'excessiva do abade sobre os monges.',
                                        'source_ref': 'Regra de Pacômio, preceitos sobre obediência e '
                                                      'disciplina, na tradução latina de Jerônimo'}],
                         'note': 'As fontes pacomianas apresentam a comunidade como escola de caridade '
                                 'e humildade; os riscos apontados pelos críticos são reais na '
                                 'história posterior, mas não anulam a intenção original documentada.'},
                        {'title': 'A regra veio de um anjo ou cresceu com a prática?',
                         'question': 'A Regra de Pacômio foi entregue pronta por revelação ou formada '
                                     'aos poucos?',
                         'positions': [{'label': 'Tradição das Vidas',
                                        'stance': 'A Vida de Pacômio e Paládio contam que um anjo '
                                                  'entregou a Pacômio uma tábua com a regra para os '
                                                  'que viriam. É a forma hagiográfica de dizer que a '
                                                  'ordem da comunidade vinha de Deus.',
                                        'source_ref': 'Vida de Pacômio 12; Paládio, História Lausíaca '
                                                      '32.1-7'},
                                       {'label': 'Leitura histórica da regra preservada',
                                        'stance': 'A regra que chegou até nós, completa só na tradução '
                                                  'latina de Jerônimo feita em 404 a partir do grego, '
                                                  'é uma coleção de preceitos práticos que cresceu '
                                                  'conforme os problemas apareciam, em parte já sob os '
                                                  'sucessores de Pacômio.',
                                        'source_ref': 'Regra de Pacômio, prefácio de Jerônimo 1-8 e '
                                                      'conjunto dos preceitos'}],
                         'note': 'A história do anjo expressa a autoridade espiritual da regra para a '
                                 'comunidade; a análise do texto mostra crescimento gradual. As duas '
                                 'afirmações tratam de planos diferentes.'}],
     'primary_sources': [{'author': 'Autor anônimo da comunidade pacomiana',
                          'work': 'Vida de Pacômio (Primeira Vida Grega)',
                          'locator': '1-12 e 27',
                          'summary': 'Narra a origem pagã de Pacômio, o recrutamento militar, o '
                                     'contato com cristãos caridosos, o batismo, o aprendizado com '
                                     'Palamão, a chamada em Tabenese e o episódio em que ele se '
                                     'esconde para não ser ordenado por Atanásio.',
                          'what_it_shows': 'É a narrativa fundadora da comunidade; escrita com '
                                           'intenção edificante, precisa ser lida como hagiografia '
                                           'próxima dos fatos, não como biografia moderna.'},
                         {'author': 'Pacômio e seus sucessores, tradução de Jerônimo',
                          'work': 'Regra de Pacômio (Regula Pachomii)',
                          'locator': 'Prefácio de Jerônimo 1-8 e preceitos',
                          'summary': 'Jerônimo descreve casas de cerca de quarenta monges sob um '
                                     'responsável, agrupadas por ofícios, mosteiros sob um só cabeça e '
                                     'assembleias periódicas; os preceitos regulam oração, refeições, '
                                     'trabalho, vestes, doentes, viagens e correções.',
                          'what_it_shows': 'Mostra o coração prático do cenobitismo: santidade '
                                           'organizada em rotina comum, trabalho e obediência, e não '
                                           'apenas em feitos extraordinários.'},
                         {'author': 'Paládio',
                          'work': 'História Lausíaca',
                          'locator': '32.1-9',
                          'summary': 'Conta a regra entregue pelo anjo, monges vivendo em celas dentro '
                                     'de um recinto comum, refeições e orações em horários fixos e '
                                     'números grandes de monges sob a regra no seu tempo.',
                          'what_it_shows': 'Confirma, por um visitante do monaquismo egípcio, a '
                                           'estrutura comunitária e a fama da rede pacomiana por volta '
                                           'de 420.'},
                         {'author': 'Sozomeno',
                          'work': 'História Eclesiástica',
                          'locator': '3.14',
                          'summary': 'Situa Pacômio e Tabenese no quadro mais amplo do monaquismo '
                                     'egípcio, ao lado dos eremitas, como forma organizada de vida '
                                     'comum.',
                          'what_it_shows': 'Ajuda a ver que, já no século V, os historiadores da '
                                           'igreja tratavam o modelo pacomiano como uma das duas '
                                           'grandes vias monásticas.'}],
     'decision': {'title': 'O que Pacômio decidiu',
                  'paragraphs': ['Pacômio decidiu que a vida de entrega total podia ser vivida em '
                                 'comunidade estável, com regra escrita, superiores responsáveis, '
                                 'trabalho produtivo e cuidado mútuo. Em vez de cada monge inventar '
                                 'seu caminho, a comunidade inteira caminhava junta e corrigia os '
                                 'desvios.',
                                 'Também decidiu ligar os mosteiros numa rede com direção comum e '
                                 'assembleias, o que deu escala e continuidade ao movimento depois da '
                                 'sua morte, por volta de 346.'],
                  'not_decided': 'Não aboliu o eremitismo, não declarou o celibato obrigatório para '
                                 'todos os cristãos, não criou uma ordem separada da igreja e não '
                                 'resolveu para sempre a tensão entre autoridade do abade e liberdade '
                                 'do monge.'},
     'open_questions': [{'title': 'Qual a data exata da fundação de Tabenese?',
                         'summary': 'Nenhuma fonte antiga dá o ano. A data por volta de 320 é '
                                    'estimativa a partir da sequência da Vida: recrutamento, batismo, '
                                    'anos com Palamão e depois a fundação.'},
                        {'title': 'Quanto da regra preservada é do próprio Pacômio?',
                         'summary': 'O original copta sobrevive em fragmentos; a forma completa é a '
                                    'tradução latina de Jerônimo, de 404, feita de uma versão grega. '
                                    'Separar camadas de Pacômio e dos sucessores continua trabalho dos '
                                    'especialistas.'},
                        {'title': 'Como viviam os mosteiros femininos da rede?',
                         'summary': 'Sabemos que existiram e que a irmã de Pacômio, Maria, teve papel '
                                    'neles, mas as fontes preservadas falam muito mais dos mosteiros '
                                    'masculinos.'}],
     'traditions': [{'label': 'Leitura majoritária (católicos, ortodoxos e evangélicos)',
                     'reading': 'Reconhecem Pacômio como fundador do monaquismo de vida comum e sua '
                                'regra como matriz que influenciaria Basílio no Oriente e, por '
                                'Jerônimo e Cassiano, Bento no Ocidente.'},
                    {'label': 'Tradição ortodoxa e católica',
                     'reading': 'Venera Pacômio como santo e pai dos cenobitas; a vida comum sob regra '
                                'continua sendo forma viva de consagração nas duas tradições.'},
                    {'label': 'Leitura evangélica',
                     'reading': 'Muitos evangélicos não adotam mosteiros nem celibato obrigatório, mas '
                                'reconhecem no modelo pacomiano lições de discipulado, disciplina, '
                                'trabalho e cuidado mútuo aplicáveis à igreja local.'}],
     'sources_note': 'O dossiê pacomiano é amplo e multilíngue: Vidas em copta, grego e latim, a Regra '
                     'completa só na tradução latina de Jerônimo de 404 e relatos de visitantes como '
                     'Paládio. Datas de nascimento, fundação e morte são aproximadas porque as Vidas '
                     'não dão anos. Nenhuma citação literal longa foi reproduzida.'},
    'nicaea-canon-27-context': {'headline': 'Niceia, em 325, aprovou vinte cânones disciplinares; o chamado cânon 27 pertence a '
                 'coleções posteriores atribuídas ao concílio e trata de evitar pessoas excomungadas.',
     'first_layer': {'title': 'Um cânon que Niceia não escreveu',
                     'paragraphs': ['O Concílio de Niceia, reunido em 325, é famoso pelo credo que '
                                    'confessou o Filho como da mesma substância do Pai contra o ensino '
                                    'de Ário. Menos conhecida é a sua parte disciplinar: os bispos '
                                    'aprovaram vinte cânones, regras práticas sobre ordenações, '
                                    'penitência dos que tinham caído na perseguição, limites entre '
                                    'bispos, usura de clérigos e oração em pé aos domingos, entre '
                                    'outros temas.',
                                    'Com o tempo, coleções de cânones de vários concílios circularam '
                                    'juntas, e cópias posteriores passaram a atribuir a Niceia muito '
                                    'mais regras do que as vinte originais. Uma coleção em árabe '
                                    'chegou a oitenta cânones atribuídos a Niceia, e outra versão a '
                                    'oitenta e quatro. Nessas listas, o cânon 27 manda evitar a pessoa '
                                    'excomungada, não receber dela a oferta e excomungar também quem '
                                    'não a evita.',
                                    'Portanto, citar o cânon 27 como decisão de Niceia em 325 é erro '
                                    'de atribuição. O tema, porém, é antigo e real: a igreja dos '
                                    'primeiros séculos tratava a excomunhão com seriedade, como '
                                    'separação da comunhão e da mesa, e discutia até onde ia o '
                                    'afastamento no convívio comum.'],
                     'key_point': 'Os vinte cânones são o que Niceia aprovou; o cânon 27 das coleções '
                                  'árabes posteriores mostra a disciplina de excomunhão de séculos '
                                  'seguintes vestida com a autoridade de Niceia.',
                     'reflection': 'Conferir a fonte antes de citar protege a igreja de dois erros: '
                                   'obedecer a regra que ninguém aprovou e desprezar a disciplina '
                                   'verdadeira que a Escritura e a igreja antiga levaram a sério.'},
     'debated_topics': [{'title': 'Quantos cânones Niceia aprovou?',
                         'question': 'Foram vinte, setenta ou oitenta cânones?',
                         'positions': [{'label': 'Leitura majoritária dos especialistas e das igrejas',
                                        'stance': 'Vinte cânones, presentes nas coleções gregas e '
                                                  'latinas mais antigas e recebidos no Oriente e no '
                                                  'Ocidente. Os demais são atribuições posteriores, '
                                                  'alguns referentes a situações claramente depois de '
                                                  '325.',
                                        'source_ref': 'Cânones de Niceia 1-20; excursão sobre o número '
                                                      'dos cânones nicenos em NPNF, série 2, vol. 14'},
                                       {'label': 'Tradição de coleções orientais posteriores',
                                        'stance': 'Algumas coleções em árabe e tradições do Oriente '
                                                  'transmitiram setenta, oitenta ou oitenta e quatro '
                                                  'cânones sob o nome de Niceia, sinal do prestígio do '
                                                  'concílio como fonte de autoridade disciplinar.',
                                        'source_ref': 'Títulos dos cânones árabes atribuídos ao '
                                                      'Concílio de Niceia, cânones 1-80, em NPNF, '
                                                      'série 2, vol. 14'}],
                         'note': 'A explicação mais aceita é o crescimento das coleções: cânones de '
                                 'concílios posteriores foram copiados em seguida aos de Niceia e, com '
                                 'o tempo, a fronteira entre eles se perdeu em algumas tradições.'},
                        {'title': 'Evitar o excomungado: até onde?',
                         'question': 'A disciplina antiga mandava cortar todo convívio com quem estava '
                                     'excomungado?',
                         'positions': [{'label': 'Disciplina rigorosa das coleções posteriores',
                                        'stance': 'O cânon 27 atribuído manda evitar o excomungado, '
                                                  'recusar sua oferta e punir quem não o evita. A '
                                                  'lógica era proteger a comunhão e levar o pecador ao '
                                                  'arrependimento pelo peso da separação.',
                                        'source_ref': 'Cânones árabes atribuídos a Niceia, cânon 27 '
                                                      '(título preservado)'},
                                       {'label': 'Disciplina com revisão e misericórdia nos cânones '
                                                 'autênticos',
                                        'stance': 'O cânon 5 autêntico de Niceia manda que '
                                                  'excomungados por um bispo não sejam recebidos por '
                                                  'outro, mas também ordena sínodos provinciais duas '
                                                  'vezes por ano para rever excomunhões injustas ou '
                                                  'por mesquinharia. Os cânones 11 a 14 regulam '
                                                  'penitência e readmissão dos caídos, inclusive na '
                                                  'hora da morte.',
                                        'source_ref': 'Cânones de Niceia 5 e 11-14'}],
                         'note': 'A igreja antiga combinava firmeza e caminho de volta: separação real '
                                 'da comunhão, revisão de abusos e readmissão de quem se arrependia. '
                                 'Ler só a parte rigorosa distorce o quadro.'}],
     'primary_sources': [{'author': 'Bispos reunidos em Niceia',
                          'work': 'Cânones do Concílio de Niceia',
                          'locator': '5 e 11-14',
                          'summary': 'O cânon 5 trata dos excomungados e manda rever as excomunhões em '
                                     'sínodos provinciais semestrais; os cânones 11 a 14 regulam a '
                                     'penitência e a readmissão dos que caíram durante a perseguição, '
                                     'com atenção aos moribundos.',
                          'what_it_shows': 'Mostra a disciplina autêntica de 325: separação séria, mas '
                                           'com revisão contra abusos e porta aberta para a '
                                           'restauração.'},
                         {'author': 'Bispos reunidos em Niceia',
                          'work': 'Cânones do Concílio de Niceia',
                          'locator': '1-20 (conjunto)',
                          'summary': 'Os vinte cânones tratam de ordenações, conduta de clérigos, '
                                     'limites de jurisdição, recepção de grupos dissidentes e oração '
                                     'em pé aos domingos e no Pentecostes.',
                          'what_it_shows': 'Delimita o que Niceia de fato legislou; não há cânon 21 em '
                                           'diante no conjunto recebido pelas coleções antigas.'},
                         {'author': 'Coleção árabe posterior, tradutores Francisco Turriano e Abraão '
                                    'Echellense',
                          'work': 'Títulos dos cânones árabes atribuídos ao Concílio de Niceia',
                          'locator': 'Cânon 27, dentro da lista de 80 títulos',
                          'summary': 'O título do cânon 27 manda evitar o excomungado, não receber '
                                     'dele a oferta e excomungar quem não o evita. A lista inteira '
                                     'mistura temas de épocas posteriores a 325.',
                          'what_it_shows': 'É a fonte exata do chamado cânon 27 e, ao mesmo tempo, a '
                                           'prova de que ele pertence a uma coleção expandida, não ao '
                                           'concílio de 325.'},
                         {'author': 'Bispos da África reunidos em Cartago',
                          'work': 'Carta sinodal ao papa Bonifácio',
                          'locator': 'Cartago, 419',
                          'summary': 'Ao contestar uma apelação a Roma apoiada num suposto cânon de '
                                     'Niceia, os bispos africanos pediram cópias autênticas ao Oriente '
                                     'e confirmaram que o cânon citado, na verdade de Sárdica, não '
                                     'estava entre os de Niceia.',
                          'what_it_shows': 'Mostra que já no século V a igreja precisava conferir '
                                           'atribuições nicenas e que o prestígio de Niceia atraía '
                                           'cânones de outras origens.'}],
     'decision': {'title': 'O que Niceia decidiu, e o que não decidiu',
                  'paragraphs': ['Niceia decidiu vinte regras disciplinares para ordenar a vida da '
                                 'igreja depois da perseguição, incluindo como tratar excomungados com '
                                 'revisão semestral e como readmitir os caídos arrependidos. Essas '
                                 'decisões moldaram o direito canônico do Oriente e do Ocidente.',
                                 'O cânon 27 das coleções árabes não foi decidido em Niceia. Ele '
                                 'registra uma disciplina posterior, mais rigorosa no convívio com '
                                 'excomungados, que buscou autoridade sob o nome do concílio mais '
                                 'prestigiado da época.'],
                  'not_decided': 'Niceia não aprovou oitenta cânones, não legislou sobre patriarcados '
                                 'na forma posterior, não tratou de heresias de séculos seguintes e '
                                 'não mandou, no texto autêntico, o afastamento social total descrito '
                                 'no cânon 27 atribuído.'},
     'open_questions': [{'title': 'De onde veio exatamente o cânon 27 atribuído?',
                         'summary': 'A coleção árabe reúne materiais de várias origens e épocas. '
                                    'Identificar a fonte precisa de cada cânon extra continua difícil '
                                    'e, para muitos deles, impossível com os manuscritos atuais.'},
                        {'title': 'Como a excomunhão funcionava na prática das aldeias?',
                         'summary': 'Os cânones dizem o ideal disciplinar, mas sabemos pouco sobre o '
                                    'convívio diário entre excomungados, familiares e vizinhos nas '
                                    'comunidades comuns.'},
                        {'title': 'Por que o nome de Niceia atraiu tantas regras?',
                         'summary': 'Prestígio do primeiro concílio imperial e costume de copiar '
                                    'coleções em sequência explicam boa parte, mas a história de cada '
                                    'coleção oriental tem lacunas documentais.'}],
     'traditions': [{'label': 'Leitura majoritária (católicos, ortodoxos e evangélicos)',
                     'reading': 'Recebem os vinte cânones como os autênticos de Niceia e tratam as '
                                'listas expandidas como atribuições posteriores, úteis para conhecer a '
                                'disciplina de séculos seguintes, sem autoridade nicena.'},
                    {'label': 'Tradição ortodoxa e católica canônica',
                     'reading': 'Os vinte cânones seguem citados no direito canônico das duas '
                                'tradições; cânones posteriores valem, quando valem, pela autoridade '
                                'dos concílios e coleções que os receberam, não por serem de Niceia.'},
                    {'label': 'Leitura evangélica',
                     'reading': 'Evangélicos em geral não se submetem aos cânones como lei, mas '
                                'reconhecem neles testemunho histórico de como a igreja antiga '
                                'praticava disciplina, revisão de abusos e restauração dos '
                                'arrependidos, temas presentes no Novo Testamento.'}],
     'sources_note': 'A autenticidade dos vinte cânones e o caráter posterior das listas de 70, 80 e '
                     '84 cânones são consenso amplamente documentado, com os títulos árabes '
                     'preservados em NPNF, série 2, vol. 14. O conteúdo do cânon 27 é conhecido pelo '
                     'título preservado nessa coleção; por isso ele é resumido, não citado como texto '
                     'de 325.'},
    'edict-thessalonica': {'headline': 'Em 27 de fevereiro de 380, Teodósio e seus coimperadores ordenam que todos os povos '
                 'sigam a fé nicena, confessando Pai, Filho e Espírito Santo em igual majestade.',
     'first_layer': {'title': 'A fé de Niceia vira lei do império',
                     'paragraphs': ['Sessenta e sete anos depois da liberdade de 313, o pêndulo chegou '
                                    'ao outro extremo. O édito conhecido pelas palavras iniciais '
                                    'latinas Cunctos populos, emitido em Tessalônica em 27 de '
                                    'fevereiro de 380 em nome de Graciano, Valentiniano II e Teodósio '
                                    'I e dirigido ao povo de Constantinopla, declara a vontade '
                                    'imperial de que todos os povos governados pelo império pratiquem '
                                    'a religião transmitida pelo apóstolo Pedro aos romanos, '
                                    'professada então por Dâmaso de Roma e Pedro de Alexandria.',
                                    'O texto define essa fé como crer na única divindade do Pai, do '
                                    'Filho e do Espírito Santo, em igual majestade e santa Trindade. '
                                    'Quem seguisse essa lei receberia o nome de cristãos católicos; os '
                                    'demais seriam julgados dementes e insensatos, carregariam a '
                                    'infâmia da heresia, suas reuniões não poderiam chamar-se igrejas '
                                    'e ficariam sujeitos primeiro ao juízo divino e depois à punição '
                                    'imperial.',
                                    'O édito não fechou templos pagãos de uma vez nem converteu o '
                                    'império por decreto. Mas mudou o princípio: o Estado passou a '
                                    'definir qual cristianismo era o legítimo e a tratar os outros '
                                    'como fora da lei. No ano seguinte, o Concílio de Constantinopla '
                                    'confirmaria essa fé e Teodósio entregaria as igrejas da capital '
                                    'aos bispos nicenos.'],
                     'key_point': 'Tessalônica, em 380, é o momento em que a fé nicena deixa de ser '
                                  'apenas confessada pela igreja e passa a ser imposta como norma pelo '
                                  'Estado.',
                     'reflection': 'A verdade do evangelho não precisa de decreto para ser verdade. '
                                   'Quando a fé vira lei, ela pode ganhar prédios e perder o coração; '
                                   'lembrar disso guarda a igreja de confundir vitória cultural com '
                                   'fidelidade.'},
     'debated_topics': [{'title': 'Religião de Estado ou apenas definição de ortodoxia?',
                         'question': 'O édito de 380 criou oficialmente uma igreja estatal?',
                         'positions': [{'label': 'Leitura majoritária',
                                        'stance': 'Sim, no sentido decisivo: pela primeira vez uma lei '
                                                  'imperial define a fé cristã correta, reserva o nome '
                                                  'de católicos aos que a professam e ameaça os demais '
                                                  'com punição. É o marco jurídico do cristianismo '
                                                  'niceno como religião do Estado.',
                                        'source_ref': 'Código Teodosiano 16.1.2'},
                                       {'label': 'Leitura que enfatiza os limites do texto',
                                        'stance': 'O édito é dirigido ao povo de Constantinopla, não '
                                                  'contém ainda o aparato de proibições contra pagãos '
                                                  'e heréticos que viria em leis posteriores e sua '
                                                  'aplicação dependia de medidas seguintes, como a lei '
                                                  'de 381 que entregou igrejas aos bispos nicenos '
                                                  'nomeados.',
                                        'source_ref': 'Código Teodosiano 16.1.2 (endereçamento) e '
                                                      '16.1.3'}],
                         'note': 'As duas leituras se completam: o princípio da religião oficial nasce '
                                 'em 380; a máquina de enforcement foi montada nos anos seguintes.'},
                        {'title': 'Vitória da verdade ou começo da coerção cristã?',
                         'question': 'Como avaliar teologicamente o édito?',
                         'positions': [{'label': 'Leitura tradicional favorável',
                                        'stance': 'Para muitos cristãos antigos e tradições '
                                                  'posteriores, Teodósio defendeu a fé apostólica '
                                                  'contra o arianismo que tinha dominado cortes e '
                                                  'igrejas por décadas, e o édito protegeu a confissão '
                                                  'trinitária que a igreja já cria.',
                                        'source_ref': 'Sozomeno, História Eclesiástica 7.4; Teodoreto, '
                                                      'História Eclesiástica 5.6-8'},
                                       {'label': 'Leitura crítica',
                                        'stance': 'Outros veem aqui a inversão perigosa: a igreja '
                                                  'antes perseguida passa a contar com o braço do '
                                                  'Estado contra dissidentes, abrindo caminho para '
                                                  'séculos de coerção religiosa feita em nome de '
                                                  'Cristo.',
                                        'source_ref': 'Código Teodosiano 16.1.2 (ameaça de punição) e '
                                                      'leis posteriores do livro 16'}],
                         'note': 'É possível confessar a fé trinitária do édito como verdadeira e, ao '
                                 'mesmo tempo, julgar errado o método de impô-la por lei. As tradições '
                                 'cristãs divergem justamente nesse ponto.'}],
     'primary_sources': [{'author': 'Imperadores Graciano, Valentiniano II e Teodósio I',
                          'work': 'Édito Cunctos populos, preservado no Código Teodosiano',
                          'locator': '16.1.2, Tessalônica, 27 de fevereiro de 380',
                          'summary': 'Ordena que todos os povos sigam a religião transmitida por Pedro '
                                     'aos romanos e professada por Dâmaso e Pedro de Alexandria, '
                                     'confessando Pai, Filho e Espírito Santo em igual majestade; '
                                     'reserva o nome de cristãos católicos a esses e ameaça os demais '
                                     'com infâmia e punição.',
                          'what_it_shows': 'É o texto legal central: curto, direto e com definição '
                                           'doutrinária dentro da lei, algo impensável em 313.'},
                         {'author': 'Imperadores Graciano, Valentiniano II e Teodósio I',
                          'work': 'Constituição imperial preservada no Código Teodosiano',
                          'locator': '16.1.3, 10 de janeiro de 381',
                          'summary': 'Determina que as igrejas sejam entregues aos bispos que '
                                     'confessam a fé nicena, nomeando bispos de referência em várias '
                                     'regiões como critério de comunhão.',
                          'what_it_shows': 'Mostra a aplicação prática do princípio de 380: prédios e '
                                           'reconhecimento oficial passam a depender da confissão '
                                           'aprovada pelo Estado.'},
                         {'author': 'Sozomeno',
                          'work': 'História Eclesiástica',
                          'locator': '7.4',
                          'summary': 'Narra o batismo de Teodósio durante uma doença em Tessalônica e '
                                     'sua decisão de favorecer a fé nicena e afastar os arianos das '
                                     'igrejas.',
                          'what_it_shows': 'Liga o édito à trajetória pessoal e política de Teodósio, '
                                           'recém-chegado ao poder no Oriente após o desastre de '
                                           'Adrianópolis em 378.'},
                         {'author': 'Sócrates Escolástico',
                          'work': 'História Eclesiástica',
                          'locator': '5.6-7',
                          'summary': 'Conta a chegada de Teodósio a Constantinopla, a expulsão do '
                                     'bispo ariano Demófilo por não aceitar a fé nicena e a entrega '
                                     'das igrejas aos nicenos.',
                          'what_it_shows': 'Mostra o efeito concreto na capital: mudança de bispos e '
                                           'de posse das igrejas por decisão imperial.'}],
     'decision': {'title': 'O que o édito decidiu',
                  'paragraphs': ['O édito decidiu que a fé nicena, definida como a única divindade de '
                                 'Pai, Filho e Espírito Santo em igual majestade, seria a religião '
                                 'reconhecida pelo império, e que só seus professantes levariam '
                                 'oficialmente o nome de cristãos católicos.',
                                 'Também decidiu que dissidência doutrinária passaria a ser assunto de '
                                 'lei penal, e não apenas de debate e disciplina interna da igreja. '
                                 'Esse princípio orientou a legislação religiosa dos séculos '
                                 'seguintes.'],
                  'not_decided': 'Não aboliu de imediato os cultos pagãos, não fechou todos os '
                                 'templos, não converteu a população por decreto, não definiu todos os '
                                 'detalhes da doutrina trinitária e não encerrou as disputas, que '
                                 'continuaram dentro e fora das fronteiras do império.'},
     'open_questions': [{'title': 'Quem redigiu o texto e com que intenção imediata?',
                         'summary': 'O édito fala em nome de três imperadores, mas foi emitido por '
                                    'Teodósio no Oriente. Quanto houve de iniciativa dele, de '
                                    'conselheiros eclesiásticos e de negociação com o Ocidente ainda '
                                    'se discute.'},
                        {'title': 'Como foi recebido fora de Constantinopla?',
                         'summary': 'O endereçamento é ao povo da capital, em linguagem universal. A '
                                    'recepção em províncias arianas ou majoritariamente pagãs é '
                                    'conhecida só por medidas posteriores.'},
                        {'title': 'O batismo de Teodósio influenciou a data?',
                         'summary': 'As fontes ligam doença, batismo e decisão religiosa no mesmo '
                                    'período em Tessalônica, mas a cronologia exata entre batismo e '
                                    'édito é debatida.'}],
     'traditions': [{'label': 'Leitura majoritária (católicos, ortodoxos e evangélicos)',
                     'reading': 'Confessam a fé trinitária definida no édito como a fé apostólica, '
                                'reconhecendo 380 como marco da cristianização oficial do império e '
                                'debatendo entre si a legitimidade de impô-la por lei.'},
                    {'label': 'Tradição ortodoxa e católica',
                     'reading': 'Teodósio é lembrado como defensor da ortodoxia nicena e o édito como '
                                'proteção pública da fé contra o arianismo, dentro de uma visão de '
                                'cooperação entre império e igreja.'},
                    {'label': 'Leitura evangélica e de igrejas livres',
                     'reading': 'Muitos evangélicos, batistas e anabatistas veem em 380 o ponto de '
                                'virada para a cristandade coercitiva e defendem que a fé deve ser '
                                'professada livremente, sem imposição do Estado.'}],
     'sources_note': 'O texto do édito sobrevive no Código Teodosiano 16.1.2, compilado no século V a '
                     'partir das leis imperiais; a data e o local constam da própria subscrição da '
                     'lei. Os relatos de Sozomeno e Sócrates são do século V e escrevem a partir da '
                     'vitória nicena. Nenhuma citação literal longa foi reproduzida.'},
    'constantinople': {'headline': 'Em 381, cerca de cento e cinquenta bispos orientais reunidos em Constantinopla '
                 'reafirmam Niceia, confessam o Espírito Santo como Senhor e doador da vida e dão à '
                 'capital honra logo depois de Roma.',
     'first_layer': {'title': 'O credo completado e uma capital reconhecida',
                     'paragraphs': ['Um ano depois do édito de Tessalônica, Teodósio convocou os '
                                    'bispos do Oriente para Constantinopla. Cerca de cento e cinquenta '
                                    'bispos nicenos se reuniram a partir de maio de 381, com a tarefa '
                                    'de confirmar a fé de Niceia, encerrar décadas de domínio ariano '
                                    'nas igrejas orientais e dar um bispo à capital. Trinta e seis '
                                    'bispos do partido macedoniano, que aceitavam a divindade do Filho '
                                    'mas negavam a do Espírito Santo, foram convidados, recusaram a '
                                    'fórmula nicena e se retiraram.',
                                    'O concílio reafirmou a fé dos trezentos e dezoito padres de '
                                    'Niceia e anatematizou as heresias contrárias, incluindo arianos, '
                                    'pneumatomacos, os que combatiam o Espírito, e apolinaristas. O '
                                    'credo associado ao concílio confessa o Espírito Santo como Senhor '
                                    'e doador da vida, que procede do Pai e, com o Pai e o Filho, é '
                                    'adorado e glorificado. É esse texto, niceno-constantinopolitano, '
                                    'que a maior parte das igrejas históricas recita até hoje.',
                                    'Nos cânones, o concílio proibiu bispos de interferir fora de suas '
                                    'regiões e declarou que o bispo de Constantinopla teria a '
                                    'prerrogativa de honra depois do bispo de Roma, porque '
                                    'Constantinopla é a Nova Roma. Nasceu ali uma tensão duradoura: a '
                                    'ordem entre as grandes sedes passava a ser argumentada também '
                                    'pela importância política da cidade, e não só pela tradição '
                                    'apostólica.'],
                     'key_point': 'Constantinopla, em 381, completou a confissão trinitária ao '
                                  'defender a divindade do Espírito Santo e, ao mesmo tempo, elevou a '
                                  'capital imperial na ordem de honra da igreja.',
                     'reflection': 'Confessar o Espírito Santo como Senhor muda a oração e a vida: ele '
                                   'não é uma força impessoal, mas Deus presente que dá vida à igreja. '
                                   'A doutrina certa, aqui, protege uma experiência verdadeira de '
                                   'Deus.'},
     'debated_topics': [{'title': 'O credo de 381 foi mesmo escrito pelo concílio?',
                         'question': 'O texto recitado hoje saiu da reunião de 381 ou foi atribuído a '
                                     'ela depois?',
                         'positions': [{'label': 'Leitura majoritária das igrejas',
                                        'stance': 'O credo é o do concílio dos cento e cinquenta '
                                                  'padres, como o Concílio de Calcedônia o apresentou '
                                                  'em 451 ao colocá-lo ao lado do credo de Niceia. A '
                                                  'igreja o recebeu assim por séculos e ele expressa a '
                                                  'fé defendida em 381.',
                                        'source_ref': 'Definição de Calcedônia (451), que cita o credo '
                                                      'dos cento e cinquenta padres de Constantinopla'},
                                       {'label': 'Observação histórica dos especialistas',
                                        'stance': 'As atas e o tomo doutrinário de 381 se perderam, e '
                                                  'a carta e os cânones preservados não contêm o '
                                                  'credo. O texto pode ter origem em credo batismal '
                                                  'anterior, adotado e confirmado pelo concílio, e só '
                                                  'aparece citado com clareza em Calcedônia, setenta '
                                                  'anos depois.',
                                        'source_ref': 'Carta sinodal de Constantinopla a Teodósio e '
                                                      'cânones 1-4; Sócrates, História Eclesiástica '
                                                      '5.8'}],
                         'note': 'A dúvida é sobre a redação e a transmissão do texto, não sobre a fé '
                                 'que ele expressa, que corresponde ao que os bispos de 381 defenderam '
                                 'contra os pneumatomacos.'},
                        {'title': 'Honra depois de Roma: reconhecimento ou ambição política?',
                         'question': 'O cânon 3 foi justo reconhecimento da Nova Roma ou começo de '
                                     'rivalidade entre sedes?',
                         'positions': [{'label': 'Leitura oriental',
                                        'stance': 'Constantinopla era a capital e sede do imperador e '
                                                  'do senado; dar-lhe o segundo lugar de honra, depois '
                                                  'de Roma, apenas reconhecia a realidade e organizava '
                                                  'a igreja do Oriente.',
                                        'source_ref': 'Cânones de Constantinopla (381), cânon 3'},
                                       {'label': 'Leitura romana posterior',
                                        'stance': 'Roma resistiu por séculos a fundamentar precedência '
                                                  'na importância política da cidade, defendendo que a '
                                                  'ordem das sedes vinha da tradição apostólica de '
                                                  'Pedro, Paulo e Marcos. O cânon 3 não foi aceito de '
                                                  'imediato no Ocidente.',
                                        'source_ref': 'Cânones de Constantinopla (381), cânon 3, lido '
                                                      'com a recepção ocidental posterior registrada '
                                                      'nas coleções canônicas'}],
                         'note': 'O cânon fala de prerrogativa de honra, não ainda de jurisdição '
                                 'universal. A disputa sobre seu alcance atravessaria os séculos e '
                                 'alimentaria o afastamento entre Oriente e Ocidente.'}],
     'primary_sources': [{'author': 'Bispos reunidos em Constantinopla',
                          'work': 'Cânones do Concílio de Constantinopla',
                          'locator': '1-3',
                          'summary': 'O cânon 1 mantém firme a fé de Niceia e anatematiza arianos, '
                                     'pneumatomacos, apolinaristas e outros; o cânon 2 proíbe bispos '
                                     'de atuar fora de suas regiões; o cânon 3 dá ao bispo de '
                                     'Constantinopla a prerrogativa de honra depois do de Roma, por '
                                     'ser a Nova Roma.',
                          'what_it_shows': 'Resume as duas frentes do concílio: doutrina trinitária '
                                           'defendida e ordem eclesiástica redesenhada em torno da '
                                           'capital.'},
                         {'author': 'Bispos reunidos em Constantinopla',
                          'work': 'Carta sinodal ao imperador Teodósio',
                          'locator': 'Constantinopla, 381',
                          'summary': 'Os bispos relatam que ratificaram a fé de Niceia, condenaram as '
                                     'heresias contrárias, ordenaram bispos e elaboraram cânones, '
                                     'pedindo a confirmação imperial do que foi feito.',
                          'what_it_shows': 'Mostra a relação nova entre concílio e imperador: a igreja '
                                           'decide a fé e pede ao Estado que a confirme e a faça '
                                           'valer.'},
                         {'author': 'Gregório de Nazianzo',
                          'work': 'Orações',
                          'locator': '42.20-27',
                          'summary': 'No discurso de despedida aos cento e cinquenta bispos, Gregório, '
                                     'que presidira o concílio após a morte de Melécio e renunciara à '
                                     'sé da capital em meio a contestações, se despede da cidade e do '
                                     'cargo.',
                          'what_it_shows': 'É a voz de um participante central e revela que, por trás '
                                           'da confissão solene, houve disputa pessoal e política pela '
                                           'sé de Constantinopla.'},
                         {'author': 'Sócrates Escolástico',
                          'work': 'História Eclesiástica',
                          'locator': '5.8',
                          'summary': 'Narra a convocação pelo imperador, a presença dos cento e '
                                     'cinquenta bispos, a retirada dos trinta e seis macedonianos, a '
                                     'morte de Melécio, a renúncia de Gregório e a escolha de '
                                     'Nectário, ainda não batizado, para a sé da capital.',
                          'what_it_shows': 'É a narrativa histórica principal do concílio, escrita '
                                           'décadas depois; as atas oficiais se perderam, e dependemos '
                                           'de historiadores como Sócrates, Sozomeno e Teodoreto.'}],
     'decision': {'title': 'O que o concílio decidiu',
                  'paragraphs': ['O concílio decidiu manter a fé de Niceia como norma, condenar as '
                                 'leituras que negavam a plena divindade do Filho ou do Espírito Santo '
                                 'e confessar o Espírito como Senhor e doador da vida, adorado e '
                                 'glorificado com o Pai e o Filho. Com isso, a confissão trinitária '
                                 'ganhou a forma que atravessaria os séculos.',
                                 'Decidiu também reorganizar a ordem da igreja oriental: limites de '
                                 'atuação dos bispos e o segundo lugar de honra para Constantinopla, '
                                 'depois de Roma. Doutrina e geografia eclesiástica foram definidas '
                                 'juntas.'],
                  'not_decided': 'Não resolveu a relação exata entre as naturezas de Cristo, questão '
                                 'que explodiria no século seguinte, não incluiu a cláusula do '
                                 'Filioque, acréscimo ocidental posterior ao credo, não obteve '
                                 'aceitação imediata de Roma para o cânon 3 e não reuniu o Ocidente, '
                                 'sendo inicialmente um concílio oriental só depois reconhecido como '
                                 'ecumênico.'},
     'open_questions': [{'title': 'O que dizia o tomo doutrinário perdido?',
                         'summary': 'O documento com as definições e anátemas do concílio não '
                                    'sobreviveu. Reconstruímos seu conteúdo pelos cânones, pela carta '
                                    'a Teodósio e pela carta sinodal de 382.'},
                        {'title': 'Quantos cânones são de 381?',
                         'summary': 'As coleções gregas transmitem sete cânones, mas os três últimos '
                                    'são atribuídos por muitos especialistas ao sínodo de 382. Os '
                                    'quatro primeiros são os mais seguros para 381.'},
                        {'title': 'Quando o concílio virou ecumênico?',
                         'summary': 'Em 381 era uma reunião oriental convocada pelo imperador. Seu '
                                    'reconhecimento como segundo concílio ecumênico se consolidou '
                                    'depois, sobretudo a partir de Calcedônia, em 451.'}],
     'traditions': [{'label': 'Leitura majoritária (católicos, ortodoxos e evangélicos históricos)',
                     'reading': 'Recebem Constantinopla como segundo concílio ecumênico e o credo '
                                'niceno-constantinopolitano como confissão comum da fé trinitária, '
                                'recitada na liturgia e afirmada nas confissões históricas.'},
                    {'label': 'Tradição ortodoxa',
                     'reading': 'Defende o texto do credo sem o Filioque e lê o cânon 3 como '
                                'fundamento da posição de Constantinopla na ordem das sedes, em tensão '
                                'histórica com as pretensões romanas.'},
                    {'label': 'Tradição católica romana e evangélica ocidental',
                     'reading': 'Recita o credo com o Filioque, acrescentado no Ocidente séculos '
                                'depois, e muitos evangélicos o afirmam como resumo fiel da fé '
                                'bíblica, mesmo sem atribuir aos concílios autoridade igual à da '
                                'Escritura.'}],
     'sources_note': 'As atas de 381 se perderam; o que resta são os cânones, a carta a Teodósio, o '
                     'discurso de despedida de Gregório de Nazianzo e as narrativas de Sócrates, '
                     'Sozomeno e Teodoreto, escritas décadas depois. O credo é conhecido na forma '
                     'citada por Calcedônia em 451. Nenhuma citação literal longa foi reproduzida.'},
    'jerome-vulgate': {'debated_topics': [{'note': 'O debate não era entre fé e incredulidade: os dois queriam o texto '
                                 'fiel. A diferença estava no peso dado ao original hebraico de um '
                                 'lado e ao uso eclesial consagrado da Septuaginta do outro — tensão '
                                 'que reaparece em cada nova tradução até hoje.',
                         'positions': [{'label': 'Jerônimo: a verdade hebraica',
                                        'source_ref': 'Jerônimo, prefácios às traduções do Antigo '
                                                      'Testamento (ex.: prefácio ao Pentateuco e o '
                                                      'chamado Prólogo Galeato)',
                                        'stance': 'Jerônimo defendeu voltar ao hebraico como fonte, '
                                                  'argumentando que uma tradução deve ser conferida no '
                                                  'original e que os textos gregos divergiam entre si. '
                                                  'Ele chamou esse princípio de hebraica veritas, a '
                                                  '“verdade hebraica”.'},
                                       {'label': 'Agostinho: cautela pastoral',
                                        'source_ref': 'Agostinho, Carta 71 a Jerônimo, 3–5',
                                        'stance': 'Agostinho temia que abandonar a Septuaginta, texto '
                                                  'conhecido e citado nas igrejas, gerasse confusão '
                                                  'entre os fiéis e afastasse latinos e gregos. Ele '
                                                  'relatou o tumulto numa igreja do norte da África '
                                                  'quando a nova tradução de Jonas trocou a planta '
                                                  'conhecida por outra palavra.'}],
                         'question': 'Para o Antigo Testamento, a base mais fiel é o texto hebraico ou '
                                     'a antiga tradução grega, a Septuaginta, usada pelos apóstolos e '
                                     'pelas igrejas do Oriente?',
                         'title': 'Traduzir do hebraico ou da Septuaginta?'},
                        {'note': 'É aqui que nasce boa parte da diferença atual entre Bíblias '
                                 'católicas e ortodoxas, que incluem esses livros (deuterocanônicos), '
                                 'e Bíblias protestantes, que seguem a lista hebraica de Jerônimo para '
                                 'o Antigo Testamento.',
                         'positions': [{'label': 'Jerônimo: distinção de nível',
                                        'source_ref': 'Jerônimo, Prólogo Galeato (prefácio a Samuel e '
                                                      'Reis)',
                                        'stance': 'No Prólogo Galeato, Jerônimo listou os livros do '
                                                  'cânon hebraico e tratou os demais como livros '
                                                  '“apócrifos” no sentido de fora dessa lista, úteis '
                                                  'para edificação, mas não para firmar doutrina. '
                                                  'Mesmo assim, traduziu alguns deles, como Tobias e '
                                                  'Judite, a pedido de amigos.'},
                                       {'label': 'Agostinho e as igrejas do Ocidente: uso amplo',
                                        'source_ref': 'Agostinho, A doutrina cristã 2.8.13; cânones de '
                                                      'Cartago (397)',
                                        'stance': 'Agostinho e os concílios africanos incluíram esses '
                                                  'livros na lista das Escrituras lidas na igreja, '
                                                  'seguindo o uso herdado da Septuaginta e da tradição '
                                                  'latina.'}],
                         'question': 'Livros como Tobias, Judite, Sabedoria e 1–2 Macabeus, presentes '
                                     'na tradição grega e latina, mas ausentes do cânon hebraico, '
                                     'devem ser lidos como Escritura no mesmo nível?',
                         'title': 'E os livros que estão na Septuaginta, mas não na Bíblia hebraica?'}],
     'decision': {'not_decided': 'Não se decidiu de uma vez o cânon do Antigo Testamento nem se '
                                 'encerrou a discussão sobre a Septuaginta: o Oriente grego continuou '
                                 'com ela, e o Ocidente latino conviveu por séculos com versões '
                                 'antigas misturadas à de Jerônimo. Nem todo livro da Vulgata final é '
                                 'tradução dele — alguns, como Sabedoria e Eclesiástico, permaneceram '
                                 'na versão latina antiga.',
                  'paragraphs': ['Não houve um concílio que decretasse a Vulgata. O que aconteceu foi '
                                 'um processo: a revisão dos evangelhos (383) e a tradução do Antigo '
                                 'Testamento do hebraico (c. 390–405) foram ganhando espaço nas '
                                 'igrejas latinas, copiadas e corrigidas ao longo dos séculos, até se '
                                 'tornarem o texto comum do Ocidente. Só muito depois, no Concílio de '
                                 'Trento (1546), a Igreja Católica declarou a Vulgata “autêntica” para '
                                 'uso público.',
                                 'Também ficou estabelecido um princípio que atravessou as tradições: '
                                 'a tradução deve prestar contas às línguas originais. Mesmo quem '
                                 'discordou de Jerônimo na época acabou reconhecendo o valor de '
                                 'conferir o texto nas fontes.'],
                  'title': 'O que ficou estabelecido'},
     'first_layer': {'key_point': 'A Vulgata nasceu de um retorno às fontes: evangelhos revistos pelo '
                                  'grego e Antigo Testamento traduzido do hebraico, num trabalho que '
                                  'só aos poucos se tornou o texto latino padrão do Ocidente.',
                     'paragraphs': ['Em 382, o bispo de Roma, Dâmaso, encarregou Jerônimo de rever as '
                                    'traduções latinas dos evangelhos, que circulavam em versões '
                                    'diferentes e nem sempre fiéis. Jerônimo comparou o latim antigo '
                                    'com manuscritos gregos e fez uma revisão cuidadosa, concluída por '
                                    'volta de 383. Depois, já vivendo em Belém, ele foi além: entre '
                                    'cerca de 390 e 405, traduziu a maior parte do Antigo Testamento '
                                    'diretamente do hebraico, e não da antiga tradução grega chamada '
                                    'Septuaginta, como era o costume.',
                                    'O trabalho de Jerônimo não virou de imediato “a” Bíblia oficial '
                                    'de todo mundo. Sua tradução conviveu por séculos com as versões '
                                    'latinas antigas e foi sendo copiada, misturada e corrigida. Com o '
                                    'tempo, essa forma latina passou a ser chamada de Vulgata — '
                                    'palavra ligada a “comum, divulgada” — e tornou-se a Bíblia padrão '
                                    'das igrejas do Ocidente latino por mais de mil anos, base de '
                                    'pregação, liturgia e das primeiras traduções para línguas '
                                    'europeias.',
                                    'O gesto de Jerônimo continua instrutivo: ele amava a Escritura o '
                                    'bastante para voltar às fontes, aprender línguas difíceis e '
                                    'aceitar ser corrigido pelo texto. Ao mesmo tempo, sua obra mostra '
                                    'que toda tradução envolve escolhas — e que a igreja sempre '
                                    'precisou conferir suas Bíblias com os originais.'],
                     'reflection': 'Você lê a Bíblia numa tradução — e isso é um presente de séculos '
                                   'de trabalho paciente. Que tal, de vez em quando, comparar duas '
                                   'traduções do mesmo trecho e perguntar o que cada uma tentou '
                                   'preservar?',
                     'title': 'Uma Bíblia latina refeita a partir das fontes'},
     'headline': 'Jerônimo volta às línguas originais e a tradução latina que ele preparou molda a '
                 'Bíblia do Ocidente por mais de mil anos',
     'open_questions': [{'summary': 'Os evangelhos são revisão dele; grande parte do Antigo '
                                    'Testamento, tradução dele do hebraico; mas há livros e trechos '
                                    'vindos do latim antigo e revisões posteriores. Reconstruir '
                                    'exatamente o texto que saiu das mãos de Jerônimo continua sendo '
                                    'trabalho de especialistas.',
                         'title': 'Quanto da Vulgata é mesmo de Jerônimo?'},
                        {'summary': 'O hebraico que Jerônimo leu em Belém era próximo do texto '
                                    'massorético que conhecemos, mas não idêntico em todos os pontos. '
                                    'Comparar suas escolhas com os manuscritos do Mar Morto ajuda a '
                                    'conhecer a história do texto bíblico.',
                         'title': 'Qual texto hebraico Jerônimo tinha em mãos?'}],
     'primary_sources': [{'author': 'Jerônimo',
                          'locator': 'Praefatio in Evangelia (383)',
                          'summary': 'Jerônimo explica que, a pedido de Dâmaso, comparou as versões '
                                     'latinas correntes com manuscritos gregos para corrigir erros de '
                                     'copistas e tradutores, com o cuidado de não mudar o que já '
                                     'estava bem traduzido.',
                          'what_it_shows': 'Mostra o método da revisão: nem reescrever tudo, nem '
                                           'aceitar qualquer cópia — conferir o latim pelo grego.',
                          'work': 'Prefácio aos Evangelhos, dedicado a Dâmaso'},
                         {'author': 'Jerônimo',
                          'locator': 'Prologus Galeatus',
                          'summary': 'Jerônimo apresenta a lista dos livros da Bíblia hebraica como um '
                                     '“capacete” (galea) para o leitor se defender nas discussões, e '
                                     'distingue esses livros dos que estão fora da lista hebraica.',
                          'what_it_shows': 'É a fonte clássica da posição de Jerônimo sobre o cânon do '
                                           'Antigo Testamento e da palavra “apócrifo” nesse debate.',
                          'work': 'Prólogo Galeato (prefácio aos livros de Samuel e Reis)'},
                         {'author': 'Jerônimo',
                          'locator': 'Epistula 57, 5–6 (395)',
                          'summary': 'Jerônimo defende traduzir sentido por sentido, e não palavra por '
                                     'palavra, citando o exemplo dos tradutores antigos — com a '
                                     'ressalva de que, na Escritura, até a ordem das palavras carrega '
                                     'mistério e pede reverência.',
                          'what_it_shows': 'Mostra que o debate sobre tradução literal ou por sentido '
                                           'é antigo e que Jerônimo pensava nele com profundidade.',
                          'work': 'Carta a Pamáquio sobre a melhor maneira de traduzir'},
                         {'author': 'Agostinho',
                          'locator': 'Epistula 71, 3–5 (c. 403)',
                          'summary': 'Agostinho pede que Jerônimo prefira traduzir da Septuaginta '
                                     'grega e conta o episódio de Oea, onde a nova palavra para a '
                                     'planta de Jonas causou protesto na congregação acostumada ao '
                                     'texto antigo.',
                          'what_it_shows': 'Mostra o lado pastoral da questão: mudar a palavra da '
                                           'Bíblia que o povo conhece tem custo real na vida da '
                                           'igreja.',
                          'work': 'Carta a Jerônimo'}],
     'sources_note': 'Fontes primárias citadas por obra e trecho verificáveis: prefácios e cartas de '
                     'Jerônimo e a Carta 71 de Agostinho. Os resumos são paráfrases; nenhuma citação '
                     'literal longa foi reproduzida. Datas de conclusão das traduções são aproximadas, '
                     'como na literatura especializada.',
     'traditions': [{'label': 'Leitura majoritária — católicos',
                     'reading': 'A Igreja Católica honra Jerônimo como doutor da Igreja e padroeiro '
                                'dos estudiosos da Bíblia. Trento declarou a Vulgata autêntica, e hoje '
                                'a Nova Vulgata é o texto latino oficial, embora as traduções '
                                'católicas atuais sejam feitas das línguas originais.'},
                    {'label': 'Ortodoxos',
                     'reading': 'As igrejas ortodoxas mantêm a Septuaginta como texto do Antigo '
                                'Testamento, valorizando seu uso apostólico e litúrgico. Respeitam '
                                'Jerônimo como santo e erudito, mas não seguiram sua opção pelo '
                                'hebraico como base principal.'},
                    {'label': 'Protestantes e evangélicos',
                     'reading': 'A Reforma retomou o princípio de Jerônimo de voltar às fontes — '
                                'hebraico e grego — e sua lista do Antigo Testamento. Ao mesmo tempo, '
                                'protestantes criticaram erros da Vulgata e produziram traduções novas '
                                'a partir dos originais.'}]},
    'carthage-canon': {'debated_topics': [{'note': 'As duas coisas são verdadeiras ao mesmo tempo: havia um uso '
                                 'consolidado e houve um ato de autoridade que o fixou por escrito. A '
                                 'discussão honesta é sobre o peso de cada elemento, não sobre um '
                                 'deles excluir o outro.',
                         'positions': [{'label': 'Reconhecimento de um uso anterior',
                                        'source_ref': 'Atanásio, Carta Festal 39 (367); cânones de '
                                                      'Cartago (397)',
                                        'stance': 'Os livros listados já eram lidos, citados e '
                                                  'copiados havia muito tempo; listas parecidas '
                                                  'aparecem antes, como a Carta Festal 39 de Atanásio '
                                                  '(367), com os mesmos 27 livros do Novo Testamento. '
                                                  'Cartago organizou e confirmou esse uso para sua '
                                                  'região.'},
                                       {'label': 'Decisão com autoridade real',
                                        'source_ref': 'Cânones de Cartago III (397), cânone da lista '
                                                      'de livros; reafirmação de 419',
                                        'stance': 'Mesmo reconhecendo um uso, o concílio exerceu '
                                                  'autoridade: determinou o que podia ser lido na '
                                                  'igreja “sob o nome de Escritura divina” e o que '
                                                  'devia ficar de fora, e a lista foi depois '
                                                  'reafirmada em Cartago em 419 e enviada a Roma.'}],
                         'question': 'A lista de Cartago foi uma decisão que criou a Bíblia ou o '
                                     'reconhecimento oficial de livros que as igrejas já tratavam como '
                                     'Escritura?',
                         'title': 'O concílio criou o cânon ou reconheceu um uso?'},
                        {'note': 'O desacordo é antigo e atravessa os séculos com argumentos sérios '
                                 'dos dois lados. O que não se sustenta é dizer que esses livros foram '
                                 '“acrescentados” de repente na Idade Média ou, ao contrário, que '
                                 'ninguém na igreja antiga fez distinção alguma.',
                         'positions': [{'label': 'Sim, na lista sem distinção',
                                        'source_ref': 'Cânones de Cartago (397); Agostinho, A doutrina '
                                                      'cristã 2.8.13',
                                        'stance': 'Cartago e Agostinho apresentam a lista sem separar '
                                                  'esses livros numa categoria inferior: são lidos na '
                                                  'igreja como Escritura. Essa linha foi confirmada '
                                                  'para os católicos em Trento (1546).'},
                                       {'label': 'Úteis, mas em outro nível',
                                        'source_ref': 'Atanásio, Carta Festal 39; Jerônimo, Prólogo '
                                                      'Galeato',
                                        'stance': 'Atanásio e Jerônimo distinguiam os livros do cânon '
                                                  'hebraico dos livros “lidos” para edificação. A '
                                                  'Reforma protestante seguiu essa distinção, '
                                                  'chamando-os de apócrifos: podem ser lidos, mas não '
                                                  'firmam doutrina.'}],
                         'question': 'Tobias, Judite, Sabedoria, Eclesiástico, Baruque e 1–2 Macabeus, '
                                     'incluídos na lista de Cartago, são Escritura no mesmo sentido '
                                     'que Gênesis ou Isaías?',
                         'title': 'Os livros deuterocanônicos têm o mesmo nível?'}],
     'decision': {'not_decided': 'Cartago foi um concílio regional, não um concílio ecumênico de toda '
                                 'a cristandade: o Oriente grego seguiu com suas próprias listas, em '
                                 'geral ainda mais amplas no Antigo Testamento. Também não se decidiu '
                                 'ali o texto ou a tradução oficial, nem se encerrou para sempre a '
                                 'discussão sobre os deuterocanônicos, retomada com força na Reforma.',
                  'paragraphs': ['Para as igrejas do norte da África e, por influência, do Ocidente '
                                 'latino, ficou fixada uma lista: o Antigo Testamento amplo da '
                                 'tradição grega e latina e os 27 livros do Novo Testamento. A lista '
                                 'foi reafirmada em Cartago em 419 e comunicada ao bispo de Roma, e '
                                 'reaparece séculos depois na definição católica de Trento.',
                                 'O critério também ficou claro: cânon não é lista de livros '
                                 'favoritos, mas reconhecimento dos livros recebidos pelas igrejas '
                                 'como palavra de Deus, lidos publicamente e transmitidos desde os '
                                 'apóstolos.'],
                  'title': 'O que ficou estabelecido'},
     'first_layer': {'key_point': 'Cartago (397) reconheceu por escrito a lista de livros lidos como '
                                  'Escritura nas igrejas africanas e latinas: 27 livros do Novo '
                                  'Testamento e um Antigo Testamento amplo, na linha da Septuaginta.',
                     'paragraphs': ['No fim do século IV, as igrejas já liam, havia gerações, um '
                                    'conjunto reconhecível de livros. Mas ainda havia dúvidas '
                                    'práticas: que livros podem ser lidos publicamente no culto como '
                                    'Escritura? Quais ficam de fora? Em 397, bispos reunidos em '
                                    'Cartago, no norte da África — região de Agostinho — aprovaram uma '
                                    'lista de livros do Antigo e do Novo Testamento para a leitura nas '
                                    'igrejas.',
                                    'A lista de Cartago traz os 27 livros do Novo Testamento que hoje '
                                    'todas as tradições cristãs reconhecem, incluindo Hebreus e '
                                    'Apocalipse, sobre os quais já houve hesitação em alguns lugares. '
                                    'No Antigo Testamento, ela segue o uso amplo herdado da '
                                    'Septuaginta grega e da tradição latina, incluindo Tobias, Judite, '
                                    'Sabedoria, Eclesiástico e 1–2 Macabeus.',
                                    'Cartago não inventou a Bíblia nem fechou o assunto para o mundo '
                                    'inteiro num único ato. O concílio reconheceu e organizou o que as '
                                    'igrejas já recebiam. Entender isso ajuda a ler a história do '
                                    'cânon sem dois exageros: nem “a igreja inventou a Bíblia num '
                                    'concílio”, nem “a lista sempre foi óbvia e nunca foi discutida”.'],
                     'reflection': 'A Bíblia que você abre chegou até você porque igrejas reais, ao '
                                   'longo de séculos, leram, copiaram e discerniram esses livros. Isso '
                                   'muda o modo de você receber cada página?',
                     'title': 'Uma lista para saber o que ler na igreja'},
     'headline': 'Em Cartago, bispos do norte da África listam os livros lidos como Escritura — a '
                 'lista que o Ocidente latino seguiria',
     'open_questions': [{'summary': 'Sabemos que a lista africana influenciou o Ocidente, mas os '
                                    'caminhos concretos — cópias, cartas, uso litúrgico — são '
                                    'reconstruídos a partir de fragmentos. A relação precisa entre '
                                    'Hipona (393), Cartago (397) e Cartago (419) depende de coleções '
                                    'de cânones transmitidas depois.',
                         'title': 'Como exatamente a lista circulou e foi recebida?'},
                        {'summary': 'As listas dos bispos nem sempre descrevem tudo o que era lido nas '
                                    'comunidades. Livros hoje fora do cânon circularam e foram '
                                    'estimados em alguns lugares, e reconstruir essa vida real, além '
                                    'das listas oficiais, continua sendo tarefa dos historiadores.',
                         'title': 'Qual era a prática real das igrejas comuns?'}],
     'primary_sources': [{'author': 'Concílio de Cartago III',
                          'locator': 'Cânone da lista de livros (397), preservado no Codex Canonum '
                                     'Ecclesiae Africanae; numeração varia conforme a coleção',
                          'summary': 'O cânone enumera os livros do Antigo e do Novo Testamento que '
                                     'podem ser lidos na igreja como Escritura divina, incluindo os '
                                     'deuterocanônicos e os 27 livros do Novo Testamento.',
                          'what_it_shows': 'É o documento central do evento: a lista oficial das '
                                           'igrejas africanas, depois influente em todo o Ocidente '
                                           'latino.',
                          'work': 'Cânones do concílio'},
                         {'author': 'Agostinho',
                          'locator': 'De doctrina christiana 2.8.13 (c. 397)',
                          'summary': 'Agostinho apresenta a lista completa dos livros canônicos '
                                     'praticamente idêntica à de Cartago e explica o critério: '
                                     'preferir os livros recebidos por todas as igrejas, ou pela '
                                     'maioria e pelas mais importantes.',
                          'what_it_shows': 'Mostra o raciocínio por trás da lista: recepção pelas '
                                           'igrejas, não gosto pessoal.',
                          'work': 'A doutrina cristã'},
                         {'author': 'Atanásio de Alexandria',
                          'locator': 'Carta Festal 39 (367), trecho da lista de livros',
                          'summary': 'Trinta anos antes de Cartago, Atanásio lista os mesmos 27 livros '
                                     'do Novo Testamento e um Antigo Testamento mais próximo da lista '
                                     'hebraica, colocando livros como Sabedoria e Tobias entre os '
                                     '“lidos” para instrução, e não entre os canônicos.',
                          'what_it_shows': 'Mostra que o Novo Testamento já estava consolidado e que a '
                                           'divergência antiga concentrava-se no Antigo Testamento.',
                          'work': 'Carta Festal 39'},
                         {'author': 'Jerônimo',
                          'locator': 'Prologus Galeatus (prefácio a Samuel e Reis)',
                          'summary': 'Jerônimo defende a lista hebraica do Antigo Testamento e trata '
                                     'os livros fora dela como não pertencentes ao cânon, ainda que '
                                     'alguns fossem lidos nas igrejas.',
                          'what_it_shows': 'Mostra que, na mesma época de Cartago, um dos maiores '
                                           'estudiosos da Bíblia sustentava posição diferente sobre o '
                                           'Antigo Testamento.',
                          'work': 'Prólogo Galeato'}],
     'sources_note': 'Fontes primárias citadas por obra e trecho: cânones de Cartago (a numeração do '
                     'cânone varia entre coleções), Agostinho, Atanásio e Jerônimo. Resumos em '
                     'paráfrase, sem citação literal longa. Contagens de livros do Antigo Testamento '
                     'variam conforme o modo de agrupar livros (ex.: Jeremias e Lamentações).',
     'traditions': [{'label': 'Leitura majoritária — católicos',
                     'reading': 'A Igreja Católica reconhece na lista de Cartago a mesma lista '
                                'definida em Trento: 46 livros no Antigo Testamento (contando de modo '
                                'próprio) e 27 no Novo, incluindo os deuterocanônicos como Escritura '
                                'inspirada.'},
                    {'label': 'Ortodoxos',
                     'reading': 'As igrejas ortodoxas recebem o Antigo Testamento da Septuaginta, em '
                                'geral com lista ainda um pouco mais ampla que a de Cartago '
                                '(incluindo, por exemplo, 3 Macabeus em algumas tradições), sem ter '
                                'definido o cânon com a mesma rigidez jurídica de Trento.'},
                    {'label': 'Protestantes e evangélicos',
                     'reading': 'Protestantes concordam com Cartago nos 27 livros do Novo Testamento, '
                                'mas seguem Jerônimo e a lista hebraica no Antigo Testamento (39 '
                                'livros). Os deuterocanônicos são tratados como apócrifos: leitura '
                                'histórica e edificante possível, sem autoridade doutrinária.'}]},
    'sack-of-rome-410': {'debated_topics': [{'note': 'As duas leituras captam algo verdadeiro: o trauma simbólico foi '
                                 'enorme e, ao mesmo tempo, Roma não acabou em 410. Confundir o choque '
                                 'com destruição total distorce tanto a história quanto a resposta de '
                                 'Agostinho.',
                         'positions': [{'label': 'Choque civilizacional',
                                        'source_ref': 'Jerônimo, Epistula 127, 12–13 (a Principia)',
                                        'stance': 'Contemporâneos como Jerônimo descreveram o '
                                                  'acontecimento em tons de luto profundo, como se o '
                                                  'mundo tivesse desabado. Para quem viveu a época, o '
                                                  'impacto simbólico foi imenso, mesmo que a cidade '
                                                  'não tenha sido arrasada.'},
                                       {'label': 'Violência real, mas continuidade',
                                        'source_ref': 'Orósio, História contra os pagãos 7.39',
                                        'stance': 'Fontes como Orósio registram que os visigodos, em '
                                                  'grande parte cristãos arianos, pouparam quem se '
                                                  'refugiou nas basílicas dos apóstolos Pedro e Paulo '
                                                  'e que a cidade se recuperou nos anos seguintes. O '
                                                  'Império do Ocidente continuou existindo até 476.'}],
                         'question': 'O saque de 410 destruiu Roma e encerrou uma era, ou foi um '
                                     'episódio violento, mas limitado, após o qual a cidade continuou '
                                     'funcionando?',
                         'title': 'Ruptura total ou saque limitado?'},
                        {'note': 'Agostinho recusou a teologia do “Deus protege nosso império se '
                                 'formos fiéis”. Para ele, justos e injustos sofrem os mesmos '
                                 'desastres terrenos, e a diferença está no destino final, não na '
                                 'imunidade histórica.',
                         'positions': [{'label': 'A acusação pagã e a resposta de Agostinho',
                                        'source_ref': 'Agostinho, A cidade de Deus, prefácio e 1.1–7; '
                                                      '2.3',
                                        'stance': 'Pagãos diziam que os deuses abandonaram Roma depois '
                                                  'que o cristianismo os expulsou. Agostinho respondeu '
                                                  'que Roma já sofrera desastres muito antes do '
                                                  'cristianismo e que os deuses antigos nunca '
                                                  'protegeram ninguém; a queda de cidades não prova '
                                                  'abandono divino.'},
                                       {'label': 'Leitura moral e providencial dos contemporâneos',
                                        'source_ref': 'Agostinho, Sermão 81; Orósio, História contra '
                                                      'os pagãos 7.39',
                                        'stance': 'Pregadores e cronistas cristãos também leram o '
                                                  'saque como juízo sobre a corrupção e o orgulho '
                                                  'romanos, chamando os fiéis ao arrependimento em vez '
                                                  'de ao desespero.'}],
                         'question': 'Roma caiu porque abandonou os deuses antigos, porque os cristãos '
                                     'eram fracos, ou por razões que não cabem numa explicação simples '
                                     'de castigo e recompensa?',
                         'title': 'De quem foi a culpa — e o que Deus estava fazendo?'}],
     'decision': {'not_decided': 'O saque não decidiu o fim do Império Romano do Ocidente, que só '
                                 'terminou em 476, nem o destino de Roma como sede episcopal, que '
                                 'continuou. Também não resolveu a relação entre igreja e poder '
                                 'político, que seria renegociada por séculos.',
                  'paragraphs': ['Não houve decreto nem concílio em 410: o “resultado” do saque foi '
                                 'uma clarificação teológica. Na resposta de Agostinho, ficou '
                                 'estabelecido para o Ocidente cristão que a igreja não se identifica '
                                 'com nenhum império e que a providência de Deus não se mede pela '
                                 'sobrevivência de capitais.',
                                 'Também ficou visível que os “bárbaros” invasores já eram, em grande '
                                 'parte, cristãos — ainda que arianos — e que o futuro da fé no '
                                 'Ocidente passaria por esses povos novos, não apenas pela velha '
                                 'Roma.'],
                  'title': 'O que o saque revelou'},
     'first_layer': {'key_point': 'O saque de Roma (410) foi menos um fim de mundo e mais uma crise de '
                                  'sentido: ele forçou os cristãos a distinguir o reino de Deus de '
                                  'qualquer império terreno.',
                     'paragraphs': ['Em 24 de agosto de 410, as tropas visigodas de Alarico entraram '
                                    'em Roma e saquearam a cidade por três dias. Roma já não era a '
                                    'capital administrativa do Império havia mais de um século, mas '
                                    'continuava sendo o símbolo máximo do mundo romano — a “cidade '
                                    'eterna”. Vê-la saqueada por um exército estrangeiro causou um '
                                    'choque profundo em todo o Mediterrâneo.',
                                    'Muitos pagãos culparam os cristãos: Roma teria caído porque '
                                    'abandonou os deuses antigos que a protegiam. Muitos cristãos, por '
                                    'sua vez, ficaram abalados e perguntaram onde estava Deus. Foi '
                                    'para responder a essa crise que Agostinho escreveu A cidade de '
                                    'Deus, uma das obras mais influentes da história cristã: nenhum '
                                    'império terreno é o reino de Deus, e a história não se confunde '
                                    'com a sorte de uma cidade, por maior que ela seja.',
                                    'O saque de 410 não foi o fim do Império Romano do Ocidente — isso '
                                    'só viria décadas depois — nem destruiu Roma por completo. Mas ele '
                                    'expôs uma verdade que a igreja precisava reaprender: a fé cristã '
                                    'não é um seguro de proteção para impérios, e Deus continua Deus '
                                    'quando as estruturas que pareciam eternas ruem.'],
                     'reflection': 'Quando algo que parecia sólido desaba — um país, uma instituição, '
                                   'um plano de vida —, a pergunta de 410 volta: minha fé estava '
                                   'apoiada em Deus ou na estrutura que caiu?',
                     'title': 'O dia em que Roma, a “cidade eterna”, foi saqueada'},
     'headline': 'Visigodos saqueiam Roma em 410 e o choque abala a fé de muitos: onde está Deus '
                 'quando a cidade “eterna” cai?',
     'open_questions': [{'summary': 'As fontes antigas têm intenções claras — lamentar, defender, '
                                    'minimizar — e os números de mortos, cativos e tesouros levados '
                                    'variam. A arqueologia ajuda, mas não fecha todas as contas do que '
                                    'Roma perdeu em 410.',
                         'title': 'Qual foi a escala real da destruição e das perdas?'},
                        {'summary': 'Alarico negociou por anos com o governo imperial buscando posição '
                                    'e terras para seu povo dentro do império, não simplesmente '
                                    'destruí-lo. Até que ponto o saque foi plano ou fracasso de '
                                    'negociação continua sendo discutido.',
                         'title': 'O que Alarico realmente queria?'}],
     'primary_sources': [{'author': 'Agostinho de Hipona',
                          'locator': 'De civitate Dei, prefácio e livro 1, capítulos 1–7 (iniciada c. '
                                     '413)',
                          'summary': 'Agostinho responde aos que culpavam o cristianismo pelo saque: '
                                     'lembra que os invasores pouparam refugiados nas basílicas '
                                     'cristãs, algo incomum na guerra antiga, e desenvolve a distinção '
                                     'entre a cidade terrena e a cidade de Deus.',
                          'what_it_shows': 'É a grande interpretação cristã do acontecimento e a fonte '
                                           'da distinção entre reino de Deus e império terreno.',
                          'work': 'A cidade de Deus'},
                         {'author': 'Orósio',
                          'locator': 'Historiae adversus paganos 7.39 (c. 417)',
                          'summary': 'Orósio, discípulo de Agostinho, narra a entrada de Alarico, o '
                                     'saque de três dias, a proteção aos refugiados nas igrejas e a '
                                     'retirada dos visigodos, minimizando a destruição em comparação '
                                     'com desastres do passado pagão.',
                          'what_it_shows': 'Mostra como um contemporâneo cristão contou os fatos — com '
                                           'intenção apologética declarada, o que pede leitura '
                                           'crítica.',
                          'work': 'História contra os pagãos'},
                         {'author': 'Jerônimo',
                          'locator': 'Epistula 127, 12–13 (412)',
                          'summary': 'De Belém, Jerônimo lamenta a queda de Roma e a dispersão de '
                                     'refugiados, descrevendo o choque de quem via a cidade-símbolo do '
                                     'mundo tomada e saqueada.',
                          'what_it_shows': 'Registra o impacto emocional e simbólico do saque sobre os '
                                           'cristãos da época, longe do campo de batalha.',
                          'work': 'Carta a Principia'},
                         {'author': 'Agostinho de Hipona',
                          'locator': 'Sermo 81, 8–9 (c. 410–411)',
                          'summary': 'Pregando logo depois do saque, Agostinho enfrenta a pergunta '
                                     '“por que Deus permitiu?” e recusa tanto o desespero quanto a '
                                     'ideia de que os cristãos teriam direito a proteção especial '
                                     'neste mundo.',
                          'what_it_shows': 'Mostra a resposta pastoral imediata, antes da grande obra '
                                           'teórica: consolo sem promessa falsa.',
                          'work': 'Sermão 81'}],
     'sources_note': 'Fontes primárias citadas por obra e trecho: Agostinho, Orósio e Jerônimo, todos '
                     'contemporâneos ou quase. Resumos em paráfrase, sem citação literal longa. As '
                     'intenções apologéticas das fontes são nomeadas para leitura crítica.',
     'traditions': [{'label': 'Leitura majoritária — católicos e protestantes ocidentais',
                     'reading': 'A tradição ocidental lê 410 sobretudo com Agostinho: a cidade de Deus '
                                'não é Roma nem qualquer Estado, e a fé não promete imunidade '
                                'histórica. Essa leitura moldou tanto o pensamento católico medieval '
                                'quanto a teologia política protestante.'},
                    {'label': 'Ortodoxos',
                     'reading': 'Para o Oriente, cuja capital Constantinopla não caiu, o saque de Roma '
                                'confirmou a fragilidade do Ocidente e reforçou a ideia de uma “nova '
                                'Roma” cristã no Bósforo — leitura que também precisaria ser corrigida '
                                'pela história, séculos depois.'},
                    {'label': 'Evangélicos brasileiros hoje',
                     'reading': 'A lição mais citada é o alerta contra identificar o reino de Deus com '
                                'um país, um governo ou uma cultura “cristã”. Quando estruturas caem, '
                                'a fé que estava nelas cai junto; a que está em Deus permanece.'}]},
    'ephesus': {'debated_topics': [{'note': 'Historiadores debatem até hoje quanto da condenação foi teologia e '
                                 'quanto foi rivalidade entre Alexandria, Constantinopla e Antioquia. '
                                 'O acordo cristológico de 1994 entre a Igreja Católica e a Igreja '
                                 'Assíria do Oriente reconheceu fé comum em Cristo apesar da história '
                                 'dividida — sem apagar o desacordo sobre 431.',
                         'positions': [{'label': 'A leitura de Cirilo e de Éfeso',
                                        'source_ref': 'Cirilo de Alexandria, Terceira Carta a '
                                                      'Nestório, com os Doze Anatematismos',
                                        'stance': 'Cirilo argumentou que a linguagem de Nestório '
                                                  'separava o homem Jesus do Verbo divino, como se '
                                                  'Deus apenas habitasse um homem. Seus Doze '
                                                  'Anatematismos condenaram qualquer divisão de Cristo '
                                                  'em dois sujeitos.'},
                                       {'label': 'A defesa de Nestório e da Igreja do Oriente',
                                        'source_ref': 'Nestório, O Bazar de Heráclides (escrito '
                                                      'posterior, transmitido em siríaco)',
                                        'stance': 'Nestório, em escritos posteriores, afirmou '
                                                  'confessar um só Cristo, Deus e homem, e disse que '
                                                  'sua resistência era ao uso impróprio do título, não '
                                                  'à divindade de Jesus. A Igreja Assíria do Oriente, '
                                                  'que o venera como mestre, sustenta que ele foi '
                                                  'condenado sem ser devidamente ouvido e que sua fé '
                                                  'não dividia Cristo.'}],
                         'question': 'Nestório ensinou de fato que há dois “filhos” em Cristo, ou foi '
                                     'vítima de terminologia diferente e de política eclesiástica?',
                         'title': 'Nestório dividia Cristo em dois?'},
                        {'note': 'Entender esse ponto evita dois mal-entendidos comuns: o título não '
                                 'coloca Maria acima de Deus nem faz dela fonte da divindade; ele '
                                 'protege a confissão de que Jesus é um só.',
                         'positions': [{'label': 'É uma afirmação cristológica',
                                        'source_ref': 'Cirilo de Alexandria, Segunda Carta a Nestório',
                                        'stance': 'Cirilo insistiu que ninguém diz que a natureza '
                                                  'divina começou em Maria. O título afirma que aquele '
                                                  'que nasceu dela é, pessoalmente, Deus Filho; por '
                                                  'isso ela é mãe de Deus segundo a carne.'},
                                       {'label': 'O receio de Nestório',
                                        'source_ref': 'Nestório, Carta a Cirilo e sermões sobre o '
                                                      'título (preservados nas atas e em citações)',
                                        'stance': 'Nestório temia que o título, sem explicações, '
                                                  'fizesse o povo pensar que a divindade teve começo '
                                                  'ou sofreu como divindade, e preferia linguagem que '
                                                  'distinguisse as naturezas.'}],
                         'question': 'Chamar Maria de “Mãe de Deus” significa que ela é origem da '
                                     'divindade, ou é uma afirmação sobre a identidade do filho que '
                                     'ela gerou?',
                         'title': 'O título Theotokos é sobre Maria ou sobre Cristo?'}],
     'decision': {'not_decided': 'Éfeso não resolveu como falar com precisão das duas naturezas de '
                                 'Cristo depois da união — essa seria a crise de Calcedônia, vinte '
                                 'anos depois. Também não reconciliou as igrejas que rejeitaram o '
                                 'procedimento do concílio: a Igreja do Oriente, fora do Império '
                                 'Romano, nunca aceitou a deposição de Nestório.',
                  'paragraphs': ['Éfeso condenou e depôs Nestório e afirmou que Maria é Theotokos, Mãe '
                                 'de Deus, porque o filho que ela gerou é pessoalmente o Filho de Deus '
                                 'feito homem. A Fórmula de Reunião de 433 confirmou esse núcleo com '
                                 'linguagem aceita também pelos antioquenos.',
                                 'Ficou estabelecido que não se pode dividir Jesus em um homem e um '
                                 'Deus apenas associados: o mesmo e único Cristo é quem nasce, cresce, '
                                 'sofre, morre e ressuscita.'],
                  'title': 'O que ficou estabelecido'},
     'first_layer': {'key_point': 'Éfeso (431) afirmou o título Theotokos para proteger a unidade de '
                                  'Cristo: um só Jesus, verdadeiramente Deus e verdadeiramente homem, '
                                  'nascido de Maria.',
                     'paragraphs': ['No início do século V, uma discussão sobre como falar de Maria '
                                    'virou uma discussão sobre quem é Jesus. Nestório, patriarca de '
                                    'Constantinopla, resistia ao título Theotokos, “Mãe de Deus” '
                                    '(literalmente, “aquela que gerou Deus”), preferindo expressões '
                                    'como “mãe de Cristo”. Cirilo de Alexandria respondeu que, se '
                                    'Maria gerou Jesus e Jesus é Deus, recusar o título acabava '
                                    'dividindo Jesus em dois: um homem comum e o Filho de Deus apenas '
                                    '“ligado” a ele.',
                                    'Em 431, bispos se reuniram em Éfeso. A sessão principal, '
                                    'presidida por Cirilo, condenou e depôs Nestório antes da chegada '
                                    'dos bispos da Síria, liderados por João de Antioquia, que então '
                                    'realizaram sua própria sessão e depuseram Cirilo. Houve confusão, '
                                    'pressão imperial e dois sínodos rivais — a história real foi bem '
                                    'menos arrumada que os resumos.',
                                    'No fim, prevaleceu a confissão de Cirilo: Jesus Cristo é um só '
                                    'sujeito, o Filho de Deus feito homem, e por isso Maria pode e '
                                    'deve ser chamada Mãe de Deus. Dois anos depois, em 433, Cirilo e '
                                    'João de Antioquia selaram uma fórmula de reconciliação. O ponto '
                                    'central de Éfeso não é exaltar Maria por si mesma, mas proteger a '
                                    'unidade de Cristo: quem nasceu, sofreu e morreu na cruz é o '
                                    'próprio Filho de Deus, em carne verdadeira.'],
                     'reflection': 'Quando você confessa Jesus, você o imagina como um só, Deus que se '
                                   'fez homem de verdade — ou como um homem especialmente ligado a '
                                   'Deus? Éfeso diz que essa diferença muda tudo, inclusive a cruz.',
                     'title': '“Mãe de Deus”: um título sobre Jesus, antes de ser sobre Maria'},
     'headline': 'Em Éfeso (431), a igreja confessa Maria como Mãe de Deus para afirmar que Jesus é um '
                 'só, verdadeiramente Deus e verdadeiramente homem',
     'open_questions': [{'summary': 'Boa parte dos escritos de Nestório se perdeu ou sobrevive em '
                                    'citações dos adversários e numa obra tardia em siríaco. '
                                    'Reconstruir sua posição exata, sem depender só dos oponentes, '
                                    'continua sendo trabalho delicado.',
                         'title': 'O que Nestório realmente ensinava?'},
                        {'summary': 'Rivalidades entre Alexandria, Constantinopla e Antioquia e a '
                                    'intervenção do imperador Teodósio II marcaram o concílio. Separar '
                                    'convicção teológica de disputa de poder, sem reduzir uma à outra, '
                                    'é tarefa permanente dos historiadores.',
                         'title': 'Quanto pesou a política imperial e episcopal?'}],
     'primary_sources': [{'author': 'Cirilo de Alexandria',
                          'locator': 'Epistula 4 (430)',
                          'summary': 'Cirilo expõe sua cristologia: o Verbo de Deus uniu-se à carne de '
                                     'modo real, de forma que um só é Cristo, e por isso Maria é '
                                     'chamada Mãe de Deus, sem que a divindade tenha origem nela.',
                          'what_it_shows': 'É a exposição mais clara e moderada da posição que Éfeso '
                                           'acolheria; foi lida e aprovada depois também em '
                                           'Calcedônia.',
                          'work': 'Segunda Carta a Nestório'},
                         {'author': 'Cirilo de Alexandria',
                          'locator': 'Epistula 17 (430)',
                          'summary': 'Cirilo apresenta doze condenações contra quem divide Cristo em '
                                     'dois sujeitos, nega que Maria seja Mãe de Deus ou atribui os '
                                     'sofrimentos apenas a um homem separado do Verbo.',
                          'what_it_shows': 'Mostra o tom duro da polêmica e os limites que Cirilo '
                                           'considerava inegociáveis.',
                          'work': 'Terceira Carta a Nestório, com os Doze Anatematismos'},
                         {'author': 'Atas do Concílio de Éfeso',
                          'locator': 'Sessão de 22 de junho de 431',
                          'summary': 'As atas registram a leitura das cartas, a condenação e deposição '
                                     'de Nestório pelos bispos reunidos com Cirilo, antes da chegada '
                                     'da delegação síria de João de Antioquia.',
                          'what_it_shows': 'Mostra o procedimento real do concílio, incluindo o fato '
                                           'de a decisão ter sido tomada sem uma parte importante dos '
                                           'bispos — origem de muita contestação.',
                          'work': 'Atas da primeira sessão'},
                         {'author': 'Cirilo de Alexandria e João de Antioquia',
                          'locator': 'Preservada na Carta 39 de Cirilo a João (433)',
                          'summary': 'Cirilo aceita a fórmula dos antioquenos que confessa Cristo '
                                     'perfeito em divindade e humanidade e Maria como Mãe de Deus, '
                                     'selando a reconciliação entre Alexandria e Antioquia.',
                          'what_it_shows': 'Mostra que o desfecho de Éfeso incluiu reconciliação e '
                                           'linguagem compartilhada, não apenas condenação.',
                          'work': 'Fórmula de Reunião'}],
     'sources_note': 'Fontes primárias citadas por obra e trecho: cartas de Cirilo, atas de Éfeso e a '
                     'Fórmula de Reunião. A voz de Nestório é indicada por sua obra tardia transmitida '
                     'em siríaco. Resumos em paráfrase, sem citação literal longa.',
     'traditions': [{'label': 'Leitura majoritária — católicos, ortodoxos e protestantes históricos',
                     'reading': 'Católicos, ortodoxos (bizantinos), orientais ortodoxos e a maioria '
                                'dos protestantes históricos recebem Éfeso como concílio ecumênico e '
                                'confessam Maria como Mãe de Deus no sentido cristológico de Cirilo, '
                                'ainda que protestantes evitem a devoção mariana posterior.'},
                    {'label': 'Orientais ortodoxos (coptas, siríacos, armênios e outros)',
                     'reading': 'Para as igrejas orientais ortodoxas, Éfeso e Cirilo são centrais: '
                                'elas guardam a confissão da unidade de Cristo com especial zelo e '
                                'veem em Cirilo o defensor da fé contra a divisão de Cristo. É também '
                                'a partir dessa fidelidade a Cirilo que elas julgarão Calcedônia, '
                                'depois.'},
                    {'label': 'Igreja Assíria do Oriente, em sua própria voz',
                     'reading': 'A Igreja Assíria do Oriente não aceita a deposição de Nestório nem o '
                                'chama de herege; venera-o como mestre e confessa, em sua própria '
                                'linguagem siríaca, um só Cristo, verdadeiramente Deus e '
                                'verdadeiramente homem, sem divisão. Ela rejeita o rótulo “nestoriana” '
                                'como descrição de sua fé e, em diálogos modernos, tem afirmado com '
                                'outras igrejas uma fé cristológica comum, sem renunciar à sua memória '
                                'de 431.'}]},
    'chalcedon': {'debated_topics': [{'note': 'Diálogos modernos entre igrejas calcedonianas e orientais ortodoxas '
                                 'têm reconhecido que as duas linguagens procuram proteger a mesma fé '
                                 '— unidade e humanidade plena de Cristo — embora a comunhão plena '
                                 'ainda não tenha sido restaurada e a memória das deposições e '
                                 'perseguições pese dos dois lados.',
                         'positions': [{'label': 'A definição de Calcedônia',
                                        'source_ref': 'Definição de Fé de Calcedônia (quinta sessão, '
                                                      '451)',
                                        'stance': 'A definição afirma que as propriedades de cada '
                                                  'natureza se conservam na união: Cristo é '
                                                  'consubstancial ao Pai quanto à divindade e '
                                                  'consubstancial a nós quanto à humanidade, um só '
                                                  'sujeito em duas naturezas, sem confusão nem '
                                                  'separação.'},
                                       {'label': 'A confissão oriental ortodoxa, em sua própria voz',
                                        'source_ref': 'Severo de Antioquia, Philalethes (c. 508), '
                                                      'defesa da linguagem de Cirilo contra Calcedônia',
                                        'stance': 'As igrejas orientais ortodoxas confessam, com '
                                                  'Cirilo, “uma só natureza do Verbo de Deus '
                                                  'encarnada” (mia physis), entendendo que, depois da '
                                                  'união, não se contam duas naturezas como se fossem '
                                                  'dois sujeitos. Elas rejeitam Eutiques e afirmam a '
                                                  'humanidade completa e real de Cristo; recusam ser '
                                                  'chamadas de “monofisitas” no sentido eutiquiano.'}],
                         'question': 'Depois da união, deve-se dizer que Cristo é “em duas naturezas”, '
                                     'como definiu Calcedônia, ou “uma só natureza do Verbo '
                                     'encarnada”, na fórmula de Cirilo guardada pelas igrejas '
                                     'orientais ortodoxas?',
                         'title': '“Duas naturezas” ou “uma natureza encarnada”?'},
                        {'note': 'Teologia e política estiveram entrelaçadas: havia uma questão real '
                                 'sobre a humanidade de Cristo e, ao mesmo tempo, disputa de '
                                 'autoridade entre Roma, Constantinopla e Alexandria — visível também '
                                 'no cânone 28, que deu privilégios a Constantinopla e foi rejeitado '
                                 'por Roma.',
                         'positions': [{'label': 'Leão e a cristologia ocidental',
                                        'source_ref': 'Leão Magno, Epistula 28 (Tomo a Flaviano), '
                                                      'capítulos 3–4; atas de Calcedônia, segunda '
                                                      'sessão',
                                        'stance': 'No Tomo a Flaviano (449), Leão expôs que cada '
                                                  'natureza age em comunhão com a outra, o Verbo '
                                                  'fazendo o que é do Verbo e a carne o que é da '
                                                  'carne, num só Cristo. Em Calcedônia, bispos '
                                                  'aclamaram que “Pedro falou por Leão” depois de '
                                                  'conferirem o Tomo com os escritos de Cirilo.'},
                                       {'label': 'Dióscoro e a queixa alexandrina',
                                        'source_ref': 'Atas de Calcedônia, sessões sobre Dióscoro '
                                                      '(primeira e terceira sessões)',
                                        'stance': 'Dióscoro de Alexandria foi deposto em Calcedônia '
                                                  'sobretudo por desobediência e por sua conduta em '
                                                  '449, e não por uma condenação formal de heresia '
                                                  'cristológica. Para seus defensores, Alexandria foi '
                                                  'punida e humilhada, e a fórmula aprovada traía '
                                                  'Cirilo ao reabilitar linguagem associada a '
                                                  'Nestório.'}],
                         'question': 'Calcedônia foi uma vitória da teologia de Leão de Roma sobre '
                                     'Alexandria, ou um acerto de contas político depois do sínodo de '
                                     '449?',
                         'title': 'O Tomo de Leão e a deposição de Dióscoro'}],
     'decision': {'not_decided': 'Calcedônia não restaurou a unidade da igreja: as igrejas orientais '
                                 'ortodoxas rejeitaram a definição e a deposição de Dióscoro, e a '
                                 'separação permanece. Também não resolveu a disputa de autoridade '
                                 'entre Roma e Constantinopla — o cânone 28 foi rejeitado pelos '
                                 'legados romanos — nem encerrou as discussões sobre como a vontade e '
                                 'a ação de Cristo se relacionam, que voltariam séculos depois.',
                  'paragraphs': ['Calcedônia definiu a confissão de Cristo em duas naturezas, sem '
                                 'confusão nem separação, condenou Eutiques, depôs Dióscoro e '
                                 'reabilitou bispos depostos em 449. A definição tornou-se a régua '
                                 'cristológica de católicos, ortodoxos e da maioria dos protestantes.',
                                 'Também ficou estabelecido um modo de falar com quatro negações — sem '
                                 'confusão, sem mudança, sem divisão, sem separação — que funciona '
                                 'como cerca de proteção do mistério, mais do que como explicação '
                                 'completa dele.'],
                  'title': 'O que ficou estabelecido'},
     'first_layer': {'key_point': 'Calcedônia (451) definiu Cristo como um só sujeito em duas '
                                  'naturezas, sem confusão nem divisão — fórmula central para a '
                                  'maioria das igrejas e rejeitada pelas igrejas orientais ortodoxas, '
                                  'que confessam a unidade de Cristo na linguagem de Cirilo.',
                     'paragraphs': ['Depois de Éfeso, surgiu o problema oposto. Se Jesus é um só, como '
                                    'falar de sua divindade e de sua humanidade sem misturar as duas '
                                    'nem separar o que Deus uniu? Um monge chamado Eutiques foi '
                                    'acusado de dissolver a humanidade de Cristo na divindade, como '
                                    'uma gota no oceano. Em 449, um sínodo em Éfeso — depois chamado '
                                    'de “latrocínio” por seus críticos — o reabilitou e depôs bispos '
                                    'que o haviam condenado, com violência e pressão imperial.',
                                    'Em 451, um novo concílio reuniu-se em Calcedônia, com centenas de '
                                    'bispos e forte presença de representantes do imperador Marciano. '
                                    'A definição aprovada confessa um só e mesmo Cristo, Filho, '
                                    'Senhor, “em duas naturezas”, sem confusão, sem mudança, sem '
                                    'divisão e sem separação: a diferença das naturezas não é anulada '
                                    'pela união, e a unidade não é quebrada pela distinção.',
                                    'Calcedônia é recebida como concílio ecumênico por católicos, '
                                    'ortodoxos e pela maioria dos protestantes. Mas as igrejas hoje '
                                    'chamadas orientais ortodoxas — coptas, siríacas, armênias, '
                                    'etíopes e outras — não aceitaram a fórmula nem a deposição de seu '
                                    'patriarca Dióscoro, e a separação dura até hoje. Contar '
                                    'Calcedônia com honestidade exige ouvir os dois lados: para uns, a '
                                    'definição protegeu a humanidade real de Jesus; para outros, a '
                                    'linguagem de “duas naturezas” soou como volta à divisão que Éfeso '
                                    'condenara.'],
                     'reflection': 'Jesus não é Deus disfarçado de homem, nem um homem promovido a '
                                   'Deus. Por que a humanidade verdadeira dele importa para a sua '
                                   'salvação — e para o modo como você encara o próprio corpo e '
                                   'sofrimento?',
                     'title': 'Verdadeiramente Deus, verdadeiramente homem, um só Cristo'},
     'headline': 'Calcedônia (451) confessa Cristo em duas naturezas, sem confusão nem divisão — e a '
                 'fórmula que uniu muitos dividiu outros até hoje',
     'open_questions': [{'summary': 'Comissões de diálogo entre igrejas calcedonianas e orientais '
                                    'ortodoxas concluíram, em documentos modernos, que ambas confessam '
                                    'o mesmo Cristo, com terminologias diferentes. Transformar esse '
                                    'reconhecimento em comunhão plena esbarra em memória histórica, '
                                    'autoridade e prática, não só em teologia.',
                         'title': 'As duas linguagens dizem a mesma fé?'},
                        {'summary': 'Eutiques é conhecido sobretudo pelos adversários e por '
                                    'declarações registradas nas atas. Separar sua posição real da '
                                    'caricatura posterior — e da fé das igrejas orientais, que também '
                                    'o rejeitam — continua sendo necessário para contar a história com '
                                    'justiça.',
                         'title': 'O que exatamente Eutiques ensinava?'}],
     'primary_sources': [{'author': 'Leão Magno, bispo de Roma',
                          'locator': 'Epistula 28, capítulos 3–4 (449)',
                          'summary': 'Leão confessa um só Cristo em duas naturezas, cada uma agindo em '
                                     'comunhão com a outra, e condena tanto a divisão nestoriana '
                                     'quanto a confusão eutiquiana.',
                          'what_it_shows': 'É a principal exposição ocidental acolhida em Calcedônia e '
                                           'o documento por trás da aclamação sobre Pedro e Leão.',
                          'work': 'Tomo a Flaviano'},
                         {'author': 'Concílio de Calcedônia',
                          'locator': 'Quinta sessão (22 de outubro de 451)',
                          'summary': 'A definição confessa um só e mesmo Filho, perfeito em divindade '
                                     'e perfeito em humanidade, em duas naturezas sem confusão, '
                                     'mudança, divisão ou separação, reunidas num só sujeito.',
                          'what_it_shows': 'É o texto normativo do concílio, referência cristológica '
                                           'da maioria das igrejas até hoje.',
                          'work': 'Definição de Fé'},
                         {'author': 'Atas do Concílio de Calcedônia',
                          'locator': 'Primeira e segunda sessões (outubro de 451)',
                          'summary': 'As atas registram a revisão do sínodo de 449, as acusações '
                                     'contra Dióscoro e a leitura do Tomo de Leão, conferido com os '
                                     'escritos de Cirilo antes da aclamação dos bispos.',
                          'what_it_shows': 'Mostra o concílio como processo real, com leituras, '
                                           'protestos e pressão imperial, e não apenas uma fórmula '
                                           'caída do céu.',
                          'work': 'Atas das sessões'},
                         {'author': 'Severo de Antioquia',
                          'locator': 'Philalethes (c. 508)',
                          'summary': 'Severo, grande teólogo da tradição siríaca oriental ortodoxa, '
                                     'defende a linguagem de Cirilo da “uma natureza encarnada” e '
                                     'argumenta que Calcedônia, ao falar em duas naturezas depois da '
                                     'união, reabriu a porta à divisão de Cristo.',
                          'what_it_shows': 'Dá voz primária e teologicamente séria à rejeição oriental '
                                           'de Calcedônia, longe da caricatura de que eles negariam a '
                                           'humanidade de Jesus.',
                          'work': 'Philalethes'}],
     'sources_note': 'Fontes primárias citadas por obra e trecho: Tomo de Leão, definição e atas de '
                     'Calcedônia e Severo de Antioquia pela tradição oriental ortodoxa. Resumos em '
                     'paráfrase, sem citação literal longa. Números de bispos presentes variam nas '
                     'fontes e foram evitados como dado exato.',
     'traditions': [{'label': 'Leitura majoritária — católicos, ortodoxos e protestantes',
                     'reading': 'A maioria das igrejas recebe Calcedônia como quarto concílio '
                                'ecumênico e sua definição como confissão normativa: um só Cristo, '
                                'verdadeiramente Deus e verdadeiramente homem, em duas naturezas sem '
                                'confusão nem divisão.'},
                    {'label': 'Orientais ortodoxos, em sua própria voz',
                     'reading': 'Coptas, siríacos, armênios, etíopes, eritreus e malancaras confessam, '
                                'com Cirilo, uma só natureza encarnada do Verbo, afirmando a '
                                'humanidade plena e real de Cristo e rejeitando Eutiques. Para eles, '
                                'Calcedônia errou na linguagem e na deposição de Dióscoro, e o rótulo '
                                '“monofisita” não descreve sua fé.'},
                    {'label': 'Igreja Assíria do Oriente',
                     'reading': 'A Igreja do Oriente não participou de Calcedônia, realizada dentro do '
                                'Império Romano, e não se define por esse concílio. Sua cristologia, '
                                'em linguagem siríaca própria, confessa a divindade e a humanidade de '
                                'Cristo sem divisão, e diálogos modernos têm buscado reconhecer a fé '
                                'comum sem reescrever a história das separações.'}]},
    'hagia-sophia-rebuilt': {'debated_topics': [{'note': 'As duas leituras convivem nas próprias fontes: o mesmo Procópio que '
                                 'elogia a construção na obra oficial critica o imperador em outro '
                                 'texto. Beleza e poder não se excluem — e é justamente essa mistura '
                                 'que pede discernimento.',
                         'positions': [{'label': 'Confissão e liturgia',
                                        'source_ref': 'Procópio, Sobre as construções 1.1; Paulo '
                                                      'Silenciário, Descrição de Santa Sofia',
                                        'stance': 'Procópio descreve a igreja como obra que eleva a '
                                                  'mente a Deus, e o poeta Paulo Silenciário, na '
                                                  'rededicação de 562, celebra a luz e a cúpula como '
                                                  'imagem do céu. Para os fiéis bizantinos, o edifício '
                                                  'era teologia em pedra e luz.'},
                                       {'label': 'Poder, custo e coerção',
                                        'source_ref': 'Procópio, Sobre as construções 1.1; o mesmo '
                                                      'autor, na História secreta, critica duramente '
                                                      'Justiniano',
                                        'stance': 'A obra consumiu recursos imensos do império, '
                                                  'materiais trazidos de longe e trabalho de milhares '
                                                  'de operários, num reinado marcado por impostos '
                                                  'pesados e repressão. A rapidez e a escala também '
                                                  'serviam para afirmar a autoridade de Justiniano '
                                                  'após a Revolta Niká.'}],
                         'question': 'Santa Sofia nasceu principalmente como casa de culto e confissão '
                                     'da Sabedoria divina, ou como demonstração de poder de Justiniano '
                                     'depois da revolta?',
                         'title': 'Triunfo da fé ou monumento do poder imperial?'},
                        {'note': 'Projetar a aparência posterior sobre a igreja de 537 distorce a '
                                 'história: a teologia visual de Santa Sofia mudou ao longo dos '
                                 'séculos, inclusive por causa da controvérsia iconoclasta.',
                         'positions': [{'label': 'Decoração inicial sobretudo não figurativa',
                                        'source_ref': 'Procópio, Sobre as construções 1.1; Paulo '
                                                      'Silenciário, Descrição de Santa Sofia (562)',
                                        'stance': 'A decoração original de 537 era dominada por '
                                                  'mármores, mosaicos dourados, cruzes e motivos '
                                                  'vegetais e geométricos. Os grandes mosaicos '
                                                  'figurativos, como o Cristo Pantocrator e a Mãe de '
                                                  'Deus com o Menino, são de séculos posteriores.'},
                                       {'label': 'Centro posterior da iconografia bizantina',
                                        'source_ref': 'Fontes bizantinas sobre a inauguração do '
                                                      'mosaico da abside (867), como a homilia de '
                                                      'Fócio',
                                        'stance': 'Com o tempo, Santa Sofia tornou-se um dos grandes '
                                                  'palcos dos mosaicos bizantinos, e sua abside com a '
                                                  'Mãe de Deus, inaugurada em 867 após a crise '
                                                  'iconoclasta, virou símbolo da restauração dos '
                                                  'ícones.'}],
                         'question': 'A Santa Sofia de Justiniano era decorada como as igrejas '
                                     'bizantinas posteriores, cheias de ícones e mosaicos figurativos?',
                         'title': 'Uma igreja sem imagens de Cristo e dos santos?'}],
     'decision': {'not_decided': 'A construção não resolveu as divisões da igreja do século VI — '
                                 'orientais ortodoxos e calcedonianos continuaram separados — nem '
                                 'garantiu o futuro do edifício: Santa Sofia seria mesquita, museu e '
                                 'novamente mesquita, e seu estatuto e conservação seguem sendo tema '
                                 'de debate internacional.',
                  'paragraphs': ['Com a dedicação de 537 e a rededicação de 562, Santa Sofia tornou-se '
                                 'a catedral de Constantinopla e o modelo maior da arquitetura '
                                 'bizantina: cúpula central sobre pendentes, espaço amplo e luz como '
                                 'linguagem teológica. Igrejas por todo o mundo ortodoxo, e depois '
                                 'além dele, dialogam com essa solução até hoje.',
                                 'Também ficou estabelecido o lugar de Santa Sofia como símbolo da '
                                 'cristandade oriental: sede do patriarca, palco de coroações e de '
                                 'decisões que afetaram a vida da igreja por quase mil anos.'],
                  'title': 'O que ficou estabelecido'},
     'first_layer': {'key_point': 'Reconstruída por Justiniano entre 532 e 537 (e refeita após o '
                                  'colapso da cúpula em 558), Santa Sofia uniu engenharia ousada e '
                                  'teologia da luz para confessar Cristo, a Sabedoria de Deus.',
                     'paragraphs': ['Em janeiro de 532, uma revolta popular em Constantinopla, a '
                                    'Revolta Niká, incendiou grande parte da cidade, incluindo a '
                                    'igreja de Santa Sofia. O imperador Justiniano, que quase perdeu o '
                                    'trono na crise, decidiu reconstruí-la em escala sem precedentes. '
                                    'Para isso chamou dois mestres da geometria e da engenharia: '
                                    'Antêmio de Trales e Isidoro de Mileto.',
                                    'A nova igreja foi dedicada em 27 de dezembro de 537, menos de '
                                    'cinco anos depois do início das obras. Sua cúpula, com cerca de '
                                    '31 metros de diâmetro e a mais de 50 metros de altura, apoiada '
                                    'sobre pendentes, parecia flutuar sobre a luz das janelas. O nome '
                                    'Santa Sofia não homenageia uma santa chamada Sofia: significa '
                                    '“Santa Sabedoria”, referência a Cristo como Sabedoria de Deus.',
                                    'A cúpula original ruiu num terremoto em 558 e foi reconstruída '
                                    'mais alta e mais resistente, sendo a igreja rededicada em 562. '
                                    'Santa Sofia serviu por quase mil anos como catedral do patriarca '
                                    'de Constantinopla e coração da liturgia bizantina. Sua história '
                                    'posterior — mesquita após 1453, museu no século XX e novamente '
                                    'mesquita desde 2020 — mostra como um edifício pode carregar, ao '
                                    'mesmo tempo, fé, império e disputa de memória.'],
                     'reflection': 'Espaços também pregam. O que a sua casa, a sua igreja e os lugares '
                                   'onde você passa o tempo dizem sobre aquilo que você considera mais '
                                   'importante?',
                     'title': 'A igreja da Santa Sabedoria, refeita depois do incêndio'},
     'headline': 'Justiniano reconstrói Santa Sofia em cinco anos: a cúpula que parecia suspensa do '
                 'céu vira símbolo do cristianismo bizantino',
     'open_questions': [{'summary': 'Não temos os projetos de Antêmio e Isidoro. Reconstruir seus '
                                    'métodos geométricos e o canteiro de obras a partir do edifício e '
                                    'das descrições antigas continua sendo trabalho de historiadores '
                                    'da arquitetura e engenheiros.',
                         'title': 'Como exatamente a cúpula foi calculada e construída?'},
                        {'summary': 'As fontes oficiais celebram a rapidez e a grandeza, mas não '
                                    'apresentam contas. Estimativas modernas de custo e de mão de obra '
                                    'variam muito, e o peso da obra sobre os contribuintes do império '
                                    'é discutido até hoje.',
                         'title': 'Qual foi o custo humano e financeiro real?'}],
     'primary_sources': [{'author': 'Procópio de Cesareia',
                          'locator': 'De aedificiis 1.1',
                          'summary': 'Procópio descreve a reconstrução por Justiniano, os arquitetos '
                                     'Antêmio e Isidoro, a cúpula e o efeito de luz, apresentando a '
                                     'igreja como obra que parece suspensa do céu.',
                          'what_it_shows': 'É o relato contemporâneo mais famoso da construção — '
                                           'elogioso ao imperador, o que pede leitura crítica.',
                          'work': 'Sobre as construções'},
                         {'author': 'Paulo Silenciário',
                          'locator': 'Ekphrasis (poema recitado na rededicação de 562)',
                          'summary': 'O poema celebra a igreja reconstruída após o colapso da cúpula, '
                                     'descrevendo em detalhe a arquitetura, os mármores e a luz, em '
                                     'linguagem de louvor litúrgico.',
                          'what_it_shows': 'Mostra como os bizantinos do século VI viam e celebravam o '
                                           'edifício por dentro, não só sua engenharia.',
                          'work': 'Descrição de Santa Sofia'},
                         {'author': 'Agatias',
                          'locator': 'Historiae 5.9',
                          'summary': 'Agatias relata o terremoto e o colapso da cúpula em 558 e a '
                                     'reconstrução sob Isidoro, o Jovem, com cúpula mais alta.',
                          'what_it_shows': 'Documenta que a Santa Sofia que chegou até nós não é '
                                           'exatamente a de 537: ela foi refeita depois de ruir.',
                          'work': 'Histórias'},
                         {'author': 'Evágrio Escolástico',
                          'locator': 'Historia ecclesiastica 4.31',
                          'summary': 'Evágrio descreve a igreja de Justiniano com admiração e registra '
                                     'dados da construção e de suas dimensões, dentro de sua história '
                                     'da igreja do século VI.',
                          'what_it_shows': 'Oferece um olhar de historiador da igreja, posterior e '
                                           'independente do elogio oficial de Procópio.',
                          'work': 'História eclesiástica'}],
     'sources_note': 'Fontes primárias citadas por obra e trecho: Procópio, Paulo Silenciário, Agatias '
                     'e Evágrio. Medidas da cúpula são aproximadas. Resumos em paráfrase, sem citação '
                     'literal longa. O estatuto atual do edifício é mencionado de forma factual e '
                     'breve.',
     'traditions': [{'label': 'Leitura majoritária — ortodoxos e católicos',
                     'reading': 'Para ortodoxos, Santa Sofia é memória viva da liturgia bizantina e da '
                                'fé da igreja antiga; católicos a reconhecem como patrimônio comum do '
                                'cristianismo do primeiro milênio, anterior à separação entre Oriente '
                                'e Ocidente.'},
                    {'label': 'Orientais ortodoxos',
                     'reading': 'As igrejas orientais ortodoxas admiram a obra como parte da história '
                                'cristã comum, mas lembram que ela foi construída pela capital do '
                                'império que perseguia suas comunidades após Calcedônia — beleza e '
                                'memória de sofrimento caminham juntas.'},
                    {'label': 'Protestantes e evangélicos',
                     'reading': 'Evangélicos tendem a valorizar Santa Sofia como marco histórico e '
                                'artístico da fé cristã, ao mesmo tempo em que alertam contra '
                                'confundir grandeza arquitetônica com fidelidade espiritual — lição '
                                'que o próprio século VI, com suas divisões, confirma.'}]},
    'constantinople-ii': {'debated_topics': [{'note': 'O paradoxo é real: os dois lados diziam defender Calcedônia. A '
                                 'questão de fundo — pode um concílio posterior julgar pessoas e '
                                 'textos que um concílio anterior poupou? — continua sendo discutida '
                                 'por teólogos e historiadores.',
                         'positions': [{'label': 'Defesa: Calcedônia não era nestoriana',
                                        'source_ref': 'Atas de Constantinopla II, sentença contra os '
                                                      'Três Capítulos (oitava sessão)',
                                        'stance': 'Justiniano e os bispos de 553 argumentaram que '
                                                  'condenar escritos de sabor nestoriano provava que '
                                                  'Calcedônia confessava a fé de Cirilo e não a de '
                                                  'Nestório, abrindo caminho para a reconciliação com '
                                                  'os orientais.'},
                                       {'label': 'Traição: condenar mortos e rever Calcedônia',
                                        'source_ref': 'Facundo de Hermiane, Em defesa dos Três '
                                                      'Capítulos (Pro defensione trium capitulorum)',
                                        'stance': 'Defensores dos Três Capítulos, como Facundo de '
                                                  'Hermiane, argumentaram que condenar homens já '
                                                  'mortos e em comunhão com a igreja, e rever decisões '
                                                  'de Calcedônia, destruía a confiança nos concílios e '
                                                  'servia à política imperial.'}],
                         'question': 'Condenar Teodoro, Teodoreto e Ibas — autores que Calcedônia, de '
                                     'algum modo, havia poupado ou reabilitado — protegia ou '
                                     'enfraquecia a autoridade daquele concílio?',
                         'title': 'Defesa de Calcedônia ou traição a Calcedônia?'},
                        {'note': 'A incerteza documental aqui é um bom exemplo de honestidade '
                                 'histórica: nem tudo que a tradição posterior atribui a um concílio '
                                 'pode ser provado nas atas que sobreviveram.',
                         'positions': [{'label': 'Parte do processo de 553',
                                        'source_ref': 'Anatematismos contra o origenismo transmitidos '
                                                      'junto às atas de 553',
                                        'stance': 'A tradição posterior associou a condenação de teses '
                                                  'origenistas — como a preexistência das almas — ao '
                                                  'quinto concílio, e ela foi recebida assim em '
                                                  'coleções de cânones.'},
                                       {'label': 'Ato distinto, anterior ao concílio',
                                        'source_ref': 'Evágrio Escolástico, História eclesiástica '
                                                      '4.38, sobre o contexto de 553',
                                        'stance': 'Estudiosos observam que a condenação do origenismo '
                                                  'parece ter ocorrido num sínodo de bispos presentes '
                                                  'na capital antes da abertura formal do concílio, '
                                                  'sob iniciativa de Justiniano, e que sua relação '
                                                  'exata com as sessões oficiais é incerta.'}],
                         'question': 'Os quinze anatematismos contra teses atribuídas a Orígenes, '
                                     'ligados a 553, fazem parte oficial do concílio ou de um sínodo '
                                     'anterior reunido pelo imperador?',
                         'title': 'E a condenação do origenismo?'}],
     'decision': {'not_decided': 'O concílio não reconciliou as igrejas orientais ortodoxas, que '
                                 'continuaram rejeitando Calcedônia e, portanto, não recebem 553 como '
                                 'concílio ecumênico. Também não encerrou a resistência ocidental de '
                                 'imediato: partes da África, Milão e Aquileia romperam com Roma por '
                                 'anos ou décadas, e a relação entre autoridade imperial e concílios '
                                 'seguiu tensa.',
                  'paragraphs': ['Constantinopla II condenou os Três Capítulos e foi recebido por '
                                 'católicos e ortodoxos como quinto concílio ecumênico, reafirmando ao '
                                 'mesmo tempo a fé de Niceia, Éfeso e Calcedônia e a linguagem de '
                                 'Cirilo sobre a unidade de Cristo.',
                                 'Ficou também estabelecido, na prática, que a interpretação de '
                                 'Calcedônia seria feita em chave ciriliana: Calcedônia não podia ser '
                                 'lida como reabilitação do nestorianismo.'],
                  'title': 'O que ficou estabelecido'},
     'first_layer': {'key_point': 'Constantinopla II (553) condenou os Três Capítulos para mostrar que '
                                  'Calcedônia não era nestoriana, mas o fez sob forte pressão imperial '
                                  'e sem reconciliar as igrejas orientais ortodoxas.',
                     'paragraphs': ['Um século depois de Calcedônia, a divisão continuava. Muitos '
                                    'cristãos do Oriente, fiéis a Cirilo, achavam que Calcedônia tinha '
                                    'reabilitado autores ligados a Nestório. Para tentar '
                                    'reconciliá-los, o imperador Justiniano promoveu a condenação dos '
                                    'chamados “Três Capítulos”: a pessoa e os escritos de Teodoro de '
                                    'Mopsuéstia, os escritos de Teodoreto contra Cirilo e uma carta de '
                                    'Ibas de Edessa. A ideia era provar que Calcedônia não era '
                                    'nestoriana.',
                                    'O concílio reuniu-se em Constantinopla em 553, quase só com '
                                    'bispos orientais. Vigílio, bispo de Roma, estava na cidade, mas '
                                    'recusou-se a participar e publicou um documento defendendo os '
                                    'Três Capítulos, alegando que condená-los abalaria Calcedônia. '
                                    'Pressionado e detido, Vigílio acabou aceitando a condenação no '
                                    'ano seguinte. No Ocidente, muitos resistiram por décadas, e '
                                    'algumas igrejas romperam com Roma por causa disso.',
                                    'Constantinopla II é recebido por católicos e ortodoxos como '
                                    'quinto concílio ecumênico. Sua história é um lembrete sóbrio: '
                                    'concílios acontecem dentro da história, com imperadores, pressões '
                                    'e medos reais. Reconhecer isso não anula a fé confessada neles, '
                                    'mas impede uma visão ingênua de como as decisões foram tomadas.'],
                     'reflection': 'Até onde vale ir para “ganhar” uma disputa teológica? Quando a '
                                   'defesa da verdade usa coerção, o que se perde no caminho?',
                     'title': 'Defender Calcedônia condenando escritos de três autores antigos'},
     'headline': 'Constantinopla II (553) condena os “Três Capítulos” para defender Calcedônia — e '
                 'mostra o preço de concílios sob pressão imperial',
     'open_questions': [{'summary': 'Vigílio foi detido em Constantinopla, pressionado e só depois '
                                    'aceitou a sentença, em 554. Quanto houve de convencimento e '
                                    'quanto de coerção é discutido até hoje — e tem implicações para '
                                    'como católicos e ortodoxos contam a história da autoridade de '
                                    'Roma.',
                         'title': 'Vigílio agiu livremente ao aceitar a condenação?'},
                        {'summary': 'Condenar escritos e a memória de autores mortos havia um século '
                                    'levanta questões que atravessam as tradições: o que exatamente se '
                                    'condena — a pessoa, os textos, as teses — e com que efeitos para '
                                    'a comunhão da igreja.',
                         'title': 'A condenação póstuma é teologicamente legítima?'}],
     'primary_sources': [{'author': 'Concílio de Constantinopla II',
                          'locator': 'Oitava sessão e anatematismos finais (553)',
                          'summary': 'O concílio condena Teodoro de Mopsuéstia e seus escritos, os '
                                     'escritos de Teodoreto contra Cirilo e a carta de Ibas, com uma '
                                     'série de anatematismos que também reafirmam a fé de Calcedônia e '
                                     'de Cirilo.',
                          'what_it_shows': 'É o documento decisório central: mostra exatamente o que '
                                           'foi condenado e como o concílio se apresentou como '
                                           'defensor de Calcedônia.',
                          'work': 'Atas e sentença contra os Três Capítulos'},
                         {'author': 'Vigílio, bispo de Roma',
                          'locator': 'Constitutum de 14 de maio de 553',
                          'summary': 'Vigílio, recusando participar do concílio, condena teses '
                                     'nestorianas, mas defende as pessoas de Teodoreto e Ibas e proíbe '
                                     'rever o que Calcedônia decidira, sob pena de anátema.',
                          'what_it_shows': 'Mostra a resistência inicial de Roma e o argumento de que '
                                           'condenar os Três Capítulos abalaria Calcedônia.',
                          'work': 'Primeiro Constitutum'},
                         {'author': 'Facundo de Hermiane',
                          'locator': 'Pro defensione trium capitulorum (c. 546–548)',
                          'summary': 'Facundo, bispo africano, argumenta extensamente que condenar os '
                                     'Três Capítulos era injusto com mortos, contrário a Calcedônia e '
                                     'perigoso para a autoridade dos concílios.',
                          'what_it_shows': 'Dá voz articulada à oposição ocidental e africana, '
                                           'mostrando que a resistência não era ignorância, mas '
                                           'argumento teológico e jurídico.',
                          'work': 'Em defesa dos Três Capítulos'},
                         {'author': 'Evágrio Escolástico',
                          'locator': 'Historia ecclesiastica 4.38',
                          'summary': 'Evágrio narra a convocação do concílio por Justiniano, a questão '
                                     'dos Três Capítulos e o desfecho com a aceitação de Vigílio, '
                                     'dentro de sua história do século VI.',
                          'what_it_shows': 'Oferece o quadro narrativo de um historiador da igreja '
                                           'relativamente próximo dos fatos.',
                          'work': 'História eclesiástica'}],
     'sources_note': 'Fontes primárias citadas por obra e trecho: atas e sentença de 553, Constitutum '
                     'de Vigílio, Facundo de Hermiane e Evágrio. Resumos em paráfrase, sem citação '
                     'literal longa. A relação dos anatematismos antiorigenistas com as sessões '
                     'oficiais é apresentada como debatida.',
     'traditions': [{'label': 'Leitura majoritária — católicos e ortodoxos',
                     'reading': 'Católicos e ortodoxos recebem Constantinopla II como quinto concílio '
                                'ecumênico e sua condenação dos Três Capítulos como defesa legítima da '
                                'fé de Calcedônia lida com Cirilo, ainda que reconheçam as pressões '
                                'imperiais do processo.'},
                    {'label': 'Orientais ortodoxos, em sua própria voz',
                     'reading': 'As igrejas orientais ortodoxas não recebem 553 como concílio '
                                'ecumênico, pois já rejeitavam Calcedônia. Ao mesmo tempo, a '
                                'condenação de escritos associados a Nestório soa, para elas, como '
                                'reconhecimento tardio de que sua preocupação com Cirilo era justa — '
                                'sem que isso tenha produzido reconciliação.'},
                    {'label': 'Protestantes e evangélicos',
                     'reading': 'Protestantes em geral reconhecem com mais peso os quatro primeiros '
                                'concílios e tratam Constantinopla II como episódio histórico '
                                'instrutivo: a fé cristológica confessada é amplamente compartilhada, '
                                'mas o processo, com coerção imperial e condenação de mortos, é visto '
                                'com reserva.'}]}
}


# Correção editorial: o evento é a Carta Festal 39 (27 livros do NT),
# não um cânone disciplinar atribuído a Niceia.
EVENT_DETAILS["nicaea-canon-27-context"] = {'headline': 'Em 367, Atanásio listou os 27 livros do Novo Testamento que a maioria das igrejas '
             'reconhece até hoje — mas a lista não nasceu de uma votação única.',
 'first_layer': {'title': 'O que aconteceu, em linguagem simples',
                 'paragraphs': ['Todos os anos, o bispo de Alexandria escrevia uma carta '
                                'anunciando a data da Páscoa. Na Carta Festal 39, de 367, Atanásio '
                                'foi além do calendário: listou os livros que deviam ser recebidos '
                                'como Escritura, os que podiam ser lidos para edificação e os '
                                'apócrifos que deviam ser rejeitados.',
                                'A lista do Novo Testamento dele tem exatamente os 27 livros '
                                'reconhecidos hoje pela maioria das tradições cristãs, de Mateus a '
                                'Apocalipse, incluindo Hebreus, Tiago, 2 Pedro, 2 e 3 João, Judas '
                                'e Apocalipse, livros que em algumas regiões ainda eram '
                                'discutidos.',
                                'Atanásio não inventou a lista numa tarde nem a impôs por decreto '
                                'a toda a igreja. Ele registrou, com autoridade de bispo de uma '
                                'das maiores sedes cristãs, um reconhecimento que vinha se '
                                'formando havia gerações nas igrejas, pelo uso na leitura pública, '
                                'na pregação e na defesa da fé.'],
                 'key_point': 'A Carta Festal 39 é a primeira lista preservada com exatamente os '
                              '27 livros do Novo Testamento; ela testemunha um cânon reconhecido, '
                              'não um cânon criado por votação.',
                 'reflection': 'A Bíblia que lemos chegou até nós guardada por comunidades que '
                               'copiaram, leram e discerniram esses textos por séculos. Receber o '
                               'cânon é também receber esse cuidado — e conferir as fontes faz '
                               'parte dele.'},
 'debated_topics': [{'title': 'O cânon foi decidido ou reconhecido?',
                     'question': 'Um concílio escolheu os livros da Bíblia, ou as igrejas '
                                 'reconheceram os que já usavam?',
                     'positions': [{'label': 'Leitura da maioria das tradições',
                                    'stance': 'As igrejas reconheceram gradualmente os escritos '
                                              'apostólicos usados na leitura e no ensino; listas '
                                              'como a de Atanásio e os concílios regionais de '
                                              'Hipona (393) e Cartago (397) registraram esse '
                                              'reconhecimento, não criaram a autoridade dos '
                                              'livros.',
                                    'source_ref': 'Atanásio, Carta Festal 39 (367); cânones de '
                                                  'Hipona/Cartago transmitidos no Breviarium '
                                                  'Hipponense e nos registros de Cartago'},
                                   {'label': 'Leitura popular do concílio que montou a Bíblia',
                                    'stance': 'Niceia ou outro concílio único teria votado os '
                                              'livros e descartado os demais. Não há ata, cânone '
                                              'ou fonte antiga de Niceia tratando de lista de '
                                              'livros; os 20 cânones de 325 são disciplinares.',
                                    'source_ref': 'Cânones de Niceia 1–20; ausência de lista nas '
                                                  'fontes do concílio'}],
                     'note': 'A pergunta certa não é qual reunião montou a Bíblia, mas como '
                             'comunidades diferentes, em línguas e regiões distintas, convergiram '
                             'para a mesma coleção central.'},
                    {'title': 'E os livros ainda discutidos?',
                     'question': 'Se a lista de 367 é a de hoje, todo mundo concordava?',
                     'positions': [{'label': 'Atanásio e a recepção majoritária posterior',
                                    'stance': 'Hebreus, Tiago, 2 Pedro, 2–3 João, Judas e '
                                              'Apocalipse entram como Escritura; Didaquê e Pastor '
                                              'de Hermas ficam como leitura útil, fora do cânon.',
                                    'source_ref': 'Atanásio, Carta Festal 39, §§5–7 (numeração '
                                                  'varia por edição)'},
                                   {'label': 'Diferenças regionais antigas e atuais',
                                    'stance': 'Eusébio, uma geração antes, classificava alguns '
                                              'desses livros como discutidos; igrejas orientais '
                                              'antigas e a Igreja Etíope guardam coleções mais '
                                              'amplas até hoje, e a Reforma reabriu o debate sobre '
                                              'os deuterocanônicos do Antigo Testamento.',
                                    'source_ref': 'Eusébio, História Eclesiástica 3.25; cânones '
                                                  'das igrejas orientais e etíope'}],
                     'note': 'Convergência ampla não é unanimidade instantânea: a lista de '
                             'Atanásio é marco do reconhecimento, não foto de um consenso sem '
                             'bordas.'}],
 'primary_sources': [{'author': 'Atanásio de Alexandria',
                      'work': 'Carta Festal 39',
                      'locator': 'Escrita para a Páscoa de 367; texto grego preservado em '
                                 'fragmentos e na tradução siríaca das Cartas Festais',
                      'summary': 'Lista os livros do Antigo e do Novo Testamento recebidos como '
                                 'Escritura, separa livros de leitura edificante, como Didaquê e '
                                 'Pastor de Hermas, e rejeita apócrifos atribuídos falsamente aos '
                                 'apóstolos.',
                      'what_it_shows': 'A primeira lista preservada com os 27 livros do Novo '
                                       'Testamento exatamente como a maioria das igrejas os '
                                       'reconhece hoje.'},
                     {'author': 'Eusébio de Cesareia',
                      'work': 'História Eclesiástica',
                      'locator': 'Livro 3, cap. 25',
                      'summary': 'Classifica os escritos em reconhecidos, discutidos e rejeitados, '
                                 'mostrando que no início do século IV o centro já era estável e '
                                 'as bordas ainda eram debatidas.',
                      'what_it_shows': 'O estado da questão uma geração antes de Atanásio: '
                                       'convergência no núcleo, discussão nas margens.'},
                     {'author': 'Fragmento Muratoriano',
                      'work': 'Lista antiga de escritos reconhecidos',
                      'locator': 'Manuscrito latino medieval, texto de origem e data debatidas '
                                 '(séc. II–IV)',
                      'summary': 'Lista antiga, incompleta no início, de livros recebidos e '
                                 'discutidos numa comunidade cristã, incluindo os quatro '
                                 'evangelhos e cartas de Paulo.',
                      'what_it_shows': 'Que delimitar a coleção era preocupação antiga e gradual, '
                                       'muito antes de 367.'},
                     {'author': 'Concílios de Hipona e Cartago',
                      'work': 'Cânones sobre as Escrituras',
                      'locator': 'Hipona 393 e Cartago 397, transmitidos nos registros conciliares '
                                 'norte-africanos',
                      'summary': 'Concílios regionais do Ocidente latino registram listas de '
                                 'livros recebidos, incluindo os deuterocanônicos do Antigo '
                                 'Testamento.',
                      'what_it_shows': 'A recepção ocidental se consolidando em registros '
                                       'conciliares regionais, não num decreto universal único.'}],
 'decision': {'title': 'O que a carta decidiu — e o que ela não fez',
              'paragraphs': ['Para as igrejas sob a autoridade de Alexandria, a carta fixou quais '
                             'livros seriam lidos como Escritura, quais serviriam de leitura de '
                             'edificação e quais deviam ser rejeitados como apócrifos. É um ato '
                             'pastoral de um bispo, com peso enorme pela sede que ele ocupava e '
                             'pela vida que tinha passado defendendo a fé de Niceia.',
                             'A carta virou referência porque registrava bem o que as igrejas já '
                             'reconheciam. Hipona e Cartago, no Ocidente, registraram listas '
                             'convergentes no Novo Testamento uma geração depois.'],
              'not_decided': 'Nenhum concílio ecumênico votou a lista dos 27 livros; Niceia não '
                             'tratou do cânon. E a carta não encerrou as diferenças: coleções '
                             'orientais mais amplas e o debate posterior sobre deuterocanônicos '
                             'continuaram.'},
 'open_questions': [{'title': 'Por que esses critérios?',
                     'summary': 'Apostolicidade, uso nas igrejas e conformidade com a fé recebida '
                                'são os critérios que as fontes mostram em ação, mas nenhuma fonte '
                                'antiga entrega uma fórmula única e fechada aplicada livro a '
                                'livro.'},
                    {'title': 'E o Antigo Testamento de Atanásio?',
                     'summary': 'A lista dele segue a contagem hebraica de 22 livros e coloca '
                                'Ester entre os de leitura, fora do cânon — diferente da prática '
                                'católica, ortodoxa e da maioria evangélica atual sobre Ester. O '
                                'Novo Testamento convergiu mais que o Antigo.'},
                    {'title': 'Quem guardou os textos?',
                     'summary': 'Copistas, leitores e comunidades que pagaram caro por pergaminho '
                                'e, em perseguição, às vezes com a vida. A história do cânon é '
                                'também história de preservação material.'}],
 'traditions': [{'label': 'Leitura da maioria das tradições cristãs',
                 'reading': 'Católicos, ortodoxos e a maioria dos evangélicos recebem os mesmos 27 '
                            'livros do Novo Testamento listados por Atanásio, divergindo sobre a '
                            'autoridade formal do cânon e sobre os deuterocanônicos do Antigo '
                            'Testamento.'},
                {'label': 'Coleções orientais e etíope',
                 'reading': 'Igrejas orientais antigas e a Igreja Ortodoxa Etíope guardam cânones '
                            'mais amplos, com livros além dos 27 no Novo Testamento etíope. A '
                            'divergência é registrada como ela é, sem tratar essas igrejas como '
                            'nota de rodapé.'},
                {'label': 'Historiografia atual',
                 'reading': 'A pesquisa descreve formação gradual, com núcleo estável cedo e '
                            'bordas discutidas por séculos, sem o mito da votação única nem a '
                            'ideia de imposição tardia de uma lista estranha às igrejas.'}],
 'sources_note': 'Síntese editorial a partir das fontes primárias citadas, em traduções de domínio '
                 'público quando disponíveis. Trechos são paráfrases fiéis, não citações literais '
                 'longas; confira obra e trecho indicados.'}


# Destino dos apóstolos (2026-12-25): fecha a lacuna entre a geração
# apostólica e os Padres apostólicos, apóstolo por apóstolo, em três
# camadas de evidência separadas.
EVENT_DETAILS["apostles-destiny"] = {
 "headline": "Atos termina com Paulo em Roma. E os outros apóstolos, como terminaram?",
 "first_layer": {
  "title": "O que aconteceu, em linguagem simples",
  "paragraphs": [
   "O livro de Atos conta a expansão da igreja de Jerusalém até Roma, mas não conta o fim da vida dos apóstolos. A única morte de um dos Doze narrada no Novo Testamento é a de Tiago, filho de Zebedeu, executado por Herodes Agripa I por volta de 44 (Atos 12,2). Pedro aparece pela última vez em Atos 12 e nas cartas; João, nas listas e nos escritos joaninos; dos demais, o texto simplesmente não diz onde foram parar.",
   "Isso não quer dizer que ninguém saiba nada. Fontes antigas, dos séculos I a III, preservam o fim de alguns: 1 Clemente, ainda no século I, fala do testemunho e da morte de Pedro e Paulo; Josefo relata a execução de Tiago, irmão do Senhor, em Jerusalém; a tradição antiga situa João em Éfeso, velho, depois de Patmos. Para outros apóstolos, o que existe é tradição posterior, escrita séculos depois, muitas vezes em atos apócrifos cheios de milagres — e para alguns, como Tiago, filho de Alfeu, e Matias, honestamente não sabemos.",
   "Este registro fecha a lacuna entre a geração apostólica e os Padres apostólicos — Clemente, Inácio, Policarpo — que já aparecem no período seguinte. Cada apóstolo vem em três camadas separadas: o que o Novo Testamento diz, o que a fonte antiga preserva e o que é tradição posterior. O selo de evidência mostra até onde a certeza alcança, sem vender lenda como fato nem apagar a tradição que a igreja guardou."
  ],
  "key_point": "Só um dos Doze tem a morte narrada no Novo Testamento. O resto é uma mistura de fonte antiga, tradição respeitável e lenda tardia — e dá para separar as três coisas.",
  "reflection": "A fé não depende de sabermos como cada apóstolo morreu. Depende do testemunho que eles deixaram — e esse, mesmo quando o fim da vida se perdeu na história, chegou até nós. Quem foi fiel sem deixar registro também conta."
 },
 "debated_topics": [
  {
   "title": "Todos os apóstolos morreram mártires?",
   "question": "A imagem popular é a de doze mártires. As fontes sustentam isso?",
   "positions": [
    {
     "label": "Tradição da maioria das igrejas",
     "stance": "A tradição recebida apresenta quase todos os apóstolos como mártires, cada um com lugar e modo de morte guardados pela memória das igrejas locais — Pedro crucificado em Roma, André numa cruz em Patras, Tomé na Índia, e assim por diante. Para católicos e ortodoxos, essa memória tem peso próprio de tradição.",
     "source_ref": "Atos apócrifos; Jerônimo, De viris illustribus; Lenda Áurea"
    },
    {
     "label": "Historiografia",
     "stance": "Martírio bem atestado em fonte antiga só para alguns: Tiago, filho de Zebedeu (Atos), Tiago, irmão do Senhor (Josefo), e, com tradição antiga forte, Pedro e Paulo em Roma. Para vários outros, os relatos são séculos posteriores e seguem o molde literário dos atos apócrifos. João, segundo a tradição antiga, morreu de velho em Éfeso — o que por si só quebra a imagem dos doze mártires.",
     "source_ref": "Atos 12,2; Josefo, Antiguidades Judaicas 20.200; 1 Clemente 5; Eusébio, História Eclesiástica 3.31"
    }
   ],
   "note": "Dizer que um relato é tardio não é dizer que o apóstolo não foi fiel até a morte; é dizer que não temos como afirmar o lugar e o modo. A régua aqui é a mesma dos estudos: tradição primeiro, debate nomeado."
  },
  {
   "title": "Quem é quem entre os Tiagos, Judas e Filipe?",
   "question": "As listas dos Doze trazem nomes repetidos e variantes. Como não confundir?",
   "positions": [
    {
     "label": "Leitura cuidadosa das listas",
     "stance": "São três Tiagos diferentes: o filho de Zebedeu, irmão de João; o filho de Alfeu, só nas listas; e Tiago, irmão do Senhor, que não era dos Doze e liderou Jerusalém. Judas Tadeu (ou Lebeu) não é Judas Iscariotes nem o Tadeu dos setenta ligado a Edessa. Filipe apóstolo, de Betsaida, é distinto de Filipe, o evangelista de Atos 6 e 21 — confusão que já aparece em fontes antigas.",
     "source_ref": "Mateus 10,2–4; Marcos 3,16–19; Lucas 6,14–16; Atos 1,13; Gálatas 1,19"
    },
    {
     "label": "Tradições posteriores",
     "stance": "Relatos tardios nem sempre distinguem essas pessoas, e parte das tradições de martírio pode ter migrado de um homônimo para outro — por exemplo, o Filipe de Hierápolis e o Tadeu de Edessa.",
     "source_ref": "Eusébio, História Eclesiástica 3.31, 39; 1.13"
    }
   ],
   "note": "Onde a identidade é incerta, a ficha de cada apóstolo diz isso abertamente, em vez de escolher em silêncio."
  },
  {
   "title": "A igreja se espalhou mesmo para tão longe?",
   "question": "Índia, Etiópia, Armênia, Pérsia: os apóstolos chegaram lá?",
   "positions": [
    {
     "label": "Tradição das igrejas do Oriente",
     "stance": "Igrejas antigas fora do Império Romano guardam memória apostólica própria: Tomé na Índia, Tadeu em Edessa e na Mesopotâmia, Bartolomeu na Armênia. A existência antiga dessas igrejas é fato histórico; a ligação pessoal com o apóstolo é a memória que elas transmitem.",
     "source_ref": "Atos de Tomé; Doutrina de Adai; Eusébio, História Eclesiástica 5.10"
    },
    {
     "label": "Historiografia",
     "stance": "Comunidades cristãs antigas na Mesopotâmia, na Pérsia e na Índia são atestadas cedo, mas os relatos que as ligam a um apóstolo específico são posteriores e lendários nos detalhes. O mapa, por isso, não coloca pino nesses lugares: lugar exato não é seguro.",
     "source_ref": "Eusébio, História Eclesiástica 5.10; atos apócrifos"
    }
   ],
   "note": "O cristianismo antigo foi mais largo que o mapa romano que costumamos ver — mesmo quando não dá para provar qual apóstolo pisou onde."
  }
 ],
 "decision": {
  "title": "O que dá para afirmar",
  "paragraphs": [
   "Com o Novo Testamento e as fontes mais antigas, dá para afirmar: Tiago, filho de Zebedeu, executado em Jerusalém por volta de 44; Tiago, irmão do Senhor, executado em Jerusalém em 62, relatado por Josefo; Pedro e Paulo mortos em Roma na época de Nero, segundo 1 Clemente e a tradição antiga; João ligado a Patmos pelo próprio Apocalipse e, pela tradição antiga, aos últimos anos em Éfeso.",
   "Com tradição antiga provável, mas sem relato contemporâneo preservado: o modo da morte de Pedro e Paulo e a velhice de João em Éfeso. Com tradição posterior, séculos depois: André em Patras, Filipe em Hierápolis, Tomé na Índia. Como lenda tardia ou desconhecido: Bartolomeu, Mateus, Tiago, filho de Alfeu, Tadeu, Simão, o Zelote, e Matias."
  ],
  "not_decided": "Não dá para afirmar lugar e modo de morte da maioria dos Doze, nem transformar os atos apócrifos em ata histórica. Quem promete a lista completa e certa dos doze martírios está vendendo certeza que as fontes não entregam."
 },
 "primary_sources": [
  {
   "author": "Lucas",
   "work": "Atos dos Apóstolos",
   "locator": "Atos 1,13–26; 12,1–2",
   "summary": "A lista dos Doze depois da ascensão, a escolha de Matias e a única morte de um dos Doze narrada no Novo Testamento: Tiago, filho de Zebedeu, morto à espada por Herodes Agripa I.",
   "what_it_shows": "O ponto de partida e o limite do relato bíblico: Atos acompanha Pedro até o capítulo 12 e Paulo até Roma, e para aí."
  },
  {
   "author": "Clemente de Roma (atribuído)",
   "work": "1 Clemente",
   "locator": "Cap. 5",
   "summary": "Escrita de Roma ainda no século I, apresenta Pedro e Paulo como exemplos recentes de testemunho até a morte, em meio a perseguição. Não descreve lugar nem modo com detalhe.",
   "what_it_shows": "A fonte mais antiga fora do Novo Testamento sobre o fim de Pedro e Paulo — próxima dos fatos, mas sóbria nos detalhes que a tradição posterior completou."
  },
  {
   "author": "Flávio Josefo",
   "work": "Antiguidades Judaicas",
   "locator": "Livro 20, §§200–203",
   "summary": "O historiador judeu relata que o sumo sacerdote Anano fez apedrejar Tiago, irmão de Jesus chamado Cristo, e outros, em 62, e foi deposto por isso.",
   "what_it_shows": "Confirmação fora da literatura cristã da morte de Tiago, irmão do Senhor — uma das mais bem atestadas da geração apostólica."
  },
  {
   "author": "Eusébio de Cesareia",
   "work": "História Eclesiástica",
   "locator": "Livros 2–3, citando Hegesipo, Papias, Polícrates e Orígenes",
   "summary": "Eusébio, no século IV, recolhe tradições anteriores sobre Pedro e Paulo em Roma, João em Éfeso, Filipe em Hierápolis e as filhas profetisas, e a sucessão em Jerusalém depois de Tiago.",
   "what_it_shows": "A ponte entre a memória antiga e nós: muito do que sabemos vem citado aqui, com as camadas de transmissão visíveis."
  },
  {
   "author": "Autores anônimos",
   "work": "Atos apócrifos (André, Tomé, Pedro, João, Filipe)",
   "locator": "Séculos II–IV, em várias redações",
   "summary": "Romances edificantes sobre as viagens e mortes dos apóstolos, com milagres e discursos. São a origem de vários lugares e modos de martírio guardados pela tradição posterior.",
   "what_it_shows": "Como a igreja dos séculos seguintes imaginou e honrou os apóstolos — fonte preciosa para a devoção antiga, não ata dos fatos."
  }
 ],
 "open_questions": [
  {
   "title": "Pedro esteve mesmo em Roma?",
   "summary": "A tradição antiga é unânime e 1 Clemente, escrita de Roma, trata Pedro e Paulo como testemunhas recentes; 1 Pedro fecha com saudações da Babilônia, lida como Roma. A historiografia discute data, duração e o papel exato de Pedro na comunidade romana, e o túmulo sob a basílica de São Pedro é questão arqueológica debatida. A leitura principal continua sendo Roma."
  },
  {
   "title": "João morreu mártir ou de velho?",
   "summary": "A tradição antiga majoritária o faz morrer idoso em Éfeso. Uma leitura de Marcos 10,39 e de um fragmento de Papias levou alguns a propor martírio de João junto com Tiago; a maioria dos estudiosos não aceita essa reconstrução. O Apocalipse o situa em Patmos, sem narrar sua morte."
  },
  {
   "title": "E os que somem do relato?",
   "summary": "Bartolomeu, Tiago, filho de Alfeu, Tadeu, Simão, o Zelote, e Matias aparecem nas listas e somem. As tradições tardias preenchem o vazio com viagens e martírios distantes; a resposta honesta, com as fontes que temos, é: não sabemos."
  }
 ],
 "traditions": [
  {
   "label": "Leitura da maioria das tradições cristãs",
   "reading": "Católicos, ortodoxos e a maioria dos evangélicos recebem a memória apostólica com respeito: Pedro e Paulo em Roma, João em Éfeso, Tiago em Jerusalém. Católicos e ortodoxos dão peso próprio às tradições de martírio e às relíquias; evangélicos em geral as tratam como história provável ou piedosa, subordinada ao texto bíblico."
  },
  {
   "label": "Historiografia atual",
   "reading": "A pesquisa separa as camadas: mortes atestadas em fonte antiga para poucos, tradição antiga provável para Pedro, Paulo e João, e relatos tardios para o restante. Isso não apaga a memória das igrejas locais; só impede apresentar lenda do século IV como fato do século I."
  }
 ],
 "apostles": [
  {
   "name": "Pedro",
   "nt": "Líder proeminente dos Doze nos evangelhos e na primeira metade de Atos (Atos 1–12); depois aparece em Antioquia (Gálatas 2,11-14) e some da narrativa. O NT não narra a sua morte: João 21,18-19 a anuncia de forma velada ('com que morte havia de glorificar a Deus'), 2 Pedro 1,14 fala de morte próxima e 1 Pedro 5,13 saúda da 'Babilônia', entendida pela maioria como Roma.",
   "early_source": "1 Clemente 5 (fim do século I) já o apresenta, ao lado de Paulo, como mártir, sem dizer lugar nem modo. Inácio de Antioquia, Aos Romanos 4,3, associa Pedro e Paulo a Roma. Dionísio de Corinto e o presbítero Gaio, citados por Eusébio (História Eclesiástica 2,25), falam do martírio e dos 'troféus' dos dois em Roma (Vaticano e Via Ostiense). Tertuliano (Scorpiace 15; De praescriptione 36) diz que Pedro sofreu como o Senhor, isto é, crucificado; Orígenes, citado por Eusébio (HE 3,1), acrescenta que foi crucificado de cabeça para baixo, a pedido dele.",
   "later_tradition": "Os Atos de Pedro (apócrifo do fim do século II) contam a disputa com Simão Mago em Roma, o episódio do 'Quo vadis?' e a crucificação invertida; é narrativa piedosa, não registro histórico. Eusébio (HE 2,25) e Jerônimo (De viris illustribus 1) consolidam Roma e o reinado de Nero. A Lenda Áurea (século XIII) recolhe e enfeita essas versões.",
   "evidence": "tradição antiga provável",
   "places": "Galileia e Jerusalém (NT); Antioquia (NT); Roma (tradição antiga)."
  },
  {
   "name": "André",
   "nt": "Irmão de Pedro, chamado junto ao mar da Galileia (Mateus 4,18-20; João 1,35-42); aparece nas listas dos Doze e em episódios pontuais de João. A última menção é Atos 1,13, no cenáculo. O NT nada diz da sua atuação posterior nem da sua morte.",
   "early_source": "Orígenes, citado por Eusébio (HE 3,1), atribui a André a evangelização da Cítia (ao norte do Mar Negro) — é uma repartição tradicional das missões, não um relato verificável. Os Atos de André (apócrifo dos séculos II–III, preservado em fragmentos e resumos) já o fazem missionário e mártir na Grécia, mas são literatura edificante, não fonte histórica.",
   "later_tradition": "A tradição posterior fixa o martírio em Patras, na Acaia (Grécia), crucificado numa cruz em forma de X (cruz de Santo André); esse detalhe da cruz em X só se firma na iconografia e nos textos medievais. A Lenda Áurea conta a pregação, o martírio em Patras e a trasladação das relíquias para Constantinopla e depois Amalfi.",
   "evidence": "tradição posterior",
   "places": "Galileia e Jerusalém (NT); Cítia e Mar Negro (tradição); Patras, na Grécia (tradição posterior)."
  },
  {
   "name": "Tiago filho de Zebedeu",
   "nt": "Irmão de João, um dos três mais próximos de Jesus. É o único dos Doze cuja morte o NT narra: Herodes Agripa I 'matou à espada Tiago, irmão de João' (Atos 12,2), em Jerusalém, por volta de 44 d.C. Não confundir com Tiago filho de Alfeu nem com Tiago, irmão do Senhor, que ainda vivia depois disso (Atos 15; 21).",
   "early_source": "Além de Atos, Clemente de Alexandria, citado por Eusébio (HE 2,9), conta que o guarda que conduzia Tiago ao tribunal se converteu e foi decapitado com ele — relato do século II, sem confirmação independente.",
   "later_tradition": "A tradição medieval espanhola afirma que Tiago evangelizou a Espanha e que seu corpo foi trasladado para a Galiza, origem do santuário de Santiago de Compostela. Não há fonte antiga que sustente a missão espanhola; a Lenda Áurea já a conta como fato, com milagres da trasladação.",
   "evidence": "NT",
   "places": "Galileia e Jerusalém (NT); Espanha e Santiago de Compostela (tradição medieval)."
  },
  {
   "name": "João",
   "nt": "Irmão de Tiago, filho de Zebedeu, um dos três mais próximos de Jesus. O NT o mostra em Jerusalém nos primeiros anos (Atos 3–4; Gálatas 2,9) e o Apocalipse apresenta um João exilado em Patmos (Apocalipse 1,9) — a identificação com o apóstolo é a leitura tradicional, debatida pela crítica. O NT não narra a sua morte.",
   "early_source": "Irineu (Contra as Heresias 3,1,1; 3,3,4) e Polícrates de Éfeso, citado por Eusébio (HE 3,31; 5,24), colocam João em Éfeso até o tempo de Trajano, morrendo ali em idade avançada; Clemente de Alexandria (Quem é o rico que se salva? 42) conta um episódio dele já idoso na região de Éfeso. Tertuliano (De praescriptione 36) relata a tradição de que em Roma foi mergulhado em óleo fervente e saiu ileso. Um fragmento tardio atribuído a Papias, segundo o qual João teria sido morto pelos judeus como o irmão, é de autenticidade muito duvidosa e contraria a tradição efésia majoritária.",
   "later_tradition": "Os Atos de João (apócrifo do século II) e depois a Lenda Áurea contam milagres em Éfeso, o cálice de veneno bebido sem dano e uma morte serena, quase uma assunção. A leitura majoritária continua sendo morte natural em Éfeso, já velho — o que faz dele, na tradição, o único dos Doze a não morrer mártir.",
   "evidence": "tradição antiga provável",
   "places": "Galileia e Jerusalém (NT); Patmos (Apocalipse); Éfeso (tradição antiga)."
  },
  {
   "name": "Filipe",
   "nt": "Um dos Doze, de Betsaida (João 1,43-46), com falas pontuais em João (6,5-7; 12,21-22; 14,8-9); última menção em Atos 1,13. Não confundir com Filipe, o evangelista: um dos Sete de Atos 6, que evangeliza Samaria e o eunuco etíope (Atos 8) e mora em Cesareia com quatro filhas profetisas (Atos 21,8-9). O NT distingue os dois; a tradição posterior nem sempre.",
   "early_source": "Polícrates de Éfeso, citado por Eusébio (HE 3,31; 5,24), diz que 'Filipe, um dos doze apóstolos', morreu em Hierápolis, na Frígia, onde também estariam sepultadas filhas dele — detalhe que sugere confusão com o evangelista de Cesareia e suas filhas. Papias, citado por Eusébio (HE 3,39), ouviu em Hierápolis relatos das filhas de Filipe. Ou seja: a fonte antiga já mistura os dois Filipes, e não há relato antigo seguro da morte do apóstolo.",
   "later_tradition": "Os Atos de Filipe (apócrifo tardio, na forma preservada dos séculos IV–V) o fazem pregar e ser crucificado de cabeça para baixo em Hierápolis. A Lenda Áurea repete Hierápolis como lugar do martírio. É tradição posterior, construída sobre a confusão com o evangelista.",
   "evidence": "tradição posterior",
   "places": "Betsaida e Jerusalém (NT); Hierápolis, na Frígia (tradição, com confusão provável com Filipe, o evangelista)."
  },
  {
   "name": "Bartolomeu",
   "nt": "Aparece apenas nas listas dos Doze (Mateus 10,3; Marcos 3,18; Lucas 6,14; Atos 1,13), sem nenhuma atuação narrada. A identificação com Natanael, o discípulo de João 1,45-51 e 21,2, é uma hipótese tradicional plausível (nas listas, Bartolomeu vem ao lado de Filipe, que chama Natanael), mas o NT nunca a afirma.",
   "early_source": "Eusébio (HE 5,10) conta que Panteno, no século II, foi à Índia e lá encontrou cristãos que guardavam um evangelho de Mateus em hebraico, levado por Bartolomeu. É o relato antigo que o liga à Índia, mas não diz nada da sua morte; nenhuma fonte antiga preservada narra o seu fim.",
   "later_tradition": "O Martírio de Bartolomeu (texto apócrifo tardio, séculos V–VI) o faz pregar e morrer na Armênia, esfolado e decapitado; outras tradições o colocam morrendo na Índia ou na Licaônia. A Lenda Áurea consagra a versão do esfolamento, que virou sua marca na arte. São lendas tardias e incompatíveis entre si.",
   "evidence": "lenda tardia",
   "places": "Desconhecido no NT; Índia (relato de Eusébio); Armênia (lenda posterior)."
  },
  {
   "name": "Tomé",
   "nt": "Um dos Doze, com falas marcantes em João (11,16; 14,5; 20,24-29) e última menção em Atos 1,13. O NT nada diz da sua atuação posterior nem da sua morte.",
   "early_source": "Orígenes, citado por Eusébio (HE 3,1), atribui a Tomé a Pártia, na repartição tradicional das missões. Os Atos de Tomé (apócrifo do século III, de Edessa, em siríaco) o levam à Índia, onde prega, faz milagres e é morto à lança por ordem de um rei. É literatura edificante antiga, mas não registro histórico; no século IV já se veneravam relíquias dele em Edessa, como atesta Efrém.",
   "later_tradition": "A tradição dos cristãos de São Tomé, no sul da Índia (Kerala), guarda a memória de uma fundação apostólica ligada a ele, e o túmulo em Mylapore (Chennai) é venerado até hoje — memória antiga e respeitável, sem comprovação documental do século I. A Lenda Áurea conta a viagem à Índia como arquiteto de um rei e o martírio à lança.",
   "evidence": "tradição posterior",
   "places": "Jerusalém (NT); Pártia (repartição tradicional); Índia e Edessa (tradição posterior)."
  },
  {
   "name": "Mateus",
   "nt": "Publicano chamado por Jesus (Mateus 9,9); Marcos 2,14 e Lucas 5,27 chamam o publicano de Levi — a identificação Mateus = Levi é a leitura tradicional, não explicitada no texto. Aparece nas listas dos Doze e pela última vez em Atos 1,13. O NT não narra atuação posterior nem morte.",
   "early_source": "Papias, citado por Eusébio (HE 3,39), atribui a Mateus uma coletânea dos ditos de Jesus em hebraico; Irineu (Contra as Heresias 3,1,1) liga o evangelho ao seu nome. Sobre a sua morte, nenhuma fonte antiga preservada diz coisa alguma.",
   "later_tradition": "Textos apócrifos tardios (Atos e Martírio de Mateus) o fazem pregar na Etiópia e ser morto à espada; outras tradições o colocam na Pérsia ou morrendo de morte natural. A Lenda Áurea conta o martírio na Etiópia. As versões se contradizem e nenhuma é antiga.",
   "evidence": "desconhecido",
   "places": "Cafarnaum e Jerusalém (NT); Etiópia ou Pérsia (lenda tardia)."
  },
  {
   "name": "Tiago filho de Alfeu",
   "nt": "Aparece apenas nas listas dos Doze (Mateus 10,3; Marcos 3,18; Lucas 6,15; Atos 1,13), sem atuação narrada. Não confundir com Tiago filho de Zebedeu (morto em Atos 12) nem com Tiago, irmão do Senhor (líder em Jerusalém). Se ele é o 'Tiago, o Menor', filho de Maria (Marcos 15,40), é hipótese debatida; o NT não o afirma.",
   "early_source": "Nenhuma fonte antiga preservada fala dele de forma distinguível dos outros Tiagos; os relatos antigos de 'Tiago' referem-se ao filho de Zebedeu ou ao irmão do Senhor.",
   "later_tradition": "Tradições tardias o fazem pregar no Egito ou morrer em Jerusalém, serrado ou apedrejado — relatos que claramente tomam emprestada a morte do irmão do Senhor. A Lenda Áurea trata de 'Tiago, o Menor' fundindo-o com o irmão do Senhor, confusão que a leitura cuidadosa precisa desfazer.",
   "evidence": "desconhecido",
   "places": "Desconhecido; Egito e Jerusalém aparecem só em tradição tardia e confusa."
  },
  {
   "name": "Tadeu/Judas Tadeu",
   "nt": "As listas não coincidem no nome: Mateus 10,3 e Marcos 3,18 trazem Tadeu (alguns manuscritos de Mateus leem Lebeu); Lucas 6,16 e Atos 1,13 trazem 'Judas, filho de Tiago'; João 14,22 menciona um 'Judas, não o Iscariotes'. A leitura tradicional identifica todos como a mesma pessoa — Judas Tadeu — para não confundir com Judas Iscariotes, mas o NT não faz essa identificação explicitamente. Nenhuma atuação posterior ou morte é narrada.",
   "early_source": "Eusébio (HE 1,13; 2,1) conta a missão de um Tadeu a Edessa, enviado a Abgar — mas esse Tadeu é apresentado como um dos setenta discípulos (o Addai da tradição siríaca), não necessariamente o apóstolo. Hegesipo, citado por Eusébio (HE 3,20), fala dos netos de Judas, 'irmão do Senhor', que é outra pessoa. Ou seja, a fonte antiga já mistura figuras com esse nome, e nada seguro se preserva sobre o fim do apóstolo.",
   "later_tradition": "Atos apócrifos tardios e a Lenda Áurea (que o trata junto com Simão) o fazem pregar na Mesopotâmia e na Pérsia, morto a golpes de clava ou machado — daí o machado como seu símbolo na arte. É tradição posterior, sem base antiga verificável.",
   "evidence": "desconhecido",
   "places": "Jerusalém (NT); Edessa (tradição sobre outro Tadeu); Mesopotâmia e Pérsia (tradição posterior)."
  },
  {
   "name": "Simão o Zelote",
   "nt": "Aparece apenas nas listas dos Doze: 'Simão, o Zelote' (Lucas 6,15; Atos 1,13) ou 'Simão, o Cananeu' (Mateus 10,4; Marcos 3,18) — 'cananeu' aqui translitera o aramaico para 'zeloso', não indica origem em Caná nem na terra de Canaã. O NT não narra atuação nem morte.",
   "early_source": "Nenhuma fonte antiga preservada fala do apóstolo Simão. Hegesipo, citado por Eusébio (HE 3,11; 4,22), conta o martírio de Simão filho de Clopas, sucessor de Tiago em Jerusalém, sob Trajano — é outra pessoa, embora a tradição posterior às vezes os funda.",
   "later_tradition": "Tradições tardias o fazem pregar no Egito, na Pérsia ao lado de Tadeu (morto serrado ao meio, segundo a Lenda Áurea, que trata Simão e Judas juntos) ou até na Britânia. São relatos incompatíveis e sem base antiga.",
   "evidence": "desconhecido",
   "places": "Desconhecido; Egito, Pérsia e Britânia aparecem só em tradição tardia."
  },
  {
   "name": "Matias",
   "nt": "Escolhido por sorteio para ocupar o lugar de Judas Iscariotes entre os Doze (Atos 1,15-26), por ter acompanhado Jesus desde o batismo de João. Depois disso, o NT nunca mais o menciona.",
   "early_source": "Eusébio (HE 1,12) o conta entre os setenta discípulos, sem acrescentar feitos nem morte. Nenhuma fonte antiga preservada narra a sua atuação ou o seu fim.",
   "later_tradition": "Tradições tardias o fazem pregar na Etiópia ou na Judeia e morrer apedrejado e decapitado; relíquias atribuídas a ele são veneradas em Trier, na Alemanha. A Lenda Áurea recolhe versões do seu martírio. Nada disso tem apoio antigo.",
   "evidence": "desconhecido",
   "places": "Jerusalém (NT); Etiópia ou Judeia (lenda tardia); Trier (relíquias, tradição medieval)."
  },
  {
   "name": "Paulo",
   "nt": "Apóstolo chamado depois da ressurreição (Atos 9; 1 Coríntios 15,8-9), missionário pelo Mediterrâneo. Atos termina com ele preso em Roma, em prisão domiciliar por dois anos (Atos 28,30-31), sem narrar o desfecho do processo nem a sua morte. 2 Timóteo 4,6-8 fala de morte próxima, mas a data e a autoria da carta são debatidas.",
   "early_source": "1 Clemente 5 (fim do século I) o apresenta como mártir após 'dar testemunho diante dos governantes', sem nomear a cidade. Inácio, Aos Romanos 4,3, o associa a Roma, com Pedro. Dionísio de Corinto e Gaio, citados por Eusébio (HE 2,25), falam do martírio dos dois em Roma e dos seus 'troféus' (o de Paulo, na Via Ostiense). Tertuliano (Scorpiace 15) diz que Paulo foi decapitado em Roma — modo coerente com a cidadania romana que Atos lhe atribui. Os Atos de Paulo (apócrifo do século II) já contam o martírio sob Nero.",
   "later_tradition": "Eusébio (HE 2,25) fixa o martírio em Roma sob Nero; Jerônimo (De viris illustribus 5) acrescenta o ano 14 de Nero, a decapitação e o sepultamento na Via Ostiense, onde fica a basílica de São Paulo Fora dos Muros. A Lenda Áurea enfeita a cena (leite em vez de sangue, cabeça que salta três vezes). A viagem à Espanha, planejada em Romanos 15,24, não tem confirmação antiga segura.",
   "evidence": "fonte antiga",
   "places": "Damasco, Antioquia e as cidades das viagens (NT); Roma (NT e tradição antiga)."
  },
  {
   "name": "Tiago irmão do Senhor",
   "nt": "Irmão de Jesus (Marcos 6,3; Gálatas 1,19), a quem o Ressuscitado apareceu (1 Coríntios 15,7). Torna-se a figura de referência da igreja de Jerusalém (Atos 15; 21,18; Gálatas 2,9.12). O NT não narra a sua morte — Atos 12,2 é outro Tiago, o filho de Zebedeu. Não confundir também com Tiago filho de Alfeu; identificá-lo com este último é tradição posterior, debatida.",
   "early_source": "Josefo (Antiguidades Judaicas 20,200-203), historiador judeu do século I, conta que em 62 d.C. o sumo sacerdote Anano fez apedrejar 'Tiago, irmão de Jesus, chamado Cristo', com outros, num intervalo de poder em Jerusalém. Hegesipo, citado por Eusébio (HE 2,23), dá uma versão mais dramática: lançado do pináculo do templo, apedrejado e morto com uma clava de pisoeiro; Clemente de Alexandria, citado por Eusébio (HE 2,1; 2,23), também fala da queda do pináculo. Os detalhes divergem, mas o núcleo — morte violenta em Jerusalém, por volta de 62 d.C. — tem apoio antigo e independente.",
   "later_tradition": "Jerônimo (De viris illustribus 2) recolhe a versão de Hegesipo. A Lenda Áurea o trata como 'Tiago, o Menor', fundindo-o com o filho de Alfeu. O chamado ossuário de Tiago, divulgado em 2002 com a inscrição 'Tiago, filho de José, irmão de Jesus', teve a autenticidade da inscrição fortemente contestada e não serve como prova.",
   "evidence": "fonte antiga",
   "places": "Nazaré e Jerusalém (NT); Jerusalém (morte, segundo Josefo e Hegesipo)."
  }
 ],
 "sources_note": "Síntese editorial a partir das fontes citadas em cada camada. Novo Testamento, fonte antiga (séculos I–III) e tradição posterior vêm separados de propósito; onde a evidência não alcança, o registro diz que não sabemos."
}


# Cristianismo medieval (2026-12-27): conteúdo completo mora em módulo
# próprio para o arquivo patrístico não virar parede; aqui só entra no
# mesmo dicionário que busca, download e tela já consomem.
from app.services.timeline_medieval_details import MEDIEVAL_EVENT_DETAILS

EVENT_DETAILS.update(MEDIEVAL_EVENT_DETAILS)

# Reforma e Contrarreforma (2026-12-27): mesmo padrão, módulo próprio.
from app.services.timeline_reformation_details import REFORMATION_EVENT_DETAILS

EVENT_DETAILS.update(REFORMATION_EVENT_DETAILS)

from app.services.timeline_early_modern_details import EARLY_MODERN_EVENT_DETAILS

EVENT_DETAILS.update(EARLY_MODERN_EVENT_DETAILS)

from app.services.timeline_modern_details import MODERN_EVENT_DETAILS

EVENT_DETAILS.update(MODERN_EVENT_DETAILS)

from app.services.timeline_contemporary_details import CONTEMPORARY_EVENT_DETAILS

EVENT_DETAILS.update(CONTEMPORARY_EVENT_DETAILS)


def attach_event_details(events: list[dict]) -> list[dict]:
    """Devolve cópias dos eventos com ``detail`` onde houver conteúdo completo.

    Não muta os dados originais: o detalhe mora neste módulo e é anexado na
    resposta da linha do tempo, para o evento continuar uma fonte só.
    """
    result = []
    for event in events:
        detail = EVENT_DETAILS.get(event.get("id"))
        result.append({**event, "detail": detail} if detail else event)
    return result


def render_event_detail_markdown(event: dict) -> str:
    """Markdown do conteúdo completo do evento, para baixar e guardar.

    Gerado da mesma estrutura que a tela mostra (uma fonte só): o arquivo
    nunca diverge do que o leitor viu no evento. Inclui fontes primárias com
    obra e trecho, decisão, o que ficou aberto e tradições separadas.
    """
    detail = EVENT_DETAILS[event["id"]]
    lines: list[str] = []
    title = event.get("title") or event.get("name") or event["id"]
    lines.append(f"# {title}")
    lines.append("")
    if event.get("date_label"):
        lines.append(f"**Data:** {event['date_label']}  ")
    lines.append("**Fonte:** Bereia — Linha do tempo, história da Igreja")
    lines.append("")
    if detail.get("headline"):
        lines.append(f"> {detail['headline']}")
        lines.append("")
    if event.get("description"):
        lines.append(event["description"])
        lines.append("")

    first = detail.get("first_layer") or {}
    if first:
        lines.append(f"## {first.get('title') or 'O que aconteceu'}")
        lines.append("")
        for paragraph in first.get("paragraphs", []):
            lines.append(paragraph)
            lines.append("")
        if first.get("key_point"):
            lines.append(f"**Em uma frase:** {first['key_point']}")
            lines.append("")
        if first.get("reflection"):
            lines.append(f"**Para a fé hoje:** {first['reflection']}")
            lines.append("")

    if detail.get("debated_topics"):
        lines.append("## Assuntos debatidos")
        lines.append("")
        for topic in detail["debated_topics"]:
            lines.append(f"### {topic['title']}")
            lines.append("")
            if topic.get("question"):
                lines.append(f"*{topic['question']}*")
                lines.append("")
            for position in topic.get("positions", []):
                lines.append(f"**{position['label']}:** {position['stance']}")
                if position.get("source_ref"):
                    lines.append(f"  Fonte: {position['source_ref']}")
                lines.append("")
            if topic.get("note"):
                lines.append(topic["note"])
                lines.append("")

    decision = detail.get("decision") or {}
    if decision:
        lines.append(f"## {decision.get('title') or 'O que foi decidido'}")
        lines.append("")
        for paragraph in decision.get("paragraphs", []):
            lines.append(paragraph)
            lines.append("")
        if decision.get("not_decided"):
            lines.append(f"**O que não foi decidido:** {decision['not_decided']}")
            lines.append("")

    if detail.get("primary_sources"):
        lines.append("## Fontes primárias")
        lines.append("")
        for source in detail["primary_sources"]:
            lines.append(f"### {source['author']} — {source['work']}")
            lines.append("")
            if source.get("locator"):
                lines.append(f"*{source['locator']}*")
                lines.append("")
            lines.append(source["summary"])
            lines.append("")
            if source.get("what_it_shows"):
                lines.append(f"**O que esta fonte mostra:** {source['what_it_shows']}")
                lines.append("")

    if detail.get("open_questions"):
        lines.append("## O que continuou aberto")
        lines.append("")
        for question in detail["open_questions"]:
            lines.append(f"### {question['title']}")
            lines.append("")
            lines.append(question["summary"])
            lines.append("")

    if detail.get("traditions"):
        lines.append("## Tradições e interpretações")
        lines.append("")
        for tradition in detail["traditions"]:
            lines.append(f"**{tradition['label']}:** {tradition['reading']}")
            lines.append("")

    if detail.get("apostles"):
        lines.append("## Apóstolo por apóstolo")
        lines.append("")
        lines.append(
            "Três camadas separadas: o que o Novo Testamento diz, o que a "
            "fonte antiga preserva e o que é tradição posterior."
        )
        lines.append("")
        for apostle in detail["apostles"]:
            lines.append(f"### {apostle['name']}")
            lines.append("")
            lines.append(f"**Evidência:** {apostle['evidence']}"
                         + (f" · {apostle['places']}" if apostle.get("places") else ""))
            lines.append("")
            lines.append(f"**No Novo Testamento:** {apostle['nt']}")
            lines.append("")
            lines.append(f"**Fonte antiga:** {apostle['early_source']}")
            lines.append("")
            lines.append(f"**Tradição posterior:** {apostle['later_tradition']}")
            lines.append("")

    if event.get("sources"):
        lines.append("## Referências do registro")
        lines.append("")
        for source in event["sources"]:
            lines.append(f"- {source}")
        lines.append("")
    if detail.get("sources_note"):
        lines.append("---")
        lines.append("")
        lines.append(detail["sources_note"])
        lines.append("")
    return "\n".join(lines)
