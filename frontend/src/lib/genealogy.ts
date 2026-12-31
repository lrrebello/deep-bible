export type GenealogyEra = { id: string; label: string; range: string; summary: string };
export type GenealogyPerson = {
  id: string; name: string; era: number; branch: string; parents?: string[];
  spouse?: string; mother?: string; family: string; note: string; references: string[];
  badge?: string; dashed?: boolean; subtitle?: string;
};
export const GENEALOGY_ERAS: GenealogyEra[] = [
  { id: "adao-noe", label: "Adão a Noé", range: "Gênesis 4–5", summary: "De Adão e Eva, a linha de Sete chega a Noé; Caim e Abel aparecem ao lado, sem esconder a ruptura." },
  { id: "noe-abraao", label: "Noé a Abraão", range: "Gênesis 9–11", summary: "Sem, Cam e Jafé se espalham nos povos de Gênesis 10; pela linha de Sem a história chega a Terá e Abrão." },
  { id: "abraao", label: "Abraão", range: "Gênesis 11–25", summary: "A promessa começa numa família: Abrão, Sarai e Ló partem de Harã." },
  { id: "isaque", label: "Isaque", range: "Gênesis 21–28", summary: "A promessa passa ao filho de Sara e se abre também para Ismael e os filhos de Quetura." },
  { id: "jaco-esau", label: "Jacó e Esaú", range: "Gênesis 25–36", summary: "Dois irmãos, dois povos: Israel e Edom nascem da mesma casa." },
  { id: "filhos", label: "Filhos de Jacó e Esaú", range: "Gênesis 29–36; 46", summary: "As doze tribos e as casas de Edom aparecem com mães, nomes e referências." },
  { id: "juda-davi", label: "Judá a Davi", range: "Gênesis 38; Êxodo 6; Rute 4", summary: "De Perez, filho de Judá e Tamar, a linha chega a Davi passando por Raabe e Rute; ao lado, a casa de Levi chega a Moisés." },
  { id: "davi-exilio", label: "Davi ao exílio", range: "Mateus 1,6-11; 1 Crônicas 3", summary: "Os reis de Judá de Salomão a Jeconias, incluindo os que Mateus omite para fechar suas catorze gerações." },
  { id: "exilio-jesus", label: "Exílio a Jesus", range: "Mateus 1,12-16; Lucas 3,23-38", summary: "Mateus e Lucas contam a chegada a Jesus por caminhos diferentes — Salomão e Natã, Jacó e Eli. As duas linhas ficam lado a lado, divergência nomeada, sem harmonização forçada." },
];
const FAMILY_BY_BRANCH: Record<string, string> = {
  Origem: "origem", Promessa: "promessa", Família: "familia", Ismael: "ismael", Quetura: "quetura",
  Israel: "israel", Edom: "edom", "Primeiras gerações": "sete", "Linha de Sete": "sete", "Linha de Caim": "caim",
  Noé: "noe", Sem: "sem", Cam: "cam", Jafé: "jafe", Judá: "juda", Levi: "levi-casa",
  "Casa de Davi": "davi", "Reis de Judá": "reis", Mateus: "mateus", Lucas: "lucas", Jesus: "jesus",
};
type Extra = { badge?: string; dashed?: boolean; subtitle?: string };
const p = (id: string, name: string, era: number, branch: string, note: string, references: string[], parents?: string[], spouse?: string, mother?: string, family?: string, extra?: Extra): GenealogyPerson =>
  ({ id, name, era, branch, note, references, parents, spouse, mother, family: family ?? FAMILY_BY_BRANCH[branch] ?? "familia", badge: extra?.badge, dashed: extra?.dashed, subtitle: extra?.subtitle });
/* cadeia de gerações: cada nome é filho do anterior na lista */
const chain = (items: [string, string][], era: number, branch: string, firstParent: string, note: string, references: string[], family?: string): GenealogyPerson[] =>
  items.map(([id, name], i) => p(id, name, era, branch, note, references, [i === 0 ? firstParent : items[i - 1][0]], undefined, undefined, family));

