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
}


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
