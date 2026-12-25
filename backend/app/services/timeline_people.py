"""Fichas detalhadas das pessoas da igreja antiga, no próprio registro.

Pedido do Lucas (2026-12-25): os principais nomes do período ganham
descrição detalhada onde já estão — origens, livros que escreveram, onde
pastorearam/ensinaram, ministério e morte — sem duplicar conteúdo em
outro lugar. A barra de duração continua sendo a fonte de nome, datas e
papel curto (``timeline_data.TIMELINE_SPANS``); aqui mora o aprofundamento,
anexado como ``person_detail`` na resposta da linha do tempo.

Régua editorial do Bereia: tradição da maioria como leitura principal,
debate nomeado como aprofundamento, sem esconder divergência nem vender
consenso. Morte/martírio separa evidência de tradição posterior no campo
``death.evidence``. Fontes são obras verificáveis com trecho, nunca
citação inventada.
"""

PEOPLE_DETAILS: dict[str, dict] = {
 "ignatius": {
  "headline": "Bispo de Antioquia a caminho do martírio em Roma, autor das sete cartas que são o retrato mais antigo do episcopado monárquico e da unidade em torno do bispo.",
  "origins": "Origem exata desconhecida, provavelmente sírio de Antioquia ou de seu entorno. Nenhuma fonte antiga confiável informa família, nascimento ou conversão; as tradições posteriores que o fazem discípulo direto de João ou criança tomada nos braços por Jesus não têm base nos textos mais antigos e devem ser lidas como devoção posterior.",
  "ministry": [
   {
    "place": "Antioquia da Síria",
    "role": "Bispo (epíscopo) da comunidade cristã",
    "period": "fim do séc. I até c. 107/110"
   },
   {
    "place": "Esmirna e Troas (em trânsito, prisioneiro)",
    "role": "Autor de cartas às igrejas da Ásia Menor e a Policarpo",
    "period": "c. 107/110, durante a viagem para Roma"
   },
   {
    "place": "Roma",
    "role": "Condenado às feras; destino final da escolta",
    "period": "c. 107/110"
   }
  ],
  "works": [
   {
    "title": "Cartas às igrejas de Éfeso, Magnésia, Trales, Roma, Filadélfia e Esmirna, e a Policarpo (recensão média, 7 cartas)",
    "note": "Corpus central e geralmente aceito; defendem unidade, bispo único, eucaristia e a realidade da carne de Cristo contra leituras docéticas e judaizantes.",
    "status": "preservadas"
   },
   {
    "title": "Recensão longa das cartas e cartas adicionais (a Maria de Cassobola, aos antioquenos, a Hero etc.)",
    "note": "Expansões e acréscimos de séculos posteriores; úteis para a história da recepção, não para reconstruir Inácio.",
    "status": "preservadas, mas consideradas inautênticas"
   },
   {
    "title": "Recensão curta (síria) de três cartas",
    "note": "Versões abreviadas em siríaco de Éfeso, Roma e Policarpo; debate antigo sobre prioridade, hoje a maioria prefere a recensão média grega.",
    "status": "preservadas em siríaco"
   }
  ],
  "life": [
   "Inácio aparece na história já como bispo preso, conduzido por soldados da Síria a Roma. Nas paradas, igrejas o visitam e ele escreve cartas curtas, urgentes e pessoais. O quadro que ele pressupõe é o de comunidades com um bispo, presbíteros e diáconos, e ele insiste que nada se faça sem o bispo — formulação que a tradição posterior leu como fundamento do episcopado monárquico, embora historiadores debatam quanto disso era realidade geral e quanto era o programa que Inácio defendia para igrejas ainda em organização variada.",
   "Teologicamente, ele é testemunha precoce de linguagem alta sobre Cristo — chama Jesus de Deus em várias passagens — e de uma eucaristia entendida como carne do Salvador, contra quem negava a realidade do sofrimento de Cristo. Ao mesmo tempo, pede às igrejas que não intervenham para livrá-lo, porque deseja o martírio como discipulado. Essa desejo expresso nas cartas moldou séculos de espiritualidade do martírio, e também gerou debate: leitura majoritária vê convicção pastoral sincera; leituras críticas discutem retórica, contexto de perseguição local e o risco de transformar o desejo dele em norma para todos."
  ],
  "death": {
   "summary": "Martirizado em Roma, provavelmente lançado às feras, por volta de 107/110, no reinado de Trajano segundo a tradição cronológica antiga.",
   "evidence": "Evidência antiga: as próprias cartas (sobretudo Romanos) anunciam a condenação às feras; Policarpo, em Filipenses 9 e 13, já fala de Inácio entre os que sofreram e pede notícias dele; Eusébio, História Eclesiástica 3.36, registra o envio a Roma e as cartas. Tradição posterior: atas de martírio detalhadas (Martyrium Ignatii), data exata, ano preciso e relatos de relíquias são tardios e lendários; a data oscila entre c. 107 e c. 110 ou pouco depois, e não há ata contemporânea do processo."
  },
  "traditions": [
   {
    "label": "Tradição da maioria (católica, ortodoxa e boa parte protestante histórica)",
    "reading": "Padre apostólico e mártir; testemunha da estrutura episcopal antiga, da eucaristia e da cristologia alta já no início do séc. II."
   },
   {
    "label": "Debate histórico nomeado",
    "reading": "Até que ponto o bispo único já era norma universal ou proposta de Inácio; autenticidade e data das cartas foram muito contestadas no séc. XIX e hoje a recensão média é amplamente aceita, sem unanimidade sobre detalhes."
   },
   {
    "label": "Leitura evangélica brasileira contemporânea",
    "reading": "Costuma valorizar a coragem e a centralidade de Cristo, mas questiona usar Inácio como prova direta de um modelo único e obrigatório de governo da igreja para hoje."
   }
  ],
  "sources": [
   "Inácio, Cartas (recensão média): Romanos; Esmirniotas 8; Magnésios 6–7; Efésios 20",
   "Policarpo, Carta aos Filipenses 9; 13",
   "Eusébio de Cesareia, História Eclesiástica 3.36",
   "Jerônimo, De viris illustribus 16"
  ]
 },
 "polycarp": {
  "headline": "Bispo de Esmirna e elo vivo, na memória da igreja antiga, entre os apóstolos e a geração de Ireneu; mártir idoso cuja morte foi narrada em um dos relatos de martírio mais antigos.",
  "origins": "Nascido por volta de 69, provavelmente na Ásia Menor; o local exato e a família são desconhecidos. Ireneu afirma que Policarpo conviveu com João e com outros que viram o Senhor, afirmação central para sua autoridade, mas transmitida por memória de discípulo, não por documento contemporâneo de Policarpo.",
  "ministry": [
   {
    "place": "Esmirna (Ásia Menor)",
    "role": "Bispo da igreja local",
    "period": "início do séc. II até c. 155/156"
   },
   {
    "place": "Roma",
    "role": "Visita ao bispo Aniceto para tratar da data da Páscoa (quartodecimanismo)",
    "period": "c. 154/155"
   }
  ],
  "works": [
   {
    "title": "Carta aos Filipenses",
    "note": "Exortação pastoral com forte uso de textos que hoje estão no Novo Testamento; trata de presbíteros, viúvas, jovens e do caso de um presbítero caído. Debate se são uma ou duas cartas fundidas.",
    "status": "preservada (grego parcial e latim completo)"
   },
   {
    "title": "Outras cartas às igrejas vizinhas",
    "note": "Ireneu menciona cartas de Policarpo a igrejas e irmãos; não sobreviveram.",
    "status": "perdidas"
   },
   {
    "title": "Martírio de Policarpo (sobre ele, não dele)",
    "note": "Carta da igreja de Esmirna narrando sua prisão e morte; texto fundamental para a memória do martírio, com camadas e acréscimos debatidos.",
    "status": "preservada"
   }
  ],
  "life": [
   "Policarpo é lembrado menos por um sistema teológico próprio e mais por autoridade pastoral e memória apostólica. Ireneu, que o ouviu quando jovem, o apresenta como testemunha fiel do ensino recebido, que se opunha a Marcião e a outras leituras que considerava desvios. Na visita a Roma, segundo Ireneu citado por Eusébio, ele e Aniceto não concordaram sobre o dia de celebrar a Páscoa, mas mantiveram a comunhão — episódio muito citado como exemplo de divergência antiga sem ruptura, embora também mostre que práticas diferentes já coexistiam.",
   "Sua carta aos filipenses é sóbria, bíblica e moral, sem especulação. A tradição majoritária o lê como ponte entre era apostólica e igreja do séc. II; a pesquisa histórica discute a precisão das lembranças de Ireneu décadas depois e a datação exata de sua vida, sem que isso apague o peso que ele já tinha para contemporâneos como Inácio, que lhe escreveu e confiou recados a ele."
  ],
  "death": {
   "summary": "Martirizado em Esmirna, queimado em fogueira e, segundo o relato, atingido por punhal quando o fogo não o consumiu, por volta de 155/156 (alguns propõem data um pouco posterior).",
   "evidence": "Evidência antiga: o Martírio de Policarpo, carta da igreja de Esmirna, narra prisão, interrogatório pelo procônsul, recusa de amaldiçoar Cristo e execução pública; Eusébio, História Eclesiástica 4.15, reproduz trechos. Tradição e debate: elementos miraculosos do relato (fogo em forma de abóbada, pomba, perfume) e a data exata são discutidos; a maioria dos historiadores aceita um núcleo histórico de execução pública de um bispo idoso, sem tratar cada detalhe narrativo como ata judicial."
  },
  "traditions": [
   {
    "label": "Tradição da maioria",
    "reading": "Padre apostólico, discípulo de João, modelo de fidelidade até a morte e de sucessão apostólica entendida como continuidade de ensino."
   },
   {
    "label": "Debate histórico nomeado",
    "reading": "Data do martírio (155/156 contra propostas posteriores), unidade da Carta aos Filipenses e camadas do relato de martírio."
   },
   {
    "label": "Leitura evangélica brasileira contemporânea",
    "reading": "Valoriza a firmeza e a simplicidade bíblica; tende a ler a sucessão como fidelidade ao evangelho, não como garantia automática de cargo."
   }
  ],
  "sources": [
   "Policarpo, Carta aos Filipenses",
   "Martírio de Policarpo (carta da igreja de Esmirna), esp. 9–16",
   "Ireneu, Contra as Heresias 3.3.4; citado em Eusébio, História Eclesiástica 5.20 e 5.24",
   "Eusébio de Cesareia, História Eclesiástica 4.14–15"
  ]
 },
 "justin": {
  "headline": "Filósofo convertido que abriu escola cristã em Roma e defendeu a fé diante do império com as Apologias e o Diálogo com Trifão.",
  "origins": "Nascido por volta de 100 em Flávia Neápolis, na Samaria (atual Nablus), de família pagã de origem grega ou romana. Ele mesmo conta sua busca filosófica — estoicismo, peripatetismo, pitagorismo e platonismo — até o encontro com um ancião que o apontou para os profetas, relato programático da abertura do Diálogo com Trifão.",
  "ministry": [
   {
    "place": "Éfeso (tradição do diálogo)",
    "role": "Debate com o judeu Trifão, cenário literário do Diálogo",
    "period": "c. 132–135 (cenário narrado)"
   },
   {
    "place": "Roma",
    "role": "Mestre cristão com escola própria; apologista diante das autoridades",
    "period": "c. 150–165, em dois períodos"
   }
  ],
  "works": [
   {
    "title": "Primeira Apologia",
    "note": "Defesa do cristianismo ao imperador Antonino Pio; descreve culto, batismo e eucaristia dos cristãos de seu tempo — fonte preciosa e debatida sobre prática antiga.",
    "status": "preservada"
   },
   {
    "title": "Segunda Apologia",
    "note": "Texto mais curto, ligado a injustiças recentes contra cristãos em Roma; relação exata com a Primeira é debatida.",
    "status": "preservada"
   },
   {
    "title": "Diálogo com Trifão",
    "note": "Longo debate com um interlocutor judeu sobre Lei, profecias e Cristo; mistura memória, construção literária e polêmica antiga que exige leitura crítica hoje.",
    "status": "preservada"
   },
   {
    "title": "Sintagma contra todas as heresias; Contra Marcião; Sobre a ressurreição e outros tratados citados por autores antigos",
    "note": "Conhecidos por citações de Ireneu, Eusébio e outros; o conteúdo só pode ser reconstruído parcialmente.",
    "status": "perdidas ou fragmentárias"
   }
  ],
  "life": [
   "Justino manteve o manto de filósofo depois de convertido e apresentou o cristianismo como a filosofia verdadeira. Sua doutrina do Logos — Cristo como Palavra de Deus que também semeou sementes de verdade entre filósofos e povos — abriu caminho para diálogo com a cultura grega, e ao mesmo tempo gerou debate duradouro: tradição majoritária vê ponte missionária e apologética; críticos, antigos e modernos, perguntam se a linguagem do Logos subordina o Filho ao Pai ou heleniza demais a fé. Ele também esperava um reino milenar literal, posição que ele mesmo reconhece não ser de todos os cristãos de seu tempo.",
   "Em Roma, ensinava, debatia com filósofos rivais como o cínico Crescente e formava alunos. Não era bispo: era mestre leigo reconhecido, o que mostra a variedade de autoridades na igreja do séc. II. Sua descrição dominical — leituras, exortação, orações, pão e vinho com água, coleta para necessitados — é das mais antigas fora do Novo Testamento e deve ser lida como retrato de sua comunidade, não como regra uniforme de todas as igrejas."
  ],
  "death": {
   "summary": "Martirizado em Roma por volta de 165, decapitado com companheiros após recusar sacrificar aos deuses, sob o prefeito Rústico.",
   "evidence": "Evidência antiga: as Atas de Justino e companheiros registram interrogatório e sentença em forma próxima a ata, embora transmitidas em recensões posteriores; Eusébio, História Eclesiástica 4.16, liga a morte à hostilidade de Crescente e ao tempo de Marco Aurélio. Tradição posterior: detalhes de culto, relíquias e data festiva exata são desenvolvimento devocional; o núcleo — execução de um mestre cristão em Roma nos anos 160 — é amplamente aceito."
  },
  "traditions": [
   {
    "label": "Tradição da maioria",
    "reading": "Primeiro grande apologista, mártir e testemunha da fé racional e pública do cristianismo antigo."
   },
   {
    "label": "Debate nomeado",
    "reading": "Logos e subordinação, milenarismo, relação entre filosofia grega e evangelho, e o tom polêmico do Diálogo em relação ao judaísmo, hoje lido com crítica histórica e teológica."
   },
   {
    "label": "Leitura evangélica brasileira contemporânea",
    "reading": "Valoriza a apologética e a coragem; nem sempre acompanha o milenarismo nem todas as formulações sobre o Logos."
   }
  ],
  "sources": [
   "Justino, Primeira Apologia 61–67 (batismo, eucaristia e culto dominical)",
   "Justino, Diálogo com Trifão 2–8 (itinerário filosófico); 80 (milenarismo)",
   "Atas de Justino e companheiros (interrogatório diante de Rústico)",
   "Eusébio de Cesareia, História Eclesiástica 4.8–9; 4.16–18"
  ]
 },
 "origen": {
  "headline": "O maior erudito cristão dos três primeiros séculos: mestre em Alexandria e Cesareia, autor da Hexapla e de uma obra imensa que formou — e dividiu — a teologia posterior.",
  "origins": "Nascido por volta de 185, provavelmente em Alexandria, em família cristã; o pai, Leônidas, foi martirizado na perseguição de Sétimo Severo (c. 202), segundo Eusébio. Formado na cultura grega alexandrina e, segundo a tradição antiga, ouvinte de Amônio Sacas, o mesmo ambiente filosófico de Plotino — ponto debatido nos detalhes.",
  "ministry": [
   {
    "place": "Alexandria",
    "role": "Mestre da escola catequética; pregador e comentarista",
    "period": "c. 203–231/232"
   },
   {
    "place": "Cesareia da Palestina",
    "role": "Mestre, pregador ordenado presbítero e fundador de escola e biblioteca",
    "period": "c. 232–250"
   },
   {
    "place": "Capadócia, Atenas, Antioquia e Arábia (viagens)",
    "role": "Convidado a ensinar e a debater doutrina com bispos e comunidades",
    "period": "anos 230–240"
   }
  ],
  "works": [
   {
    "title": "Hexapla",
    "note": "Edição monumental do Antigo Testamento em seis colunas (hebraico e versões gregas) para estudo textual; restaram fragmentos e sua influência nas versões posteriores.",
    "status": "perdida como conjunto; fragmentária"
   },
   {
    "title": "Sobre os Princípios (De principiis)",
    "note": "Primeira tentativa sistemática de teologia cristã; preservada sobretudo na tradução latina de Rufino, que suavizou trechos — problema textual real para citar Orígenes.",
    "status": "preservada em tradução e fragmentos gregos"
   },
   {
    "title": "Contra Celso",
    "note": "Resposta ao ataque pagão de Celso; fonte maior para apologética, exegese e vida cristã do séc. III.",
    "status": "preservada"
   },
   {
    "title": "Comentários e homilias sobre quase toda a Bíblia; Sobre a Oração; Exortação ao Martírio; cartas",
    "note": "Produção vastíssima ditada a taquígrafos; parte em grego, parte em traduções latinas de Rufino e Jerônimo, parte perdida.",
    "status": "parcialmente preservadas; muito se perdeu"
   }
  ],
  "life": [
   "Orígenes uniu erudição filológica, pregação pastoral e especulação teológica como ninguém antes dele. Seu método distinguia sentidos da Escritura — literal, moral e espiritual/alegórico — e formou gerações no Oriente e, via traduções, no Ocidente. A tradição majoritária reconhece dívida enorme: sem ele, não há Atanásio nem Capadócios do mesmo jeito. Ao mesmo tempo, teses associadas a ele — preexistência das almas, restauração final de todos (apokatastasis), certa subordinação do Filho e do Espírito na linguagem anterior a Niceia — foram debatidas já na antiguidade e condenadas em sínodos dos séculos VI, numa recepção que mistura textos dele, de discípulos e de origenistas posteriores; historiadores insistem em separar Orígenes do origenismo tardio.",
   "Sua vida também foi conflito institucional: ordenado presbítero em Cesareia sem aprovação do bispo Demétrio de Alexandria, foi deposto e expulso de Alexandria, e refez a escola na Palestina com apoio de bispos locais. O episódio é lido de formas opostas — indisciplina contra autoridade legítima, ou perseguição de um mestre por rivalidade — e as fontes antigas já tomam partido. O relato de Eusébio sobre sua automutilação juvenil, ligado a uma leitura literal de Mateus 19, é transmitido como fato por Eusébio e repetido por muitos, mas também contestado como difamação ou mal-entendido; deve ser apresentado como relato antigo debatido, não como certeza."
  ],
  "death": {
   "summary": "Morreu por volta de 253/254, provavelmente em Tiro, depois de preso e torturado na perseguição de Décio (250–251) e libertado já muito debilitado; não foi executado.",
   "evidence": "Evidência antiga: Eusébio, História Eclesiástica 6.39, registra prisão, torturas e morte pouco depois, aos cerca de 69 anos; cartas dele citadas por Eusébio descrevem o sofrimento. Tradição e debate: local exato da morte e da sepultura (Tiro) vêm de tradição posterior; chamá-lo simplesmente de mártir executado simplifica — ele é melhor descrito como confessor que morreu em consequência da perseguição."
  },
  "traditions": [
   {
    "label": "Tradição da maioria",
    "reading": "Mestre genial e controverso: fonte indispensável de exegese e teologia, recebido seletivamente; santo para alguns calendários orientais antigos, condenado em teses específicas por sínodos posteriores."
   },
   {
    "label": "Debate nomeado",
    "reading": "Alegoria e seus limites, apokatastasis, preexistência das almas, linguagem trinitária pré-nicena e quanto das condenações do séc. VI atinge o próprio Orígenes."
   },
   {
    "label": "Leitura evangélica brasileira contemporânea",
    "reading": "Admira a erudição e o Contra Celso; costuma rejeitar alegoria sem freio e restauração universal como doutrina, sem apagar sua importância histórica."
   }
  ],
  "sources": [
   "Eusébio de Cesareia, História Eclesiástica 6 (biografia extensa de Orígenes)",
   "Orígenes, Contra Celso; Sobre os Princípios (prefácio e livros 1–4); Sobre a Oração",
   "Jerônimo, De viris illustribus 54; Cartas sobre a controvérsia origenista",
   "Gregório Taumaturgo, Discurso de agradecimento a Orígenes"
  ]
 },
 "athanasius": {
  "headline": "Bispo de Alexandria e defensor central da fé de Niceia — o Filho consubstancial ao Pai — ao custo de cinco exílios ao longo de quase meio século de episcopado.",
  "origins": "Nascido por volta de 296/298, provavelmente em Alexandria, em família cristã de língua grega e também conhecedor do copta do Egito. Formado no ambiente alexandrino; a tradição de que foi secretário de Alexandre e presente em Niceia (325) como diácono é antiga e plausível, embora detalhes biográficos da juventude sejam escassos.",
  "ministry": [
   {
    "place": "Alexandria",
    "role": "Bispo (patriarca) da igreja do Egito",
    "period": "328–373, com cinco exílios intercalados"
   },
   {
    "place": "Tréveris (Gália), Roma, deserto do Egito e outros refúgios",
    "role": "Exilado que escrevia, articulava apoio e pastoreava à distância",
    "period": "exílios em 335–337, 339–346, 356–362, 362–363 e 365–366"
   }
  ],
  "works": [
   {
    "title": "Sobre a Encarnação do Verbo (e Contra os Gentios)",
    "note": "Obra juvenil clássica: o Verbo se fez homem para restaurar a humanidade; leitura devocional e teológica permanente.",
    "status": "preservada"
   },
   {
    "title": "Discursos contra os Arianos; Defesa contra os Arianos; História dos Arianos; Sobre os Sínodos",
    "note": "Arsenal polêmico e histórico da controvérsia nicena; fontes primárias, mas também peças de parte que exigem confronto com outras vozes do séc. IV.",
    "status": "preservadas"
   },
   {
    "title": "Cartas Festais, sobretudo a 39ª (367)",
    "note": "Cartas anuais de Páscoa; a de 367 lista os 27 livros do Novo Testamento como hoje reconhecidos — marco na história do cânon, sem ser decreto universal instantâneo.",
    "status": "preservadas (grego, copta e siríaco, em parte)"
   },
   {
    "title": "Vida de Antão",
    "note": "Biografia do monge do deserto que espalhou o monaquismo pelo império; autoria atanasiana amplamente aceita, com debates de detalhe.",
    "status": "preservada"
   },
   {
    "title": "Cartas a Serapião sobre o Espírito Santo; Tomo aos Antioquenos",
    "note": "Defesa da divindade do Espírito e esforço de reconciliação terminológica entre nicenos.",
    "status": "preservadas"
   }
  ],
  "life": [
   "Atanásio sucedeu Alexandre em 328 e passou o episcopado no centro da crise ariana: Ário e seus apoiadores ensinavam um Filho criado e inferior; Niceia (325) confessou o Filho consubstancial (homoousios) ao Pai. Imperadores oscilaram, sínodos se contradisseram e Atanásio foi deposto, exilado e restaurado repetidas vezes. A tradição majoritária o celebra como confessor da fé; a pesquisa histórica acrescenta que ele também era político hábil, duro com adversários e capaz de simplificar o campo oposto sob o rótulo de arianos — o que não apaga a centralidade teológica do que defendeu, mas impede retrato de vitral.",
   "Pastoralmente, ligou Alexandria ao monaquismo do deserto, escreveu para monges e virgens e usou as Cartas Festais para ensinar e ordenar a vida da igreja egípcia. Sua teologia da encarnação e da divinização (theosis) — Deus se fez homem para que o homem fosse divinizado, na fórmula que ele consagrou a partir de tradição anterior — marcou sobretudo o Oriente. No Ocidente e no meio evangélico brasileiro, ele é lido principalmente como defensor da divindade plena de Cristo e testemunha do cânon."
  ],
  "death": {
   "summary": "Morreu em Alexandria em 2 de maio de 373, de causas naturais, ainda bispo, após o último retorno do exílio.",
   "evidence": "Evidência antiga: cronologias antigas e historiadores como Sócrates e Sozomeno registram a morte em 373 e a sucessão por Pedro II; Gregório de Nazianzo, Oração 21, é elogio fúnebre próximo aos fatos. Tradição posterior: relatos de milagres, relíquias e detalhes de culto são desenvolvimento devocional; não há martírio — sua confissão foi o exílio repetido, não a execução."
  },
  "traditions": [
   {
    "label": "Tradição da maioria",
    "reading": "Doutor da Igreja e pilar de Niceia; sua defesa do homoousios é recebida como fidelidade ao evangelho por católicos, ortodoxos e protestantes históricos."
   },
   {
    "label": "Debate nomeado",
    "reading": "Métodos políticos e retórica contra adversários, alcance real da Carta Festal 39 sobre o cânon fora do Egito e quanto o termo ariano descreve bem todos os seus oponentes."
   },
   {
    "label": "Leitura evangélica brasileira contemporânea",
    "reading": "Alta estima pela defesa da divindade de Cristo e pela lista do Novo Testamento; leitura mais cautelosa da divinização e do monaquismo como modelo."
   }
  ],
  "sources": [
   "Atanásio, Sobre a Encarnação; Discursos contra os Arianos 1–3; Carta Festal 39 (367)",
   "Atanásio, Vida de Antão; Cartas a Serapião 1",
   "Gregório de Nazianzo, Oração 21 (elogio a Atanásio)",
   "Sócrates Escolástico, História Eclesiástica 1–4; Sozomeno, História Eclesiástica 2–6"
  ]
 },
 "augustine": {
  "headline": "Bispo de Hipona e pensador mais influente do cristianismo ocidental: Confissões, A Cidade de Deus e a teologia da graça que moldou catolicismo e Reforma — e segue debatida.",
  "origins": "Nascido em 13 de novembro de 354 em Tagaste, na Numídia (atual Souk Ahras, Argélia), filho de Patrício, pagão que se batizou no fim da vida, e de Mônica, cristã cuja oração e persistência ele narra nas Confissões. Formação retórica em Cartago; passou pelo maniqueísmo, pelo ceticismo e pelo neoplatonismo antes da conversão em Milão (386) e do batismo por Ambrósio (387).",
  "ministry": [
   {
    "place": "Tagaste",
    "role": "Vida comunitária de estudo e oração após o retorno à África",
    "period": "388–391"
   },
   {
    "place": "Hipona (atual Annaba, Argélia)",
    "role": "Presbítero (391) e depois bispo; pregador, juiz de causas e escritor",
    "period": "391/395–430"
   },
   {
    "place": "Cartago e concílios africanos",
    "role": "Debatedor contra donatistas e pelagianos; voz teológica da África latina",
    "period": "411 (conferência de Cartago) e anos seguintes"
   }
  ],
  "works": [
   {
    "title": "Confissões",
    "note": "Autobiografia espiritual e teológica em forma de oração; fonte primária de sua vida até c. 400, escrita com intenção pastoral e literária, não como ata neutra.",
    "status": "preservada"
   },
   {
    "title": "A Cidade de Deus",
    "note": "Resposta ao saque de Roma (410) e visão da história entre cidade de Deus e cidade terrena; obra de maturidade em 22 livros.",
    "status": "preservada"
   },
   {
    "title": "Sobre a Trindade",
    "note": "Longa elaboração da doutrina trinitária latina e da imagem de Deus na mente humana.",
    "status": "preservada"
   },
   {
    "title": "Sobre a Doutrina Cristã; Enchiridion; Retratações",
    "note": "Hermeneutica e pregação; resumo da fé; revisão crítica que ele mesmo fez da própria obra no fim da vida.",
    "status": "preservadas"
   },
   {
    "title": "Tratados contra maniqueus, donatistas e pelagianos; sermões e cartas (centenas)",
    "note": "Corpus imenso; sermões novos continuam sendo identificados em manuscritos, e parte da pregação antiga se perdeu.",
    "status": "preservadas em grande parte; parte perdida"
   }
  ],
  "life": [
   "Agostinho pastoreou uma cidade portuária africana por quase quarenta anos, pregando com frequência, arbitrando disputas e escrevendo sem parar. Enfrentou três frentes que definiram sua teologia: o maniqueísmo de sua juventude, o donatismo que dividia a igreja africana sobre a pureza dos ministros, e o pelagianismo sobre graça e vontade humana. Daí nasceram formulações decisivas para o Ocidente: pecado original, graça preveniente, predestinação, igreja como corpo misto até o juízo e sacramentos cuja validade não depende da santidade do ministro.",
   "A tradição majoritária ocidental o recebe como doutor maior; ao mesmo tempo, é o padre mais debatido: católicos, reformados, luteranos, arminianos e ortodoxos leem Agostinho de modos diferentes e disputam sua herança, sobretudo sobre graça, livre-arbítrio e predestinação. Leituras críticas modernas também discutem sua defesa da coerção contra donatistas, suas posições sobre sexualidade e casamento e o peso do neoplatonismo em sua teologia. Nada disso é consenso simples — inclusive a igreja brasileira contemporânea, de centro evangélico, costuma acolher a graça e as Confissões com entusiasmo e divergir, internamente, sobre predestinação."
  ],
  "death": {
   "summary": "Morreu em Hipona em 28 de agosto de 430, durante o cerco dos vândalos à cidade, de doença na velhice; não foi martirizado.",
   "evidence": "Evidência antiga: Possídio, seu discípulo, escreveu a Vida de Agostinho logo depois, narrando os últimos dias, a oração com salmos penitenciais e a morte durante o cerco; as Retratações e cartas finais confirmam o período. Tradição posterior: transferência de relíquias para a Sardenha e depois Pavia, milagres e iconografia são desenvolvimentos medievais; o núcleo biográfico de Possídio é fonte próxima e geralmente confiável nos fatos centrais."
  },
  "traditions": [
   {
    "label": "Tradição da maioria ocidental",
    "reading": "Doutor da graça e mestre do Ocidente; católicos e protestantes históricos o citam como autoridade maior, cada um destacando o Agostinho que confirma sua leitura."
   },
   {
    "label": "Debate nomeado",
    "reading": "Predestinação e vontade, pecado original e bebês, coerção religiosa, sexualidade, e a recepção mais reservada no Oriente ortodoxo, que o honra sem adotar todas as suas formulações latinas."
   },
   {
    "label": "Leitura evangélica brasileira contemporânea",
    "reading": "Confissões e graça são muito amadas; predestinação divide calvinistas e arminianos, e ambos reivindicam Agostinho — sinal de que ele não resolve sozinho a disputa."
   }
  ],
  "sources": [
   "Agostinho, Confissões 1–9 (vida até a conversão e morte de Mônica)",
   "Agostinho, A Cidade de Deus 1; 14; 19; Sobre a Graça e o Livre-Arbítrio; Retratações (prólogo)",
   "Possídio, Vida de Agostinho 27–31 (últimos dias e morte)",
   "Agostinho, Cartas 93 (coerção e donatistas) e 186/194 (graça e pelagianismo)"
  ]
 },
 "irenaeus-lyons": {
  "headline": "Bispo de Lião vindo da Ásia Menor, autor de Contra as Heresias — a grande defesa da regra da fé, da Escritura e da recapitulação de tudo em Cristo.",
  "origins": "Nascido por volta de 130, provavelmente em Esmirna ou região da Ásia Menor; ouviu Policarpo quando jovem, memória que ele mesmo registra. Formado na cultura grega e nas Escrituras, migrou para a Gália, onde a comunidade de Lião e Vienne reunia muitos cristãos de origem oriental.",
  "ministry": [
   {
    "place": "Lião (Gália)",
    "role": "Presbítero e depois bispo, sucedendo Potino após a perseguição de 177",
    "period": "c. 177–202"
   },
   {
    "place": "Roma (missão)",
    "role": "Portador da carta dos mártires de Lião ao bispo Eleutério; depois mediador na controvérsia da Páscoa com Vítor",
    "period": "177 e c. 190–195"
   }
  ],
  "works": [
   {
    "title": "Contra as Heresias (Adversus haereses), 5 livros",
    "note": "Refutação sobretudo do gnosticismo valentiniano e exposição da fé apostólica; preservada completa em latim antigo e em fragmentos gregos e armênios.",
    "status": "preservada em tradução latina e fragmentos"
   },
   {
    "title": "Demonstração da Pregação Apostólica",
    "note": "Resumo catequético da fé a partir da história da salvação; redescoberta em armênio no séc. XX.",
    "status": "preservada em armênio"
   },
   {
    "title": "Cartas e tratados (a Florino, a Vítor, Sobre o Ogdóade e outros citados por Eusébio)",
    "note": "Conhecidos por citações; a carta a Vítor sobre a Páscoa sobrevive em trechos via Eusébio.",
    "status": "perdidas ou fragmentárias"
   }
  ],
  "life": [
   "Ireneu escreveu contra mestres gnósticos que dividiam Deus, desprezavam a criação e a carne e reivindicavam conhecimento secreto. Sua resposta virou clássica: um só Deus criador, um só Cristo que recapitula — resume e refaz — a história de Adão, Escritura lida inteira e regra da fé recebida publicamente nas igrejas, com sucessão de bispos como verificação pública do ensino, não como segredo. A tradição majoritária o lê como pai da teologia católica e ortodoxa nesse sentido amplo; leituras protestantes valorizam a regra da fé e a centralidade de Cristo, discutindo quanto a sucessão episcopal dele autoriza estruturas posteriores.",
   "Ele também é testemunha importante do cânon em formação — usa os quatro evangelhos como dado e cita amplamente cartas apostólicas — e de expectativas milenares e da restauração da criação, que nem todas as tradições posteriores mantiveram do mesmo modo. Como pastor, interveio junto a Vítor de Roma pedindo que não rompesse comunhão com as igrejas da Ásia pela data da Páscoa, episódio de moderação que Eusébio preservou e que contrasta com a dureza de sua polêmica anti-gnóstica."
  ],
  "death": {
   "summary": "Morreu por volta de 202, em Lião; o martírio que a tradição posterior lhe atribui não é confirmado por fonte antiga próxima.",
   "evidence": "Evidência antiga: Eusébio, História Eclesiástica 5, registra seu episcopado e escritos sem narrar martírio; Jerônimo também não o apresenta como mártir executado. Tradição posterior: a partir de séculos depois (Gregório de Tours e martirológios), Ireneu aparece como mártir na perseguição de Sétimo Severo; historiadores tratam isso como tradição tardia possível, não comprovada, e a data de 202 é aproximação."
  },
  "traditions": [
   {
    "label": "Tradição da maioria",
    "reading": "Doutor da unidade da fé, da Escritura e da recapitulação; ponte entre Policarpo e a teologia do séc. III."
   },
   {
    "label": "Debate nomeado",
    "reading": "Alcance da sucessão apostólica, milenarismo, precisão de seu retrato dos gnósticos — hoje confrontado com textos gnósticos originais encontrados em Nag Hammadi — e martírio tardio."
   },
   {
    "label": "Leitura evangélica brasileira contemporânea",
    "reading": "Valoriza regra da fé, Cristo centro e criação boa; tende a ler sucessão como fidelidade doutrinária pública, não como cadeia automática de autoridade."
   }
  ],
  "sources": [
   "Ireneu, Contra as Heresias 1.10 (regra da fé); 3.1–4 (Escritura e sucessão); 5 (ressurreição e recapitulação)",
   "Ireneu, Demonstração da Pregação Apostólica",
   "Eusébio de Cesareia, História Eclesiástica 5.4–8; 5.20; 5.23–24",
   "Jerônimo, De viris illustribus 35"
  ]
 },
 "clement-alexandria": {
  "headline": "Mestre alexandrino que tentou pensar a fé cristã em diálogo aberto com a filosofia e a cultura grega, autor da trilogia Exortação, Pedagogo e Tapeçarias.",
  "origins": "Nascido por volta de 150, provavelmente em Atenas ou de família ateniense, convertido já adulto após viajar e ouvir mestres cristãos em vários lugares, até fixar-se em Alexandria junto a Panteno. Os dados biográficos são escassos e vêm sobretudo de suas alusões e de Eusébio; nem o nome Tito Flávio Clemente é totalmente seguro nos detalhes.",
  "ministry": [
   {
    "place": "Alexandria",
    "role": "Mestre da escola catequética, sucessor de Panteno; formador de Orígenes na geração seguinte",
    "period": "c. 190–202/203"
   },
   {
    "place": "Capadócia e Jerusalém (refúgio)",
    "role": "Exilado durante a perseguição de Sétimo Severo; apoiou igrejas locais",
    "period": "c. 203–215"
   }
  ],
  "works": [
   {
    "title": "Exortação aos Gregos (Protréptico)",
    "note": "Convite aos pagãos cultos para deixar os mitos e seguir o Logos; apologética em linguagem literária grega.",
    "status": "preservada"
   },
   {
    "title": "O Pedagogo (Paedagogus)",
    "note": "Formação moral cristã no cotidiano — comida, roupa, casamento, conduta; retrato vivo de uma comunidade urbana abastada.",
    "status": "preservada"
   },
   {
    "title": "Tapeçarias (Stromata), 8 livros",
    "note": "Notas eruditas e nem sempre sistemáticas sobre fé, conhecimento (gnosis cristã), filosofia e Escritura; o livro 8 é fragmentário.",
    "status": "preservada em grande parte"
   },
   {
    "title": "Hipotyposes (Esboços) e outros tratados e cartas",
    "note": "Comentários bíblicos citados por Eusébio e Fócio; sobreviveram fragmentos, incluindo trechos discutidos sobre Marcos.",
    "status": "perdidas ou fragmentárias"
   }
  ],
  "life": [
   "Clemente é o primeiro cristão a tratar a filosofia grega, de forma ampla e positiva, como preparação e aliada da fé, sem igualar as duas: a filosofia seria para os gregos algo como a Lei para os judeus, um pedagogo até Cristo. Sua imagem do cristão maduro como verdadeiro gnóstico — que conhece por amor e vive em impassibilidade e caridade — reapropria a linguagem dos gnósticos que ele combatia. A tradição majoritária reconhece nele o início da teologia culta alexandrina; críticas antigas e modernas perguntam se ele intelectualizou a fé para uma elite e se certas teses suas sobre Logos, casamento e riqueza equilibram bem o evangelho.",
   "Ele também é testemunha antiga de tradições sobre os evangelhos, da vida urbana cristã e de uma leitura alegórica moderada, anterior ao sistema de Orígenes. Não foi bispo nem mártir conhecido: foi mestre. Sua canonização antiga foi revertida no Ocidente quando seu nome saiu do Martirológio Romano no séc. XVI por dúvidas sobre culto e doutrina — episódio que mostra recepção dividida, enquanto o Oriente o manteve em memória mais favorável."
  ],
  "death": {
   "summary": "Morreu por volta de 215, provavelmente na Capadócia ou na Palestina, longe de Alexandria; causa e circunstâncias desconhecidas, sem martírio registrado.",
   "evidence": "Evidência antiga: Eusébio, História Eclesiástica 6.11 e 6.14, e uma carta do bispo Alexandre de Jerusalém citada por Eusébio mostram Clemente vivo e ativo após a fuga de Alexandria, já por volta de 211; depois disso some das fontes. Tradição posterior: datas exatas, local de sepultura e culto são reconstruções tardias; qualquer ano preciso deve ser apresentado como estimativa."
  },
  "traditions": [
   {
    "label": "Tradição da maioria",
    "reading": "Pioneiro do diálogo fé e cultura e da escola alexandrina; lido com gratidão e cautela, sem o peso doutrinário de Atanásio ou Agostinho."
   },
   {
    "label": "Debate nomeado",
    "reading": "Filosofia como preparação ou contaminação, gnosis cristã, alegoria, ética dos ricos e a autenticidade de fragmentos atribuídos a ele, como a chamada Carta a Teodoro sobre Marcos secreto."
   },
   {
    "label": "Leitura evangélica brasileira contemporânea",
    "reading": "Interessa para apologética cultural e formação; gera reserva quando o conhecimento parece virar nível superior de cristão."
   }
  ],
  "sources": [
   "Clemente de Alexandria, Exortação aos Gregos; O Pedagogo 1; Tapeçarias 1 e 6–7",
   "Eusébio de Cesareia, História Eclesiástica 5.11; 6.6; 6.11; 6.13–14",
   "Jerônimo, De viris illustribus 38",
   "Fócio, Biblioteca, códice 109–111 (resumos de obras perdidas)"
  ]
 },
 "tertullian": {
  "headline": "Escritor cartaginês de latim afiado que deu ao Ocidente vocabulário teológico decisivo — trindade, substância, pessoa — e terminou ligado ao montanismo rigorista.",
  "origins": "Nascido por volta de 160 em Cartago, no norte da África romana, de família pagã; formação retórica e possivelmente jurídica, embora a identificação com um jurista homônimo citado no Digesto seja debatida. Converteu-se adulto, impressionado, segundo sua retórica, pela coragem dos mártires; era casado e escreveu à esposa.",
  "ministry": [
   {
    "place": "Cartago",
    "role": "Escritor, apologista e mestre cristão; a tradição antiga o chama presbítero, ponto discutido",
    "period": "c. 197–220"
   },
   {
    "place": "Cartago (círculo montanista)",
    "role": "Defensor do montanismo, movimento profético e rigorista da Nova Profecia",
    "period": "a partir de c. 207/208"
   }
  ],
  "works": [
   {
    "title": "Apologético (Apologeticum)",
    "note": "Defesa dos cristãos diante das autoridades romanas; frase célebre sobre o sangue dos mártires como semente, em paráfrase frequente que não deve ser citada sem conferir o texto.",
    "status": "preservada"
   },
   {
    "title": "Prescrição contra os Hereges; Contra Marcião (5 livros); Contra Práxeas",
    "note": "Fundamentos da polêmica ocidental; em Contra Práxeas desenvolve linguagem de uma substância e três pessoas para falar de Pai, Filho e Espírito.",
    "status": "preservadas"
   },
   {
    "title": "Sobre o Batismo; Sobre a Oração; Sobre a Penitência; Aos Mártires",
    "note": "Fontes antigas para prática, disciplina e espiritualidade; suas posições mudam com o rigor montanista posterior.",
    "status": "preservadas"
   },
   {
    "title": "Obras em grego e tratados perdidos citados por Jerônimo e outros",
    "note": "Ele escreveu também em grego no início; esse corpus se perdeu quase todo.",
    "status": "perdidas"
   }
  ],
  "life": [
   "Tertuliano é paradoxo permanente: ninguém deu tanto ao latim cristão e poucos foram tão pouco recebidos como autoridade plena. Ele cunhou ou consolidou termos que o Ocidente herdou e defendeu, contra Marcião e contra o modalismo de Práxeas, um Deus e distinção real entre Pai, Filho e Espírito — sem que sua formulação seja idêntica, sem mais, aos credos posteriores. Sua pergunta retórica sobre o que Atenas tem a ver com Jerusalém virou símbolo de rejeição da filosofia, embora ele mesmo usasse retórica e direito com mestria e dialogasse com a cultura que atacava.",
   "Com o tempo, aproximou-se do montanismo, movimento que valorizava profecia atual, jejuns e disciplina rigorosa, e passou a criticar a igreja majoritária como psíquica e relaxada, sobretudo em penitência, casamento após viuvez e fuga na perseguição. A tradição majoritária o lê seletivamente: gênio apologético e teológico inicial, voz rigorista e separatista no fim. Evangélicos brasileiros costumam citar o apologista e o defensor da Trindade, e deixar de lado o montanista — recorte que deve ser nomeado, não escondido."
  ],
  "death": {
   "summary": "Morreu por volta de 220 ou pouco depois, provavelmente em Cartago, já idoso segundo Jerônimo; não há martírio registrado.",
   "evidence": "Evidência antiga: Jerônimo, De viris illustribus 53, diz que viveu até idade avançada e resume sua trajetória e obras; nenhum relato antigo de execução existe. Tradição posterior: datas exatas, retorno à igreja majoritária ou fundação de seita própria (tertulianistas) são reconstruções a partir de menções tardias como Agostinho, Sobre as Heresias 86; devem ser apresentadas como incertas."
  },
  "traditions": [
   {
    "label": "Tradição da maioria",
    "reading": "Pai da teologia latina e apologista maior, recebido com reserva por causa do montanismo; não é santo no calendário romano."
   },
   {
    "label": "Debate nomeado",
    "reading": "Presbiterado, formação jurídica, cronologia da virada montanista, alcance de sua linguagem trinitária e rigor disciplinar contra a prática pastoral majoritária."
   },
   {
    "label": "Leitura evangélica brasileira contemporânea",
    "reading": "Valoriza apologética, Trindade e seriedade moral; rejeita, em geral, o rigorismo que negava restauração após pecados graves."
   }
  ],
  "sources": [
   "Tertuliano, Apologético 50; Prescrição contra os Hereges 7; 21; 36",
   "Tertuliano, Contra Práxeas 2; 12; Sobre o Batismo 1–8",
   "Jerônimo, De viris illustribus 53",
   "Eusébio de Cesareia, História Eclesiástica 2.2; 3.20 (citações do Apologético)"
  ]
 },
 "cyprian-carthage": {
  "headline": "Bispo de Cartago na perseguição de Décio, organizador da unidade da igreja africana e mártir sob Valeriano; autor de Sobre a Unidade da Igreja Católica.",
  "origins": "Nascido por volta de 200, provavelmente em Cartago, em família pagã abastada; mestre de retórica antes da conversão, já adulto, por volta de 245/246, quando distribuiu bens e adotou vida ascética, segundo seu biógrafo Pontio e seu próprio escrito A Donato.",
  "ministry": [
   {
    "place": "Cartago",
    "role": "Presbítero e logo bispo da igreja cartaginesa e referência para a África latina",
    "period": "248/249–258"
   },
   {
    "place": "Refúgio fora de Cartago",
    "role": "Governou por cartas durante a perseguição de Décio",
    "period": "250–251"
   },
   {
    "place": "Curubis (exílio) e Cartago",
    "role": "Exilado sob Valeriano e depois executado",
    "period": "257–258"
   }
  ],
  "works": [
   {
    "title": "Sobre a Unidade da Igreja Católica (De unitate)",
    "note": "Defesa da unidade em torno dos bispos contra cisma; duas recensões do capítulo 4 geram debate antigo sobre o papel de Pedro e de Roma.",
    "status": "preservada em duas recensões"
   },
   {
    "title": "Cartas (81 preservadas)",
    "note": "Arquivo pastoral e político da crise dos lapsi, do cisma de Novaciano e da disputa do rebatismo; fonte primária de primeira ordem.",
    "status": "preservadas"
   },
   {
    "title": "A Donato; Sobre os Caídos (De lapsis); Sobre a Oração do Senhor; Sobre a Mortalidade",
    "note": "Conversão, disciplina dos que sacrificaram na perseguição, oração e consolo na peste.",
    "status": "preservadas"
   },
   {
    "title": "Testemunhos a Quirino e outros tratados de compilação bíblica",
    "note": "Coleções de textos bíblicos por tema, muito usadas depois; parte da atribuição de tratados menores é debatida.",
    "status": "preservadas; atribuições menores debatidas"
   }
  ],
  "life": [
   "Cipriano assumiu Cartago às vésperas da perseguição de Décio (250), que exigia sacrifício e gerou multidões de caídos — os lapsi — e depois o problema de como restaurá-los. Fugindo para governar por cartas, foi acusado de covardia por uns e defendido como pastor prudente por outros; ao voltar, impôs penitência ordenada contra tanto o rigor que negava perdão quanto a pressa que readmitia sem disciplina. Contra cismas, formulou uma eclesiologia forte do bispo e da unidade: fora da igreja não há salvação, frase dele em contexto de cisma que tradições posteriores ampliaram ou restringiram de modos muito diferentes.",
   "Nos anos 255–257, entrou em choque com Estêvão de Roma sobre batismo administrado por hereges: Cipriano e concílios africanos exigiam rebatismo; Roma aceitava o batismo anterior com imposição de mãos. A prática que prevaleceu no Ocidente foi a romana, não a de Cipriano — fato importante para não vender sua autoridade como vitória em tudo. A tradição majoritária o honra como mártir e pastor da unidade; o debate nomeado inclui fuga na perseguição, rebatismo, alcance da frase sobre salvação fora da igreja e a leitura do capítulo 4 de Sobre a Unidade nas duas recensões."
  ],
  "death": {
   "summary": "Martirizado em Cartago em 14 de setembro de 258, decapitado após recusar sacrificar, sob o procônsul Galério Máximo na perseguição de Valeriano.",
   "evidence": "Evidência antiga excepcional: as Atas proconsulares de Cipriano registram interrogatórios de 257 e 258 em forma próxima a processo; Pontio, Vida de Cipriano, narra prisão, exílio e execução por testemunha próxima; Eusébio, História Eclesiástica 7.3, e Jerônimo confirmam o quadro. Tradição posterior: milagres, relíquias e detalhes devocionais acrescentam camadas, mas o núcleo — exílio, julgamento e decapitação pública em 258 — é dos martírios antigos melhor documentados."
  },
  "traditions": [
   {
    "label": "Tradição da maioria",
    "reading": "Mártir, pastor da unidade e modelo de bispo em perseguição e peste; autoridade maior da África latina antes de Agostinho."
   },
   {
    "label": "Debate nomeado",
    "reading": "Rebatismo (posição vencida na prática ocidental), fuga em 250, sentido exato de fora da igreja não há salvação e recensões de Sobre a Unidade 4."
   },
   {
    "label": "Leitura evangélica brasileira contemporânea",
    "reading": "Admira coragem, cuidado com os pobres e disciplina restauradora; questiona eclesiologia episcopal forte e qualquer uso da frase dele para fechar a salvação a uma instituição."
   }
  ],
  "sources": [
   "Cipriano, Sobre a Unidade da Igreja Católica 4–6; Sobre os Caídos; Cartas 55; 73–75 (rebatismo)",
   "Atas proconsulares de Cipriano (interrogatórios de 257 e 258)",
   "Pontio, Vida de Cipriano",
   "Eusébio de Cesareia, História Eclesiástica 6.43; 7.3; Jerônimo, De viris illustribus 67"
  ]
 },
 "ephrem-syrian": {
  "headline": "Diácono e poeta-teólogo de língua siríaca em Nísibis e Edessa, cujos hinos ensinaram a fé a um povo inteiro e lembram que a igreja antiga não falava só grego e latim.",
  "origins": "Nascido por volta de 306 em Nísibis, na fronteira romano-persa (atual Nusaybin, Turquia), em família cristã segundo a tradição siríaca mais confiável; relatos posteriores de pai pagão e conversão dramática são considerados lendários por muitos estudiosos. Formado na escola e na igreja de Nísibis sob o bispo Tiago e seus sucessores.",
  "ministry": [
   {
    "place": "Nísibis",
    "role": "Diácono, mestre e comentarista; defensor da cidade em hinos durante cercos persas",
    "period": "c. 330–363"
   },
   {
    "place": "Edessa (atual Şanlıurfa, Turquia)",
    "role": "Diácono, mestre e poeta da igreja siríaca após a entrega de Nísibis aos persas",
    "period": "363–373"
   }
  ],
  "works": [
   {
    "title": "Hinos (madrashe): Sobre a Fé, Sobre o Paraíso, Sobre a Natividade, Contra as Heresias, Sobre Nísibis",
    "note": "Poesia teológica cantada por coros, incluindo vozes femininas segundo a tradição; doutrina em imagem, paradoxo e símbolo, não em tratado escolástico.",
    "status": "preservados em siríaco, em grande parte"
   },
   {
    "title": "Comentários ao Gênesis e ao Êxodo; Comentário ao Diatessarão",
    "note": "Exegese siríaca antiga; o comentário à harmonia dos evangelhos de Taciano sobrevive em siríaco parcial e armênio.",
    "status": "preservados parcialmente"
   },
   {
    "title": "Sermões em verso (memre) e prosa polêmica contra Bardaisan, Marcião e Mani",
    "note": "Defesa da fé nicena e da criação boa contra dualismos e determinismo astral.",
    "status": "preservados em parte"
   },
   {
    "title": "Obras gregas e latinas atribuídas a Efrém (Efrém grego)",
    "note": "Corpus enorme de textos ascéticos e homilias sob seu nome, em maioria pseudepígrafos posteriores; não devem ser citados como se fossem o Efrém siríaco.",
    "status": "preservadas, mas em grande parte inautênticas"
   }
  ],
  "life": [
   "Efrém viveu entre impérios: Nísibis foi cercada repetidas vezes pelos persas sassânidas e, em 363, entregue por tratado, forçando a população cristã a migrar para Edessa. Ele transformou essa experiência em hinos de lamento, confiança e ensino. Como diácono — não bispo, e a tradição de que fugiu da ordenação episcopal deve ser lida com cautela —, ensinou por poesia: símbolos (raza), tipos bíblicos e paradoxos da encarnação, com Maria, a Igreja e a alma em linguagem rica que tradições posteriores desenvolveram de modos distintos.",
   "Sua teologia é nicena sem o vocabulário técnico grego dos Capadócios: ele confessa o Filho verdadeiro Deus contra arianos e contra dualistas, mantendo reverência diante do mistério e crítica a quem quer definir Deus por curiosidade. A tradição majoritária, sobretudo siríaca e ortodoxa, o honra como Harpa do Espírito Santo e doutor; o Ocidente latino o reconheceu doutor da Igreja só em 1920. Para o leitor brasileiro, Efrém corrige o mapa: houve teologia profunda em siríaco, cantada, feminina também nos coros, fora do eixo grego-latino — sem precisar romantizar nem apagar debates sobre autoria e transmissão dos hinos."
  ],
  "death": {
   "summary": "Morreu em Edessa em 9 de junho de 373, segundo a tradição cronológica siríaca, provavelmente após ajudar no socorro durante uma fome; não foi martirizado.",
   "evidence": "Evidência antiga: Jerônimo, De viris illustribus 115, já o conhece como diácono de Edessa e escritor em siríaco traduzido ao grego; cronologias siríacas fixam a morte em 373. Tradição posterior: a Vida de Efrém siríaca é tardia e hagiográfica, com encontros lendários (como a visita a Basílio de Cesareia) e milagres; detalhes de fome, testamento e sepultura vêm dessa camada e devem ser apresentados como tradição, não como ata."
  },
  "traditions": [
   {
    "label": "Tradição da maioria (siríaca, ortodoxa e católica)",
    "reading": "Doutor e poeta da fé, testemunha da teologia siríaca nicena e da espiritualidade do símbolo e do hino."
   },
   {
    "label": "Debate nomeado",
    "reading": "Autoria e camadas dos hinos, relação entre Efrém siríaco e Efrém grego pseudepígrafo, mariologia posterior projetada sobre ele e detalhes lendários da Vida tardia."
   },
   {
    "label": "Leitura evangélica brasileira contemporânea",
    "reading": "Valoriza poesia bíblica, encarnação e igreja fora do Ocidente; lê com cautela desenvolvimentos marianos e ascéticos posteriores atribuídos a ele."
   }
  ],
  "sources": [
   "Efrém, Hinos sobre o Paraíso; Hinos sobre a Fé; Hinos contra as Heresias; Hinos sobre Nísibis",
   "Efrém, Comentário ao Gênesis; Comentário ao Diatessarão (siríaco e armênio)",
   "Jerônimo, De viris illustribus 115",
   "Crônicas e tradição siríaca antiga sobre Nísibis e Edessa (com cautela diante da Vida tardia de Efrém)"
  ]
 },
 "eusebius-caesarea": {
  "headline": "O historiador que preservou a memória da igreja dos primeiros séculos — e o bispo próximo de Constantino cuja teologia foi disputada",
  "origins": "Eusébio (c. 260–339) nasceu provavelmente na Palestina, talvez na própria Cesareia Marítima, numa família cristã sobre a qual quase nada se sabe com segurança. Formou-se na escola de Cesareia, herdeira da biblioteca e do trabalho de Orígenes e de Pânfilo, seu mestre e amigo, a quem dedicou uma biografia hoje perdida. Sobreviveu à perseguição de Diocleciano (303–313), que descreveu de perto; Pânfilo foi martirizado em 310 e Eusébio assumiu a continuidade da escola e da biblioteca, uma das maiores do cristianismo antigo.",
  "ministry": [
   {
    "place": "Cesareia Marítima (Palestina)",
    "role": "Presbítero e depois bispo; responsável pela escola e pela biblioteca",
    "period": "bispo c. 314–339"
   },
   {
    "place": "Niceia (Bitínia)",
    "role": "Participante do Concílio de Niceia; apresentou uma confissão de fé da sua igreja e subscreveu o credo niceno",
    "period": "325"
   },
   {
    "place": "Corte imperial (Nicomédia / Constantinopla)",
    "role": "Conselheiro e orador próximo de Constantino, sem cargo cortesão formal conhecido",
    "period": "c. 324–337"
   }
  ],
  "works": [
   {
    "title": "História Eclesiástica",
    "note": "Em dez livros, narra a igreja dos apóstolos até a vitória de Constantino sobre Licínio (324). É a fonte principal — muitas vezes a única — para documentos, listas de bispos e escritos perdidos dos três primeiros séculos, que ele cita extensamente.",
    "status": "preservada integralmente em grego"
   },
   {
    "title": "Crônica (Chronicon)",
    "note": "Tabelas cronológicas sincronizando história bíblica e história dos povos; moldou a cronologia cristã posterior. O original grego perdeu-se; conhece-se pela tradução latina de Jerônimo, que a continuou, e por uma versão armênia.",
    "status": "preservada em traduções e fragmentos"
   },
   {
    "title": "Vida de Constantino",
    "note": "Biografia elogiosa do imperador escrita após a morte dele (337), com documentos e cartas imperiais transcritos. Leitura devocional e política ao mesmo tempo: precisa ser lida como panegírico, não como reportagem neutra.",
    "status": "preservada integralmente"
   },
   {
    "title": "Preparação Evangélica e Demonstração Evangélica",
    "note": "Apologia em larga escala: a Preparação reúne citações de autores pagãos e judeus (preservando textos hoje perdidos); a Demonstração argumenta o cumprimento das profecias em Cristo.",
    "status": "Preparação preservada; Demonstração parcial (livros 1–10 de 15)"
   },
   {
    "title": "Sobre os mártires da Palestina",
    "note": "Relato das perseguições na Palestina entre 303 e 311, com testemunho próximo dos acontecimentos.",
    "status": "preservada em versão longa e em versão breve"
   },
   {
    "title": "Onomasticon",
    "note": "Dicionário de lugares bíblicos com distâncias e situação no seu tempo; fonte valiosa para a geografia da Palestina antiga.",
    "status": "preservado em grego e na tradução latina de Jerônimo"
   }
  ],
  "life": [
   "A tradição da maioria das igrejas o recebe, antes de tudo, como o pai da história da igreja: sem a História Eclesiástica, muito do que se sabe dos séculos II e III — cartas de bispos, atas de mártires, listas de obras de autores perdidos — simplesmente não existiria. O método dele, de citar documentos longos em vez de só resumi-los, é o que permite até hoje conferir as fontes por trás da narrativa. Ao mesmo tempo, a leitura crítica nomeia o limite: ele escreve como cristão vitorioso depois de Constantino, organiza o passado como marcha da ortodoxia contra heresias e perseguições, e a Vida de Constantino é elogio declarado ao imperador que ele via como instrumento de Deus.",
   "Na controvérsia ariana, Eusébio ficou no meio do fogo. Em Niceia (325), apresentou a confissão batismal de Cesareia, que o concílio considerou insuficiente, e acabou subscrevendo o credo com o termo homoousios (da mesma substância), explicando-se depois por carta à sua igreja. Nos anos seguintes, aproximou-se do grupo que buscava fórmulas mais brandas que as de Atanásio e participou de sínodos que depuseram bispos nicenos, como Eustácio de Antioquia e o próprio Atanásio em Tiro (335). Por isso, a tradição nicena posterior o tratou com desconfiança teológica, enquanto reconhecia sua erudição; historiadores modernos debatem se ele era um ariano convicto, um subordinacionista de formação origenista anterior à polêmica, ou um moderado que queria paz a qualquer preço. Não há consenso, e a ficha honesta registra os três lados sem canonizar nenhum.",
   "Como pastor em Cesareia, sua marca foi a escola e a biblioteca: copistas, estudo das Escrituras no texto grego, comentários e a formação de leitores. Foi também quem recebeu de Constantino o pedido de cinquenta cópias luxuosas da Bíblia para as igrejas da nova capital — episódio contado por ele mesmo na Vida de Constantino (4.36) e ainda discutido pelos estudiosos quanto à relação dessas cópias com manuscritos famosos como o Códice Sinaítico e o Vaticano. Essa ligação direta é hipótese, não fato estabelecido."
  ],
  "death": {
   "summary": "Morreu por volta de 339, provavelmente em Cesareia, já idoso, dois anos depois da morte de Constantino (337). Não há relato de martírio nem de morte violenta; a tradição não o venera como mártir, e seu nome não entrou nos calendários de santos da maioria das igrejas, justamente pela sombra da controvérsia ariana.",
   "evidence": "A data é inferida: ele ainda escreve a Vida de Constantino depois de 337 e seu sucessor em Cesareia, Acácio, já aparece como bispo por volta de 340 (Jerônimo, Sobre os homens ilustres, 98, trata de Acácio como sucessor). Não existe relato contemporâneo da morte, da causa ou do sepultamento; qualquer detalhe além disso é reconstrução posterior."
  },
  "traditions": [
   {
    "label": "Tradição da maioria",
    "reading": "Pai da história da igreja e preservador indispensável das fontes dos primeiros séculos; lido com gratidão pelo arquivo que salvou e com cautela pelo elogio a Constantino e pela posição ambígua na crise ariana."
   },
   {
    "label": "Debate nomeado: era ariano?",
    "reading": "Atanásio e a tradição nicena posterior o agruparam aos arianos; defensores antigos e parte dos estudiosos modernos veem um teólogo de formação anterior a Niceia, subordinacionista sem ser ariano no sentido de Ário. A carta dele à igreja de Cesareia após Niceia, preservada por Atanásio (Sobre os decretos de Niceia, 33) e por Teodoreto, é a peça central do debate."
   },
   {
    "label": "Debate nomeado: confiabilidade histórica",
    "reading": "Historiadores divergem sobre quanto ele selecionou e moldou documentos. O consenso prático é usá-lo como fonte primária insubstituível, conferindo sempre que possível o documento citado contra outras testemunhas, em vez de tratá-lo como cronista neutro ou como falsificador."
   }
  ],
  "sources": [
   "Eusébio, História Eclesiástica 1.1 (propósito e método); 8–9 (perseguição de Diocleciano); 10 (paz da igreja)",
   "Eusébio, Vida de Constantino 3.7–13 (Niceia); 4.36 (as cinquenta Bíblias); 4.62–75 (morte de Constantino)",
   "Carta de Eusébio à igreja de Cesareia, preservada em Atanásio, Sobre os decretos do Concílio de Niceia, 33",
   "Jerônimo, Sobre os homens ilustres, 81 (Eusébio) e 98 (Acácio, sucessor)",
   "Sócrates Escolástico, História Eclesiástica 1.8; Sozomeno, História Eclesiástica 1.21 (Niceia e a confissão de Cesareia)"
  ]
 },
 "macrina-younger": {
  "headline": "A irmã mais velha que formou Basílio e Gregório de Nissa — filósofa, fundadora de comunidade e mestra da família",
  "origins": "Macrina, a Jovem (c. 327–379), nasceu na Capadócia, provavelmente em Cesareia, filha mais velha de Basílio, o Velho, e Emélia, numa família cristã rica e influente. Recebeu o nome da avó paterna, Macrina, a Velha, que, segundo a tradição familiar registrada por Gregório de Nissa, havia ouvido Gregório Taumaturgo e sofrido na perseguição. Teve nove irmãos, entre eles Basílio de Cesareia, Gregório de Nissa e Pedro de Sebaste. A educação dela, incomum para uma menina da época, foi feita em casa, centrada nas Escrituras — Gregório conta que a mãe evitava a literatura pagã para ela e punha os Salmos e a Sabedoria de Salomão no centro da formação.",
  "ministry": [
   {
    "place": "Propriedade da família em Annesi, às margens do rio Íris (Ponto)",
    "role": "Fundadora e dirigente de uma comunidade ascética feminina, depois mista com a comunidade masculina vizinha",
    "period": "c. 352–379"
   },
   {
    "place": "Annesi e região",
    "role": "Mestra espiritual da família e de discípulas; conselheira procurada na região, segundo o relato do irmão",
    "period": "c. 352–379"
   }
  ],
  "works": [
   {
    "title": "Nenhuma obra escrita preservada",
    "note": "Macrina não deixou escritos próprios conhecidos. O que se sabe dela vem quase inteiramente de dois textos do irmão Gregório de Nissa: a Vida de Macrina, biografia escrita após a morte dela, e o diálogo Sobre a alma e a ressurreição, em que Gregório a apresenta como mestra que responde às perguntas dele sobre a morte e a esperança cristã. São fontes primárias preciosas, mas são a memória de um irmão que a admirava — leitura que pede esse desconto.",
    "status": "sem obra própria; conhecida pelos escritos de Gregório de Nissa"
   }
  ],
  "life": [
   "A tradição da maioria — ortodoxa e católica, que a veneram como santa, e também a leitura protestante que a reconhece como figura histórica — a apresenta como a verdadeira mestra dos capadócios. Gregório de Nissa a chama de mestra dele e de Basílio. Quando Basílio voltou dos estudos em Atenas, cheio de orgulho da retórica, foi Macrina, segundo Gregório, quem o atraiu para a vida ascética e filosófica. Quando o noivo dela morreu ainda jovem, ela recusou novo casamento, dizendo-se já comprometida, e permaneceu na casa materna. Após a morte do pai, convenceu a mãe Emélia a transformar a propriedade de Annesi numa comunidade em que senhoras e servas viviam em igualdade, com oração, trabalho manual e partilha de bens — um arranjo socialmente radical para uma família da elite.",
   "A comunidade de Annesi cresceu e virou referência: acolhia órfãs e mulheres em tempo de fome, e Macrina dirigia a casa feminina enquanto o irmão Pedro, e depois Basílio por um tempo, cuidavam da comunidade masculina do outro lado do rio. Gregório a descreve debatendo filosofia com naturalidade: no diálogo Sobre a alma e a ressurreição, ambientado nos dias finais dela, é Macrina quem conduz o argumento sobre a imortalidade da alma e a ressurreição do corpo, consolando o irmão que chorava a morte recente de Basílio. Historiadores debatem quanto das falas é dela e quanto é construção literária de Gregório, que conhecia o modelo do Fédon de Platão; o debate é nomeado e não se resolve com o material que restou. O que não se disputa é o papel formador dela sobre os irmãos, atestado também por Gregório de Nazianzo.",
   "Ela também sustentou a família nas crises: cuidou da mãe até a morte, administrou os bens que foram sendo distribuídos aos pobres e manteve a comunidade unida durante os conflitos com o imperador Valente e a pressão ariana sobre Basílio. A imagem que fica das fontes não é a de uma reclusa distante, mas a de uma administradora e teóloga prática, cuja autoridade era reconhecida sem cargo eclesiástico formal — ela nunca foi ordenada, e sua liderança foi a de fundadora e mestra, não a de bispa ou presbítera."
  ],
  "death": {
   "summary": "Morreu em 379, em Annesi, poucos meses depois da morte de Basílio (janeiro de 379), após uma doença que Gregório descreve com febre e fraqueza progressiva. Gregório chegou a tempo de conversar com ela nos últimos dias e relatou a morte e o funeral em detalhe na Vida de Macrina.",
   "evidence": "A fonte é a Vida de Macrina de Gregório de Nissa (capítulos finais, 21–34), escrita por testemunha ocular e irmão. É evidência primária forte para os fatos gerais — doença, morte em Annesi, funeral com grande participação da comunidade e da região, sepultamento junto aos pais na igreja dos Quarenta Mártires próxima dali. Os discursos e orações finais que Gregório transcreve são a memória literária dele, não gravação; devem ser lidos como retrato fiel ao espírito, sem garantia palavra por palavra."
  },
  "traditions": [
   {
    "label": "Tradição da maioria",
    "reading": "Santa venerada no Oriente e no Ocidente (festa em 19 de julho), lembrada como modelo de vida ascética, de igualdade dentro da comunidade e de sabedoria teológica feminina no século IV."
   },
   {
    "label": "Debate nomeado: quanto é dela, quanto é de Gregório?",
    "reading": "Estudiosos divergem sobre a autoria real dos argumentos no diálogo Sobre a alma e a ressurreição. A posição mais comum hoje é intermediária: Gregório compôs o texto, mas a partir de conversas reais com uma irmã cuja capacidade intelectual ele e outros testemunham. Vender o diálogo como transcrição literal ou descartá-lo como invenção são os dois extremos a evitar."
   },
   {
    "label": "Leitura contemporânea",
    "reading": "Pesquisadoras e pesquisadores da história das mulheres na igreja antiga a citam como evidência de liderança teológica feminina reconhecida, exercida fora dos cargos ordenados. Essa leitura é interpretação moderna sobre as fontes antigas, não uma reivindicação que a própria Macrina tenha registrado."
   }
  ],
  "sources": [
   "Gregório de Nissa, Vida de Macrina (biografia completa; formação, comunidade de Annesi, morte e funeral)",
   "Gregório de Nissa, Sobre a alma e a ressurreição (diálogo em que Macrina é a mestra)",
   "Gregório de Nazianzo, Carta 76 (consolo a Gregório de Nissa pela morte de Macrina) e Epitáfios sobre Emélia e Macrina",
   "Basílio de Cesareia, Cartas (referências à família e a Annesi, ex. Carta 223 sobre a formação recebida em casa)"
  ]
 },
 "basil-caesarea": {
  "headline": "Basílio Magno: o bispo que organizou a vida monástica, enfrentou o imperador e construiu um hospital para os pobres",
  "origins": "Basílio (330–379) nasceu em Cesareia da Capadócia, numa família cristã rica e culta: o pai, Basílio, o Velho, era retórico; a mãe, Emélia, vinha de família de mártires; a irmã mais velha, Macrina, foi sua formadora espiritual. Estudou em Cesareia, Constantinopla e Atenas, onde fez amizade para a vida toda com Gregório de Nazianzo. De volta à Capadócia, abandonou a carreira de retórico, foi batizado e retirou-se para Annesi, onde, com Gregório, compilou a Filocalia, antologia dos escritos de Orígenes.",
  "ministry": [
   {
    "place": "Annesi (Ponto) e comunidades da Capadócia",
    "role": "Fundador e organizador de comunidades monásticas; redator das Regras para a vida comum",
    "period": "c. 358–365"
   },
   {
    "place": "Cesareia da Capadócia",
    "role": "Presbítero e braço direito do bispo Eusébio; organizou o socorro na fome de 368",
    "period": "365–370"
   },
   {
    "place": "Cesareia da Capadócia",
    "role": "Bispo e metropolita da Capadócia; defensor da fé nicena contra a pressão do imperador Valente",
    "period": "370–379"
   }
  ],
  "works": [
   {
    "title": "Sobre o Espírito Santo",
    "note": "Tratado de 375 em defesa da divindade do Espírito Santo, escrito com linguagem cuidadosa num momento em que chamá-lo abertamente de Deus gerava processo. Base teológica para o artigo sobre o Espírito no credo de Constantinopla (381).",
    "status": "preservado integralmente"
   },
   {
    "title": "Contra Eunômio",
    "note": "Refutação em três livros do arianismo radical de Eunômio; os livros 4–5 atribuídos a ele são hoje considerados de outro autor, provavelmente Dídimo, o Cego.",
    "status": "preservado; autoria parcial debatida"
   },
   {
    "title": "Hexaémeron",
    "note": "Nove homilias sobre os seis dias da criação (Gênesis 1), pregadas na Quaresma; leitura literal e pastoral do texto, com atenção à natureza criada.",
    "status": "preservado integralmente"
   },
   {
    "title": "Regras Morais e Regras Ascéticas (Grandes e Pequenas)",
    "note": "O ordenamento da vida monástica em comunidade: oração, trabalho, obediência, partilha e cuidado com os pobres. É a base do monaquismo oriental até hoje e influenciou Bento no Ocidente.",
    "status": "preservadas, em redações que cresceram com o uso"
   },
   {
    "title": "Cartas",
    "note": "Cerca de 365 cartas preservadas: teologia, disciplina, diplomacia com o Ocidente, pedidos de socorro e conflitos. É a fonte primária mais rica para o pastorado dele.",
    "status": "preservadas em coleção antiga"
   },
   {
    "title": "Homilias e sermões",
    "note": "Pregações sobre Salmos, sobre a riqueza, contra a usura e sobre a fome — o sermão em tempo de seca e fome (Homilia 8) é clássico da ética social cristã antiga.",
    "status": "preservadas em grande parte"
   },
   {
    "title": "Liturgia de São Basílio",
    "note": "A anáfora (oração eucarística) que leva seu nome é usada nas igrejas ortodoxas em dias determinados. Ele provavelmente revisou uma forma anterior; atribuir cada palavra a ele seria vender certeza que as fontes não dão.",
    "status": "preservada no uso litúrgico; autoria em camadas"
   }
  ],
  "life": [
   "A tradição da maioria o chama de Basílio Magno, um dos três capadócios e um dos grandes mestres da igreja, no Oriente e no Ocidente. O retrato que as fontes sustentam é o de um organizador: da vida monástica, que ele tirou do isolamento individual e pôs em comunidade com regra, trabalho e serviço; da caridade, com o complexo chamado Basiliade nos arredores de Cesareia — hospital, hospedaria para viajantes, oficinas e atendimento a leprosos, descrito por Gregório de Nazianzo como uma cidade nova; e da teologia trinitária, com a distinção entre substância (ousia) e pessoa (hypostasis) que ele, com os dois Gregórios, ajudou a fixar para dizer um só Deus em três pessoas sem cair nem no arianismo nem no modalismo.",
   "Como bispo, viveu sob pressão direta do imperador Valente, ariano, que percorria o Oriente depondo bispos nicenos. O encontro entre Basílio e o prefeito Modesto, que o ameaçou com confisco, exílio, tortura e morte e ouviu que nada disso o atingia, é contado por Gregório de Nazianzo na Oração fúnebre 43 e repetido por historiadores posteriores; o episódio central é bem atestado, as falas exatas são memória literária. Basílio também dividiu a Capadócia em duas províncias eclesiásticas para enfrentar a reorganização imperial, consagrando o amigo Gregório para Sásima, uma cidadezinha sem importância — decisão que quase destruiu a amizade e que Gregório nunca perdoou de todo. E manteve correspondência tensa com Roma e com Atanásio, pedindo apoio ocidental que demorou a vir; sua Carta 70 e outras mostram frustração com a demora do Ocidente, não uma igreja unida e harmoniosa como às vezes se imagina.",
   "Na doutrina do Espírito Santo, a cautela dele gerou debate já em vida: amigos como Gregório de Nazianzo achavam que ele deveria afirmar abertamente que o Espírito é Deus. Basílio argumentava que, naquele momento, a linguagem bíblica de glorificação protegia melhor a verdade e evitava dar pretexto jurídico aos adversários. A tradição posterior leu essa prudência como estratégia pastoral; críticos, antigos e modernos, a leram como hesitação. O concílio de Constantinopla, dois anos depois da morte dele, confessou o Espírito como Senhor e doador da vida, adorado e glorificado com o Pai e o Filho — formulação devedora direta do tratado dele."
  ],
  "death": {
   "summary": "Morreu em 1º de janeiro de 379 (data tradicional), em Cesareia, com cerca de 49 anos, após doença prolongada — provavelmente agravada por anos de ascetismo rigoroso, trabalho excessivo e saúde frágil desde a juventude. O funeral reuniu multidão de cristãos, judeus e pagãos, segundo Gregório de Nazianzo.",
   "evidence": "Gregório de Nazianzo, Oração 43 (fúnebre, pronunciada em 381), é a fonte principal e próxima. Não há relato de martírio nem de violência; a causa médica exata é desconhecida e diagnósticos retrospectivos são especulação. A data de 1º de janeiro é a tradição litúrgica oriental; estudiosos discutem se a morte foi no fim de 378 ou início de 379."
  },
  "traditions": [
   {
    "label": "Tradição da maioria",
    "reading": "Um dos três capadócios, pai do monaquismo oriental em comunidade, defensor dos pobres e teólogo do Espírito Santo; venerado como santo e doutor no Oriente e no Ocidente."
   },
   {
    "label": "Debate nomeado: prudência ou hesitação sobre o Espírito?",
    "reading": "Gregório de Nazianzo registrou a divergência com carinho e firmeza (Cartas 58 e Oração 43). A leitura dominante hoje reconhece estratégia pastoral num contexto de perseguição jurídica, sem negar que a formulação plena veio depois dele."
   },
   {
    "label": "Debate nomeado: Sásima e o uso do poder",
    "reading": "A consagração de Gregório para Sásima e a divisão da província mostram um bispo que também jogava o jogo político-eclesiástico do império. Admiradores veem defesa necessária da fé; críticos, inclusive o próprio Gregório, viram ambição e dureza. As cartas dos dois permitem ouvir os dois lados."
   }
  ],
  "sources": [
   "Gregório de Nazianzo, Oração 43 (elogio fúnebre de Basílio: família, Atenas, Basiliade, confronto com Modesto, morte)",
   "Basílio, Sobre o Espírito Santo; Contra Eunômio 1–3; Hexaémeron, homilias 1–9",
   "Basílio, Cartas 70, 90, 92 (pedidos ao Ocidente); 223–224 (formação e conflitos); 188, 199, 217 (cânones disciplinares)",
   "Basílio, Regras Ascéticas (Grandes Regras, perguntas 1–55) e Homilia 8, em tempo de fome e seca",
   "Sócrates Escolástico, História Eclesiástica 4.26; Sozomeno, História Eclesiástica 6.15–17; Teodoreto, História Eclesiástica 4.19"
  ]
 },
 "gregory-nazianzus": {
  "headline": "Gregório, o Teólogo: o pregador dos Cinco Discursos que definiu a Trindade — e o bispo que renunciou para não dividir a igreja",
  "origins": "Gregório de Nazianzo (329–390) nasceu em Arianzo, perto de Nazianzo, na Capadócia, filho de Gregório, o Velho, bispo de Nazianzo, e de Nona, mulher de fé intensa que a tradição apresenta como decisiva na conversão do marido e na formação do filho. Estudou retórica em Cesareia da Palestina, Alexandria e Atenas, onde conviveu com Basílio e também, brevemente, com o futuro imperador Juliano. Era de temperamento contemplativo e avesso a cargos: fugiu mais de uma vez das ordenações que lhe impunham.",
  "ministry": [
   {
    "place": "Nazianzo (Capadócia)",
    "role": "Presbítero auxiliar do pai; pregador",
    "period": "361–372, com interrupções"
   },
   {
    "place": "Sásima (Capadócia)",
    "role": "Consagrado bispo por Basílio, mas nunca assumiu de fato a sede; episódio de conflito entre os amigos",
    "period": "372"
   },
   {
    "place": "Constantinopla, igreja da Anastasis (Ressurreição)",
    "role": "Pregador da pequena comunidade nicena na capital ariana; ali pronunciou os Cinco Discursos Teológicos",
    "period": "379–381"
   },
   {
    "place": "Constantinopla",
    "role": "Bispo da capital e presidente inicial do Concílio de Constantinopla, após a morte de Melécio de Antioquia",
    "period": "381"
   },
   {
    "place": "Nazianzo e Arianzo",
    "role": "Retiro final, escrita e cuidado pastoral local",
    "period": "381–390"
   }
  ],
  "works": [
   {
    "title": "Cinco Discursos Teológicos (Orações 27–31)",
    "note": "Pronunciados em Constantinopla em 380, defendem a divindade do Filho e do Espírito Santo com argumentação bíblica e filosófica. São a razão do título de o Teólogo, dado pela tradição oriental a apenas três pessoas: João, o Evangelista, Gregório e Simeão, o Novo Teólogo.",
    "status": "preservados integralmente"
   },
   {
    "title": "Orações (45 discursos)",
    "note": "Pregações festivas, fúnebres e de defesa: a Oração 43 é o elogio de Basílio; as Orações 4–5 são invectivas contra Juliano; a Oração 42 é a despedida de Constantinopla.",
    "status": "preservadas em coleção antiga"
   },
   {
    "title": "Poemas",
    "note": "Cerca de 17 mil versos: teologia em poesia, autobiografia (Sobre a própria vida) e epitáfios. O poema autobiográfico é fonte primária para a crise de Constantinopla contada por ele mesmo.",
    "status": "preservados em grande parte"
   },
   {
    "title": "Cartas",
    "note": "Cerca de 245 cartas: amizade com Basílio, consolo, teologia e os conflitos dos anos 370–380.",
    "status": "preservadas em coleção antiga"
   },
   {
    "title": "Cartas a Cledônio (Cartas 101–102)",
    "note": "Escritas já no retiro, contra o apolinarismo: defendem que Cristo assumiu a humanidade completa, inclusive a mente humana, pois o que não é assumido não é curado — argumento que a tradição resumiu nessa fórmula a partir do texto dele.",
    "status": "preservadas integralmente"
   }
  ],
  "life": [
   "A tradição da maioria o recebe como Gregório, o Teólogo, a voz mais precisa da doutrina da Trindade no século IV. O paradoxo da vida dele é que o maior teólogo da época detestava administração e conflito: ordenado presbítero pelo pai sem consentimento pleno, fugiu para o Ponto e voltou explicando-se na Oração 2, um dos textos mais antigos sobre o peso do ministério pastoral. Consagrado bispo de Sásima por Basílio numa manobra provincial, sentiu-se usado pelo amigo e nunca tomou posse; a amizade sobreviveu, mas com cicatriz registrada nas cartas e nos poemas dos dois lados.",
   "O momento decisivo veio em 379, quando a pequena comunidade nicena de Constantinopla, capital dominada pelo arianismo havia décadas, o chamou para pregar. Numa casa transformada em igreja, a Anastasis, ele pronunciou os discursos que reconstruíram a fé nicena na capital. Com a chegada do imperador Teodósio, favorável a Niceia, Gregório foi instalado como bispo da cidade e presidiu o início do Concílio de Constantinopla (381). Mas sua posição era frágil: bispos egípcios e macedônios contestaram a transferência dele de Sásima para a capital como violação dos cânones, e a disputa pela sucessão de Antioquia dividiu o concílio. Gregório então renunciou diante dos bispos, com a Oração 42 de despedida, dizendo preferir sair a ser causa de divisão — gesto que a tradição celebra como humildade e que historiadores também leem como reconhecimento de que ele não tinha base política para sustentar o cargo. As duas leituras não se excluem.",
   "No retiro final em Arianzo, escreveu poemas e as cartas contra Apolinário, que negava a mente humana plena de Cristo. A defesa dele — Cristo inteiro para curar o ser humano inteiro — tornou-se referência permanente da cristologia. Morreu sem ver o reconhecimento posterior: foi a geração seguinte, e sobretudo a tradição bizantina, que o colocou no topo dos mestres da igreja."
  ],
  "death": {
   "summary": "Morreu em 390, em Arianzo, na propriedade da família, após anos de saúde frágil e retiro de escrita. Foi sepultado inicialmente em Nazianzo; suas relíquias foram depois trasladadas para Constantinopla e, séculos mais tarde, parte delas chegou a Roma — traslados que pertencem à história da veneração, não à evidência sobre a morte.",
   "evidence": "Não há relato contemporâneo detalhado da morte; a data de 390 é reconstruída a partir das últimas cartas e poemas e do testamento dele, preservado em grego, no qual dispõe dos bens e liberta escravos da casa. Causa da morte: desconhecida. Qualquer cena de leito de morte é tradição posterior, não fonte primária."
  },
  "traditions": [
   {
    "label": "Tradição da maioria",
    "reading": "Gregório, o Teólogo: autoridade máxima na doutrina da Trindade e da pessoa de Cristo, venerado no Oriente e no Ocidente, modelo de pregador e de renúncia ao poder."
   },
   {
    "label": "Debate nomeado: a renúncia de 381",
    "reading": "Humildade exemplar, segundo a tradição devocional; derrota política reconhecida com dignidade, segundo parte dos historiadores. O poema autobiográfico dele e a Oração 42 permitem ouvir a versão do próprio Gregório, que mistura as duas coisas: cansaço, mágoa e convicção de não dividir a igreja."
   },
   {
    "label": "Debate nomeado: transferência de sede",
    "reading": "Os adversários invocaram o cânone de Niceia que proibia bispo mudar de cidade. A questão canônica era real e foi usada politicamente; o concílio acabou aceitando a saída dele e escolhendo Nectário, um leigo recém-batizado, o que mostra que o problema não era só canônico."
   }
  ],
  "sources": [
   "Gregório de Nazianzo, Orações 27–31 (Cinco Discursos Teológicos); Oração 2 (fuga e ministério); Oração 42 (despedida); Oração 43 (Basílio)",
   "Gregório de Nazianzo, Sobre a própria vida (poema autobiográfico); Cartas 101–102 a Cledônio; Carta 58 (sobre Basílio e o Espírito)",
   "Testamento de Gregório de Nazianzo (texto grego preservado)",
   "Sócrates Escolástico, História Eclesiástica 5.6–8; Sozomeno, História Eclesiástica 7.5–9 (Constantinopla e o concílio de 381)"
  ]
 },
 "gregory-nyssa": {
  "headline": "O irmão mais novo de Basílio e Macrina: o filósofo da fé que pensou a ressurreição, a alma e o crescimento sem fim em Deus",
  "origins": "Gregório de Nissa (c. 335–c. 395) nasceu na Capadócia, provavelmente em Cesareia, filho de Basílio, o Velho, e Emélia, irmão mais novo de Macrina e de Basílio Magno. Não estudou em Atenas como o irmão: formou-se em casa e na região, com Macrina como mestra, e trabalhou inicialmente como professor de retórica. Casou-se — a esposa, Teosebia, é mencionada por Gregório de Nazianzo numa carta de consolo — e só depois, sob influência de Basílio, foi ordenado e entrou para o ministério. O casamento de um futuro bispo era comum na época e não deve ser lido com as regras de séculos posteriores.",
  "ministry": [
   {
    "place": "Nissa (Capadócia)",
    "role": "Bispo da pequena cidade de Nissa, consagrado por Basílio para reforçar o campo niceno na província",
    "period": "372–376 (deposto e exilado) e 378–c. 395"
   },
   {
    "place": "Capadócia e Ponto",
    "role": "Pregador, visitador e mediador em conflitos eclesiásticos após o retorno do exílio",
    "period": "378–395"
   },
   {
    "place": "Constantinopla",
    "role": "Participante de destaque do Concílio de Constantinopla (381) e de sínodos seguintes na capital; orador fúnebre da corte",
    "period": "381–385"
   }
  ],
  "works": [
   {
    "title": "Contra Eunômio",
    "note": "Refutação extensa, em vários livros, do arianismo radical de Eunômio, escrita depois da morte de Basílio para defender também a memória do irmão. É a obra teológica mais volumosa dele.",
    "status": "preservada integralmente"
   },
   {
    "title": "Grande Catequese (Oratio catechetica magna)",
    "note": "Manual de ensino da fé para catequistas: Trindade, encarnação, redenção e sacramentos, com argumentação voltada também a quem vinha do judaísmo e do paganismo.",
    "status": "preservada integralmente"
   },
   {
    "title": "Vida de Macrina e Sobre a alma e a ressurreição",
    "note": "Biografia da irmã e diálogo filosófico-teológico ambientado nos dias finais dela; fontes centrais para Macrina e para a doutrina dele sobre a alma e a ressurreição.",
    "status": "preservadas integralmente"
   },
   {
    "title": "Sobre a criação do homem",
    "note": "Continuação do Hexaémeron de Basílio: antropologia cristã, imagem de Deus, corpo e alma, escrita para completar o que o irmão não terminou.",
    "status": "preservada integralmente"
   },
   {
    "title": "Vida de Moisés",
    "note": "Leitura da vida de Moisés como caminho de crescimento espiritual sem fim: quanto mais se avança para Deus, mais se descobre que há a avançar. Tornou-se clássico da espiritualidade oriental.",
    "status": "preservada integralmente"
   },
   {
    "title": "Homilias sobre o Cântico dos Cânticos e sobre o Pai-Nosso",
    "note": "Pregações de leitura espiritual das Escrituras, muito lidas na tradição monástica posterior.",
    "status": "preservadas integralmente"
   },
   {
    "title": "Cartas e sermões ocasionais",
    "note": "Inclui a Carta 38, sobre a diferença entre substância e pessoa — cuja autoria é debatida entre ele e Basílio — e orações fúnebres por membros da casa imperial.",
    "status": "preservados; autoria de alguns itens debatida"
   }
  ],
  "life": [
   "A tradição da maioria o conta entre os três capadócios, ao lado de Basílio e Gregório de Nazianzo, como teólogo de primeira grandeza — embora, em vida, ele fosse o menos político dos três e o mais dado à especulação filosófica. Basílio o consagrou bispo de Nissa, cidade pequena, em 372, para somar votos nicenos na província; Gregório, sem experiência administrativa, envolveu-se em acusações de má gestão de fundos e foi deposto por um sínodo de tendência ariana em 376, passando anos exilado e escondido até a morte do imperador Valente (378) permitir seu retorno. As cartas de Basílio mostram o irmão mais velho ora defendendo, ora repreendendo a ingenuidade política dele.",
   "Depois de 379, com a morte de Basílio e de Macrina no mesmo ano, Gregório assumiu o papel de herdeiro intelectual da família: terminou obras do irmão, escreveu a biografia da irmã e enfrentou Eunômio por escrito. No Concílio de Constantinopla (381), sua teologia trinitária ajudou a consolidar a fórmula de uma substância e três pessoas. Como pensador, é o mais filosófico dos capadócios: dialoga com Platão e com a tradição grega sem se submeter a ela, e desenvolve ideias que a tradição posterior abraçou com entusiasmo variável — o crescimento eterno da alma em Deus (que estudiosos chamam de epectasis, a partir de Filipenses 3,13), a restauração final de todas as coisas e a leitura espiritual das Escrituras em camadas.",
   "É justamente aí que mora o debate nomeado sobre ele: passagens de Gregório sugerem que, no fim, até o mal será abolido e todos serão restaurados a Deus, na linha de Orígenes. A tradição oriental o venerou como santo e mestre mesmo assim, lendo essas passagens como esperança e especulação, não como dogma; no Ocidente, e em leituras mais recentes, discute-se se ele ensinava uma salvação universal garantida. O material não permite vender consenso: há textos fortes nos dois sentidos de interpretação, e a ficha registra o debate em vez de resolvê-lo à força. Também se debate, entre especialistas, a autoria da Carta 38, peça-chave da teologia trinitária capadócia, atribuída ora a Basílio, ora a Gregório."
  ],
  "death": {
   "summary": "Morreu por volta de 395, provavelmente em Nissa ou na Capadócia, já idoso para os padrões da época. Não há relato de martírio; sua memória foi preservada como a de mestre e santo, com festa no calendário oriental.",
   "evidence": "A data é aproximada: ele ainda participa de um sínodo em Constantinopla em 394 e depois desaparece dos registros. Não existe relato contemporâneo da morte, da causa ou do funeral. O ano de 395 é convenção dos manuais a partir desse silêncio, não um dado de fonte primária."
  },
  "traditions": [
   {
    "label": "Tradição da maioria",
    "reading": "Um dos três capadócios, santo e mestre da igreja oriental, referência em teologia trinitária, antropologia e vida espiritual; no Ocidente, redescoberto com força no século XX."
   },
   {
    "label": "Debate nomeado: restauração universal",
    "reading": "Textos como a Grande Catequese (capítulos finais) e Sobre a alma e a ressurreição falam da abolição final do mal. Leitores dividem-se entre salvação universal afirmada, esperança piedosa sem dogma e linguagem retórica sobre a vitória de Deus. A tradição que o canonizou não tratou isso como heresia dele, e concílios posteriores condenaram formulações origenistas sem condenar Gregório pelo nome."
   },
   {
    "label": "Debate nomeado: autoria da Carta 38",
    "reading": "A carta sobre substância e pessoa circula na coleção de Basílio, mas muitos especialistas a atribuem a Gregório. O debate importa porque muda quem formulou primeiro a distinção clássica; para o leitor comum, o conteúdo é capadócio comum aos dois irmãos."
   }
  ],
  "sources": [
   "Gregório de Nissa, Vida de Macrina; Sobre a alma e a ressurreição; Grande Catequese; Vida de Moisés (prefácio e parte 2)",
   "Gregório de Nissa, Contra Eunômio 1 (defesa de Basílio); Sobre a criação do homem, prefácio",
   "Basílio de Cesareia, Cartas 58–60 e 231 (sobre o irmão Gregório, a deposição e o exílio)",
   "Gregório de Nazianzo, Carta 197 (consolo pela morte de Teosebia, esposa de Gregório de Nissa)",
   "Sócrates Escolástico, História Eclesiástica 5.8; Sozomeno, História Eclesiástica 7.9 (concílio de 381)"
  ]
 },
 "ambrose-milan": {
  "headline": "O governador que virou bispo por aclamação popular, enfrentou imperadores e batizou Agostinho",
  "origins": "Ambrósio (c. 340–397) nasceu em Tréveris (atual Trier, Alemanha), filho de um alto funcionário imperial — o pai era prefeito pretoriano das Gálias — numa família cristã romana de prestígio. A irmã mais velha, Marcelina, consagrou-se virgem em Roma e foi referência espiritual para ele. Formado em direito e retórica em Roma, fez carreira administrativa e, por volta de 370, tornou-se governador da província da Emília-Ligúria, com sede em Milão, então uma das capitais do império.",
  "ministry": [
   {
    "place": "Milão",
    "role": "Governador provincial; mediador na eleição episcopal disputada entre nicenos e arianos",
    "period": "c. 370–374"
   },
   {
    "place": "Milão",
    "role": "Bispo de Milão, aclamado pelo povo ainda catecúmeno; batizado e ordenado em poucos dias",
    "period": "374–397"
   },
   {
    "place": "Milão e corte imperial do Ocidente",
    "role": "Conselheiro e, quando julgava necessário, opositor dos imperadores Graciano, Valentiniano II e Teodósio I",
    "period": "374–397"
   }
  ],
  "works": [
   {
    "title": "Sobre os deveres dos ministros (De officiis)",
    "note": "Manual de ética para o clero, modelado no De officiis de Cícero e reescrito com exemplos bíblicos; formou a ética pastoral ocidental por séculos.",
    "status": "preservado integralmente"
   },
   {
    "title": "Sobre a fé (De fide) e Sobre o Espírito Santo",
    "note": "Tratados trinitários escritos a pedido do imperador Graciano contra o arianismo; dependem em parte de fontes gregas, como Basílio, que Ambrósio lia e adaptava para o latim.",
    "status": "preservados integralmente"
   },
   {
    "title": "Sobre os mistérios e Sobre os sacramentos",
    "note": "Catequeses para recém-batizados sobre batismo e eucaristia. O Sobre os sacramentos chegou sem nome de autor e sua atribuição a Ambrósio é hoje amplamente aceita, mas foi debatida.",
    "status": "preservados; autoria de um deles debatida no passado"
   },
   {
    "title": "Hexaémeron e comentários bíblicos",
    "note": "Homilias sobre a criação e comentários a Lucas, Salmos e outros livros, com leitura alegórica de tradição origenista mediada por Fílon e Orígenes.",
    "status": "preservados em grande parte"
   },
   {
    "title": "Cartas",
    "note": "Cerca de 90 cartas: os confrontos com a corte, a questão do altar da Vitória, a penitência de Teodósio e a administração da igreja de Milão.",
    "status": "preservadas em coleção antiga"
   },
   {
    "title": "Hinos",
    "note": "Compôs hinos cantados pelo povo em Milão — forma de ensinar a fé nicena cantando. Alguns hinos atribuídos a ele são autênticos; muitos outros são posteriores, da tradição ambrosiana.",
    "status": "preservados; autoria mista"
   }
  ],
  "life": [
   "A tradição da maioria o conta entre os quatro grandes doutores da igreja latina, ao lado de Jerônimo, Agostinho e Gregório Magno. A eleição dele é o episódio fundador: morto o bispo ariano Auxêncio em 374, nicenos e arianos disputavam a sucessão na catedral; Ambrósio, governador e ainda não batizado, entrou para acalmar a multidão e, segundo o relato do secretário Paulino e dos historiadores, uma voz de criança gritou seu nome e o povo o aclamou bispo. Ele resistiu, escondeu-se, tentou fugir, mas o imperador confirmou a escolha; em uma semana foi batizado e ordenado. A cena da criança pode ser memória piedosa, mas a aclamação de um leigo governador é o fato central bem atestado — e mostra como eleição de bispo, na época, envolvia povo, clero e imperador ao mesmo tempo.",
   "Como bispo, Ambrósio fez de Milão, sede da corte ocidental, um centro de resistência nicena. Enfrentou a imperatriz Justina, mãe de Valentiniano II e simpatizante ariana, que exigia uma basílica para os arianos: Ambrósio ocupou a igreja com o povo, que passou a noite cantando os hinos dele — episódio que ele mesmo conta na Carta 76 (à irmã Marcelina). Enfrentou também Teodósio I: depois do massacre de Tessalônica (390), em que tropas imperiais mataram milhares de civis em represália, Ambrósio escreveu ao imperador exigindo penitência pública antes de ele voltar à comunhão, e Teodósio se submeteu. A carta (Carta 51) é fonte primária; os detalhes pitorescos da cena na porta da catedral, com o imperador barrado pelo bispo, vêm de historiadores posteriores e devem ser lidos como ampliação da tradição, não como transcrição do fato.",
   "O outro lado do retrato também está nas fontes: Ambrósio interveio contra a reconstrução de uma sinagoga queimada por cristãos em Calinico (388), pressionando Teodósio a não punir os responsáveis nem mandar reconstruí-la com dinheiro cristão (Cartas 40–41). A tradição devocional costuma silenciar esse episódio; a leitura histórica o registra como parte do mesmo personagem que defendia a autonomia da igreja diante do imperador e, ao mesmo tempo, usava essa autonomia de modo excludente. E foi sob a pregação dele, em Milão, que Agostinho — então professor de retórica e maniqueu em crise — ouviu sermões que o moveram, até ser batizado por Ambrósio na Páscoa de 387, como Agostinho conta nas Confissões (livros 5, 6 e 9)."
  ],
  "death": {
   "summary": "Morreu em 4 de abril de 397, em Milão, após doença breve, na véspera da Páscoa daquele ano segundo o relato do secretário. Foi sepultado na basílica que ele mesmo construíra, hoje conhecida como Basílica de Santo Ambrósio, onde seus restos foram encontrados séculos depois ao lado dos mártires Gervásio e Protásio, cujos corpos ele havia trasladado em 386.",
   "evidence": "Paulino de Milão, Vida de Ambrósio (escrita por volta de 422 a pedido de Agostinho), capítulos 42–48, relata os últimos dias, a morte e o funeral com participação de multidão. É fonte próxima, embora hagiográfica. A data de 4 de abril é consistente com a tradição litúrgica. Não há evidência de morte violenta."
  },
  "traditions": [
   {
    "label": "Tradição da maioria",
    "reading": "Doutor da igreja latina, modelo de bispo que não se curva ao imperador, pai do canto de hinos pelo povo e pastor que formou Agostinho."
   },
   {
    "label": "Debate nomeado: a penitência de Teodósio",
    "reading": "O núcleo — carta de Ambrósio e penitência pública do imperador — está nas fontes primárias. A cena teatral na porta da igreja é de Teodoreto e de historiadores posteriores. Separar os dois níveis é o cuidado básico ao contar o episódio."
   },
   {
    "label": "Debate nomeado: Calinico e os judeus",
    "reading": "As Cartas 40–41 mostram Ambrósio defendendo os cristãos que queimaram a sinagoga. Historiadores debatem o peso disso no retrato dele; a ficha registra o fato documentado sem apagá-lo nem reduzir a vida inteira a ele."
   }
  ],
  "sources": [
   "Paulino de Milão, Vida de Ambrósio (eleição, conflitos, morte e funeral)",
   "Ambrósio, Cartas 40–41 (Calinico); 51 (a Teodósio após Tessalônica); 72–73 (altar da Vitória); 76 (a Marcelina, ocupação da basílica)",
   "Agostinho, Confissões 5.13–14; 6.3–4; 9.6–7 (pregação de Ambrósio e batismo em Milão)",
   "Ambrósio, Sobre os deveres dos ministros; Sobre os mistérios; Sobre a fé 1–2",
   "Teodoreto, História Eclesiástica 5.17–18 (versão posterior e ampliada da penitência de Teodósio)"
  ]
 },
 "jerome": {
  "headline": "O tradutor da Vulgata: erudito briguento, monge em Belém e a ponte entre o hebraico e a Bíblia latina do Ocidente",
  "origins": "Jerônimo (c. 347–420), de nome completo Eusébio Sofrônio Jerônimo, nasceu em Estridão, cidade na fronteira entre a Dalmácia e a Panônia (localização exata debatida, na região da atual Croácia/Eslovênia), numa família cristã abastada. Estudou gramática e retórica em Roma com o famoso Donato, foi batizado já adulto e viajou pelo Oriente: Antioquia, onde aprendeu grego e teve contato com Apolinário, e o deserto de Cálcis, na Síria, onde viveu como eremita, aprendeu hebraico com um mestre judeu convertido e sofreu as tentações que descreveu em carta famosa.",
  "ministry": [
   {
    "place": "Antioquia e deserto de Cálcis (Síria)",
    "role": "Eremita e estudioso; ordenado presbítero por Paulino de Antioquia, sem assumir paróquia",
    "period": "c. 373–380"
   },
   {
    "place": "Constantinopla",
    "role": "Aluno e tradutor de Gregório de Nazianzo; traduziu crônicas e homilias gregas para o latim",
    "period": "380–382"
   },
   {
    "place": "Roma",
    "role": "Secretário do papa Dâmaso I e diretor espiritual de um círculo de mulheres aristocratas, entre elas Paula e Marcela",
    "period": "382–385"
   },
   {
    "place": "Belém (Palestina)",
    "role": "Fundador e dirigente de mosteiros masculino e feminino, com Paula; tradutor e comentarista bíblico",
    "period": "386–420"
   }
  ],
  "works": [
   {
    "title": "Vulgata (tradução latina da Bíblia)",
    "note": "A pedido de Dâmaso, revisou os evangelhos e os Salmos a partir do grego; depois, em Belém, traduziu o Antigo Testamento diretamente do hebraico — decisão ousada, criticada por contemporâneos como Agostinho, que preferia a Septuaginta grega. A Vulgata tornou-se a Bíblia oficial do Ocidente latino por mais de um milênio.",
    "status": "preservada; texto transmitido em muitos manuscritos com variantes"
   },
   {
    "title": "Comentários bíblicos",
    "note": "Comentários a Isaías, Jeremias (inacabado), Ezequiel, Daniel, aos profetas menores, a Mateus, Gálatas, Efésios e outros. Mistura erudição filológica com polêmica contra adversários.",
    "status": "preservados em grande parte"
   },
   {
    "title": "Sobre os homens ilustres (De viris illustribus)",
    "note": "Catálogo de 135 escritores cristãos, de Pedro a ele mesmo; fonte primária para a bibliografia da igreja antiga, embora com erros e juízos parciais.",
    "status": "preservado integralmente"
   },
   {
    "title": "Cartas",
    "note": "Cerca de 154 cartas preservadas: direção espiritual, polêmicas, exegese e a correspondência tensa com Agostinho sobre tradução e sobre Gálatas 2. A Carta 22, a Eustóquio, sobre a virgindade, e a Carta 108, elogio fúnebre de Paula, são clássicos.",
    "status": "preservadas em coleção antiga"
   },
   {
    "title": "Vidas de monges (Paulo, Malco, Hilarião)",
    "note": "Biografias monásticas em estilo romanceado, muito lidas na Idade Média; valor histórico variável, valor literário e espiritual enorme.",
    "status": "preservadas integralmente"
   },
   {
    "title": "Traduções de Orígenes, Eusébio e Dídimo",
    "note": "Verteu homilias de Orígenes, a Crônica de Eusébio (continuando-a até 378) e o tratado de Dídimo sobre o Espírito Santo, dando ao Ocidente acesso a autores gregos.",
    "status": "preservadas; algumas só na tradução dele"
   }
  ],
  "life": [
   "A tradição da maioria o venera como doutor da igreja e padroeiro dos tradutores e estudiosos da Bíblia. O retrato das fontes é mais áspero: um erudito brilhante, de língua afiada, que colecionou inimigos em cada cidade por onde passou. Em Roma, a proximidade com viúvas ricas como Paula e a crítica mordaz ao clero romano geraram escândalo; morto Dâmaso (384), Jerônimo foi acusado, investigado e praticamente expulso, partindo para o Oriente em 385 com Paula e a filha dela, Eustóquio. Em Belém, com o dinheiro de Paula, fundaram mosteiros, hospedaria para peregrinos e uma oficina de cópia e tradução que virou o centro de produção dele por mais de trinta anos.",
   "A obra central é a tradução do Antigo Testamento do hebraico. Na época, a igreja lia o Antigo Testamento em grego (Septuaginta) e nas traduções latinas feitas dela; Jerônimo sustentou que voltar ao texto hebraico era voltar à verdade do original, e chamou os livros presentes só no grego de apócrifos — origem distante da distinção posterior entre livros protocanônicos e deuterocanônicos, que católicos e protestantes ainda tratam de modo diferente. Agostinho, em cartas respeitosas mas firmes (Cartas 28 e 71 de Agostinho; respostas nas Cartas 102, 105 e 112 de Jerônimo), temeu que a nova tradução dividisse as igrejas e pediu que ele traduzisse também a partir do grego. O tempo deu razão prática a Jerônimo no Ocidente: a Vulgata dominou por séculos, embora a igreja só a declarasse autêntica oficialmente no Concílio de Trento (1546), mais de mil anos depois.",
   "As polêmicas marcaram a segunda metade da vida dele: contra Joviniano, que igualava casamento e virgindade; contra Vigilâncio, que criticava relíquias e vigílias; e sobretudo a controvérsia origenista, em que Jerônimo, antes admirador e tradutor de Orígenes, passou a atacá-lo e a romper com o antigo amigo Rufino, que o acusou de ter mudado de lado por oportunismo. Os dois lados trocaram apologias violentas (Jerônimo, Apologia contra Rufino; Rufino, Apologia contra Jerônimo) que são fonte primária tanto dos fatos quanto do temperamento dos dois. A leitura honesta não precisa escolher um santo sem defeitos nem um vilão: as fontes mostram erudição real e caridade real com peregrinos e pobres, ao lado de vaidade e dureza verbal que ele mesmo, às vezes, reconhecia."
  ],
  "death": {
   "summary": "Morreu em 30 de setembro de 420 (data tradicional), em Belém, com cerca de 73 anos, após anos de saúde debilitada e quase cego para ler e escrever, ditando aos secretários. Foi sepultado perto da gruta da Natividade; séculos depois, seus restos foram trasladados para Roma, para a Basílica de Santa Maria Maior — trasladação da história da veneração, não evidência sobre a morte.",
   "evidence": "Não há relato contemporâneo detalhado da morte. A data de 30 de setembro vem da tradição litúrgica e do martirológio; o ano de 420 é reconstruído a partir das últimas cartas e do comentário a Jeremias, interrompido. Próspero de Aquitânia, na Crônica, registra a morte dele em Belém sob o ano de 420. Causa da morte: desconhecida."
  },
  "traditions": [
   {
    "label": "Tradição da maioria",
    "reading": "Doutor da igreja, tradutor da Vulgata e modelo de estudo das línguas bíblicas; padroeiro de tradutores, bibliotecários e estudiosos."
   },
   {
    "label": "Debate nomeado: o cânon e os deuterocanônicos",
    "reading": "Jerônimo distinguiu os livros do cânon hebraico dos demais, que chamou de apócrifos, mas traduziu também alguns deles e a igreja ocidental os manteve na Bíblia. Católicos, ortodoxos e protestantes leem essa herança de modos diferentes até hoje; atribuir a Jerônimo, sozinho, a decisão final de qualquer tradição é simplificação."
   },
   {
    "label": "Debate nomeado: caráter e polêmicas",
    "reading": "Admiradores veem zelo pela verdade; críticos antigos e modernos veem vaidade e injustiça com Rufino e outros. As cartas e apologias dos dois lados estão preservadas e permitem ao leitor julgar com as fontes na mão, sem depender de resumo alheio."
   }
  ],
  "sources": [
   "Jerônimo, Cartas 22 (a Eustóquio); 57 (sobre a melhor maneira de traduzir); 84 e Apologia contra Rufino (controvérsia origenista); 108 (elogio de Paula); 125 (a Rústico, vida monástica)",
   "Jerônimo, Prefácios à tradução dos livros bíblicos (ex.: prefácio aos livros de Samuel e Reis, o chamado Prólogo Galeato, sobre o cânon hebraico)",
   "Jerônimo, Sobre os homens ilustres, 135 (autobiografia bibliográfica)",
   "Agostinho, Cartas 28, 71 e 82 (debate com Jerônimo sobre tradução e Gálatas 2)",
   "Próspero de Aquitânia, Crônica, ano de 420 (registro da morte em Belém)"
  ]
 },
 "john-chrysostom": {
  "headline": "João Boca de Ouro: o maior pregador da igreja antiga, deposto duas vezes por dizer a verdade aos poderosos",
  "origins": "João (c. 347–407), chamado depois Crisóstomo, boca de ouro, nasceu em Antioquia da Síria, filho de Secundo, oficial militar que morreu cedo, e de Antusa, que o criou sozinha e recusou novo casamento. Estudou retórica com Libânio, o maior orador pagão da época — que, segundo o historiador Sozomeno, teria dito que João seria seu sucessor se os cristãos não o tivessem roubado. A frase é tradição posterior sobre Libânio, não documento dele. Batizado adulto, viveu anos como monge e eremita nas montanhas perto de Antioquia, até a saúde quebrada pelo ascetismo o trazer de volta à cidade.",
  "ministry": [
   {
    "place": "Antioquia da Síria",
    "role": "Diácono e depois presbítero pregador da catedral; ali pregou as homilias sobre Mateus, João, Romanos e as Homilias das Estátuas",
    "period": "381–397"
   },
   {
    "place": "Constantinopla",
    "role": "Arcebispo da capital, levado quase à força por ordem imperial; reformador do clero e defensor dos pobres",
    "period": "398–404, com deposições em 403 e 404"
   },
   {
    "place": "Cucuso (Armênia) e depois Pítios, no mar Negro",
    "role": "Exilado; pastoreou por cartas a comunidade que ficou e os monges e missionários da região",
    "period": "404–407"
   }
  ],
  "works": [
   {
    "title": "Homilias sobre Mateus, João, Atos e as cartas de Paulo",
    "note": "Centenas de sermões expositivos, pregados em Antioquia e Constantinopla, que explicam o texto versículo a versículo e terminam em aplicação moral. São o maior corpo de pregação preservado da igreja antiga.",
    "status": "preservadas em grande parte"
   },
   {
    "title": "Homilias das Estátuas (21 sermões)",
    "note": "Pregadas em Antioquia em 387, depois que a população derrubou estátuas imperiais em protesto contra impostos e temia represália. Consolo, chamado ao arrependimento e defesa da cidade diante do imperador.",
    "status": "preservadas integralmente"
   },
   {
    "title": "Sobre o sacerdócio",
    "note": "Diálogo em seis livros sobre o peso e a dignidade do ministério pastoral, escrito após a ordenação; clássico da formação pastoral no Oriente e no Ocidente.",
    "status": "preservado integralmente"
   },
   {
    "title": "Sobre a vaidade e a educação dos filhos",
    "note": "Tratado pedagógico para pais cristãos, com críticas ao luxo e à formação só para sucesso.",
    "status": "preservado integralmente"
   },
   {
    "title": "Cartas do exílio",
    "note": "Cerca de 240 cartas, muitas a Olímpia, diaconisa e amiga em Constantinopla, e a bispos e monges. Fonte primária para os anos de exílio e para o estado dele.",
    "status": "preservadas em coleção antiga"
   },
   {
    "title": "Liturgia de São João Crisóstomo",
    "note": "A liturgia eucarística mais usada nas igrejas ortodoxas leva o nome dele. Como a de Basílio, é obra em camadas: ele provavelmente revisou a forma de Antioquia; atribuir cada oração a ele seria certeza sem fonte.",
    "status": "preservada no uso litúrgico; autoria em camadas"
   }
  ],
  "life": [
   "A tradição da maioria o venera como um dos três grandes hierarcas do Oriente, ao lado de Basílio e Gregório de Nazianzo, e como o pregador modelo da igreja antiga. Em Antioquia, a pregação dele enchia a catedral: explicação clara do texto, denúncia da riqueza acumulada enquanto pobres passavam fome na porta da igreja e chamado concreto à esmola e à mudança de vida. Nas Homilias das Estátuas, sustentou uma cidade aterrorizada durante semanas. Também pregou oito sermões contra os judeus e contra cristãos que frequentavam sinagogas e festas judaicas (os chamados Discursos contra os judeus, 386–387), textos duros que a leitura histórica registra sem amenizar: eles fazem parte do legado dele e do debate sobre antijudaísmo na igreja antiga, e não devem ser escondidos nem citados fora de contexto como se fossem o centro da obra dele.",
   "Em 398 foi levado para Constantinopla para ser arcebispo da capital, cargo que não buscou. Tentou reformar um clero acostumado ao luxo da corte, cortou despesas do palácio episcopal para financiar hospitais e socorro aos pobres, e fez inimigos poderosos: bispos que ele depôs por simonia e imoralidade, cortesãos e a imperatriz Eudóxia, a quem suas pregações contra o luxo atingiam diretamente. A tradição posterior resumiu o conflito na imagem da imperatriz como nova Herodias e de João como novo João Batista; as fontes contemporâneas mostram um quadro mais político: uma coalizão de bispos rivais, liderada por Teófilo de Alexandria, usou um sínodo irregular, o Sínodo do Carvalho (403), para depô-lo com acusações que iam de desrespeito à imperatriz a questões de disciplina. O povo da capital o trouxe de volta uma primeira vez; na segunda deposição, em 404, foi exilado para Cucuso, na Armênia, de onde continuou a dirigir, por cartas, missionários, monges e a comunidade fiel em Constantinopla — influência que irritou ainda mais a corte.",
   "Por isso ordenaram transferi-lo para Pítios, na costa oriental do mar Negro, lugar mais remoto e insalubre. A viagem forçada, a pé e sob escolta, com ordens de não lhe dar descanso, quebrou a saúde já frágil dele. A tradição devocional lê o exílio como martírio sem sangue; a leitura histórica confirma o essencial — deposição injusta por processo viciado, exílio punitivo e morte em consequência das condições impostas — sem precisar enfeitar os detalhes."
  ],
  "death": {
   "summary": "Morreu em 14 de setembro de 407, em Comana, no Ponto, durante a transferência forçada de Cucuso para Pítios. Segundo o relato mais próximo, sentindo-se mal, pediu para parar numa capela do mártir Basilisco, vestiu-se de branco, comungou e morreu dizendo, em resumo, que Deus fosse glorificado por tudo. A frase exata que a tradição repete é memória piedosa da cena, não transcrição garantida.",
   "evidence": "As fontes primárias são as cartas dele do exílio (que cessam em 407), o Diálogo sobre a vida de João Crisóstomo de Paládio, bispo e defensor dele, escrito pouco depois, e os historiadores Sócrates (História Eclesiástica 6.21) e Sozomeno (8.28). Eles concordam no essencial: morte em Comana, em 407, durante a marcha do exílio, por exaustão e doença agravadas pelas condições da viagem. Os detalhes edificantes da última noite vêm de Paládio, testemunha parcial e admiradora, e devem ser lidos com esse desconto. Em 438, já sob Teodósio II, filho de Eudóxia, os restos dele foram trasladados com honras para Constantinopla — reabilitação oficial que confirma o juízo posterior de injustiça, mas é fato de 438, não evidência sobre 407."
  },
  "traditions": [
   {
    "label": "Tradição da maioria",
    "reading": "Um dos três grandes hierarcas, pregador modelo, defensor dos pobres e mártir do exílio; sua liturgia é a mais usada no cristianismo oriental e sua memória é celebrada no Oriente e no Ocidente."
   },
   {
    "label": "Debate nomeado: o Sínodo do Carvalho",
    "reading": "Defensores antigos, como Paládio, e a tradição posterior julgam o processo de 403 ilegal e as acusações fabricadas. Historiadores modernos concordam em geral com a irregularidade, mas registram também que João tinha de fato criado conflitos reais com bispos, com a corte e com monges egípcios refugiados, os Irmãos Altos, cuja acolhida por ele deu pretexto a Teófilo. Vítima de injustiça e pastor de temperamento difícil são duas verdades que as fontes sustentam juntas."
   },
   {
    "label": "Debate nomeado: os discursos contra os judeus",
    "reading": "Os oito sermões de 386–387 são estudados hoje no debate sobre as raízes cristãs do antijudaísmo. A leitura responsável nomeia o conteúdo duro, situa o alvo imediato — cristãos de Antioquia atraídos pelas festas judaicas — e não usa o contexto para apagar o efeito posterior desses textos."
   }
  ],
  "sources": [
   "João Crisóstomo, Homilias das Estátuas 1–21; Homilias sobre Mateus e sobre Romanos; Sobre o sacerdócio 1–6",
   "João Crisóstomo, Cartas do exílio, especialmente as cartas a Olímpia (Cartas 1–17 a Olímpia na coleção)",
   "Paládio, Diálogo sobre a vida de João Crisóstomo (defesa contemporânea e relato da morte)",
   "Sócrates Escolástico, História Eclesiástica 6.2–21; Sozomeno, História Eclesiástica 8.2–28 (Constantinopla, deposições e exílio)",
   "Teodoreto, História Eclesiástica 5.27–36 (versão favorável a João, uma geração depois)"
  ]
 },
 "cyril-alexandria": {
  "headline": "O defensor de Maria como Mãe de Deus em Éfeso — e o patriarca cuja vitória sobre Nestório ainda divide as igrejas",
  "origins": "Cirilo (c. 376–444) nasceu em Alexandria, no Egito, sobrinho de Teófilo, patriarca da cidade, que o formou para sucedê-lo. Recebeu educação clássica e teológica sólida, conhecia bem os escritos de Atanásio, seu grande modelo, e provavelmente passou um tempo entre os monges do deserto egípcio. Quando Teófilo morreu, em 412, Cirilo venceu a disputa pela sucessão contra o arquidiácono Timóteo, com apoio popular e dos monges — uma eleição tensa, segundo Sócrates Escolástico, que já mostra o estilo combativo dele.",
  "ministry": [
   {
    "place": "Alexandria (Egito)",
    "role": "Patriarca de Alexandria; dirigente da igreja egípcia e figura central da política eclesiástica do Oriente",
    "period": "412–444"
   },
   {
    "place": "Éfeso",
    "role": "Presidente do Concílio de Éfeso que depôs Nestório e confessou Maria como Theotokos, Mãe de Deus",
    "period": "431"
   },
   {
    "place": "Alexandria e Constantinopla (por cartas e emissários)",
    "role": "Negociador da reunificação com os bispos orientais de Antioquia após Éfeso, selada na Fórmula de União",
    "period": "433"
   }
  ],
  "works": [
   {
    "title": "Cartas",
    "note": "Cerca de 90 cartas preservadas. A Segunda Carta a Nestório e a Terceira Carta, com os Doze Anátemas, são os documentos centrais da crise de 429–431; a carta de 433 a João de Antioquia traz a Fórmula de União.",
    "status": "preservadas em coleções antigas"
   },
   {
    "title": "Contra Nestório (cinco livros) e Apologia dos Doze Capítulos",
    "note": "Refutações sistemáticas da cristologia de Nestório e defesa dos anátemas contra as críticas de Teodoreto e André de Samosata.",
    "status": "preservadas integralmente"
   },
   {
    "title": "Comentários bíblicos",
    "note": "Comentários a Isaías, aos profetas menores, a Lucas (em homilias), a João (doze livros, fonte maior da cristologia dele) e fragmentos sobre outras cartas.",
    "status": "preservados em grande parte; alguns em fragmentos e traduções"
   },
   {
    "title": "Sobre a adoração em espírito e verdade e Gláfira",
    "note": "Leitura tipológica do Pentateuco: como a lei de Moisés aponta para Cristo. Mostra o Cirilo exegeta, além do polemista.",
    "status": "preservados integralmente"
   },
   {
    "title": "Contra Juliano",
    "note": "Refutação, décadas depois, do tratado do imperador Juliano contra os cristãos; preserva trechos da obra de Juliano que de outro modo se perderiam.",
    "status": "preservado parcialmente (livros 1–10 de 30)"
   },
   {
    "title": "Cartas festais (pascais)",
    "note": "Cartas anuais anunciando a data da Páscoa e ensinando a fé; série preservada para os anos de 414 a 442, com lacunas.",
    "status": "preservadas parcialmente"
   }
  ],
  "life": [
   "A tradição da maioria — católica, ortodoxa e grande parte da protestante clássica — o recebe como doutor da igreja e defensor da unidade de Cristo: o mesmo que nasceu de Maria é o Filho eterno de Deus, e por isso Maria pode e deve ser chamada Theotokos, Mãe de Deus. O concílio de Éfeso (431), presidido por ele, depôs Nestório, patriarca de Constantinopla, que preferia chamar Maria de mãe de Cristo e distinguia com força as naturezas divina e humana, a ponto de os adversários ouvirem nisso dois filhos, um humano e um divino. A Fórmula de União de 433, negociada entre Cirilo e João de Antioquia, confessou Cristo como um só, perfeito em divindade e perfeito em humanidade, e foi o caminho de reconciliação entre Alexandria e Antioquia.",
   "O outro lado precisa ser ouvido com as fontes na mão, porque a divisão não acabou em 431. Nestório, em sua defesa escrita no exílio, o Livro de Heráclides, preservado em siríaco e redescoberto no início do século XX, sustentou que nunca ensinou dois filhos e que sua preocupação era proteger a divindade de Cristo de ser confundida com sofrimento e nascimento humanos. As igrejas da tradição siríaca oriental, herdeiras do cristianismo da Pérsia, veneram Nestório e não aceitam Éfeso como os outros; para elas, Cirilo foi o agressor político que usou suborno, pressão de monges e um concílio começado antes da chegada dos bispos orientais para esmagar um adversário. Historiadores modernos debatem até que ponto Nestório foi mal compreendido, até que ponto a linguagem dele era mesmo inadequada e até que ponto Cirilo agiu por convicção teológica ou por rivalidade entre Alexandria e Constantinopla. Não há consenso que apague a divisão: há um concílio recebido pela maioria e uma minoria antiga que nunca o recebeu, e a ficha registra os dois lados sem fingir que um deles não existe.",
   "Em Alexandria, o patriarcado dele também foi marcado por violência urbana: em 414–415, conflitos entre cristãos e judeus terminaram com a expulsão de grande parte da comunidade judaica da cidade, relatada por Sócrates Escolástico (História Eclesiástica 7.13), que era crítico de Cirilo; e em 415 a filósofa Hipátia foi assassinada por uma multidão de cristãos ligados ao ambiente patriarcal. Sócrates relata o crime com reprovação e o associa ao clima de conflito entre Cirilo e o prefeito Orestes, sem provar ordem direta do patriarca. A responsabilidade exata de Cirilo nos dois episódios é debatida até hoje; o que as fontes não permitem é contar a vida dele só como teologia, sem a cidade violenta em que ele governava. Ao mesmo tempo, as cartas e comentários mostram um exegeta sério e um pastor que organizou a igreja egípcia por mais de trinta anos."
  ],
  "death": {
   "summary": "Morreu em 27 de junho de 444 (data tradicional), em Alexandria, ainda patriarca, após doença não descrita em detalhe pelas fontes. Foi sucedido por Dióscoro, cuja atuação no concílio de Calcedônia (451) abriria nova divisão. Não há relato de martírio nem de morte violenta.",
   "evidence": "A data vem da tradição litúrgica e das listas patriarcais de Alexandria; as cartas festais dele cessam em 442 e o sucessor já atua em 444. Não existe relato contemporâneo da morte nem da causa. Historiadores posteriores, como Teodoreto em carta privada famosa, celebraram a morte dele com alívio indisfarçado — documento do clima de divisão, não evidência sobre as circunstâncias da morte."
  },
  "traditions": [
   {
    "label": "Tradição da maioria",
    "reading": "Doutor da igreja e defensor da unidade de Cristo e do título Mãe de Deus para Maria, confessado em Éfeso (431) e mantido por católicos, ortodoxos e protestantes clássicos."
   },
   {
    "label": "O outro lado: a tradição de Nestório",
    "reading": "As igrejas siríacas orientais veneram Nestório como mestre injustiçado e leem Cirilo como político agressivo. O Livro de Heráclides, do próprio Nestório, é a fonte primária desse lado e precisa ser lido ao lado das cartas de Cirilo, não em vez delas."
   },
   {
    "label": "Debate nomeado: Alexandria, judeus e Hipátia",
    "reading": "Sócrates Escolástico relata a expulsão dos judeus e o assassinato de Hipátia em clima de conflito em torno do patriarcado. A extensão da responsabilidade pessoal de Cirilo é debatida; apagar os episódios ou transformá-los em acusação provada de homicídio são os dois exageros a evitar."
   }
  ],
  "sources": [
   "Cirilo, Segunda Carta a Nestório; Terceira Carta a Nestório, com os Doze Anátemas; Carta a João de Antioquia (433, Fórmula de União)",
   "Cirilo, Comentário a João (especialmente os livros sobre a unidade de Cristo); Contra Nestório 1–5",
   "Nestório, Livro de Heráclides (defesa escrita no exílio, preservada em siríaco) — o outro lado em fonte primária",
   "Sócrates Escolástico, História Eclesiástica 7.7 (sucessão em Alexandria); 7.13–15 (judeus, Orestes e Hipátia); 7.34 (Éfeso)",
   "Atas do Concílio de Éfeso (431), sessões e cartas trocadas entre Cirilo, Nestório e a corte"
  ]
 },
 "leo-great": {
  "headline": "Leão Magno: o papa que definiu Cristo em duas naturezas, organizou a autoridade de Roma — e encontrou Átila às portas da Itália",
  "origins": "Leão (c. 400–461) nasceu provavelmente na Toscana ou em Roma, numa família romana sobre a qual pouco se sabe com segurança. Aparece na história já como diácono influente da igreja de Roma, correspondente de Agostinho e de Cirilo de Alexandria e enviado em missões diplomáticas. Estava na Gália, reconciliando generais romanos rivais, quando foi eleito papa em 440, após a morte de Sisto III. Sua formação era a de um administrador e pregador latino, sem o grego fluente dos teólogos orientais — fato que importa para entender como ele trabalhou por meio de tradutores e correspondentes no Oriente.",
  "ministry": [
   {
    "place": "Roma",
    "role": "Diácono e conselheiro dos papas Celestino I e Sisto III",
    "period": "antes de 440"
   },
   {
    "place": "Roma e o Ocidente latino",
    "role": "Papa (bispo de Roma); organizou a disciplina, o calendário e a autoridade da sé romana sobre as igrejas ocidentais",
    "period": "440–461"
   },
   {
    "place": "Calcedônia (por legados e pela carta dogmática)",
    "role": "Autor do Tomo a Flaviano, lido e aclamado no Concílio de Calcedônia como exposição da fé sobre Cristo",
    "period": "449–451"
   },
   {
    "place": "Mântua e Roma",
    "role": "Negociador diante de Átila, rei dos hunos (452), e de Genserico, rei dos vândalos (455)",
    "period": "452 e 455"
   }
  ],
  "works": [
   {
    "title": "Tomo a Flaviano (Carta 28)",
    "note": "Carta dogmática de 449 ao patriarca Flaviano de Constantinopla: Cristo é uma só pessoa em duas naturezas, divina e humana, cada uma agindo o que lhe é próprio em comunhão com a outra. Lida em Calcedônia (451), foi aclamada pelos bispos como a fé de Pedro falando por Leão, segundo as atas do concílio.",
    "status": "preservada integralmente em latim e grego"
   },
   {
    "title": "Sermões",
    "note": "Cerca de 96 sermões preservados: Natal, Epifania, Quaresma, Páscoa, Pentecostes e aniversário da ordenação dele. Pregação clara, latim lapidado e teologia concentrada para o povo de Roma.",
    "status": "preservados em coleção antiga"
   },
   {
    "title": "Cartas",
    "note": "Cerca de 173 cartas preservadas: disciplina das igrejas ocidentais, a crise de Éfeso II (449), Calcedônia, correspondência com imperadores e com bispos do Oriente e do Ocidente.",
    "status": "preservadas em coleções antigas"
   }
  ],
  "life": [
   "A tradição da maioria católica o venera como Leão Magno, doutor da igreja e um dos papas mais importantes da antiguidade; ortodoxos o reconhecem como santo e mestre, e a definição de Calcedônia, devedora do Tomo dele, é recebida por católicos, ortodoxos e protestantes clássicos. Como bispo de Roma, Leão deu forma duradoura à ideia de que o papa sucede a Pedro com responsabilidade sobre toda a igreja — ele pregava isso nos sermões do aniversário da própria ordenação, ligando a autoridade dele à confissão de Pedro em Mateus 16. Essa leitura é a tradição romana que se consolidou a partir dele; as igrejas orientais, já na época, aceitavam a honra e a voz de Roma sem aceitar nos mesmos termos a jurisdição universal que Leão reivindicava, e esse debate sobre o papado continua aberto entre as igrejas até hoje. A ficha registra a reivindicação dele e a recepção dividida, sem vender como consenso antigo o que nunca foi.",
   "Na crise cristológica, Leão entrou quando o chamado segundo concílio de Éfeso (449), dominado por Dióscoro de Alexandria, depôs Flaviano e reabilitou Eutiques, que confundia as naturezas de Cristo. Leão chamou aquela assembleia de latrocínio, sínodo de ladrões, na Carta 95, e pressionou por um novo concílio. Em Calcedônia (451), seu Tomo foi lido, comparado com os escritos de Cirilo e aclamado. O concílio definiu Cristo em duas naturezas, sem confusão, sem mudança, sem divisão e sem separação. As igrejas orientais antigas do Egito, da Síria e da Armênia não receberam Calcedônia, por entenderem que a fórmula traía Cirilo e reabria a porta para Nestório; para elas, Leão é parte do problema, não o herói. Também aqui há dois lados antigos e vivos, e contá-los os dois é o mínimo de honestidade.",
   "O episódio mais famoso da vida dele é o encontro com Átila em 452. Os hunos haviam devastado o norte da Itália e marchavam sobre Roma; Leão saiu ao encontro de Átila perto de Mântua, acompanhado de senadores, e Átila recuou e deixou a Itália. A tradição posterior, ampliada em crônicas medievais e na arte — como o afresco de Rafael no Vaticano, com Pedro e Paulo armados no céu —, transformou o encontro em milagre em que o papa, sozinho, deteve o flagelo de Deus. As fontes primárias são bem mais secas: Próspero de Aquitânia, contemporâneo, registra na Crônica que Átila, impressionado com a presença do papa e dos embaixadores, fez a paz e se retirou. Historiadores apontam também motivos práticos para o recuo: fome e doença no exército huno, falta de suprimentos na Itália devastada, pressão militar do império do Oriente e o pagamento de tributo. A negociação de Leão foi real e corajosa; o milagre com espadas no céu é tradição posterior. Em 455, diante de Genserico e dos vândalos, Leão negociou de novo e conseguiu ao menos que Roma fosse saqueada sem massacre nem incêndio generalizado, segundo Próspero — limite real do que a diplomacia dele podia fazer."
  ],
  "death": {
   "summary": "Morreu em 10 de novembro de 461 (data tradicional), em Roma, após 21 anos de pontificado, e foi sepultado na Basílica de São Pedro. Não há relato de martírio nem de violência; morreu idoso, no cargo, numa Roma já muito enfraquecida politicamente.",
   "evidence": "As datas do pontificado são registradas no Liber Pontificalis, catálogo dos papas compilado a partir de fontes antigas, e combinam com a correspondência dele, que cessa em 460. Não há relato contemporâneo da doença ou da morte. A data de 10 de novembro é a tradição litúrgica romana. Qualquer cena de leito de morte é elaboração posterior."
  },
  "traditions": [
   {
    "label": "Tradição da maioria",
    "reading": "Leão Magno, doutor da igreja, autor do Tomo aclamado em Calcedônia e pastor que defendeu Roma com diplomacia quando o império já não conseguia defendê-la com exércitos."
   },
   {
    "label": "Tradição posterior: Leão e Átila",
    "reading": "O encontro de 452 é fato atestado por Próspero de Aquitânia; a aparição de Pedro e Paulo armados e a conversão milagrosa de Átila são acréscimos de crônicas e da arte posteriores. O recuo huno teve também causas materiais — fome, doença, suprimento e pressão do Oriente — que a leitura histórica coloca ao lado da negociação do papa, sem apagar a coragem dela."
   },
   {
    "label": "Debate nomeado: Calcedônia e o papado",
    "reading": "Católicos, ortodoxos e protestantes clássicos recebem a definição das duas naturezas; as igrejas orientais antigas não a receberam e mantêm outra leitura de Cirilo. Sobre a autoridade universal do papa reivindicada por Leão, a recepção oriental foi e continua parcial. Os dois debates são nomeados e seguem abertos entre as igrejas."
   }
  ],
  "sources": [
   "Leão Magno, Carta 28 (Tomo a Flaviano); Carta 95 (sobre Éfeso II como latrocínio); Sermões 1–5 (aniversário da ordenação e autoridade de Pedro); Sermões de Natal (21–30)",
   "Atas do Concílio de Calcedônia (451), sessão 2 (leitura do Tomo e aclamação dos bispos) e sessão 5 (definição das duas naturezas)",
   "Próspero de Aquitânia, Crônica, anos de 452 (Átila) e 455 (Genserico) — fonte contemporânea dos encontros",
   "Liber Pontificalis, vida de Leão I (datas do pontificado e sepultamento)"
  ]
 }
}