export const GENEALOGY_PEOPLE: GenealogyPerson[] = [
  /* Adão a Noé — Gênesis 4–5; Lucas 3,36-38 */
  p("adao", "Adão", 0, "Primeiras gerações", "Primeiro homem; Lucas fecha a genealogia de Jesus nele, «filho de Deus».", ["Gn 1,26-2,25", "Gn 5,1-5", "Lc 3,38"], undefined, "Eva", undefined, "adao"),
  p("eva", "Eva", 0, "Primeiras gerações", "Esposa de Adão, «mãe de todos os viventes».", ["Gn 2,18-25", "Gn 3,20"], undefined, "Adão", undefined, "adao"),
  p("caim", "Caim", 0, "Linha de Caim", "Primogênito de Adão e Eva; mata Abel e sai da presença do Senhor, mas sua descendência constrói cidades e ofícios.", ["Gn 4,1-17"], ["adao", "eva"], undefined, "Eva"),
  p("abel", "Abel", 0, "Primeiras gerações", "Pastor, morto pelo irmão Caim; Hebreus o lembra pela fé.", ["Gn 4,2-10", "Hb 11,4"], ["adao", "eva"], undefined, "Eva", "familia"),
  p("sete", "Sete", 0, "Linha de Sete", "Filho dado «em lugar de Abel»; é pela linha dele que Gênesis 5 e Lucas 3 seguem até Noé.", ["Gn 4,25-26", "Gn 5,3-8", "Lc 3,38"], ["adao", "eva"], undefined, "Eva"),
  p("desc-caim", "Descendentes de Caim", 0, "Linha de Caim", "Resumo de Gênesis 4: Enoque, Irade, Meujael, Metusael e Lameque; de Lameque vêm Jabal, Jubal, Tubalcaim e Naamá. Resumo dito como resumo, não pessoa única.", ["Gn 4,17-24"], ["caim"]),
  p("outros-filhos", "Outros filhos e filhas", 0, "Primeiras gerações", "Gênesis 5 repete «gerou filhos e filhas» em cada geração: a árvore mostra a linha nomeada, não toda a família.", ["Gn 5,4-32"], ["adao", "eva"]),
  ...chain([["enos", "Enos"], ["caina-enos", "Cainã"], ["maalalel", "Maalalel"], ["jarede", "Jarede"]], 0, "Linha de Sete", "sete",
    "Nome na linha de Sete em Gênesis 5, sem narrativa própria; «no tempo de Enos, começou-se a invocar o nome do Senhor».", ["Gn 4,26", "Gn 5,6-20", "Lc 3,37-38"]),
  p("enoque", "Enoque", 0, "Linha de Sete", "«Andou com Deus; e já não era, porque Deus o tomou para si.» Pai de Metusalém.", ["Gn 5,21-24", "Hb 11,5"], ["jarede"]),
  p("metusalem", "Metusalém", 0, "Linha de Sete", "O mais longevo das listas: 969 anos em Gênesis 5.", ["Gn 5,25-27"], ["enoque"]),
  p("lameque-sete", "Lameque", 0, "Linha de Sete", "Pai de Noé; espera consolo «da terra que o Senhor amaldiçoou». Não confundir com o Lameque da linha de Caim.", ["Gn 5,28-31"], ["metusalem"]),
  p("noe", "Noé", 0, "Noé", "Pai de Sem, Cam e Jafé; a família que atravessa o dilúvio e recomeça a humanidade.", ["Gn 5,32", "Gn 6,9-9,29", "Gn 10,1"], ["lameque-sete"], "esposa não nomeada", undefined, undefined, { subtitle: "pai de Sem, Cam e Jafé" }),
  /* Noé a Abraão — Gênesis 9–11 */
  p("jafe", "Jafé", 1, "Jafé", "Filho de Noé; Gênesis 10 lista seus filhos entre os povos do norte e das ilhas.", ["Gn 9,18-27", "Gn 10,2-5"], ["noe"], undefined, undefined, undefined, { subtitle: "filho de Noé" }),
  p("cam", "Cam", 1, "Cam", "Filho de Noé; pai de Cuxe, Mizraim, Pute e Canaã. A maldição de Gênesis 9 cai sobre Canaã, não sobre Cam — e o texto não fala de cor de pele.", ["Gn 9,18-27", "Gn 10,6-20"], ["noe"], undefined, undefined, undefined, { subtitle: "filho de Noé" }),
  p("sem", "Sem", 1, "Sem", "Filho de Noé; é pela linha dele que Gênesis 11 chega a Abrão. «Semitas» vem do nome dele.", ["Gn 9,26-27", "Gn 10,21-31", "Gn 11,10-26"], ["noe"], undefined, undefined, undefined, { subtitle: "filho de Noé" }),
  p("povos-jafe", "Povos de Jafé", 1, "Jafé", "Resumo de Gênesis 10: Gomer, Magogue, Madai, Javã, Tubal, Meseque e Tiras, e os filhos deles.", ["Gn 10,2-5"], ["jafe"], undefined, undefined, undefined, { subtitle: "resumo de Gênesis 10" }),
  p("povos-cam", "Povos de Cam", 1, "Cam", "Resumo de Gênesis 10: Cuxe (pai de Ninrode), Mizraim (Egito), Pute e Canaã, com suas cidades e fronteiras.", ["Gn 10,6-20"], ["cam"], undefined, undefined, undefined, { subtitle: "resumo de Gênesis 10" }),
  p("povos-sem", "Povos de Sem", 1, "Sem", "Resumo de Gênesis 10: Elão, Assur, Arfaxade, Lude e Arã. A linha que segue é a de Arfaxade.", ["Gn 10,21-31"], ["sem"], undefined, undefined, undefined, { subtitle: "resumo de Gênesis 10" }),
  p("arfacade", "Arfaxade", 1, "Sem", "Filho de Sem nascido depois do dilúvio; pai de Salá no texto hebraico de Gênesis 11.", ["Gn 10,22-24", "Gn 11,10-13"], ["sem"]),
  p("caina-lxx", "Cainã", 1, "Sem", "Nome que a Septuaginta (LXX) e Lucas 3,36 colocam entre Arfaxade e Salá; o texto hebraico de Gênesis 11 vai direto de Arfaxade a Salá. Divergência antiga, mostrada tracejada.", ["Gn 11,12-13 (LXX)", "Lc 3,36"], ["arfacade"], undefined, undefined, "lucas", { badge: "LXX · Lc 3,36", dashed: true }),
  ...chain([["sala", "Salá"], ["heber", "Héber"], ["pelegue", "Pelegue"], ["re", "Reú"], ["serugue", "Serugue"], ["naor-tera", "Naor"]], 1, "Sem", "arfacade",
    "Nome na linha de Sem em Gênesis 11; em Pelegue, diz o texto, «se repartiu a terra».", ["Gn 11,12-25", "Lc 3,34-36"]),
  p("tera", "Terá", 1, "Origem", "Pai de Abrão, Naor e Harã; sai de Ur e morre em Harã.", ["Gn 11,26-32"], ["naor-tera"], "—"),
  /* Abraão — existente, época 2 */
  p("abraao", "Abraão (Abrão)", 2, "Promessa", "Chamado a sair da terra do pai; recebe a promessa de descendência e bênção para as famílias da terra.", ["Gn 12,1-4", "Gn 17,1-8"], ["tera"], "Sara; Hagar; Quetura"),
  p("sara", "Sara (Sarai)", 2, "Promessa", "Esposa de Abraão e mãe de Isaque; a promessa passa por ela.", ["Gn 17,15-19", "Gn 21,1-7"], undefined, "Abraão"),
  p("lo", "Ló", 2, "Família", "Sobrinho de Abrão; parte com ele e depois se separa para a campina do Jordão.", ["Gn 12,4-5", "Gn 13,5-13"], undefined, undefined, undefined, undefined, { subtitle: "sobrinho de Abrão" }),
  /* Isaque — época 3 */
  p("hagar", "Hagar", 3, "Ismael", "Serva egípcia de Sara e mãe de Ismael; Deus a ouve no deserto.", ["Gn 16,1-16", "Gn 21,8-21"], undefined, "Abraão", undefined, "hagar"),
  p("ismael", "Ismael", 3, "Ismael", "Filho de Abraão com Hagar; pai de doze príncipes segundo Gênesis 25.", ["Gn 16,15", "Gn 25,12-18"], ["abraao", "hagar"], "—", "Hagar"),
  p("isaque", "Isaque", 3, "Promessa", "Filho de Abraão e Sara; herda a promessa e casa com Rebeca.", ["Gn 21,1-7", "Gn 26,1-5"], ["abraao", "sara"], "Rebeca"),
  p("rebeca", "Rebeca", 3, "Promessa", "Esposa de Isaque e mãe de Esaú e Jacó.", ["Gn 24,67", "Gn 25,21-26"], undefined, "Isaque"),
  p("quetura", "Quetura", 3, "Quetura", "Esposa de Abraão depois da morte de Sara; mãe de seis filhos.", ["Gn 25,1-6"], undefined, "Abraão", undefined, "quetura"),
  p("filhos-quetura", "Filhos de Quetura", 3, "Quetura", "Zinrã, Jocsã, Medã, Midiã, Isbaque e Suá: outras casas ligadas a Abraão.", ["Gn 25,1-6"], ["abraao", "quetura"], undefined, "Quetura", undefined, { subtitle: "casa de Abraão" }),
  /* Jacó e Esaú — época 4 */
  p("esau", "Esaú (Edom)", 4, "Edom", "Filho mais velho de Isaque; pai dos edomitas.", ["Gn 25,24-26", "Gn 36,1-8"], ["isaque", "rebeca"], "Ada; Oolibama; Basemate"),
  p("jaco", "Jacó (Israel)", 4, "Israel", "Filho de Isaque; recebe o nome Israel e é pai das doze tribos.", ["Gn 25,24-26", "Gn 32,28", "Gn 35,23-26"], ["isaque", "rebeca"], "Lia; Raquel; Bila; Zilpa"),
  p("lia", "Lia", 4, "Israel", "Primeira esposa de Jacó; mãe de Rúben, Simeão, Levi, Judá, Issacar, Zebulom e Diná.", ["Gn 29,16-35", "Gn 30,17-21"], undefined, "Jacó", undefined, "lia"),
  p("bila", "Bila", 4, "Israel", "Serva de Raquel dada a Jacó; mãe de Dã e Naftali.", ["Gn 29,29", "Gn 30,3-8"], undefined, "Jacó", undefined, "bila"),
  p("zilpa", "Zilpa", 4, "Israel", "Serva de Lia dada a Jacó; mãe de Gade e Aser.", ["Gn 29,24", "Gn 30,9-13"], undefined, "Jacó", undefined, "zilpa"),
  p("raquel", "Raquel", 4, "Israel", "Esposa amada de Jacó; mãe de José e Benjamim, morre no parto de Benjamim.", ["Gn 29,18-30", "Gn 35,16-20"], undefined, "Jacó", undefined, "raquel"),
  p("ada", "Ada", 4, "Edom", "Esposa de Esaú, filha de Elom, o heteu; mãe de Elifaz.", ["Gn 36,2-4"], undefined, "Esaú", undefined, "ada"),
  p("basemate", "Basemate", 4, "Edom", "Esposa de Esaú, filha de Ismael; mãe de Reuel. As listas de Gn 26, 28 e 36 variam nos nomes das esposas de Esaú.", ["Gn 28,9", "Gn 36,3-4"], undefined, "Esaú", undefined, "basemate"),
  p("oolibama", "Oolibama", 4, "Edom", "Esposa de Esaú, filha de Aná; mãe de Jeús, Jalão e Coré.", ["Gn 36,2-5"], undefined, "Esaú", undefined, "oolibama"),
  /* Filhos — época 5 */
  ...([
    ["ruben", "Rúben", "Lia"], ["simeao", "Simeão", "Lia"], ["levi", "Levi", "Lia"], ["juda", "Judá", "Lia"], ["issacar", "Issacar", "Lia"], ["zebulom", "Zebulom", "Lia"], ["dina", "Diná", "Lia"],
    ["da", "Dã", "Bila"], ["naftali", "Naftali", "Bila"], ["gade", "Gade", "Zilpa"], ["aser", "Aser", "Zilpa"], ["jose", "José", "Raquel"], ["benjamim", "Benjamim", "Raquel"],
  ] as [string, string, string][]).map(([id, name, mother]) => p(id, name, 5, "Israel", `Filho${name === "Diná" ? "a" : ""} de Jacó com ${mother}.`, ["Gn 29,31-35,18", "Gn 35,23-26"], ["jaco", mother.toLocaleLowerCase("pt-BR")], undefined, mother, mother.toLocaleLowerCase("pt-BR"))),
  p("efraim", "Efraim", 5, "Israel", "Filho de José com Asenate, abençoado por Jacó como tribo.", ["Gn 41,45-52", "Gn 48,8-20"], ["jose"], undefined, "Asenate", "raquel"),
  p("manasses", "Manassés", 5, "Israel", "Filho de José com Asenate, abençoado por Jacó como tribo.", ["Gn 41,45-51", "Gn 48,8-20"], ["jose"], undefined, "Asenate", "raquel"),
  ...([
    ["elifaz", "Elifaz", "Ada"], ["reuel", "Reuel", "Basemate"], ["jeus", "Jeús", "Oolibama"], ["jala", "Jalão", "Oolibama"], ["core", "Coré", "Oolibama"],
  ] as [string, string, string][]).map(([id, name, mother]) => p(id, name, 5, "Edom", `Filho de Esaú com ${mother}; casa de Edom.`, ["Gn 36,9-14"], ["esau", mother.toLocaleLowerCase("pt-BR")], undefined, mother, mother.toLocaleLowerCase("pt-BR"))),
  /* Judá a Davi — época 6 */
  p("tamar", "Tamar", 6, "Judá", "Nora de Judá; mãe de Perez e Zera. É a primeira das mulheres nomeadas na genealogia de Mateus.", ["Gn 38", "Mt 1,3"], undefined, "Judá", undefined, "tamar"),
  p("zera", "Zera", 6, "Judá", "Gêmeo de Perez, filho de Judá e Tamar; a linha de Mateus segue por Perez.", ["Gn 38,27-30", "Mt 1,3"], ["juda", "tamar"], undefined, "Tamar"),
  p("perez", "Perez", 6, "Judá", "Filho de Judá e Tamar; dele descem as casas de Judá até Davi.", ["Gn 38,29", "Rt 4,18-22", "Mt 1,3"], ["juda", "tamar"], undefined, "Tamar"),
  p("esrom", "Esrom", 6, "Judá", "Filho de Perez; pai de Rão em Rute e Mateus. Lucas 3,33 traz Admim e Arni entre Esrom e Aminadabe — as listas não coincidem nome a nome.", ["Rt 4,18-19", "Mt 1,3", "Lc 3,33"], ["perez"]),
  p("rao", "Rão", 6, "Judá", "Filho de Esrom (Mateus ARA o chama Arão); pai de Aminadabe.", ["Rt 4,19", "1Cr 2,9-10", "Mt 1,3-4"], ["esrom"]),
  p("aminadabe", "Aminadabe", 6, "Judá", "Pai de Naassom e de Eliseba, esposa de Arão.", ["Êx 6,23", "Rt 4,19-20"], ["rao"]),
  p("naassom", "Naassom", 6, "Judá", "Príncipe de Judá no deserto; pai de Salmom.", ["Nm 1,7", "Rt 4,20"], ["aminadabe"]),
  p("salmom", "Salmom", 6, "Judá", "Pai de Boaz. Mateus diz que foi «de Raabe»; Lucas 3,32 o chama Salá. O Antigo Testamento não nomeia a esposa dele.", ["Rt 4,20-21", "Mt 1,5", "Lc 3,32"], ["naassom"], "Raabe"),
  p("raabe", "Raabe", 6, "Judá", "De Jericó, acolhe os espias e entra na genealogia de Jesus em Mateus como mãe de Boaz.", ["Js 2", "Mt 1,5"], undefined, "Salmom", undefined, "raabe"),
  p("boaz", "Boaz", 6, "Judá", "Resgatador de Rute em Belém; pai de Obede.", ["Rt 2-4", "Mt 1,5"], ["salmom", "raabe"], "Rute", "Raabe"),
  p("rute", "Rute", 6, "Judá", "Moabita que se apega a Noemi e ao Deus de Israel; mãe de Obede, avó de Jessé.", ["Rt 1,16-17", "Rt 4,13-17", "Mt 1,5"], undefined, "Boaz", undefined, "rute"),
  p("obede", "Obede", 6, "Judá", "Filho de Boaz e Rute; pai de Jessé.", ["Rt 4,17-22"], ["boaz", "rute"], undefined, "Rute"),
  p("jesse", "Jessé", 6, "Judá", "De Belém, pai de Davi, o mais novo dos seus filhos.", ["1Sm 16,1-13", "Rt 4,22"], ["obede"]),
  p("davi", "Davi", 6, "Casa de Davi", "Rei de Israel; Mateus o chama «rei Davi» e Lucas volta a ele por Natã, outro filho. Salomão e Natã são filhos de Bate-Seba.", ["1Sm 16-17", "2Sm 7", "Mt 1,6", "Lc 3,31"], ["jesse"], "Bate-Seba e outras"),
  p("bate-seba", "Bate-Seba", 6, "Casa de Davi", "Mãe de Salomão e Natã; Mateus a nomeia como «a que fora mulher de Urias», sem esconder o caminho.", ["2Sm 11-12", "1Cr 3,5", "Mt 1,6"], undefined, "Davi", undefined, "bate-seba"),
  p("coate", "Coate", 6, "Levi", "Filho de Levi; dele vêm Anrão e a casa sacerdotal.", ["Êx 6,16-18"], ["levi"]),
  p("anrao", "Anrão", 6, "Levi", "Filho de Coate; marido de Joquebede, pai de Moisés, Arão e Miriã.", ["Êx 6,18-20"], ["coate"], "Joquebede"),
  p("joquebede", "Joquebede", 6, "Levi", "Mãe de Moisés, Arão e Miriã; esconde o bebê no Nilo.", ["Êx 2,1-10", "Êx 6,20"], undefined, "Anrão", undefined, "joquebede"),
  p("moises", "Moisés", 6, "Levi", "Libertador e legislador; não é antepassado de Jesus, mas a casa de Levi anda ao lado da de Judá na história.", ["Êx 2-4", "Êx 6,20"], ["anrao", "joquebede"], undefined, "Joquebede"),
  p("arao", "Arão", 6, "Levi", "Irmão de Moisés, primeiro sumo sacerdote; casa com Eliseba, filha de Aminadabe — Judá e Levi se cruzam aqui.", ["Êx 4,14-16", "Êx 6,23"], ["anrao", "joquebede"], "Eliseba", "Joquebede"),
  p("miria", "Miriã", 6, "Levi", "Profetisa, irmã de Moisés e Arão; canta depois da travessia do mar.", ["Êx 15,20-21", "Êx 6,20"], ["anrao", "joquebede"], undefined, "Joquebede"),
  /* Davi ao exílio — época 7 */
  p("salomao", "Salomão", 7, "Reis de Judá", "Filho de Davi e Bate-Seba; rei sábio, constrói o templo. É por ele que Mateus segue; Lucas segue por Natã.", ["1Rs 1-11", "Mt 1,6-7"], ["davi", "bate-seba"], undefined, "Bate-Seba"),
  ...chain([["roboao", "Roboão"], ["abias", "Abias"], ["asa", "Asa"], ["josafa", "Josafá"], ["jorao", "Jorão"]], 7, "Reis de Judá", "salomao",
    "Rei de Judá na linha de Mateus 1 e 1 Crônicas 3.", ["Mt 1,7-8", "1Cr 3,10-12"]),
  p("acazias", "Acazias", 7, "Reis de Judá", "Rei de Judá, filho de Jorão e Atalia. Mateus o omite entre Jorão e Uzias para fechar catorze gerações; aqui ele aparece tracejado.", ["2Rs 8,24-27", "1Cr 3,11"], ["jorao"], undefined, undefined, undefined, { badge: "omitido em Mt 1", dashed: true }),
  p("joas", "Joás", 7, "Reis de Judá", "Escondido de Atalia e coroado criança. Também omitido por Mateus entre Jorão e Uzias.", ["2Rs 11-12", "1Cr 3,11"], ["acazias"], undefined, undefined, undefined, { badge: "omitido em Mt 1", dashed: true }),
  p("amazias", "Amazias", 7, "Reis de Judá", "Filho de Joás, pai de Uzias. Terceiro rei omitido por Mateus nesse trecho.", ["2Rs 14,1-22", "1Cr 3,12"], ["joas"], undefined, undefined, undefined, { badge: "omitido em Mt 1", dashed: true }),
  ...chain([["uzias", "Uzias"], ["jotao", "Jotão"], ["acaz", "Acaz"], ["ezequias", "Ezequias"], ["manasses-rei", "Manassés"], ["amom", "Amom"], ["josias", "Josias"]], 7, "Reis de Judá", "amazias",
    "Rei de Judá na linha de Mateus 1 e 1 Crônicas 3.", ["Mt 1,8-11", "1Cr 3,12-15"]),
  p("jeoaquim", "Jeoaquim", 7, "Reis de Judá", "Filho de Josias e pai de Jeconias. Mateus passa de Josias direto a Jeconias, omitindo Jeoaquim.", ["2Rs 23,34-24,6", "1Cr 3,15-16"], ["josias"], undefined, undefined, undefined, { badge: "omitido em Mt 1", dashed: true }),
  p("jeconias", "Jeconias", 7, "Reis de Judá", "Levado ao exílio na Babilônia. Jeremias anuncia que nenhum descendente seu se sentaria no trono de Davi — tensão que a linha de Mateus carrega e a de Lucas contorna por Natã.", ["2Rs 24,8-17", "Jr 22,24-30", "Mt 1,11-12"], ["jeoaquim"]),
  p("reis-israel", "Reis de Israel (norte)", 7, "Família", "Resumo: depois de Salomão o reino se divide; os reis do norte, de Jeroboão a Oseias, não entram na linha de Mateus nem na de Lucas, e o reino cai em 722 a.C.", ["1Rs 12", "2Rs 17"], ["salomao"]),
  /* Exílio a Jesus — época 8: Mateus e Lucas lado a lado */
  p("salatiel-mt", "Salatiel", 8, "Mateus", "Mateus o faz filho de Jeconias; Lucas o faz filho de Neri, e 1 Crônicas 3 o lista entre os filhos de Jeconias, com Zorobabel filho de Pedaías. Mesmo nome, pais diferentes nas listas.", ["Mt 1,12", "Lc 3,27", "1Cr 3,17-19"], ["jeconias"]),
  p("zorobabel-mt", "Zorobabel", 8, "Mateus", "Líder do retorno do exílio e da reconstrução do templo. Depois dele, Mateus segue por Abiúde e Lucas por Resa.", ["Ed 3,1-13", "Ag 1-2", "Mt 1,12-13", "Lc 3,27"], ["salatiel-mt"]),
  ...chain([["abiude", "Abiúde"], ["eliaquim-mt", "Eliaquim"], ["azor", "Azor"], ["sadoque", "Sadoque"], ["aquim", "Aquim"], ["eliude", "Eliúde"], ["eleazar", "Eleazar"], ["mata", "Matã"]], 8, "Mateus", "zorobabel-mt",
    "Nome na lista de Mateus depois do exílio, sem narrativa própria no texto.", ["Mt 1,13-15"]),
  p("jaco-pai-jose", "Jacó", 8, "Mateus", "Pai de José segundo Mateus 1,16. Lucas 3,23 chama José de filho de Eli — as duas listas não coincidem aqui.", ["Mt 1,15-16", "Lc 3,23"], ["mata"]),
  p("nata", "Natã", 8, "Lucas", "Filho de Davi e Bate-Seba; é por ele, e não por Salomão, que Lucas 3 desce até Jesus.", ["2Sm 5,14", "1Cr 3,5", "Lc 3,31"], ["davi", "bate-seba"], undefined, "Bate-Seba", "lucas", { badge: "linha de Lucas" }),
  ...chain([["matata", "Matatá"], ["mena", "Mená"], ["melea", "Meleá"], ["eliaquim-lc", "Eliaquim"], ["jona", "Jonã"], ["jose-lc1", "José"], ["juda-lc", "Judá"], ["simeao-lc", "Simeão"], ["levi-lc1", "Levi"], ["matate-lc1", "Matate"], ["jorim", "Jorim"], ["eliezer", "Eliézer"], ["josue-lc", "Josué"], ["er-lc", "Er"], ["elmada", "Elmadã"], ["cosa", "Cosã"], ["adi", "Adi"], ["melqui-lc1", "Melqui"], ["neri", "Neri"]], 8, "Lucas", "nata",
    "Nome na lista de Lucas 3, sem narrativa própria no texto.", ["Lc 3,28-31"]),
  p("salatiel-lc", "Salatiel", 8, "Lucas", "Lucas o faz filho de Neri; Mateus, filho de Jeconias. O nome reaparece nas duas listas com pai diferente.", ["Lc 3,27", "Mt 1,12"], ["neri"]),
  p("zorobabel-lc", "Zorobabel", 8, "Lucas", "O mesmo líder do retorno; depois dele Lucas segue por Resa, e Mateus por Abiúde.", ["Lc 3,27", "Mt 1,13"], ["salatiel-lc"]),
  ...chain([["resa", "Resa"], ["joana-lc", "Joanã"], ["joda", "Jodá"], ["joseque", "Joseque"], ["semei", "Semei"], ["matatias-lc1", "Matatias"], ["maate", "Maate"], ["nagai", "Nagai"], ["esli", "Esli"], ["naum", "Naum"], ["amos", "Amós"], ["matatias-lc2", "Matatias"], ["jose-lc2", "José"], ["janai", "Janai"], ["melqui-lc2", "Melqui"], ["levi-lc2", "Levi"], ["matate-lc2", "Matate"]], 8, "Lucas", "zorobabel-lc",
    "Nome na lista de Lucas 3, sem narrativa própria no texto.", ["Lc 3,23-27"]),
  p("eli-lc", "Eli", 8, "Lucas", "Pai de José segundo Lucas 3,23; Mateus diz que o pai de José é Jacó. Explicações tradicionais — linha de Maria, levirato — são leituras posteriores: o texto de Lucas não nomeia Maria na lista.", ["Lc 3,23", "Mt 1,16"], ["matate-lc2"], undefined, undefined, undefined, { badge: "pai de José em Lc" }),
  p("jose-nt", "José", 8, "Jesus", "Marido de Maria e pai legal de Jesus: Mateus o liga a Jacó, Lucas a Eli (linha tracejada). Lucas ressalva: Jesus era «como se cuidava» filho de José.", ["Mt 1,16-25", "Lc 2,1-7", "Lc 3,23"], ["jaco-pai-jose"], "Maria", undefined, "jesus", { badge: "marido de Maria" }),
  p("maria", "Maria", 8, "Jesus", "Mãe de Jesus; Mateus quebra o padrão da lista: José é «marido de Maria, da qual nasceu Jesus».", ["Mt 1,16-25", "Lc 1,26-38", "Lc 2,1-20"], undefined, "José", undefined, "maria", { badge: "mãe de Jesus" }),
  p("jesus", "Jesus", 8, "Jesus", "Filho de Maria, chamado Cristo: «filho de Davi, filho de Abraão» em Mateus; em Lucas, a lista sobe até «Adão, filho de Deus». As duas genealogias chegam nele por caminhos diferentes.", ["Mt 1,1-17", "Lc 3,23-38"], ["maria"], undefined, "Maria", "jesus", { badge: "o Cristo" }),
];
/* Subtítulo do nó sem repetir palavra: ramo que já está no nome, ou que é o
   próprio cônjuge/mãe (Tamar: ramo Judá, cônjuge Judá), não entra duas vezes. */
