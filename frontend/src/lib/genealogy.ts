export type GenealogyEra = { id: string; label: string; range: string; summary: string };
export type GenealogyPerson = {
  id: string; name: string; era: number; branch: string; parents?: string[];
  spouse?: string; note: string; references: string[];
};
export const GENEALOGY_ERAS: GenealogyEra[] = [
  { id: "abraao", label: "Abraão", range: "Gênesis 11–25", summary: "A promessa começa numa família: Abrão, Sarai e Ló partem de Harã." },
  { id: "isaque", label: "Isaque", range: "Gênesis 21–28", summary: "A promessa passa ao filho de Sara e se abre também para Ismael e os filhos de Quetura." },
  { id: "jaco-esau", label: "Jacó e Esaú", range: "Gênesis 25–36", summary: "Dois irmãos, dois povos: Israel e Edom nascem da mesma casa." },
  { id: "filhos", label: "Filhos de Jacó e Esaú", range: "Gênesis 29–36; 46", summary: "As doze tribos e as casas de Edom aparecem com mães, nomes e referências." },
];
const p = (id:string,name:string,era:number,branch:string,note:string,references:string[],parents?:string[],spouse?:string):GenealogyPerson=>({id,name,era,branch,note,references,parents,spouse});
export const GENEALOGY_PEOPLE: GenealogyPerson[] = [
  p("tera","Terá",0,"Origem","Pai de Abrão, Naor e Harã; sai de Ur e morre em Harã.",["Gn 11,26-32"],undefined,"—"),
  p("abraao","Abraão (Abrão)",0,"Promessa","Chamado a sair da terra do pai; recebe a promessa de descendência e bênção para as famílias da terra.",["Gn 12,1-4","Gn 17,1-8"],["tera"],"Sara; Hagar; Quetura"),
  p("sara","Sara (Sarai)",0,"Promessa","Esposa de Abraão e mãe de Isaque; a promessa passa por ela.",["Gn 17,15-19","Gn 21,1-7"],undefined,"Abraão"),
  p("lo","Ló",0,"Família","Sobrinho de Abrão; parte com ele e depois se separa para a campina do Jordão.",["Gn 12,4-5","Gn 13,5-13"]),
  p("ismael","Ismael",1,"Ismael","Filho de Abraão com Hagar; pai de doze príncipes segundo Gênesis 25.",["Gn 16,15","Gn 25,12-18"],["abraao"],"—"),
  p("isaque","Isaque",1,"Promessa","Filho de Abraão e Sara; herda a promessa e casa com Rebeca.",["Gn 21,1-7","Gn 26,1-5"],["abraao","sara"],"Rebeca"),
  p("rebeca","Rebeca",1,"Promessa","Esposa de Isaque e mãe de Esaú e Jacó.",["Gn 24,67","Gn 25,21-26"],undefined,"Isaque"),
  p("filhos-quetura","Filhos de Quetura",1,"Quetura","Zinrã, Jocsã, Medã, Midiã, Isbaque e Suá: outras casas ligadas a Abraão.",["Gn 25,1-6"],["abraao"]),
  p("esau","Esaú (Edom)",2,"Edom","Filho mais velho de Isaque; pai dos edomitas.",["Gn 25,24-26","Gn 36,1-8"],["isaque","rebeca"],"Ada; Oolibama; Basemate"),
  p("jaco","Jacó (Israel)",2,"Israel","Filho de Isaque; recebe o nome Israel e é pai das doze tribos.",["Gn 25,24-26","Gn 32,28","Gn 35,23-26"],["isaque","rebeca"],"Lia; Raquel; Bila; Zilpa"),
  // filhos de Jacó por mãe
  ...[
    ["ruben","Rúben","Lia"],["simeao","Simeão","Lia"],["levi","Levi","Lia"],["juda","Judá","Lia"],["issacar","Issacar","Lia"],["zebulom","Zebulom","Lia"],["dina","Diná","Lia"],
    ["da","Dã","Bila"],["naftali","Naftali","Bila"],["gade","Gade","Zilpa"],["aser","Aser","Zilpa"],["jose","José","Raquel"],["benjamim","Benjamim","Raquel"],
  ].map(([id,name,mother])=>p(id,name,3,"Israel",`Filho${name==="Diná"?"a":""} de Jacó com ${mother}.`,["Gn 29,31-35,18","Gn 35,23-26"],["jaco"])),
  p("efraim","Efraim",3,"Israel","Filho de José, abençoado por Jacó como tribo.",["Gn 41,52","Gn 48,8-20"],["jose"]),
  p("manasses","Manassés",3,"Israel","Filho de José, abençoado por Jacó como tribo.",["Gn 41,51","Gn 48,8-20"],["jose"]),
  ...[
    ["elifaz","Elifaz","Ada"],["reuel","Reuel","Basemate"],["jeus","Jeús","Oolibama"],["jala","Jalão","Oolibama"],["core","Coré","Oolibama"],
  ].map(([id,name,mother])=>p(id,name,3,"Edom",`Filho de Esaú com ${mother}; casa de Edom.`,["Gn 36,9-14"],["esau"])),
];
export function peopleUntilEra(era:number){return GENEALOGY_PEOPLE.filter(person=>person.era<=era)}
export function genealogyPersonForStudy(text:string){
  const normalized=text.toLocaleLowerCase("pt-BR");
  const aliases:[string,string[]][]=[["abraao",["abrão","abraão","genesis 12","gênesis 12"]],["isaque",["isaque"]],["jaco",["jacó","jaco"]],["esau",["esaú","esau"]],["jose",["josé","jose"]]];
  return aliases.find(([,terms])=>terms.some(term=>normalized.includes(term)))?.[0] ?? null;
}