def attach_people_details(spans: list[dict]) -> list[dict]:
    """Devolve cópias dos registros com ``person_detail`` onde houver ficha.

    Não muta os dados originais, no mesmo padrão de
    ``timeline_event_details.attach_event_details``.
    """
    result = []
    for span in spans:
        detail = PEOPLE_DETAILS.get(span.get("id"))
        result.append({**span, "person_detail": detail} if detail else span)
    return result


def render_person_detail_markdown(span: dict) -> str:
    """Markdown da ficha completa da pessoa, para baixar e guardar.

    Gerado da mesma estrutura que a tela mostra (uma fonte só): o arquivo
    nunca diverge do que o leitor viu no próprio registro.
    """
    detail = PEOPLE_DETAILS[span["id"]]
    lines: list[str] = []
    lines.append(f"# {span.get('name') or span['id']}")
    lines.append("")
    if span.get("date_label"):
        lines.append(f"**Datas:** {span['date_label']}  ")
    lines.append("**Fonte:** Bereia — Linha do tempo, história da Igreja")
    lines.append("")
    if detail.get("headline"):
        lines.append(f"> {detail['headline']}")
        lines.append("")
    if span.get("role"):
        lines.append(span["role"])
        lines.append("")

    if detail.get("origins"):
        lines.append("## Origens")
        lines.append("")
        lines.append(detail["origins"])
        lines.append("")

    if detail.get("ministry"):
        lines.append("## Onde pastoreou, ensinou e atuou")
        lines.append("")
        for place in detail["ministry"]:
            period = f" ({place['period']})" if place.get("period") else ""
            lines.append(f"- **{place['place']}**{period}: {place['role']}")
        lines.append("")

    if detail.get("life"):
        lines.append("## Vida e ministério")
        lines.append("")
        for paragraph in detail["life"]:
            lines.append(paragraph)
            lines.append("")

    if detail.get("works"):
        lines.append("## Livros e escritos")
        lines.append("")
        for work in detail["works"]:
            status = f" [{work['status']}]" if work.get("status") else ""
            lines.append(f"- **{work['title']}**{status}: {work['note']}")
        lines.append("")

    death = detail.get("death") or {}
    if death:
        lines.append("## Morte")
        lines.append("")
        lines.append(death["summary"])
        lines.append("")
        if death.get("evidence"):
            lines.append(f"**Evidência:** {death['evidence']}")
            lines.append("")

    if detail.get("traditions"):
        lines.append("## Tradições e interpretações")
        lines.append("")
        for tradition in detail["traditions"]:
            lines.append(f"**{tradition['label']}:** {tradition['reading']}")
            lines.append("")

    if detail.get("sources"):
        lines.append("## Fontes")
        lines.append("")
        for source in detail["sources"]:
            lines.append(f"- {source}")
        lines.append("")
    if span.get("references"):
        lines.append("## Referências do registro")
        lines.append("")
        for reference in span["references"]:
            lines.append(f"- {reference}")
        lines.append("")
    lines.append("---")
    lines.append("")
    lines.append(
        "Síntese editorial a partir das fontes citadas. Tradição da maioria "
        "como leitura principal; debate nomeado como aprofundamento, sem "
        "vender consenso. Sem fonte verificável, nenhuma opinião é "
        "atribuída a autor nenhum."
    )
    lines.append("")
    return "\n".join(lines)
