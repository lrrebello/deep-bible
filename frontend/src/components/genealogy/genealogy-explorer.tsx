"use client";
import { useEffect, useMemo, useState } from "react";
import { GENEALOGY_ERAS, GENEALOGY_PEOPLE, peopleUntilEra } from "@/lib/genealogy";

export function GenealogyExplorer(){
  const [era,setEra]=useState(3);
  const [selectedId,setSelectedId]=useState("jaco");
  const [query,setQuery]=useState("");
  useEffect(()=>{
    const person=new URLSearchParams(window.location.search).get("pessoa");
    const found=GENEALOGY_PEOPLE.find(item=>item.id===person);
    if(found){setSelectedId(found.id);setEra(Math.max(era,found.era));}
    // eslint-disable-next-line react-hooks/exhaustive-deps
  },[]);
  const visible=useMemo(()=>peopleUntilEra(era).filter(person=>!query || person.name.toLocaleLowerCase("pt-BR").includes(query.toLocaleLowerCase("pt-BR"))),[era,query]);
  const selected=GENEALOGY_PEOPLE.find(person=>person.id===selectedId) ?? visible[0];
  const branches=[...new Set(visible.map(person=>person.branch))];
  return <section className="genealogy-shell">
    <div className="eyebrow">REFERÊNCIAS · FAMÍLIAS DA BÍBLIA</div>
    <h1>Árvore genealógica</h1>
    <p className="genealogy-lead">A árvore avança junto com a história: escolha até que época quer ver, como na linha do tempo. Começamos pelos patriarcas; novas épocas entram em lotes curados, com referências, sem inventar parentesco.</p>
    <div className="genealogy-era-tabs" role="tablist" aria-label="Época da árvore">
      {GENEALOGY_ERAS.map((item,index)=><button key={item.id} type="button" role="tab" aria-selected={era===index} className={era===index?"active":""} onClick={()=>setEra(index)}><strong>{item.label}</strong><span>{item.range}</span></button>)}
    </div>
    <p className="genealogy-summary"><strong>Até {GENEALOGY_ERAS[era].label}:</strong> {GENEALOGY_ERAS[era].summary}</p>
    <label className="genealogy-search">Buscar pessoa<input value={query} onChange={event=>setQuery(event.target.value)} placeholder="Ex.: Jacó, Esaú, José…" /></label>
    <div className="genealogy-layout">
      <div className="genealogy-tree" aria-label="Pessoas na árvore">
        {branches.map(branch=><section key={branch} className="genealogy-branch"><h2>{branch}</h2><div className="genealogy-nodes">
          {visible.filter(person=>person.branch===branch).map(person=><button key={person.id} type="button" className={selected?.id===person.id?"genealogy-node active":"genealogy-node"} onClick={()=>setSelectedId(person.id)}><strong>{person.name}</strong><span>{GENEALOGY_ERAS[person.era].label}</span>{person.spouse && person.spouse!=="—" && <small>com {person.spouse}</small>}</button>)}
        </div></section>)}
        {visible.length===0 && <p>Nenhuma pessoa encontrada nesta época.</p>}
      </div>
      {selected && <aside className="genealogy-detail"><div className="eyebrow">{selected.branch.toUpperCase()} · {GENEALOGY_ERAS[selected.era].label.toUpperCase()}</div><h2>{selected.name}</h2><p>{selected.note}</p>
        {selected.parents?.length ? <p><strong>Pais na árvore:</strong> {selected.parents.map(id=>GENEALOGY_PEOPLE.find(person=>person.id===id)?.name ?? id).join(" e ")}</p> : null}
        {selected.spouse && selected.spouse!=="—" && <p><strong>Cônjuge(s):</strong> {selected.spouse}</p>}
        <h3>Fontes</h3><ul>{selected.references.map(ref=><li key={ref}>{ref}</li>)}</ul>
        <p className="genealogy-note">Nomes e parentescos vêm do texto bíblico citado. Quando uma lista resume várias casas, isso está dito na nota, sem transformar resumo em pessoa única.</p>
      </aside>}
    </div>
  </section>;
}
