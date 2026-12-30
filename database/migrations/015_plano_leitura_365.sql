-- Plano de leitura da Bíblia em 365 dias (área separada dos estudos).
-- A tabela de dias (livro e capítulos de cada dia) nasce do código
-- (app/services/bible/reading_plan.py), sem geração: divisão sequencial
-- respeitando os livros, nenhum dia mistura dois livros. Aqui moram só
-- o conteúdo de cada dia (resumo curto e reflexão, alimentado em lotes
-- à frente do uso pela manutenção editorial) e o progresso de cada
-- usuário. A semente é o lote inicial: os 14 dias de Gênesis.
-- Reexecutada inteira a cada atualização: idempotente, e o ON CONFLICT
-- DO NOTHING preserva conteúdo editado na manutenção.
CREATE TABLE IF NOT EXISTS reading_plan_day_content (
    day INTEGER PRIMARY KEY CHECK (day BETWEEN 1 AND 365),
    title VARCHAR(160) NOT NULL,
    summary TEXT NOT NULL,
    reflection TEXT NOT NULL,
    updated_by BIGINT REFERENCES app_users(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS reading_plan_progress (
    user_id BIGINT NOT NULL REFERENCES app_users(id) ON DELETE CASCADE,
    day INTEGER NOT NULL CHECK (day BETWEEN 1 AND 365),
    completed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (user_id, day)
);

INSERT INTO reading_plan_day_content (day, title, summary, reflection) VALUES
(1, 'No princípio, e a queda',
 'Deus cria céus e terra, forma o ser humano à sua imagem e o coloca no jardim. A desobediência rompe a confiança, Caim mata Abel, e mesmo assim a história continua: nasce Sete e as pessoas voltam a invocar o nome do Senhor.',
 'Onde você tem tentado se esconder de Deus em vez de responder quando ele chama?'),
(2, 'O dilúvio e a arca',
 'A genealogia de Adão a Noé mostra gerações passando e a violência crescendo. Deus manda Noé construir a arca; as águas cobrem a terra, e dentro da arca a vida é guardada até as águas baixarem.',
 'Noé obedeceu por muito tempo sem ver o resultado. O que você precisa continuar fazendo com fidelidade, mesmo sem ver ainda?'),
(3, 'Aliança, nações e o chamado de Abrão',
 'Depois do dilúvio, Deus faz aliança com Noé e com toda a criação, com o arco-íris como sinal. As nações se espalham, Babel mostra o orgulho humano, e Deus chama Abrão para sair da sua terra com uma promessa.',
 'A promessa a Abrão começa com um passo de saída. Qual passo concreto a sua fé pede hoje?'),
(4, 'Abrão, Ló e a promessa das estrelas',
 'Abrão e Ló se separam; Ló escolhe a planície e acaba morando perto de Sodoma. Abrão resgata Ló, é abençoado por Melquisedeque, crê na promessa contando as estrelas e recebe Agar e Ismael pelo caminho da pressa.',
 'Abrão creu antes de ver. Em que área você está tentando apressar com as próprias mãos o que Deus prometeu?'),
(5, 'Aliança, riso e intercessão',
 'Deus muda o nome de Abrão para Abraão, estabelece a circuncisão e anuncia Isaque. Abraão recebe os visitantes, intercede por Sodoma, e a cidade é destruída enquanto Ló é tirado de lá. Depois, Abraão repete o erro de dizer que Sara é sua irmã.',
 'Abraão intercedeu por uma cidade que não era a dele. Por quem você pode interceder hoje, sem esperar nada em troca?'),
(6, 'Isaque nasce, e Deus provê',
 'Isaque nasce conforme a promessa, Agar e Ismael são enviados ao deserto e Deus cuida deles. No monte, Abraão entrega Isaque e Deus provê o cordeiro. Sara morre, e Abraão busca uma esposa para Isaque: Rebeca.',
 'Deus proveu no monte o que Abraão não tinha. Onde você precisa confiar que a provisão vem dele, e não do seu controle?'),
(7, 'Jacó, Esaú e a escada do céu',
 'Abraão morre e os gêmeos Jacó e Esaú nascem em conflito. Esaú vende a primogenitura, Jacó engana o pai e foge; no caminho, sonha com a escada e ouve Deus prometer estar com ele onde quer que vá.',
 'Deus encontrou Jacó fugindo, não vencendo. Como isso muda o jeito de você enxergar os seus próprios dias de fuga?'),
(8, 'Anos com Labão e a luta no vau',
 'Jacó trabalha anos por Raquel e Lia, os filhos nascem, e ele prospera apesar das trapaças de Labão. Na volta para casa, luta com Deus no vau do Jaboque e sai mancando, com nome novo: Israel.',
 'Jacó saiu da luta mancando e abençoado. Que marca da sua história, que você queria esconder, pode ser sinal de encontro com Deus?'),
(9, 'Reencontro, Siquém e Betel',
 'Jacó se reencontra com Esaú em paz, mas a violência contra Diná traz vingança dos irmãos. Deus manda Jacó voltar a Betel, Raquel morre no parto de Benjamim e Isaque morre cercado pelos filhos.',
 'Jacó voltou a Betel para recomeçar com Deus. Que lugar de recomeço você tem adiado?'),
(10, 'Esaú, José vendido e Judá e Tamar',
 'A descendência de Esaú ocupa Edom. José, o filho favorito, conta os sonhos e é vendido pelos irmãos ao Egito. Judá, longe da família, é confrontado por Tamar e reconhece a própria injustiça.',
 'Judá teve coragem de dizer “ela é mais justa do que eu”. Onde reconhecer o erro abriria caminho para você?'),
(11, 'José no Egito: da prisão ao palácio',
 'José resiste à tentação, vai preso injustamente e interpreta sonhos na prisão. Diante de Faraó, explica os anos de fartura e de fome e é colocado para governar o Egito e guardar alimento.',
 'José foi fiel no cárcere antes de ser honrado no palácio. Como você tem servido nos lugares que ninguém vê?'),
(12, 'Os irmãos descem ao Egito',
 'A fome leva os irmãos de José ao Egito em busca de comida. José os reconhece, mas testa o coração deles; Benjamim é trazido, o cálice aparece na sua bagagem e Judá se oferece no lugar do irmão mais novo.',
 'Judá, que um dia vendeu José, agora se oferece por Benjamim. Que mudança Deus já fez em você que vale reconhecer e agradecer?'),
(13, 'José se revela e a família desce',
 'José se dá a conhecer aos irmãos com choro e perdão: o mal que fizeram, Deus transformou em vida para muitos. Jacó desce ao Egito com toda a família e é apresentado a Faraó.',
 'José enxergou a mão de Deus numa história de dor. Olhando para trás, onde você consegue ver Deus transformando mal em bem?'),
(14, 'Bênçãos e o fim de Gênesis',
 'Jacó abençoa Efraim e Manassés cruzando as mãos, reúne os doze filhos e anuncia o futuro de cada tribo. Jacó e depois José morrem no Egito, mas José deixa a certeza: Deus certamente visitará o seu povo.',
 'Gênesis termina com promessa ainda por cumprir. Que promessa de Deus você carrega hoje, esperando o tempo dele?')
ON CONFLICT (day) DO NOTHING;

INSERT INTO schema_migrations (version, description)
VALUES ('015', 'Plano de leitura em 365 dias: conteúdo dos dias e progresso do usuário')
ON CONFLICT (version) DO NOTHING;
