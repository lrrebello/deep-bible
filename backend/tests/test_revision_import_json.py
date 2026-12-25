"""Importar JSON como revisão pendente do mesmo estudo, sem banco."""
import json
import pytest
from fastapi import HTTPException
from app.api.v1 import editorial
from tests.test_import_study_json import package_content, valid_content

class R:
    def __init__(self, rows=None, scalar=None): self.rows=rows or []; self.scalar_value=scalar
    def mappings(self): return self
    def first(self): return self.rows[0] if self.rows else None
    def all(self): return list(self.rows)
    def scalar_one(self): return self.scalar_value
    def scalar(self): return self.scalar_value

class DB:
    def __init__(self):
        self.study={"id":32,"title":"Quando o Senhor fecha a porta","passage_label":"Gênesis 7","status":"published","visibility":"shared","published_revision_id":10}
        self.previous={"id":10,"content":{**valid_content(),"title":"Antigo","passage_label":"Gênesis 7","audience_age_group":"adult"},"generation_metadata":{"audience_age_group":"adult"}}
        self.images=[{"id":1,"scene_index":-1,"title":"Central"},{"id":2,"scene_index":0,"title":"Ordem"},{"id":3,"scene_index":1,"title":"Porta"},{"id":4,"scene_index":2,"title":"Águas"}]
        self.inserted=[]; self.maps=[]; self.audits=[]; self.committed=False; self.rolled=False; self.image_updates=[]
        self.latest={"id":99,"content":{"title":"A porta que Deus fechou","passage_label":"Gênesis 7"},"generation_metadata":{}}
    def execute(self, statement, params=None):
        sql=" ".join(str(statement).split()); params=params or {}
        if "FROM shared_studies" in sql and sql.startswith("SELECT"): return R([dict(self.study)])
        if "SELECT id,content,generation_metadata FROM study_revisions" in sql: return R([dict(self.previous)])
        if "SELECT id,scene_index,title FROM study_images" in sql: return R([dict(x) for x in self.images])
        if "COALESCE(MAX(version_number)" in sql: return R(scalar=2)
        if "INSERT INTO study_revisions" in sql:
            self.inserted.append(params); self.latest={"id":99,"content":json.loads(params["content"]),"generation_metadata":json.loads(params["metadata"])}; return R(scalar=99)
        if "INSERT INTO study_maps" in sql: self.maps.append(params); return R(scalar=77)
        if "INSERT INTO study_images" in sql: return R(scalar=88)
        if "published_revision_id=COALESCE" in sql: return R([])
        if "SELECT id FROM study_revisions" in sql: return R(scalar=99)
        if "SELECT id,content,generation_metadata FROM study_revisions WHERE study_id=:id ORDER BY" in sql: return R([self.latest])
        if "EXISTS" in sql and "study_reviews" in sql: return R(scalar=True)
        if "UPDATE study_images SET scene_index" in sql: self.image_updates.append(params); return R([])
        if sql.startswith("UPDATE shared_studies"): return R([])
        return R([])
    def commit(self): self.committed=True
    def rollback(self): self.rolled=True

USER={"id":1,"email":"autor@example.com","roles":["editor_admin"]}

def payload(content=None, mapping=None):
    content=content or {**valid_content(),"title":"A porta que Deus fechou","generation_metadata":{"passage_label":"Gênesis 7","audience_age_group":"adult","model":"claude"},
      "visual_scenes":[{"title":"Entrada","description":"…","reference":"Gn 7,6-10","kind":"narrative","image_brief":"…"},
                       {"title":"Porta","description":"…","reference":"Gn 7,11-16","kind":"narrative","image_brief":"…"},
                       {"title":"Águas","description":"…","reference":"Gn 7,17-24","kind":"narrative","image_brief":"…"}]}
    return editorial.ImportRevisionPayload(raw_json=json.dumps(content,ensure_ascii=False),file_name="genesis-7-adulto.json",image_scene_mapping=mapping)

def test_importa_revisao_mesmo_estudo_preserva_publicado_e_imagens():
    db=DB(); result=editorial.import_revision_json(32,payload(mapping={"2":0,"3":1,"4":2,"1":-1}),user=USER,db=db)
    assert result["study_id"]==32 and result["pending_revision"] is True and result["published_unchanged"] is True
    assert db.study["published_revision_id"]==10 and db.committed
    metadata=json.loads(db.inserted[0]["metadata"])
    assert metadata["revision_import"]["file_name"]=="genesis-7-adulto.json"
    assert metadata["revision_import"]["based_on_revision_id"]==10
    assert [x["to_scene_index"] for x in metadata["revision_import"]["image_remap"]]==[-1,0,1,2]
    assert db.image_updates==[]  # remapeamento não mexe no ar

def test_json_outra_passagem_ou_faixa_nao_altera_nada():
    db=DB(); bad=payload(); data=json.loads(bad.raw_json); data["generation_metadata"]["passage_label"]="Gênesis 8"; bad.raw_json=json.dumps(data)
    with pytest.raises(HTTPException) as exc: editorial.import_revision_json(32,bad,user=USER,db=db)
    assert exc.value.status_code==422 and "Nada foi alterado" in exc.value.detail and not db.inserted
    db=DB(); bad=payload(); data=json.loads(bad.raw_json); data["generation_metadata"]["audience_age_group"]="youth"; bad.raw_json=json.dumps(data)
    with pytest.raises(HTTPException) as exc: editorial.import_revision_json(32,bad,user=USER,db=db)
    assert exc.value.status_code==422 and not db.inserted

def test_remapeamento_duplicado_erro_claro():
    db=DB()
    with pytest.raises(HTTPException) as exc: editorial.import_revision_json(32,payload(mapping={"2":0,"3":0}),user=USER,db=db)
    assert "mesma cena" in exc.value.detail and not db.inserted

def test_mapa_pacote_vira_proposta_pendente_catalogo():
    db=DB(); content=package_content(); content["generation_metadata"]={"passage_label":"Gênesis 7","audience_age_group":"adult"}
    content["visual_scenes"]=[{"title":"Entrada","description":"…","reference":"Gn 7,6-10","kind":"narrative","image_brief":"…"}]
    result=editorial.import_revision_json(32,payload(content,mapping={"1":-1,"2":0,"3":None,"4":None}),user=USER,db=db)
    assert result["map_id"]==77 and db.maps and json.loads(db.maps[0]["plan"])["verified_locations"]

def test_publicar_aplica_remapeamento():
    db=DB(); editorial.import_revision_json(32,payload(mapping={"2":1,"3":2,"4":0,"1":-1}),user=USER,db=db)
    # publish busca revisão mais recente com conteúdo/metadados
    orig=db.execute
    def execute(statement, params=None):
        sql=" ".join(str(statement).split())
        if "SELECT id,content,generation_metadata FROM study_revisions WHERE study_id=:id ORDER BY" in sql: return R([db.latest])
        return orig(statement,params)
    db.execute=execute
    result=editorial.publish(32,user=USER,db=db)
    assert result["published_revision_id"]==99
    assert [(x["image"],x["scene"]) for x in db.image_updates]==[(1,-1),(2,1),(3,2),(4,0)]
