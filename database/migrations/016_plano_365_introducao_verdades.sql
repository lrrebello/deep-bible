-- Plano 365 no formato definido pela leitora: breve introdução do que
-- será lido e verdades práticas só, apontando para o estudo aprofundado
-- gerado por IA quando ele existir. A coluna summary passa a guardar a
-- introdução; practical_truths guarda as verdades práticas do dia.
-- Reexecutada a cada atualização: idempotente. O lote de Gênesis só é
-- reescrito enquanto ninguém editou na manutenção (updated_by IS NULL).
ALTER TABLE reading_plan_day_content
    ADD COLUMN IF NOT EXISTS practical_truths TEXT[] NOT NULL DEFAULT '{}';

INSERT INTO reading_plan_day_content
    (day, title, summary, reflection, practical_truths) VALUES
(1, 'No princípio, e a queda', 'Você vai ler a criação do mundo e do ser humano, a entrada do pecado no jardim e o primeiro assassinato. Mesmo com a ruptura, Deus continua a história e as pessoas voltam a invocar o nome do Senhor.', 'Você foi criado à imagem de Deus: sua vida tem valor antes de qualquer desempenho.', ARRAY['Você foi criado à imagem de Deus: sua vida tem valor antes de qualquer desempenho.', 'Quando errar, responda a Deus em vez de se esconder dele.']),
(2, 'O dilúvio e a arca', 'Você vai acompanhar as gerações de Adão a Noé, o crescimento da violência e a construção da arca. As águas cobrem a terra, e a vida é guardada dentro da arca até tudo baixar.', 'Obedecer por muito tempo, sem ver resultado, também é fé.', ARRAY['Obedecer por muito tempo, sem ver resultado, também é fé.', 'Deus guarda a vida mesmo no meio do juízo.']),
(3, 'Aliança, nações e o chamado de Abrão', 'Você vai ler a aliança de Deus com Noé e toda a criação, a dispersão das nações, a torre de Babel e o chamado de Abrão para sair da sua terra com uma promessa.', 'O arco-íris lembra que Deus sustenta a criação com fidelidade.', ARRAY['O arco-íris lembra que Deus sustenta a criação com fidelidade.', 'A promessa de Deus muitas vezes começa com um passo de saída.']),
(4, 'Abrão, Ló e a promessa das estrelas', 'Você vai ver Abrão e Ló se separarem, o resgate de Ló, a bênção de Melquisedeque e Abrão crendo na promessa ao olhar as estrelas. Também aparece o caminho apressado com Agar e Ismael.', 'Crê antes de ver: a fé de Abrão foi contada como justiça.', ARRAY['Crê antes de ver: a fé de Abrão foi contada como justiça.', 'Não tente apressar com as próprias mãos o que Deus prometeu.']),
(5, 'Aliança, riso e intercessão', 'Você vai ler a mudança do nome de Abraão, o anúncio de Isaque, a visita dos mensageiros e a intercessão por Sodoma. A cidade é destruída, Ló é retirado e Abraão repete um erro antigo com Sara.', 'Interceda por quem não pode retribuir.', ARRAY['Interceda por quem não pode retribuir.', 'Deus cumpre promessa mesmo quando a gente ri de incredulidade.']),
(6, 'Isaque nasce, e Deus provê', 'Você vai acompanhar o nascimento de Isaque, o cuidado de Deus com Agar e Ismael no deserto e a entrega de Isaque no monte, onde Deus provê o cordeiro. Sara morre e Rebeca entra na história.', 'Deus provê o que você não tem para entregar.', ARRAY['Deus provê o que você não tem para entregar.', 'Deus vê quem foi enviado ao deserto.']),
(7, 'Jacó, Esaú e a escada do céu', 'Você vai ler a morte de Abraão, o nascimento dos gêmeos Jacó e Esaú, a venda da primogenitura e a fuga de Jacó. No caminho, ele sonha com a escada e ouve Deus prometer estar com ele.', 'Não troque o que é eterno por alívio imediato.', ARRAY['Não troque o que é eterno por alívio imediato.', 'Deus encontra você fugindo, não só vencendo.']),
(8, 'Anos com Labão e a luta no vau', 'Você vai acompanhar os anos de Jacó com Labão, o nascimento dos filhos, a prosperidade apesar das trapaças e a volta para casa. No vau do Jaboque, Jacó luta com Deus e sai com nome novo: Israel.', 'Deus pode abençoar você mesmo num ambiente injusto.', ARRAY['Deus pode abençoar você mesmo num ambiente injusto.', 'Sair mancando de um encontro com Deus pode ser sinal de bênção.']),
(9, 'Reencontro, Siquém e Betel', 'Você vai ver o reencontro pacífico de Jacó com Esaú, a violência contra Diná e a vingança dos irmãos. Depois Deus chama Jacó de volta a Betel; Raquel e Isaque morrem.', 'Reconciliação é possível depois de anos de medo.', ARRAY['Reconciliação é possível depois de anos de medo.', 'Volte ao lugar de recomeço com Deus que você tem adiado.']),
(10, 'Esaú, José vendido e Judá e Tamar', 'Você vai ler a descendência de Esaú, os sonhos de José e a venda dele pelos irmãos ao Egito. Também verá Judá sendo confrontado por Tamar e reconhecendo a própria injustiça.', 'Sonho de Deus não autoriza orgulho diante dos irmãos.', ARRAY['Sonho de Deus não autoriza orgulho diante dos irmãos.', 'Reconhecer o erro abre caminho que a desculpa fecha.']),
(11, 'José no Egito: da prisão ao palácio', 'Você vai acompanhar José resistindo à tentação, preso injustamente e interpretando sonhos. Diante de Faraó, ele explica os anos de fartura e fome e é colocado para guardar alimento no Egito.', 'Seja fiel no lugar que ninguém vê.', ARRAY['Seja fiel no lugar que ninguém vê.', 'Deus pode usar preparo e sabedoria para preservar vidas.']),
(12, 'Os irmãos descem ao Egito', 'Você vai ver a fome levando os irmãos de José ao Egito. José os reconhece e testa o coração deles; Benjamim é trazido, o cálice aparece e Judá se oferece no lugar do irmão mais novo.', 'Arrependimento de verdade muda atitudes, não só palavras.', ARRAY['Arrependimento de verdade muda atitudes, não só palavras.', 'Quem um dia vendeu o irmão pode aprender a se entregar por ele.']),
(13, 'José se revela e a família desce', 'Você vai ler José se dando a conhecer aos irmãos com choro e perdão. Jacó desce ao Egito com toda a família e é apresentado a Faraó.', 'Deus pode transformar o mal que fizeram em vida para muitos.', ARRAY['Deus pode transformar o mal que fizeram em vida para muitos.', 'Perdoar não apaga a história, mas liberta o futuro dela.']),
(14, 'Bênçãos e o fim de Gênesis', 'Você vai acompanhar Jacó abençoando os netos e os doze filhos. Jacó e José morrem no Egito, mas fica a certeza de José: Deus certamente visitará o seu povo.', 'Bênção se transmite de geração em geração.', ARRAY['Bênção se transmite de geração em geração.', 'Gênesis termina com promessa por cumprir: espere o tempo de Deus.'])
ON CONFLICT (day) DO UPDATE SET
    title = EXCLUDED.title, summary = EXCLUDED.summary,
    reflection = EXCLUDED.reflection,
    practical_truths = EXCLUDED.practical_truths
WHERE reading_plan_day_content.updated_by IS NULL;

INSERT INTO schema_migrations (version, description)
VALUES ('016', 'Plano 365: breve introdução e verdades práticas')
ON CONFLICT (version) DO NOTHING;