export function genealogySubtitle(person: GenealogyPerson): string {
  if (person.badge) return person.badge;
  if (person.subtitle) return person.subtitle;
  const spouse = person.spouse && person.spouse !== "—" && person.spouse !== "esposa não nomeada"
    ? person.spouse.split(";")[0].trim() : undefined;
  const relationName = person.mother ?? spouse;
  const relation = person.mother ? `mãe ${person.mother}` : spouse ? `com ${spouse}` : undefined;
  const branchRedundant = person.branch === person.name || person.name.includes(person.branch)
    || (relationName !== undefined && person.branch.split(" ").includes(relationName));
  if (relation && branchRedundant) return person.name.includes(relationName!) ? GENEALOGY_ERAS[person.era].label : relation;
  if (relation) return `${person.branch} · ${relation}`;
  return branchRedundant ? GENEALOGY_ERAS[person.era].label : person.branch;
}
export function peopleUntilEra(era: number) { return GENEALOGY_PEOPLE.filter((person) => person.era <= era); }

/* Ficha da pessoa ligada ao resto do Bereia: passagens onde ela aparece,
   estudos publicados dessas passagens (ou que a nomeiam), mapa da época
   no atlas e período/busca na linha do tempo. */
export type GenealogyStudy = {
  id: number; title: string; passage_label?: string | null; subtitle?: string | null;
  summary?: string | null; audience_age_group?: string | null;
};
const normalizeText = (value: string) =>
  value.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLocaleLowerCase("pt-BR");
