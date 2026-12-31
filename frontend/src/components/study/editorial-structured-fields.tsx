"use client";

import { derivePreviousStoryContext } from "@/lib/previous-context";

type AnyRecord = Record<string, any>;
type Field = { key: string; label: string; rows?: number; list?: boolean };

// Estudos antigos/novos podem trazer campo de lista como objeto único, string
// ou null. Normaliza para array sem perder o dado: ao editar, grava de volta
// como array (formato esperado pelo backend).
function asList(value: any): any[] {
  if (Array.isArray(value)) return value;
  if (value === null || value === undefined || value === "") return [];
  return [value];
}
function asRecord(value: any): AnyRecord {
  return value && typeof value === "object" && !Array.isArray(value) ? value : {};
}
function asText(value: any): string {
  if (Array.isArray(value)) return value.map(asText).filter(Boolean).join(", ");
  if (value === null || value === undefined) return "";
  if (typeof value === "object") return String(value.reflection || value.text || value.content || value.description || value.title || value.name || "");
  return String(value);
}

function ObjectList({ title, items, fields, onChange, disabled }: {
  title: string; items: AnyRecord[]; fields: Field[];
  onChange: (next: AnyRecord[]) => void; disabled?: boolean;
}) {
  items = asList(items).map(asRecord);
  const update = (index:number,key:string,value:any) => {
    const next=[...items]; next[index]={...(next[index]||{}),[key]:value}; onChange(next);
  };
  return <details className="editorial-section-editor">
    <summary>{title} · {items.length}</summary>
    <div className="editorial-form-list">
      {items.map((item,index)=><article className="editorial-form-card" key={index}>
        <div className="admin-panel-head"><strong>{title} {index+1}</strong><button type="button" disabled={disabled} onClick={()=>{const hasContent=Object.values(item||{}).some(v=>String(v??"").trim());if(hasContent&&!window.confirm("Remover este item? O conteúdo dele sai do rascunho."))return;onChange(items.filter((_,i)=>i!==index));}}>Remover</button></div>
        {fields.map(field=><div className="bible-field" key={field.key}>
          <label>{field.label}</label>
          {(field.rows||0)>1
            ? <textarea rows={field.rows} value={asText(item?.[field.key])} onChange={e=>update(index,field.key,field.list?e.target.value.split(",").map(x=>x.trim()).filter(Boolean):e.target.value)}/>
            : <input value={asText(item?.[field.key])} onChange={e=>update(index,field.key,field.list?e.target.value.split(",").map(x=>x.trim()).filter(Boolean):e.target.value)}/>}
        </div>)}
      </article>)}
      <button type="button" disabled={disabled} onClick={()=>{const blank:AnyRecord={};fields.forEach(field=>{blank[field.key]=field.list?[]:"";});onChange([...items,blank]);}}>Adicionar item</button>
      {!items.length&&<p className="admin-empty">Nenhum item cadastrado.</p>}
    </div>
  </details>;
}

function StringList({title,items:rawItems,onChange,disabled}:{title:string;items:any;onChange:(next:any[])=>void;disabled?:boolean}) {
 const items=asList(rawItems);
 const textOf=(item:any)=>asText(item);
 const update=(index:number,value:string)=>{const next=[...items];const current=next[index];if(current&&typeof current==="object"&&!Array.isArray(current)){const key=["reflection","text","content","description"].find(k=>typeof current[k]==="string")||"reflection";next[index]={...current,[key]:value};}else{next[index]=value;}onChange(next);};
 return <details className="editorial-section-editor"><summary>{title} · {items.length}</summary><div className="editorial-form-list">
  {items.map((item,index)=><div className="bible-field" key={index}><label>{title} {index+1}</label><div className="editorial-inline-edit"><textarea rows={2} value={textOf(item)} onChange={e=>update(index,e.target.value)}/><button type="button" disabled={disabled} onClick={()=>{const hasContent=Object.values(item||{}).some(v=>String(v??"").trim());if(hasContent&&!window.confirm("Remover este item? O conteúdo dele sai do rascunho."))return;onChange(items.filter((_,i)=>i!==index));}}>Remover</button></div></div>)}
  <button type="button" disabled={disabled} onClick={()=>onChange([...items,""])}>Adicionar item</button>
 </div></details>;
}

