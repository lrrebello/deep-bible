-- Trilha Primeiros Passos (novos convertidos), área separada dos
-- estudos por faixa etária e do plano 365. Não é idade, é maturidade
-- na fé: linguagem adulta simples, sem exegese nem textos originais.
-- A ordem e as passagens nascem do código
-- (app/services/bible/first_steps.py); aqui moram o conteúdo curto de
-- cada passo e o progresso de cada usuário, sem nota nem ranking.
-- Reexecutada inteira a cada atualização: idempotente, e o ON CONFLICT
-- DO NOTHING preserva conteúdo editado na manutenção editorial.
CREATE TABLE IF NOT EXISTS first_steps_content (
    step INTEGER PRIMARY KEY CHECK (step BETWEEN 1 AND 10),
    objective TEXT NOT NULL,
    introduction TEXT NOT NULL,
    practical_truth TEXT NOT NULL,
    weekly_practice TEXT NOT NULL,
    questions TEXT[] NOT NULL DEFAULT '{}',
    updated_by BIGINT REFERENCES app_users(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS first_steps_progress (
    user_id BIGINT NOT NULL REFERENCES app_users(id) ON DELETE CASCADE,
    step INTEGER NOT NULL CHECK (step BETWEEN 1 AND 10),
    completed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (user_id, step)
);

INSERT INTO first_steps_content
    (step, objective, introduction, practical_truth, weekly_practice, questions)
VALUES
(1, 'Conhecer quem é Jesus: não só exemplo ou profeta, mas o Verbo que se fez carne.',
 'João começa o Evangelho dizendo que Jesus já existia antes de tudo, estava com Deus e era Deus. Depois ele se fez carne e morou entre nós, cheio de graça e de verdade. Quem recebe Jesus recebe o direito de ser filho de Deus.',
 'A fé cristã começa numa pessoa, não numa religião de regras: começa em Jesus.',
 'Leia João 1,1-14 em voz alta uma vez por dia nesta semana e anote uma frase que mostre quem Jesus é.',
 ARRAY['Quem você achava que Jesus era antes de conhecê-lo melhor?', 'O que muda saber que Jesus é Deus que se fez carne, e não só um bom exemplo?', 'Você já recebeu Jesus como Senhor da sua vida? O que isso significa para você hoje?']),
(2, 'Responder ao chamado de Jesus deixando a vida antiga.',
 'Jesus anuncia que o reino de Deus chegou e chama: arrependam-se e creiam no evangelho. Arrepender-se é mudar de direção. Os primeiros discípulos largam as redes e o seguem; seguir Jesus custa, mas ele chama pelo nome.',
 'Seguir Jesus muda a direção da vida, não só a opinião sobre Deus.',
 'Escreva uma coisa da vida antiga que você precisa deixar e dê um passo concreto nesta semana, contando para quem discipula você.',
 ARRAY['O que arrependimento significa para você, na prática?', 'Que “redes” você tem medo de largar para seguir Jesus?', 'Quem pode caminhar com você para você não voltar atrás sozinho?']),
(3, 'Entender que Deus dá vida nova, não remenda a antiga.',
 'Nicodemos era religioso e respeitado, mas Jesus disse que ele precisava nascer de novo. Não é nascer outra vez do corpo: é Deus dando vida nova pelo Espírito. E o coração disso é o amor de Deus, que deu o seu Filho para quem nele crê ter vida eterna.',
 'Ninguém entra no reino de Deus por esforço, tradição ou merecimento: é vida nova que Deus dá.',
 'Ore nesta semana agradecendo a Deus pela vida nova e peça que ele mostre uma área onde você ainda tenta merecer o que já recebeu de graça.',
 ARRAY['Você já tentou “remendar” a vida antiga em vez de receber vida nova?', 'O que João 3,16 diz sobre o amor de Deus por você?', 'Como você sabe que nasceu de novo? O que já mudou?']),
(4, 'Aprender a orar como filho, com confiança no Pai.',
 'Jesus ensina a orar sem exibição e sem palavras vazias: o Pai já sabe do que precisamos. A oração que ele ensina começa com o nome e o reino de Deus, pede o pão de cada dia, perdão e livramento, e liga o perdão que recebemos ao perdão que damos.',
 'Orar é falar com o Pai todo dia, com palavras próprias, confiando e perdoando.',
 'Ore o Pai Nosso devagar, frase por frase, todos os dias desta semana, e depois fale com Deus com as suas palavras.',
 ARRAY['O que mais trava a sua oração: vergonha, pressa ou não saber o que dizer?', 'Há alguém que você precisa perdoar para orar em paz?', 'Que pedido você tem medo de fazer a Deus?']),
(5, 'Usar a Bíblia como luz para o caminho e alimento da fé.',
 'O salmista diz que a palavra de Deus é lâmpada para os pés e luz para o caminho: ela mostra o próximo passo. Paulo diz que a Escritura ensina, corrige e prepara para toda boa obra. Bíblia não é enfeite: é Deus falando e formando a gente.',
 'Leitura diária curta, com obediência ao que entendeu, alimenta a fé mais que leitura rara e longa sem prática.',
 'Leia um capítulo por dia nesta semana, nem que seja curto, e anote uma coisa para obedecer naquele dia. Se quiser, comece o plano de 365 dias aqui do Bereia.',
 ARRAY['Qual é a maior dificuldade para ler a Bíblia todo dia?', 'Que texto já foi luz para você num momento escuro?', 'Quem pode ler junto com você e tirar dúvidas?']),
(6, 'Descobrir que ninguém segue Jesus sozinho: igreja é família da fé.',
 'Depois do Pentecostes, os que creram perseveravam no ensino dos apóstolos, na comunhão, no partir do pão e nas orações. Eles cuidavam uns dos outros e ninguém ficava de fora. Igreja não é só culto de domingo: é família que anda junta.',
 'Pertencer, participar e cuidar uns dos outros faz parte de seguir Jesus, especialmente longe de casa.',
 'Nesta semana, participe de um encontro além do culto e procure conhecer pelo nome duas pessoas da igreja.',
 ARRAY['Você já se sentiu sozinho na fé? O que ajudou ou faltou?', 'Como a igreja pode ser família para quem está longe de casa?', 'Que cuidado concreto você pode oferecer a alguém esta semana?']),
(7, 'Entender o batismo como sinal público de vida nova.',
 'Paulo explica que no batismo somos unidos à morte e à ressurreição de Cristo: o velho homem morre para o pecado e a gente passa a andar em vida nova. Batismo não salva por si nem é prêmio de quem já é perfeito: é compromisso público com Jesus.',
 'Batismo não é formatura de perfeito, é o sinal de quem morreu para o pecado e vive para Deus.',
 'Converse com seu pastor ou discipulador sobre o batismo nesta semana e tire todas as suas dúvidas, sem pressa e sem medo.',
 ARRAY['O que você entende por batismo hoje?', 'Há algo que te impede de dar esse passo? O quê?', 'Que vida antiga você quer deixar para trás de forma pública?']),
(8, 'Participar da ceia lembrando de Jesus e pertencendo ao corpo.',
 'Na noite em que foi traído, Jesus tomou o pão e o cálice e mandou fazer isso em memória dele, anunciando a sua morte até que ele venha. A ceia também é comunhão: somos um só corpo. Participar pede exame sincero, não perfeição.',
 'Na ceia a gente lembra, anuncia e pertence: não é prêmio para quem se acha digno, é mesa de quem foi alcançado pela graça.',
 'Antes da próxima ceia, separe um tempo para examinar o coração, confessar o que precisa e se reconciliar com quem for preciso.',
 ARRAY['O que a ceia significa para você?', 'Você já deixou de participar por se achar indigno? Como esse texto responde a isso?', 'Há alguma relação para consertar antes de ir à mesa?']),
(9, 'Aprender a andar no Espírito e produzir fruto.',
 'Paulo contrasta a carne, que puxa para o pecado, com o Espírito, que produz fruto: amor, alegria, paz, paciência, bondade e domínio próprio. Quem é de Cristo crucificou a carne e anda no Espírito, um dia de cada vez, sem viver só de força de vontade.',
 'Tentação se vence com vida no Espírito, confissão e ajuda da igreja, não só com esforço solitário.',
 'Escolha um fruto do Espírito para praticar de propósito nesta semana e peça ajuda a Deus todos os dias antes de sair de casa.',
 ARRAY['Onde a carne mais te puxa hoje?', 'Que fruto do Espírito você mais precisa ver crescer?', 'Quem pode te ajudar quando a tentação apertar?']),
(10, 'Perseverar olhando para Jesus e contar aos outros o que ele fez.',
 'Hebreus manda correr com perseverança olhando para Jesus, que suportou a cruz e não desistiu. E Jesus, antes de subir, mandou fazer discípulos de todas as nações, prometendo estar conosco todos os dias. Fé nova cresce perseverando e servindo.',
 'Fé que persevera em meio a saudade, pressão e recomeço, e que serve na igreja, não fica parada.',
 'Nesta semana, conte para uma pessoa o que Jesus fez na sua vida e se ofereça para servir em alguma área da igreja.',
 ARRAY['O que mais ameaça fazer você desistir?', 'Como olhar para Jesus ajuda nos dias de saudade e pressão?', 'Para quem você pode testemunhar e onde pode servir?'])
ON CONFLICT (step) DO NOTHING;

INSERT INTO schema_migrations (version, description)
VALUES ('020', 'Trilha Primeiros Passos: conteúdo dos 10 passos e progresso do usuário')
ON CONFLICT (version) DO NOTHING;