export function genealogyPersonName(person: GenealogyPerson): string {
  return person.name.replace(/\s*\([^)]*\)\s*/g, "").trim();
}
function personNameTerms(person: GenealogyPerson): string[] {
  const terms = new Set<string>();
  const main = genealogyPersonName(person);
  // Resumo de várias casas não é pessoa: não casa estudo pelo nome do resumo.
  if (!/^(descendentes|outros|povos|filhos|reis)\b/i.test(main)) terms.add(main);
  const alternate = person.name.match(/\(([^)]+)\)/)?.[1];
  // Abrão/Sarai são o mesmo nome antigo; Israel/Edom são povo, não apelido.
  if (alternate && !/^(israel|edom)$/i.test(alternate)) terms.add(alternate);
  // Nome curto demais casa com palavra comum («sem», «ló»): só pela passagem.
  return [...terms].filter((term) => term.length > 3);
}
const BOOK_BY_ABBREV: Record<string, string> = {
  gn: "genesis", ex: "exodo", lv: "levitico", nm: "numeros", dt: "deuteronomio",
  js: "josue", jz: "juizes", rt: "rute", "1sm": "1 samuel", "2sm": "2 samuel",
  "1rs": "1 reis", "2rs": "2 reis", "1cr": "1 cronicas", "2cr": "2 cronicas",
  ed: "esdras", ne: "neemias", ag: "ageu", jr: "jeremias", mt: "mateus",
  lc: "lucas", hb: "hebreus",
};
type PassageRange = { book: string; from: number; to: number };
function referenceRange(reference: string): PassageRange | null {
  const match = reference.trim().match(/^([1-3]?\s?[A-Za-zÀ-ÿ]{1,3})\s+(\d+)(?:,(\d+))?(?:\s*[-–]\s*(?:(\d+),)?(\d+))?/);
  if (!match) return null;
  const book = BOOK_BY_ABBREV[normalizeText(match[1].replace(/\s/g, ""))];
  if (!book) return null;
  const from = Number(match[2]);
  // «Gn 29,31-35,18» atravessa capítulos; «Gn 12,1-4» é versículo no mesmo;
  // «Rt 2-4» é intervalo de capítulos.
  const to = match[4] ? Number(match[4]) : match[3] ? from : match[5] ? Number(match[5]) : from;
  return { book, from, to: Math.max(from, to) };
}
function passageLabelRange(label: string): PassageRange | null {
  const match = label.trim().match(/^(.+?)\s+(\d+)(?:\s*[-–]\s*(\d+))?(?:,.*)?$/);
  if (!match) return null;
  const from = Number(match[2]);
  return { book: normalizeText(match[1]), from, to: match[3] ? Math.max(from, Number(match[3])) : from };
}
/** Estudos publicados da passagem da pessoa, ou que a nomeiam no mesmo livro. */
export function studiesForGenealogyPerson(person: GenealogyPerson, studies: GenealogyStudy[], limit = 12): GenealogyStudy[] {
  const ranges = person.references.map(referenceRange).filter((range): range is PassageRange => Boolean(range));
  const books = new Set(ranges.map((range) => range.book));
  const terms = personNameTerms(person).map((term) => new RegExp(`\\b${normalizeText(term).replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}\\b`));
  return studies
    .map((study, index) => {
      const range = study.passage_label ? passageLabelRange(study.passage_label) : null;
      const passageHit = Boolean(range && ranges.some((ref) => ref.book === range.book && range.from <= ref.to && ref.from <= range.to));
      // Nome só conta no mesmo livro das referências: o José de Gênesis não
      // puxa estudo do José de Mateus, nem o contrário.
      const nameHit = Boolean(range && books.has(range.book)
        && terms.some((term) => term.test(normalizeText(`${study.title} ${study.subtitle ?? ""} ${study.summary ?? ""}`))));
      return { study, index, score: (passageHit ? 2 : 0) + (nameHit ? 1 : 0) };
    })
    .filter((entry) => entry.score > 0)
    .sort((a, b) => b.score - a.score || a.index - b.index)
    .slice(0, limit)
    .map((entry) => entry.study);
}