function TheologicalTopicsEditor({items:rawItems,onChange,disabled}:{items:any;onChange:(next:AnyRecord[])=>void;disabled?:boolean}) {
 const items:AnyRecord[]=asList(rawItems).map((item:any)=>{const record=asRecord(item);return {...record,interpretations:asList(record.interpretations).map(asRecord)};});
 const updateTopic=(index:number,key:string,value:any)=>{const next=[...items];next[index]={...next[index],[key]:value};onChange(next);};
 const updateInterpretation=(topicIndex:number,index:number,key:string,value:string)=>{const next=[...items];const interpretations=[...(next[topicIndex].interpretations||[])];interpretations[index]={...(interpretations[index]||{}),[key]:value};next[topicIndex]={...next[topicIndex],interpretations};onChange(next);};
 return <details className="editorial-section-editor"><summary>Temas teológicos · {items.length}</summary><div className="editorial-form-list">
  {items.map((item,index)=><article className="editorial-form-card" key={index}><div className="admin-panel-head"><strong>Tema {index+1}</strong><button type="button" disabled={disabled} onClick={()=>onChange(items.filter((_,i)=>i!==index))}>Remover tema</button></div>
   <div className="bible-field"><label>Tema</label><input value={asText(item.topic)} onChange={e=>updateTopic(index,"topic",e.target.value)}/></div>
   {(item.interpretations||[]).map((view:any,i:number)=><div className="editorial-form-card" key={i}><div className="bible-field"><label>Perspectiva / posição</label><input value={asText(view.position)} onChange={e=>updateInterpretation(index,i,"position",e.target.value)}/></div><div className="bible-field"><label>Explicação</label><textarea rows={3} value={asText(view.explanation)} onChange={e=>updateInterpretation(index,i,"explanation",e.target.value)}/></div><button type="button" disabled={disabled} onClick={()=>updateTopic(index,"interpretations",(item.interpretations||[]).filter((_:any,n:number)=>n!==i))}>Remover perspectiva</button></div>)}
   <button type="button" disabled={disabled} onClick={()=>updateTopic(index,"interpretations",[...(item.interpretations||[]),{position:"",explanation:""}])}>Adicionar perspectiva</button>
  </article>)}
  <button type="button" disabled={disabled} onClick={()=>onChange([...items,{topic:"",interpretations:[]}])}>Adicionar tema teológico</button>
 </div></details>;
}

function TraditionsEditor({items:rawItems,onChange,disabled}:{items:any;onChange:(next:AnyRecord[])=>void;disabled?:boolean}) {
 const items:AnyRecord[]=asList(rawItems).map((item:any)=>{const record=asRecord(item);return {...record,references:asList(record.references).map(asRecord)};});
 const update=(index:number,key:string,value:any)=>{const next=[...items];next[index]={...next[index],[key]:value};onChange(next);};
 const updateRef=(index:number,refIndex:number,key:string,value:string)=>{const next=[...items];const refs=[...(next[index].references||[])];refs[refIndex]={...(refs[refIndex]||{}),[key]:value};next[index]={...next[index],references:refs};onChange(next);};
 const fields=[["tradition_or_claim","Tradição ou afirmação"],["description","Descrição"],["earliest_attestation","Atestação mais antiga"],["source_type","Tipo de fonte"],["evidence","Evidências"],["assessment","Avaliação"],["confidence","Grau de confiança"]];
 return <details className="editorial-section-editor"><summary>Tradições e evidências · {items.length}</summary><div className="editorial-form-list">
  {items.map((item,index)=><article className="editorial-form-card" key={index}><div className="admin-panel-head"><strong>Registro {index+1}</strong><button type="button" disabled={disabled} onClick={()=>{const hasContent=Object.values(item||{}).some(v=>String(v??"").trim());if(hasContent&&!window.confirm("Remover este item? O conteúdo dele sai do rascunho."))return;onChange(items.filter((_,i)=>i!==index));}}>Remover</button></div>
   {fields.map(([key,label])=><div className="bible-field" key={key}><label>{label}</label><textarea rows={key==="description"||key==="evidence"||key==="assessment"?3:1} value={asText(item[key])} onChange={e=>update(index,key,e.target.value)}/></div>)}
   <h4>Referências</h4>{(item.references||[]).map((ref:any,refIndex:number)=><div className="editorial-form-card" key={refIndex}>{[["source","Fonte"],["locator","Localizador"],["url","URL"]].map(([key,label])=><div className="bible-field" key={key}><label>{label}</label><input value={asText(ref[key])} onChange={e=>updateRef(index,refIndex,key,e.target.value)}/></div>)}<button type="button" disabled={disabled} onClick={()=>update(index,"references",(item.references||[]).filter((_:any,n:number)=>n!==refIndex))}>Remover referência</button></div>)}
   <button type="button" disabled={disabled} onClick={()=>update(index,"references",[...(item.references||[]),{source:"",locator:"",url:""}])}>Adicionar referência</button>
  </article>)}
  <button type="button" disabled={disabled} onClick={()=>onChange([...items,{tradition_or_claim:"",description:"",earliest_attestation:"",source_type:"modern_scholarship",evidence:"",assessment:"",confidence:"unverified",references:[]}])}>Adicionar tradição ou evidência</button>
 </div></details>;
}