export type GenealogyPersonLinks = {
  atlasEra: string | null; atlasLabel: string | null;
  timelinePeriod: string; timelineLabel: string; query: string;
};
const ATLAS_ERA_LABELS: Record<string, string> = {
  patriarcas: "Patriarcas", "exodo-conquista": "Êxodo, deserto e conquista",
  juizes: "Juízes e tribos", "monarquia-unida": "Monarquia unida (Saul, Davi e Salomão)",
  "reinos-divididos": "Reinos divididos: Israel e Judá", exilio: "Queda de Judá e exílio babilônico",
  persa: "Período persa e retorno", helenistico: "Período helenístico e hasmoneus",
  "romano-nt": "Judeia romana e Novo Testamento",
};
const TIMELINE_PERIOD_LABELS: Record<string, string> = {
  origens: "Mundo primevo e genealogias", patriarcas: "Patriarcas",
  exodo: "Êxodo, deserto e conquista", juizes: "Juízes e monarquia unida",
  reinos: "Reinos divididos e exílio", persa: "Período persa e retorno",
  helenistico: "Período helenístico", romano: "Judeia romana e Novo Testamento",
};
/* [época do atlas, período da linha do tempo] por época da árvore; mundo
   primevo não tem mapa próprio: lugar sem identificação segura não ganha pino. */
const ERA_LINKS: [string | null, string][] = [
  [null, "origens"], [null, "origens"], ["patriarcas", "patriarcas"],
  ["patriarcas", "patriarcas"], ["patriarcas", "patriarcas"], ["patriarcas", "patriarcas"],
  ["juizes", "juizes"], ["reinos-divididos", "reinos"], ["helenistico", "helenistico"],
];
const PERSON_LINKS: Record<string, [string, string]> = {
  tera: ["patriarcas", "patriarcas"], tamar: ["patriarcas", "patriarcas"],
  zera: ["patriarcas", "patriarcas"], perez: ["patriarcas", "patriarcas"],
  esrom: ["patriarcas", "patriarcas"], rao: ["patriarcas", "patriarcas"],
  aminadabe: ["exodo-conquista", "exodo"], naassom: ["exodo-conquista", "exodo"],
  salmom: ["exodo-conquista", "exodo"], raabe: ["exodo-conquista", "exodo"],
  coate: ["exodo-conquista", "exodo"], anrao: ["exodo-conquista", "exodo"],
  joquebede: ["exodo-conquista", "exodo"], moises: ["exodo-conquista", "exodo"],
  arao: ["exodo-conquista", "exodo"], miria: ["exodo-conquista", "exodo"],
  davi: ["monarquia-unida", "juizes"], "bate-seba": ["monarquia-unida", "juizes"],
  salomao: ["monarquia-unida", "juizes"], nata: ["monarquia-unida", "juizes"],
  jeoaquim: ["exilio", "reinos"], jeconias: ["exilio", "reinos"],
  "salatiel-mt": ["persa", "persa"], "zorobabel-mt": ["persa", "persa"],
  "salatiel-lc": ["persa", "persa"], "zorobabel-lc": ["persa", "persa"],
  "jose-nt": ["romano-nt", "romano"], maria: ["romano-nt", "romano"],
  jesus: ["romano-nt", "romano"],
};
export function genealogyPersonLinks(person: GenealogyPerson): GenealogyPersonLinks {
  const [atlasEra, timelinePeriod] = PERSON_LINKS[person.id] ?? ERA_LINKS[person.era] ?? [null, "origens"];
  return {
    atlasEra, atlasLabel: atlasEra ? ATLAS_ERA_LABELS[atlasEra] ?? atlasEra : null,
    timelinePeriod, timelineLabel: TIMELINE_PERIOD_LABELS[timelinePeriod] ?? timelinePeriod,
    query: genealogyPersonName(person),
  };
}
/* Foco da árvore a partir de um estudo ou de ?pessoa=. O link do estudo
   precisa dizer a pessoa: sem parâmetro a árvore abre em Jesus, que é o
   fim dela, e um estudo de Abraão parecia não fixar em ninguém. Personagens
   e título mandam mais que o resumo, onde um antepassado citado de passagem
   (Abraão num estudo de Isaque, Davi num estudo de Jesus) roubava o foco. */