export function EditorialStructuredFields({content:rawContent,onChange,disabled=false}:{content:any;onChange:(next:AnyRecord)=>void;disabled?:boolean}) {
 const content=asRecord(rawContent);
 const isChild = String(content.audience_age_group || asRecord(content.generation_metadata).audience_age_group || "").toLowerCase() === "child";
 const set=(key:string,value:any)=>onChange({...content,[key]:value});
 const setNested=(root:string,key:string,value:any)=>set(root,{...asRecord(content[root]),[key]:value});
 const contexts=([
  ["literary_context","Contexto literário"],["book_context","Contexto do livro"],["speaker_and_audience","Autor, interlocutores e público original"],
  ["historical_cultural_context","Contexto histórico e cultural"],["geographical_context","Contexto geográfico"],["biblical_canonical_context","Contexto bíblico e canônico"],
  ["theological_context","Contexto teológico"],["original_meaning","Sentido original"],["interpretive_limits","Limites da interpretação"]
 ] as [string,string][]).filter(([key]) => !isChild || ["book_context","geographical_context","original_meaning"].includes(key));
 const exe=asRecord(content.exegetical_analysis);
 const near=asRecord(content.near_context);
 const previousContext=derivePreviousStoryContext(content);
 const plan=asRecord(content.study_plan);
 const nearGroups=([
  ["preceding_events","Acontecimentos anteriores — alimenta “Onde estamos na história?”",[["reference","Referência"],["event","Acontecimento"],["connection","Relação com o trecho"],["evidence_level","Nível de evidência"]]],
  ["later_developments","Desdobramentos posteriores",[["reference","Referência"],["development","Desdobramento"],["connection","Relação com o trecho"],["evidence_level","Nível de evidência"]]],
  ["character_trajectories","Trajetórias dos personagens",[["character","Personagem"],["prior_history","Histórico anterior"],["relation_to_passage","Relação com a passagem"],["textual_emotional_evidence","Evidências textuais e emocionais"],["cautious_inference","Inferência cautelosa"]]],
  ["narrative_echoes","Ecos narrativos",[["earlier_reference","Referência anterior"],["current_reference","Referência atual"],["shared_detail","Detalhe compartilhado"],["interpretive_significance","Relevância interpretativa"],["evidence_level","Nível de evidência"]]]
 ] as [string,string,string[][]][]).filter(([key]) => !isChild || key === "preceding_events");
 return <section className="editorial-production-section editorial-structured-editor" id="maint-contexto-anterior"><fieldset disabled={disabled} className="editorial-fieldset-lock">
  <div className="admin-panel-head"><div><h3>Edição estruturada do conteúdo</h3><p>{isChild ? "Infantil enxuto: só história, etapas/cenas, personagens, contexto anterior e verdade prática. Campos acadêmicos antigos ficam guardados, fora desta tela." : "Edite os campos diretamente. As alterações ficam no rascunho até salvar a versão."}</p></div></div>
  <details className="editorial-section-editor" open><summary>Contextualização interpretativa</summary><div className="editorial-form-list">
   {contexts.map(([key,label])=><div className="bible-field" key={key}><label>{label}</label><textarea rows={3} value={asText(asRecord(content.interpretive_context)[key])} onChange={e=>setNested("interpretive_context",key,e.target.value)}/></div>)}
  </div></details>
  {!isChild && <details className="editorial-section-editor" open><summary>Análise exegética</summary>
   <div className="bible-field"><label>Pergunta exegética central</label><textarea rows={2} value={asText(exe.central_question)} onChange={e=>set("exegetical_analysis",{...exe,central_question:e.target.value})}/></div>
   <div className="bible-field"><label>Tese principal do estudo</label><textarea rows={3} value={asText(exe.main_thesis)} onChange={e=>set("exegetical_analysis",{...exe,main_thesis:e.target.value})}/></div>
   <ObjectList title="Desenvolvimento exegético" items={exe.development||[]} fields={[{key:"reference",label:"Referência"},{key:"observation",label:"Observação textual",rows:3},{key:"reasoning",label:"Raciocínio",rows:3},{key:"interpretation",label:"Interpretação",rows:3},{key:"limits",label:"Limites",rows:2}]} disabled={disabled} onChange={items=>set("exegetical_analysis",{...exe,development:items})}/>
   <ObjectList title="Leituras alternativas" items={exe.alternative_readings||[]} fields={[{key:"reading",label:"Leitura"},{key:"arguments",label:"Argumentos",rows:3},{key:"assessment",label:"Avaliação",rows:3}]} disabled={disabled} onChange={items=>set("exegetical_analysis",{...exe,alternative_readings:items})}/>
  </details>}
  <details className="editorial-section-editor" open><summary>Contexto próximo e trajetórias</summary>
   <div className={previousContext.status==="pendente"?"notice":"context-card"}>
    <h4>📖 Onde estamos na história?</h4>
    {previousContext.text ? <p>{previousContext.text}</p> : <p><strong>Pendente.</strong> A caixa não aparece no pôster até haver fonte adequada.</p>}
    <small>{previousContext.detail} Fonte: {previousContext.source}. Edite “Acontecimentos anteriores” abaixo; não crie um texto duplicado para a caixa.</small>
   </div>
   {nearGroups.map(([key,label,rawFields])=><ObjectList key={key} title={label} items={near[key]||[]} fields={rawFields.map(([field,fieldLabel])=>({key:field,label:fieldLabel,rows:field.includes("connection")||field.includes("history")||field.includes("significance")||field.includes("evidence")?3:1}))} disabled={disabled} onChange={items=>set("near_context",{...near,[key]:items})}/>)}
  </details>
  {!isChild && <ObjectList title="Notas de idiomas originais" items={content.original_language_notes||[]} disabled={disabled} fields={[
   {key:"language",label:"Idioma"},{key:"kind",label:"Tipo"},{key:"original_text",label:"Texto original"},{key:"transliteration",label:"Transliteração"},
   {key:"grammatical_form",label:"Forma gramatical"},{key:"contextual_meaning",label:"Sentido no contexto",rows:3},{key:"translation_note",label:"Nota de tradução",rows:2},
   {key:"interpretive_significance",label:"Relevância interpretativa",rows:3},{key:"references",label:"Referências (separadas por vírgula)",list:true},{key:"confidence",label:"Grau de confiança"}
  ]} onChange={items=>set("original_language_notes",items)}/>}
  {!isChild && <TraditionsEditor items={content.traditions_and_evidence||[]} disabled={disabled} onChange={items=>set("traditions_and_evidence",items)}/>}
  <ObjectList title="Geografia bíblica" items={content.geography||[]} disabled={disabled} fields={[{key:"place_name",label:"Localidade bíblica"},{key:"modern_equivalent",label:"Equivalente moderno"},{key:"modern_region",label:"Região atual"},{key:"reference",label:"Referência"},{key:"note",label:"Nota e ressalvas",rows:3},{key:"confidence",label:"Grau de confiança"},{key:"identification_basis",label:"Base da identificação"},{key:"geographic_role",label:"Papel geográfico"}]} onChange={items=>set("geography",items)}/>
  <ObjectList title="Contexto histórico" items={content.historical_context||[]} disabled={disabled} fields={[{key:"title",label:"Título"},{key:"content",label:"Explicação",rows:3},{key:"confidence",label:"Grau de confiança"}]} onChange={items=>set("historical_context",items)}/>
  <ObjectList title="Personagens" items={content.characters||[]} disabled={disabled} fields={[{key:"name",label:"Nome"},{key:"role",label:"Papel no texto"},{key:"notes",label:"Observações",rows:3}]} onChange={items=>set("characters",items)}/>
  {!isChild && <ObjectList title="Referências cruzadas" items={content.cross_references||[]} disabled={disabled} fields={[{key:"reference",label:"Referência"},{key:"relationship",label:"Relação com a passagem",rows:2}]} onChange={items=>set("cross_references",items)}/>}
  {!isChild && <ObjectList title="Observações do texto" items={content.text_observations||[]} disabled={disabled} fields={[{key:"title",label:"Título"},{key:"content",label:"Observação",rows:3},{key:"references",label:"Referências (separadas por vírgula)",list:true}]} onChange={items=>set("text_observations",items)}/>}
  {!isChild && <TheologicalTopicsEditor items={content.theological_topics||[]} disabled={disabled} onChange={items=>set("theological_topics",items)}/>}
  {!isChild && <ObjectList title="História da interpretação · comentários de teólogos" items={content.historical_interpretations||[]} disabled={disabled} fields={[
   {key:"author",label:"Autor"},{key:"period",label:"Período"},{key:"tradition",label:"Tradição"},{key:"work",label:"Obra"},{key:"locator",label:"Localizador"},
   {key:"summary",label:"Síntese",rows:3},{key:"connection_to_passage",label:"Relação com a passagem",rows:3},{key:"verification_status",label:"Situação da verificação"},{key:"research_note",label:"Nota de pesquisa",rows:2}
  ]} onChange={items=>set("historical_interpretations",items)}/>}
  <ObjectList title="Cenas e briefings para imagens" items={content.visual_scenes||[]} disabled={disabled} fields={[
   {key:"title",label:"Título"},{key:"reference",label:"Referência bíblica"},{key:"kind",label:"Tipo"},{key:"caption",label:"Legenda do leitor (sentido da etapa)",rows:2},{key:"description",label:"Descrição da cena (o que acontece no texto)",rows:3},{key:"image_brief",label:"Texto-chave / briefing para geração da imagem",rows:5}
  ]} onChange={items=>set("visual_scenes",items)}/>
  <ObjectList title="Estrutura do texto" items={content.structure||[]} disabled={disabled} fields={[{key:"title",label:"Título"},{key:"reference",label:"Referência"},{key:"explanation",label:"Explicação",rows:3}]} onChange={items=>set("structure",items)}/>
  {!isChild && <details className="editorial-section-editor"><summary>Plano global do estudo</summary>
   {[["selection_scope","Escopo da seleção"],["title","Título planejado"],["subtitle","Subtítulo planejado"],["summary","Resumo global"],["main_thesis","Tese global"],["primary_focus","Foco principal"],["central_question","Pergunta central"]].map(([key,label])=><div className="bible-field" key={key}><label>{label}</label><textarea rows={key==="summary"||key==="main_thesis"?3:1} value={asText(plan[key])} onChange={e=>set("study_plan",{...plan,[key]:e.target.value})}/></div>)}
   <StringList title="Gêneros dominantes" items={plan.dominant_genres||[]} disabled={disabled} onChange={items=>set("study_plan",{...plan,dominant_genres:items})}/>
   <StringList title="Foco metodológico" items={plan.method_focus||[]} disabled={disabled} onChange={items=>set("study_plan",{...plan,method_focus:items})}/>
   <StringList title="Aspectos a não enfatizar" items={plan.deemphasize||[]} disabled={disabled} onChange={items=>set("study_plan",{...plan,deemphasize:items})}/>
   <ObjectList title="Unidades previstas" items={plan.units||[]} disabled={disabled} fields={[{key:"reference",label:"Referência"},{key:"title",label:"Título"},{key:"role",label:"Papel no estudo"}]} onChange={items=>set("study_plan",{...plan,units:items})}/>
  </details>}
  <StringList title="Reflexões pastorais" items={content.pastoral_reflections||[]} disabled={disabled} onChange={items=>set("pastoral_reflections",items)}/>
  <StringList title="Limitações e ressalvas" items={content.limitations||[]} disabled={disabled} onChange={items=>set("limitations",items)}/>
  <StringList title="Fontes a verificar" items={content.sources_to_verify||[]} disabled={disabled} onChange={items=>set("sources_to_verify",items)}/>
 </fieldset></section>;
}