const GENEALOGY_ALIASES: Record<string, string[]> = {
  abraao: ["abraao", "abraão", "abraham"],
  sara: ["sara", "sarai"],
  hagar: ["hagar", "agar"],
  jaco: ["jaco", "jacó", "israel"],
  esau: ["esau", "esaú", "edom"],
  jose: ["jose", "josé"],
  "jose-nt": ["jose", "josé"],
  juda: ["juda", "judá"],
  moises: ["moises", "moisés"],
  arao: ["arao", "arão"],
  miria: ["miria", "miriã"],
  davi: ["davi"],
  salomao: ["salomao", "salomão"],
  "bate-seba": ["bate-seba", "bateseba"],
  noe: ["noe", "noé"],
  adao: ["adao", "adão"],
  eva: ["eva"],
  maria: ["maria"],
  jesus: ["jesus"],
};
function genealogyTerms(person: GenealogyPerson): string[] {
  const terms = new Set<string>([person.id, genealogyPersonName(person), ...(GENEALOGY_ALIASES[person.id] ?? [])]);
  const alternate = person.name.match(/\(([^)]+)\)/)?.[1];
  if (alternate) terms.add(alternate);
  return [...terms].map(normalizeText).filter(Boolean);
}
export function resolveGenealogyPerson(value: string | null | undefined): GenealogyPerson | null {
  if (!value) return null;
  const wanted = normalizeText(value.trim()).replace(/_/g, "-");
  return GENEALOGY_PEOPLE.find((person) => genealogyTerms(person).includes(wanted)) ?? null;
}
export function genealogySearchMatches(query: string): GenealogyPerson[] {
  const wanted = normalizeText(query.trim());
  if (!wanted) return [];
  return GENEALOGY_PEOPLE
    .filter((person) => genealogyTerms(person).some((term) => term.includes(wanted)))
    .slice(0, 24);
}
export type GenealogyStudyFocusInput = {
  passageLabel?: string | null; title?: string | null; summary?: string | null;
  characters?: (string | { name?: string | null })[] | null;
};
function hasGenealogyTerm(text: string, term: string): boolean {
  const escaped = term.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  return new RegExp(`(^|[^a-z0-9])${escaped}([^a-z0-9]|$)`).test(text);
}
export function genealogyPersonForStudy(input: string | GenealogyStudyFocusInput): string | null {
  const study: GenealogyStudyFocusInput = typeof input === "string" ? { summary: input } : input;
  const passage = normalizeText(study.passageLabel ?? "");
  const title = normalizeText(study.title ?? "");
  const summary = normalizeText(study.summary ?? "");
  const characters = (study.characters ?? [])
    .map((character) => normalizeText(typeof character === "string" ? character : character?.name ?? ""))
    .filter(Boolean);

  // Passagens em que a família em foco é conhecida, mesmo quando o título
  // nomeia outra pessoa da casa (Gênesis 16 é de Agar, na casa de Abraão).
  const passageFocus: [RegExp, string][] = [
    [/^genesis (12|13|14|15|16|17|18|19|20)\b/, "abraao"],
    [/^genesis 21\b/, "ismael"], [/^genesis 22\b/, "isaque"],
    [/^genesis 23\b/, "sara"], [/^genesis 24\b/, "rebeca"],
    [/^genesis (26|27|28|29|30|31|32|33|35)\b/, "jaco"],
    [/^genesis 34\b/, "dina"], [/^genesis 36\b/, "esau"],
    [/^genesis 38\b/, "juda"], [/^genesis (37|39|40|41|42|43|44|45|46|47|48|49|50)\b/, "jose"],
    [/^genesis (6|7|8|9)\b/, "noe"], [/^genesis (1|2|3|4|5)\b/, "adao"],
    [/^(exodo|levitico|numeros|deuteronomio)\b/, "moises"],
    [/^rute\b/, "rute"], [/^mateus 1\b/, "jesus"], [/^lucas 3\b/, "jesus"],
    [/^lucas 1\b/, "maria"], [/^(mateus|marcos|lucas|joao)\b/, "jesus"],
  ];
  for (const [pattern, id] of passageFocus) if (pattern.test(passage)) return id;

  const scores = new Map<string, number>();
  const add = (id: string, points: number) => scores.set(id, (scores.get(id) ?? 0) + points);
  for (const person of GENEALOGY_PEOPLE) {
    const terms = genealogyTerms(person).filter((term) => term.length > 2);
    characters.forEach((character, index) => {
      if (terms.includes(character)) add(person.id, Math.max(30, 70 - index * 8));
    });
    if (terms.some((term) => hasGenealogyTerm(title, term))) add(person.id, 45);
    if (terms.some((term) => hasGenealogyTerm(summary, term))) add(person.id, 8);
  }
  // José/Judá/Levi existem dos dois lados da árvore: o livro decide.
  const newTestament = /^(mateus|marcos|lucas|joao|atos)\b/.test(passage);
  if (!newTestament) { scores.delete("jose-nt"); scores.delete("juda-lc"); scores.delete("levi-lc1"); scores.delete("levi-lc2"); }
  if (newTestament) { scores.delete("jose"); scores.delete("juda"); scores.delete("levi"); }
  return [...scores.entries()].sort((a, b) => b[1] - a[1])[0]?.[0] ?? null;
}
