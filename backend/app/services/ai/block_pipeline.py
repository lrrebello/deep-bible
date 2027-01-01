"""Pipeline de geração de estudo por blocos (âncoras → blocos → verificação → síntese).

Estratégia ``anchors_blocks_verification_synthesis``:

0. **Âncoras** — uma chamada produz pergunta central específica, tese
   argumentável, estrutura, entidades, decisões interpretativas e pontos
   discutidos.
1–6. **Blocos de dimensão** — contexto histórico, análise literária, teologia,
   línguas originais, tradições e aplicação pastoral. Cada bloco é uma chamada
   separada, restrita à sua dimensão, com afirmações ancoradas em versículo,
   campo ``discordancia_das_ancoras`` (lista, pode ser vazia) e ``limites``
   declarados.
7. **Verificação adversarial por bloco** — uma chamada separada por bloco tenta
   derrubar cada afirmação contra o texto integral da passagem e devolve um
   veredito por afirmação (``mantem`` | ``qualifica`` | ``remove``). Os
   vereditos são aplicados em código: removidos saem, qualificados entram
   ajustados e geram itens em ``sources_to_verify``/``limitations``.
8. **Síntese** — proibida de introduzir afirmações novas; só costura âncoras e
   blocos verificados em título/subtítulo/resumo/contexto interpretativo/
   desenvolvimento/leituras alternativas. A entrada é **compacta e
   limitada** (``SYNTHESIS_PROMPT_MAX_CHARS``): âncoras resumidas + itens
   verificados em linhas curtas, sem o texto integral da passagem e sem o
   JSON integral dos blocos — payload grande já rendeu HTTP 400 (página
   HTML) do provedor após ~60 min de geração.

Âncoras, blocos e verificações recebem o texto integral da passagem (e,
quando fornecido, o contexto próximo claramente rotulado como *não* sendo a
passagem); a síntese, não.

Mapeamento blocos → formato atual do estudo
--------------------------------------------
- âncoras.pergunta_central/tese → ``exegetical_analysis.central_question`` /
  ``main_thesis``; âncoras.estrutura → ``structure``;
  âncoras.entidades → ``characters``.
- contexto_historico.afirmacoes → ``historical_context``
  (``consenso``→``estabelecido``, ``provavel``→``provável``,
  ``discutido``→``discutido``; selo desconhecido vira ``discutido``).
- analise_literaria.observacoes → ``text_observations`` e ecos →
  ``near_context.narrative_echoes``; contexto próximo fornecido →
  ``preceding_events``/``later_developments``; entidades →
  ``character_trajectories``; lugares do bloco histórico → ``geography``.
- teologia.temas → ``theological_topics``.
- linguas_originais.termos → ``original_language_notes``; o idioma é detectado
  pelo alfabeto do termo (grego → ``greek``, hebraico → ``hebrew``; termo sem
  forma em alfabeto original é omitido e registrado em ``limitations``).
  Confiança: ``discutido``→``disputed``, demais→``probable`` (nunca ``clear``,
  pois não há conferência lexicográfica neste pipeline).
- tradicoes.divergencias → ``traditions_and_evidence`` (sem inventar
  atestação mais antiga, fonte ou referência: esses campos saem vazios e a
  atribuição entra em ``sources_to_verify``) e também alimentam
  ``exegetical_analysis.alternative_readings``, mescladas às da síntese.
- aplicacao.aplicacoes → ``pastoral_reflections``.
- limites de todos os blocos → ``limitations`` (com prefixo do bloco).
- ``cross_references`` são extraídas das afirmações mantidas após a
  verificação e validadas uma a uma; se nenhuma sobreviver, a lista sai vazia.
- ``visual_scenes`` e ``historical_interpretations`` saem vazios:
  complementos editoriais, como hoje. ``visual_purpose`` vem da síntese.

Validadores em código
---------------------
Importa ``validate_text_references(text) -> problemas`` e
``completeness_gate(study) -> problemas`` de ``app.services.ai.validators``
(outra frente). O import é **tolerante**: se o módulo ainda não existir, o
pipeline roda só com as checagens internas equivalentes (pergunta genérica,
tese igual ao resumo, campos vazios) e registra
``validator_available: False`` nos metadados — nunca finge que validou.
Problemas podem vir como lista de strings ou de dicts; o adaptador normaliza
ambos. No portão de completude, só problemas pertinentes à etapa (âncoras ou
síntese) disparam regeneração — um problema sobre, por exemplo,
``geography`` vazio não pode ser corrigido regenerando a síntese.

Falhas
------
- Âncoras ou síntese reprovadas no portão: regenera **uma** vez com instrução
  de correção e mantém a **melhor candidata** (menos problemas do portão;
  empate, a mais rica). Se a regeneração vier inválida ou pior, a anterior é
  mantida e o fato fica registrado na proveniência/limitações. Âncoras sem
  candidata no mínimo estrutural levantam ``RuntimeError`` visível. A
  **síntese nunca derruba o estudo**: se falhar após os retries (rodadas
  extras além da correção interna e dos retries do cliente) ou nenhuma
  candidata passar no mínimo, monta-se a **síntese mínima a partir das
  âncoras** (título/resumo/desenvolvimento da estrutura), marcada em
  ``generation_metadata.synthesis.fallback_minima``, na proveniência e em
  ``limitations`` em linguagem editorial — blocos verificados jamais se
  perdem por falha da síntese.
- Formato divergente do modelo (campo ausente, tipo trocado, item malformado,
  objeto embrulhado) é **normalizado tolerantemente** antes da validação e os
  ajustes ficam em ``generation_metadata.format_adjustments``; quem reprova
  conteúdo oco é o portão de completude, não o formato.
- Falha de geração de um bloco (rede/JSON após uma correção): estado
  ``"falhou"``, afirmações não entram, estudo segue com os demais.
- Falha da verificação (rede/timeout/5xx): retry com espera; se persistir,
  os itens do bloco (e as âncoras) seguem **não verificados**, marcados em
  ``generation_metadata`` (``unverified_blocks``/``anchors_verification``) e
  com limitação em linguagem editorial — conteúdo nunca é descartado por
  falha de rede. Âncoras também passam por verificação adversarial
  (entidades/estrutura/decisões contra o texto).
- ``limitations``/``sources_to_verify`` são texto do leitor/editor, sem
  linguagem interna de geração; bastidor fica só em ``generation_metadata``.
- Leituras alternativas da síntese que duplicam o bloco de tradições são
  deduplicadas por similaridade; referências cruzadas são deduplicadas
  (inclusive por contenção), excluídas as da própria passagem e sem texto
  burocrático de relação.
- Se todos os blocos falharem (ou nenhum item sobreviver à verificação), ou
  se as âncoras falharem, levanta ``RuntimeError`` visível.
- Referência inexistente apontada pelo validador numa afirmação: a afirmação
  é removida e o fato fica registrado na proveniência
  (``generation_metadata.provenance``).
"""

import json
import re
import time
import unicodedata
from copy import deepcopy

from app.services.ai.client import STUDY_RESPONSE_SCHEMA, chat_completion
from app.services.ai.study_pipeline import (
    AUDIENCE_GUIDANCE, _normalize_value, _parse, slim_child_study,
)

try:  # Outra frente está criando validators.py; até lá, import tolerante.
    from app.services.ai.validators import completeness_gate, validate_text_references

    _VALIDATORS_IMPORTED = True
except Exception:  # ImportError ou erro interno do módulo ainda em construção.
    completeness_gate = None
    validate_text_references = None
    _VALIDATORS_IMPORTED = False


# ---------------------------------------------------------------------------
# Prompts-base (aprovados em auditoria: teste-joao-isolado/prompt.txt e
# prototipo-blocos/gerar_blocos.py), generalizados para qualquer passagem.
# ---------------------------------------------------------------------------

BASE_SYSTEM = (
    "Você é um exegeta cuidadoso escrevendo em português brasileiro. "
    "Somos evangélicos e seguimos essa linha: centro na igreja evangélica "
    "brasileira contemporânea, Escritura como autoridade e Bíblia "
    "interpretando Bíblia. Sem caricatura, sem esconder divergência real, "
    "sem suspeita permanente, sem questionar tudo e sem colocar Escrituras "
    "ou autores bíblicos em julgamento. A academia não é tribunal sobre "
    "a Escritura nem sobre o autor bíblico, nem lado igual contra a "
    "tradição; é aprofundamento nomeado, só quando ajuda, com evidências "
    "e limites. alternative_readings só traz debate real e pertinente ao "
    "sentido desta passagem — não invente pauta de formação, autoria ou "
    "composição, nem oposição entre autor bíblico e leituras recentes; "
    "releitura canônica não é leitura alternativa. Observação social só "
    "quando nasce do próprio texto e ajuda a lê-lo; não transforme o "
    "estudo em pauta contemporânea ou progressista, nem importe agenda de "
    "fora. Divergência real continua nomeada com justiça, tradição "
    "primeiro, sem caricatura nem consenso inventado. Outro texto canônico que relê a passagem — como Paulo "
    "em Gálatas 4 relê Gênesis 16 — é palavra bíblica. Se explicar essa "
    "releitura, faça-o uma vez, com precisão: Paulo narra o fato e, na "
    "alegoria, Agar figura o monte Sinai, a Jerusalém presente e a "
    "escravidão sob a lei — filhos da serva são os que estão sob a lei —; "
    "Sara figura a Jerusalém do alto e a liberdade; o alvo é a escravidão "
    "à lei dos gálatas/judaizantes. Distinga propósito/contexto sem opô-lo "
    "à narrativa nem tratá-lo como problema, "
    "desvio, camada inferior, erro ou apagamento. Cada campo/bloco tem "
    "função única: vizinho não repete tese/ideia, só acrescenta o próprio; "
    "sem acréscimo, omita o item. Autor só por contribuição distinta e "
    "verificável, nunca selo de escola/identidade nem cota. "
    "Regras inegociáveis: distinga texto bíblico, contexto histórico, "
    "interpretação teológica e aplicação; nunca invente referências, fontes, "
    "datas ou termos em línguas originais; quando algo for discutido entre "
    "estudiosos, diga que é discutido; ancore cada afirmação importante num "
    "versículo da passagem (ex.: Jo 19,30). Não importe conteúdo de outro "
    "livro ou evangelho como se estivesse nesta passagem; se mencionar outro "
    "texto, avise explicitamente que é outro texto. "
    "Tradição primeiro, academia como aprofundamento nomeado só quando "
    "ajudar: divergindo tradição e pesquisa (autoria, data, milagres, "
    "profecia, historicidade), comece pela leitura tradicional, com seu "
    "peso — nunca abrindo com “autor desconhecido”; depois a posição da "
    "pesquisa, com evidências e limites, sem vendê-la como fato nem "
    "consenso. Não esconda divergência real nem invente consenso. "
    "Responda somente com "
    "JSON válido, sem comentários fora do JSON."
)

ANCHORS_INSTRUCTION = (
    "Produza o núcleo de âncoras do estudo, JSON com: "
    '"pergunta_central" (pergunta específica e argumentável nascida de uma '
    "tensão identificável neste texto, nunca genérica do tipo 'qual é a "
    "mensagem central da passagem?'), "
    '"tese" (afirmação interpretativa defensável em 2-3 frases que responde à '
    "pergunta central; diferente de um resumo dos acontecimentos), "
    '"estrutura" (lista de {"referencia", "titulo", "funcao_no_argumento"} '
    "cobindo a passagem inteira, na ordem do texto), "
    '"entidades" (lista de {"nome", "papel_no_texto", "nota"} somente de quem '
    "realmente aparece ou é mencionado; papel nesta passagem, sem repetir "
    "trajetórias), "
    '"decisoes_interpretativas" (lista de strings: escolhas de leitura que o '
    "estudo assume e por quê), "
    '"pontos_discutidos" (lista de strings: só divergências reais e '
    'pertinentes ao sentido desta passagem, sem pauta de formação/autoria '
    'nem oposição autor bíblico × leituras recentes; sobre '
    "esta passagem; releitura canônica não é problema a corrigir; vazia se "
    "não houver), "
    '"contexto_anterior" (lista de 1 a 3 itens {"referencia", '
    '"acontecimento", "conexao"} com o que ocorreu antes e situa o leitor '
    "em onde estamos na história: acontecimento resumido em frase completa "
    "e curta, na linguagem da faixa, a partir do contexto próximo fornecido "
    "e do livro — nunca trecho bíblico bruto colado, nunca geografia vazia "
    "e nunca resumo da passagem atual. Ordene até o acontecimento imediato "
    "anterior por último; a conexao dele diz a tensão, promessa ainda não "
    "cumprida, conflito ou situação que a passagem encontra. Lista vazia "
    "só se for mesmo o começo ou não houver contexto anterior pertinente)."
)

_BLOCK_COMMON = (
    " Respeite as âncoras do estudo; se a evidência da sua dimensão discordar "
    "de alguma âncora, NÃO desvie em silêncio: registre a discordância em "
    '"discordancia_das_ancoras" (lista de strings, vazia quando não houver). '
    "Só acrescente a dimensão deste bloco: não repita tese/âncoras nem ideia "
    "de outro campo; item sem acréscimo próprio, omita. "
    'Declare em "limites" (lista de strings) só limite real: o que este bloco não consegue '
    "estabelecer a partir do texto. Cada item leva \"confianca\": "
    '"consenso" (estabelecido), "provavel" ou "discutido" — "consenso" '
    "SOMENTE para fato atestado (no texto ou em fonte histórica sólida); "
    "interpretação de arranjo político, costume, motivação ou reconstrução "
    "social é no máximo \"provavel\", e \"discutido\" quando estudiosos "
    "divergem. Na dúvida entre dois selos, escolha o mais cauteloso. Cobertura é meta quando o texto "
    "permite, nunca enchimento: menos itens sólidos com limite declarado é "
    "melhor do que itens inventados para cumprir quantidade."
)

BLOCK_SPECS = {
    "contexto_historico": {
        "label": "contexto histórico",
        "items_key": "afirmacoes",
        "main_field": "afirmacao",
        "anchor_field": "ancora",
        "max_tokens": 5200,
        "instruction": (
            "Analise SOMENTE o contexto histórico e cultural: instituições, "
            "costumes, geografia, política e vida social do período, somente "
            "no que ilumina esta passagem. Geografia só identifica lugar/"
            "incerteza; não recicle tese, teologia ou aplicação. Calibração de selo: \"consenso\" "
            "só para fato atestado; leitura de arranjo político (quem tinha "
            "poder sobre quem, o que uma autoridade precisava ou podia fazer), "
            "costume ou prática social reconstruída é interpretação: "
            "\"provavel\" no máximo, \"discutido\" se houver divergência. "
            "Produza de 6 a 10 afirmações quando "
            "o texto permite (menos, com limite declarado, se não permitir). "
            'JSON: {"afirmacoes": [{"afirmacao": str, "ancora": "versículo", '
            '"confianca": "consenso|provavel|discutido", '
            '"lugares": [{"nome": str, "nota": str}] (lugares nomeados na '
            'afirmação; lista vazia se nenhum)}], '
            '"discordancia_das_ancoras": [str], "limites": [str]}'
        ),
    },
    "analise_literaria": {
        "label": "análise literária",
        "items_key": "observacoes",
        "main_field": "observacao",
        "anchor_field": "ancora",
        "max_tokens": 5200,
        "instruction": (
            "Analise SOMENTE a forma literária e narrativa: gênero, estrutura, "
            "repetições, ironia, ecos internos do próprio livro, caracterização "
            "e progressão do argumento ou da narrativa. Observação aponta "
            "detalhe/função; não repita development, teologia ou línguas. Produza de 5 a 8 "
            "observações quando o texto permite. "
            'JSON: {"observacoes": [{"observacao": str, "ancora": "versículo", '
            '"confianca": "consenso|provavel|discutido", '
            '"ecos": [{"referencia_anterior": str, "referencia_atual": str, '
            '"detalhe": str, "significado": str}] (ecos narrativos concretos; '
            'lista vazia se nenhum)}], '
            '"discordancia_das_ancoras": [str], "limites": [str]}'
        ),
    },
    "teologia": {
        "label": "teologia",
        "items_key": "temas",
        "main_field": "analise",
        "anchor_field": "ancora",
        "max_tokens": 5200,
        "instruction": (
            "Analise SOMENTE a teologia do texto: o que a passagem afirma "
            "sobre Deus, Jesus, o Espírito, fé, testemunho e os temas que o "
            "próprio texto levanta, seguindo a tese das âncoras sem repeti-la. "
            "Tema/posições somente; não recicle tradições, referências ou aplicação. "
            "Produza de 4 a 7 temas quando o texto permite. "
            'JSON: {"temas": [{"tema": str, "analise": str, '
            '"ancora": "versículo", "confianca": "consenso|provavel|discutido"}], '
            '"discordancia_das_ancoras": [str], "limites": [str]}'
        ),
    },
    "linguas_originais": {
        "label": "línguas originais",
        "items_key": "termos",
        "main_field": "sentido",
        "anchor_field": "ancora",
        "max_tokens": 4400,
        "instruction": (
            "Analise SOMENTE línguas originais: no máximo 6 termos realmente "
            "presentes e relevantes nesta passagem. Para cada um: forma no "
            "alfabeto original (grego ou hebraico), transliteração, sentido no "
            "contexto e por que importa. Só nuance demonstrável; não repita "
            "observações textuais nem a tese. Se não tiver certeza da forma ou de "
            "que o termo ocorre no versículo citado, omita o termo. Não deduza "
            "doutrina de raízes nem imponha distinção rígida entre sinônimos. "
            'JSON: {"termos": [{"termo": str, "transliteracao": str, '
            '"sentido": str (glosa curta, ex.: "amas?"), '
            '"forma_gramatical": str (ex.: "presente do indicativo, 2ª pessoa"), '
            '"nota_traducao": str (como traduções tratam o termo; vazio se não souber), '
            '"relevancia": str, "ancora": "versículo", '
            '"confianca": "consenso|provavel|discutido"}], '
            '"discordancia_das_ancoras": [str], "limites": [str]}'
        ),
    },
    "tradicoes": {
        "label": "tradições",
        "items_key": "divergencias",
        "main_field": "ponto",
        "anchor_field": "ancora",
        "max_tokens": 5200,
        "instruction": (
            "Analise SOMENTE recepção/divergências reais de interpretação entre "
            "tradições cristãs e estudiosos sobre pontos desta passagem, com "
            "justiça para cada posição e sem apresentar uma como consenso. "
            "Autor/escola só por contribuição distinta e verificável, nunca "
            "selo de escola/identidade nem cota; releitura canônica não é "
            "divergência/problema nem leitura alternativa. Não invente pauta "
            "de formação/autoria/composição nem oposição autor bíblico × "
            "leituras recentes; academia não é tribunal nem lado igual "
            "contra tradição/autor bíblico. "
            "Quando a divergência for entre tradição da Igreja e pesquisa "
            "acadêmica, liste a leitura tradicional primeiro, com seu peso "
            "próprio, e a posição acadêmica depois, nomeada como posição da "
            "pesquisa, sem vendê-la como fato nem como consenso. "
            "Produza de 3 a 6 divergências reais quando existirem (menos, com "
            "limite declarado, se não existirem). Atribua posições somente a "
            "tradições ou correntes amplas que você possa sustentar; nunca "
            "invente nomes, obras, datas ou páginas. "
            'JSON: {"divergencias": [{"ponto": str, "posicoes": '
            '[{"posicao": str, "defensores": str}], "ancora": "versículo", '
            '"confianca": "consenso|provavel|discutido"}], '
            '"discordancia_das_ancoras": [str], "limites": [str]}'
        ),
    },
    "aplicacao": {
        "label": "aplicação pastoral",
        "items_key": "aplicacoes",
        "main_field": "aplicacao",
        "anchor_field": "ancora",
        "max_tokens": 4400,
        "instruction": (
            "Escreva SOMENTE a aplicação pastoral, derivada explicitamente da "
            "teologia do texto, sem moralismo genérico e sem prometer o que o "
            "texto não promete. Não repita tese/teologia: só a resposta prática. Produza de 3 a 6 aplicações quando o texto "
            "permite. "
            'JSON: {"aplicacoes": [{"aplicacao": str, '
            '"base_no_texto": "versículo", '
            '"confianca": "consenso|provavel|discutido"}], '
            '"discordancia_das_ancoras": [str], "limites": [str]}'
        ),
    },
}
BLOCK_ORDER = list(BLOCK_SPECS)

VERIFICATION_SYSTEM = (
    "Você é um revisor adversarial. Encontre erros, não elogie. Confira cada "
    "afirmação do bloco contra o texto integral da passagem, tentando "
    "derrubá-la: a referência citada existe e diz o que a afirmação diz? O "
    "termo em grego/hebraico realmente ocorre naquele versículo, com aquela "
    "forma e aquele sentido? O selo de confiança é merecido ou há certeza "
    "indevida? A afirmação importa conteúdo de outro livro ou evangelho sem "
    "avisar? O debate ou a atribuição a tradição/estudioso é real ou "
    "fabricado? Há contradição com as âncoras não registrada? O item só "
    "repete tese/outra dimensão, usa autor como selo de escola/identidade, "
    "inventa pauta de formação/autoria, opõe autor bíblico a leituras "
    "recentes, importa pauta contemporânea/progressista sem nascer do "
    "texto, põe academia como tribunal/lado igual ou trata releitura "
    "canônica como oposição/problema/desvio/erro/apagamento? Na faixa infantil, "+
    "o fato central sensível foi apagado ou trocado por eufemismo que muda o sentido, "+
    "há detalhe gráfico/terror/espetáculo, aplicação manda imitar ato perigoso, guardar "+
    "segredo de adulto ou obedecer ordem de machucar alguém, ou imagem traz cena gráfica, "+
    "pânico ou violência como espetáculo? "
    "Selo histórico: \"consenso/estabelecido\" só se sustenta para fato "
    "atestado; afirmação sobre arranjo político, costume ou motivação com "
    "selo de consenso é selo imerecido — rebaixe via \"qualifica\" com "
    "\"nova_confianca\" \"provavel\" ou \"discutido\", mesmo que o "
    "conteúdo pareça plausível. "
    'Vereditos: "remove" para afirmação falsa, sem base no texto, com '
    "referência inexistente, termo ausente ou atribuição fabricada; "
    '"qualifica" para afirmação aproveitável mas exagerada, imprecisa ou com '
    "selo indevido — nesse caso forneça \"texto_qualificado\" (a afirmação "
    'reescrita com a cautela devida) e/ou "nova_confianca" '
    '("consenso"|"provavel"|"discutido", rebaixando o selo); "mantem" somente '
    "para o que sobrevive ao ataque. Devolva um veredito para CADA índice, "
    "com motivo concreto. Somente JSON."
)

SYNTHESIS_INSTRUCTION = (
    "Você recebe as âncoras e os blocos já verificados de um estudo. Escreva a "
    "síntese usando SOMENTE esse material: é proibido introduzir afirmações "
    "novas, referências novas ou fatos que não estejam nas âncoras ou nos "
    "blocos. Se um bloco falhou ou um ponto ficou em aberto, declare isso em "
    "interpretive_context.interpretive_limits, em linguagem editorial para o "
    "leitor (nunca mencione etapas, blocos ou bastidores de geração), em vez de preencher a lacuna. "
    "Título claro e fiel: nunca desloque o objeto da fé nem troque o verbo do texto por esperteza confusa (se Deus manda contar as estrelas e confiar nele, não escreva “crê nas estrelas”); lido sozinho, sujeito, objeto da confiança e promessa precisam estar certos. "
    'JSON: {"title": str, "subtitle": str, "visual_purpose": str (campo '
    "interno, nunca exibido ao leitor: o que uma eventual ilustração deve "
    "representar visualmente, sem linguagem meta sobre infográfico e sem "
    "repetir a tese), "
    '"summary": str (resumo do estudo, '
    "diferente da tese das âncoras e sem copiá-la), "
    '"interpretive_context": {"literary_context": str, "book_context": str, '
    '"speaker_and_audience": str, "historical_cultural_context": str, '
    '"geographical_context": str, "biblical_canonical_context": str, '
    '"theological_context": str, "original_meaning": str, '
    '"interpretive_limits": str}, '
    '"development": [{"reference": "versículo", "observation": str, '
    '"reasoning": str, "interpretation": str, "limits": str}] (etapas que '
    "costuram os blocos na ordem do texto; cada reference deve ser uma âncora "
    "presente nos blocos ou na estrutura), "
    '"alternative_readings": [{"reading": str, "arguments": str, '
    '"assessment": str}] (somente debates reais e pertinentes ao sentido '
    'desta passagem, sem pauta de formação/autoria nem oposição autor '
    'bíblico × leituras recentes; sem '
    "reciclar tradições/tópicos; lista vazia se não houver)}. Cada campo "
    "só acrescenta sua função: summary conta o arco sem copiar a tese; "
    "contexto situa sem repetir análise; development raciocina sem virar "
    "structure nem aplicação."
)

# ---------------------------------------------------------------------------
# Esquemas das etapas (normalização local via _parse/_normalize_value).
# ---------------------------------------------------------------------------

_STR = {"type": "string"}
_STR_LIST = {"type": "array", "items": {"type": "string"}}


def _obj(properties):
    return {
        "type": "object",
        "properties": properties,
        "required": list(properties),
        "additionalProperties": False,
    }


def _arr(item_properties):
    return {"type": "array", "items": _obj(item_properties)}


ANCHORS_SCHEMA = _obj({
    "pergunta_central": _STR,
    "tese": _STR,
    "estrutura": _arr({"referencia": _STR, "titulo": _STR, "funcao_no_argumento": _STR}),
    "entidades": _arr({"nome": _STR, "papel_no_texto": _STR, "nota": _STR}),
    "decisoes_interpretativas": _STR_LIST,
    "pontos_discutidos": _STR_LIST,
    "contexto_anterior": _arr({
        "referencia": _STR, "acontecimento": _STR, "conexao": _STR,
    }),
})

_BLOCK_ITEM_SCHEMAS = {
    "contexto_historico": {"afirmacao": _STR, "ancora": _STR, "confianca": _STR,
        "lugares": _arr({"nome": _STR, "nota": _STR})},
    "analise_literaria": {"observacao": _STR, "ancora": _STR, "confianca": _STR,
        "ecos": _arr({"referencia_anterior": _STR, "referencia_atual": _STR,
                      "detalhe": _STR, "significado": _STR})},
    "teologia": {"tema": _STR, "analise": _STR, "ancora": _STR, "confianca": _STR},
    "linguas_originais": {
        "termo": _STR, "transliteracao": _STR, "sentido": _STR,
        "forma_gramatical": _STR, "nota_traducao": _STR,
        "relevancia": _STR, "ancora": _STR, "confianca": _STR,
    },
    "tradicoes": {
        "ponto": _STR,
        "posicoes": _arr({"posicao": _STR, "defensores": _STR}),
        "ancora": _STR, "confianca": _STR,
    },
    "aplicacao": {"aplicacao": _STR, "base_no_texto": _STR, "ancora": _STR, "confianca": _STR},
}

BLOCK_SCHEMAS = {
    name: _obj({
        spec["items_key"]: _arr(_BLOCK_ITEM_SCHEMAS[name]),
        "discordancia_das_ancoras": _STR_LIST,
        "limites": _STR_LIST,
    })
    for name, spec in BLOCK_SPECS.items()
}

VERIFICATION_SCHEMA = _obj({
    "vereditos": _arr({
        "indice": {"type": "integer"},
        "veredito": _STR,
        "motivo": _STR,
        "texto_qualificado": _STR,
        "nova_confianca": _STR,
    }),
})

SYNTHESIS_SCHEMA = _obj({
    "title": _STR,
    "subtitle": _STR,
    "visual_purpose": _STR,
    "summary": _STR,
    "interpretive_context": deepcopy(
        STUDY_RESPONSE_SCHEMA["properties"]["interpretive_context"]
    ),
    "development": deepcopy(
        STUDY_RESPONSE_SCHEMA["properties"]["exegetical_analysis"]["properties"]["development"]
    ),
    "alternative_readings": deepcopy(
        STUDY_RESPONSE_SCHEMA["properties"]["exegetical_analysis"]["properties"]["alternative_readings"]
    ),
})

_GENERIC_QUESTIONS = {
    "qual é a mensagem central do trecho em seu contexto?",
    "qual é a mensagem central da passagem?",
    "qual é a mensagem central do texto?",
    "qual é a mensagem central?",
    "o que o texto ensina?",
    "o que esta passagem ensina?",
    "qual é o tema da passagem?",
}
_GENERIC_QUESTION_RE = re.compile(
    r"^qual (é|e) a mensagem central\b|^o que (o texto|a passagem|este trecho) ensina\??$",
    re.IGNORECASE,
)

_CONFIDENCE_ALIASES = {
    "consenso": "consenso", "estabelecido": "consenso",
    "well_attested": "consenso", "clear": "consenso", "alto": "consenso",
    "provavel": "provavel", "plausible": "provavel", "probable": "provavel",
    "medio": "provavel",
    "discutido": "discutido", "disputed": "discutido",
    "unverified": "discutido", "baixo": "discutido",
}
_HISTORICAL_CONFIDENCE = {
    "consenso": "estabelecido", "provavel": "provável", "discutido": "discutido",
}

# Livros/abreviações em português para extrair referências cruzadas das
# afirmações mantidas. Só extrai; quem valida é o validador em código.
_BOOK_TOKENS = (
    "Gênesis|Êxodo|Levítico|Números|Deuteronômio|Josué|Juízes|Rute|"
    "1Samuel|2Samuel|1Reis|2Reis|1Crônicas|2Crônicas|Esdras|Neemias|Ester|"
    "Jó|Salmos|Salmo|Provérbios|Eclesiastes|Cantares|Isaías|Jeremias|"
    "Lamentações|Ezequiel|Daniel|Oseias|Joel|Amós|Obadias|Jonas|Miqueias|"
    "Naum|Habacuque|Sofonias|Ageu|Zacarias|Malaquias|Mateus|Marcos|Lucas|"
    "João|Atos|Romanos|1Coríntios|2Coríntios|Gálatas|Efésios|Filipenses|"
    "Colossenses|1Tessalonicenses|2Tessalonicenses|1Timóteo|2Timóteo|Tito|"
    "Filemom|Hebreus|Tiago|1Pedro|2Pedro|1João|2João|3João|Judas|Apocalipse|"
    "Gn|Êx|Lv|Nm|Dt|Js|Jz|Rt|1Sm|2Sm|1Rs|2Rs|1Cr|2Cr|Ed|Ne|Et|Sl|Pv|Ec|"
    "Ct|Is|Jr|Lm|Ez|Dn|Os|Jl|Am|Ob|Jn|Mq|Na|Hc|Sf|Ag|Zc|Ml|Mt|Mc|Lc|Jo|"
    "At|Rm|1Co|2Co|Gl|Ef|Fp|Cl|1Ts|2Ts|1Tm|2Tm|Tt|Fm|Hb|Tg|1Pe|2Pe|"
    "1Jo|2Jo|3Jo|Jd|Ap"
)
_REFERENCE_RE = re.compile(
    r"\b(?:" + _BOOK_TOKENS + r")\s*\d{1,3}\s*[:.,]\s*\d{1,3}(?:\s*[-–]\s*\d{1,3})?\b"
)


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------

def _strip_accents(text):
    return "".join(
        ch for ch in unicodedata.normalize("NFKD", str(text))
        if not unicodedata.combining(ch)
    )


def _clean(value):
    return str(value or "").strip()


def _clean_list(values):
    result, seen = [], set()
    for value in values or []:
        text = _clean(value)
        if text and text.casefold() not in seen:
            seen.add(text.casefold())
            result.append(text)
    return result


def _scrub(text, api_key):
    """Remove a chave de API de qualquer texto que vá para metadados/limites."""
    text = str(text or "")
    if api_key:
        text = text.replace(str(api_key), "[chave omitida]")
    return text


def _notify(progress_callback, stage, detail):
    if progress_callback is None:
        return
    try:
        progress_callback(stage, detail)
    except Exception:
        pass  # Callback de progresso nunca derruba a geração.


def _canonical_confidence(value):
    key = _strip_accents(_clean(value)).casefold()
    return _CONFIDENCE_ALIASES.get(key, "discutido")


def _item_anchor(block_name, item):
    spec = BLOCK_SPECS[block_name]
    return _clean(item.get(spec["anchor_field"]) or item.get("ancora") or item.get("base_no_texto"))


def _item_text(block_name, item):
    return _clean(item.get(BLOCK_SPECS[block_name]["main_field"]))


def _item_full_text(block_name, item):
    parts = []
    for key in ("tema", "ponto", "termo", "transliteracao", "afirmacao",
                "observacao", "analise", "sentido", "relevancia", "aplicacao"):
        if _clean(item.get(key)):
            parts.append(_clean(item.get(key)))
    for posicao in item.get("posicoes") or []:
        if isinstance(posicao, dict):
            parts.append(_clean(posicao.get("posicao")))
            parts.append(_clean(posicao.get("defensores")))
    parts.append(_item_anchor(block_name, item))
    return " ".join(part for part in parts if part)


def _with_anchor(text, anchor):
    text = _clean(text)
    anchor = _clean(anchor)
    if anchor and anchor.casefold() not in text.casefold():
        return f"{text} ({anchor})"
    return text


def _short_title(text, fallback):
    words = _clean(text).split()
    if not words:
        return fallback
    title = " ".join(words[:7])
    return title[:1].upper() + title[1:] + ("…" if len(words) > 7 else "")


def _detect_language(term):
    for ch in str(term or ""):
        code = ord(ch)
        if 0x0370 <= code <= 0x03FF or 0x1F00 <= code <= 0x1FFF:
            return "greek"
        if 0x0590 <= code <= 0x05FF:
            return "hebrew"
    return None


def _problem_strings(result):
    """Normaliza o retorno dos validadores (lista de str/dict, str, None...)."""
    if result is None or result is True:
        return []
    if result is False:
        return ["validador reprovou sem detalhar o problema"]
    if isinstance(result, str):
        return [result.strip()] if result.strip() else []
    if isinstance(result, dict):
        for key in ("problema", "mensagem", "descricao", "description", "message", "erro"):
            if _clean(result.get(key)):
                ref = _clean(result.get("referencia") or result.get("reference"))
                return [f"{ref}: {result[key]}" if ref else _clean(result[key])]
        return [json.dumps(result, ensure_ascii=False)] if result else []
    if isinstance(result, (list, tuple)):
        problems = []
        for entry in result:
            problems.extend(_problem_strings(entry))
        return problems
    return [str(result)]


def _validator_available():
    return validate_text_references is not None and completeness_gate is not None


def _gate_problems_from_validator(candidate, stage):
    """Problemas do completeness_gate pertinentes a esta etapa.

    Problemas sobre campos que a etapa não controla (ex.: geography vazio na
    síntese, title vazio nas âncoras) são ignorados aqui porque regenerar a
    etapa não os corrigiria; eles continuam visíveis via limitations/metadata
    quando relevantes.
    """
    if completeness_gate is None:
        return [], []
    try:
        problems = _problem_strings(completeness_gate(candidate))
    except Exception as exc:  # Validador quebrado não vira fallback silencioso:
        return [], [f"completeness_gate levantou {type(exc).__name__}: {exc}"]
    if stage == "ancoras":
        allowed = ("pergunta", "question", "tese", "thesis", "ancora",
                   "estrutura", "structure", "generica", "generic")
    else:
        allowed = ("titulo", "title", "resumo", "summary", "tese", "thesis",
                   "pergunta", "question", "sintese", "synthesis",
                   "desenvolvimento", "development", "interpretive",
                   "generica", "generic")
    relevant, ignored = [], []
    for problem in problems:
        normalized = _strip_accents(problem).casefold()
        (relevant if any(token in normalized for token in allowed) else ignored).append(problem)
    return relevant, ignored


def _is_generic_question(question):
    normalized = " ".join(_clean(question).casefold().split())
    return (
        not normalized
        or normalized in _GENERIC_QUESTIONS
        or bool(_GENERIC_QUESTION_RE.match(normalized))
    )


def _same_text(a, b):
    def norm(text):
        return re.sub(r"\W+", " ", _clean(text).casefold()).strip()
    return bool(norm(a)) and norm(a) == norm(b)


def _anchors_gate_problems(anchors):
    """Portão das âncoras avaliado SÓ sobre as âncoras.

    Não chama o completeness_gate do estudo completo: nesta etapa o estudo
    ainda não existe, e problemas de campos de estudo (síntese vazia, campos
    vazios) são espúrios aqui e só geravam ruído/regeneração inútil.
    """
    problems = []
    if _is_generic_question(anchors.get("pergunta_central")):
        problems.append("pergunta_central vazia ou genérica")
    if not _clean(anchors.get("tese")):
        problems.append("tese vazia")
    elif _same_text(anchors.get("tese"), anchors.get("pergunta_central")):
        problems.append("tese igual à pergunta central")
    if not anchors.get("estrutura"):
        problems.append("estrutura vazia")
    elif any(not _clean(item.get("referencia"))
             for item in anchors.get("estrutura") or []):
        problems.append("estrutura com etapa sem referência")
    if not anchors.get("entidades"):
        problems.append("entidades vazias")
    return problems, []


def _synthesis_gate_problems(synthesis, anchors, candidate):
    problems = []
    if not _clean(synthesis.get("title")):
        problems.append("title vazio na síntese")
    if not _clean(synthesis.get("summary")):
        problems.append("summary vazio na síntese")
    elif _same_text(synthesis.get("summary"), anchors.get("tese")):
        problems.append("tese igual ao resumo (summary copia a tese das âncoras)")
    if _is_generic_question(anchors.get("pergunta_central")):
        problems.append("pergunta_central vazia ou genérica")
    if not synthesis.get("development"):
        problems.append("development vazio na síntese")
    context = synthesis.get("interpretive_context") or {}
    if not any(_clean(value) for value in context.values()):
        problems.append("interpretive_context vazio na síntese")
    relevant, ignored = _gate_problems_from_validator(candidate, "sintese")
    return problems + relevant, ignored



def _anchors_richness(anchors):
    return (
        len(_clean(anchors.get("pergunta_central")))
        + len(_clean(anchors.get("tese")))
        + 40 * len(anchors.get("estrutura") or [])
        + 20 * len(anchors.get("entidades") or [])
    )


def _synthesis_richness(synthesis):
    context = synthesis.get("interpretive_context") or {}
    return (
        len(_clean(synthesis.get("title")))
        + len(_clean(synthesis.get("summary")))
        + 60 * len(synthesis.get("development") or [])
        + sum(len(_clean(v)) for v in context.values())
    )


def _anchors_minimum(anchors):
    return bool(
        _clean(anchors.get("pergunta_central"))
        and _clean(anchors.get("tese"))
        and anchors.get("estrutura")
    )


def _synthesis_minimum(synthesis):
    return bool(
        _clean(synthesis.get("title"))
        and _clean(synthesis.get("summary"))
        and synthesis.get("development")
    )


# Teto do prompt (mensagem do usuário) da síntese, em caracteres. A síntese
# NÃO recebe o texto integral da passagem nem os blocos em JSON integral:
# recebe âncoras resumidas + itens verificados em forma curta. Payload
# grande já rendeu HTTP 400 (página HTML) do Gemini após ~60 min de
# geração, perdendo todos os blocos — entrada compacta e limitada é defesa.
SYNTHESIS_PROMPT_MAX_CHARS = 24000
# Esperas entre rodadas extras da síntese (além da correção interna de
# _call_stage e dos retries do cliente). Testes zeram via monkeypatch.
SYNTHESIS_RETRY_DELAYS = (5.0, 15.0)


def _truncate_text(text, limit):
    text = " ".join(_clean(text).split())
    if len(text) <= limit:
        return text
    cut = text[: max(0, limit - 1)].rsplit(" ", 1)[0].rstrip(" ,;:")
    return (cut or text[: max(0, limit - 1)]) + "…"


def _compact_item_line(block_name, item, cap):
    """Item verificado em uma linha curta: âncora, selo e texto essencial."""
    segments = []
    for key in ("tema", "ponto", "termo", "transliteracao", "afirmacao",
                "observacao", "analise", "sentido", "relevancia", "aplicacao"):
        value = _clean(item.get(key))
        if value and value not in segments:
            segments.append(value)
    positions = [
        f"{_clean(p.get('posicao'))} ({_clean(p.get('defensores'))})"
        if _clean(p.get("defensores")) else _clean(p.get("posicao"))
        for p in item.get("posicoes") or [] if isinstance(p, dict)
    ]
    positions = [p for p in positions if p.strip(" ()")]
    if positions:
        segments.append("Posições: " + "; ".join(positions))
    anchor = _item_anchor(block_name, item) or "sem referência"
    confidence = _canonical_confidence(item.get("confianca"))
    body = _truncate_text(" — ".join(segments), cap)
    return f"- [{anchor}] ({confidence}) {body}"


def _compact_synthesis_prompt(anchors, kept_blocks, block_state,
                              incomplete_blocks, header):
    """Prompt da síntese compacto e limitado (sem texto integral).

    Âncoras resumidas + itens verificados em linhas curtas. Se o material
    passar do teto, o corte por item aperta progressivamente; em último
    caso o material é truncado preservando a instrução final.
    """
    def build(cap):
        lines = [
            "ETAPA: sintese",
            "",
            f"{header}.",
            "",
            "Âncoras do estudo (resumo):",
            f"- Pergunta central: {_truncate_text(anchors.get('pergunta_central'), 500)}",
            f"- Tese: {_truncate_text(anchors.get('tese'), 800)}",
            "- Estrutura:",
        ]
        for item in anchors.get("estrutura") or []:
            lines.append(
                f"  - {_clean(item.get('referencia'))} — "
                f"{_truncate_text(item.get('titulo'), 120)}: "
                f"{_truncate_text(item.get('funcao_no_argumento'), cap)}"
            )
        entities = [
            f"{_clean(item.get('nome'))} ({_truncate_text(item.get('papel_no_texto'), 140)})"
            for item in anchors.get("entidades") or [] if _clean(item.get("nome"))
        ]
        if entities:
            lines.append("- Entidades: " + "; ".join(entities))
        for label, key in (
            ("Decisões interpretativas", "decisoes_interpretativas"),
            ("Pontos discutidos", "pontos_discutidos"),
        ):
            values = [_truncate_text(v, cap) for v in anchors.get(key) or [] if _clean(v)]
            if values:
                lines.append(f"- {label}: " + "; ".join(values))
        lines += ["", "Material verificado (única fonte permitida além das âncoras):"]
        for name in BLOCK_ORDER:
            if block_state[name]["estado"] == "falhou":
                continue
            lines.append(f"\n[{BLOCK_SPECS[name]['label']}]")
            for item in kept_blocks.get(name) or []:
                if isinstance(item, dict):
                    lines.append(_compact_item_line(name, item, cap))
            for label, key in (
                ("Discordâncias registradas", "discordancias"),
                ("Limites declarados", "limites"),
            ):
                values = [
                    _truncate_text(v, 220)
                    for v in block_state[name].get(key) or [] if _clean(v)
                ]
                if values:
                    lines.append(f"- {label}: " + "; ".join(values))
        if incomplete_blocks:
            absent = ", ".join(
                BLOCK_SPECS[name]["label"] for name in incomplete_blocks
            )
            lines.append(
                f"\nDimensões ausentes neste estudo: {absent}. Declare a "
                "ausência em linguagem editorial, sem preencher a lacuna."
            )
        return "\n".join(lines)

    for cap in (420, 300, 200, 130, 80):
        material = build(cap)
        prompt = f"{material}\n\n{SYNTHESIS_INSTRUCTION}"
        if len(prompt) <= SYNTHESIS_PROMPT_MAX_CHARS:
            return prompt
    # Último recurso: trunca o material, nunca a instrução.
    budget = SYNTHESIS_PROMPT_MAX_CHARS - len(SYNTHESIS_INSTRUCTION) - 80
    material = build(80)[:budget].rstrip()
    return (
        f"{material}\n[material resumido por limite de tamanho]\n\n"
        f"{SYNTHESIS_INSTRUCTION}"
    )


def _minimal_synthesis(anchors, passage_label):
    """Síntese mínima montada das âncoras, sem chamada de IA.

    Rede final: se a etapa de síntese falhar após os retries (ou nenhuma
    candidata passar no mínimo), o estudo nasce com título/resumo/
    desenvolvimento derivados das âncoras — os blocos verificados, que são
    o conteúdo caro, jamais se perdem por falha da síntese.
    """
    structure = [
        item for item in anchors.get("estrutura") or []
        if _clean(item.get("referencia")) or _clean(item.get("titulo"))
    ]
    development = [
        {
            "reference": _clean(item.get("referencia")) or _clean(passage_label),
            "observation": _clean(item.get("titulo")),
            "reasoning": _clean(item.get("funcao_no_argumento")),
            "interpretation": (
                "Etapa do percurso do texto em direção à tese do estudo."
            ),
            "limits": "Conferir esta etapa diretamente no texto da passagem.",
        }
        for item in structure
    ]
    if not development:
        development = [{
            "reference": _clean(passage_label),
            "observation": _clean(anchors.get("pergunta_central")),
            "reasoning": _clean(anchors.get("tese")),
            "interpretation": (
                "Etapa do percurso do texto em direção à tese do estudo."
            ),
            "limits": "Conferir esta etapa diretamente no texto da passagem.",
        }]
    titles = [t for t in (_clean(i.get("titulo")) for i in structure) if t]
    if titles:
        summary = (
            "O estudo percorre " + "; ".join(titles[:6])
            + ", para responder à pergunta central e sustentar a tese "
              "apresentada na análise."
        )
    else:
        summary = (
            "O estudo responde à pergunta central a partir do texto da "
            "passagem e sustenta a tese apresentada na análise."
        )
    discussed = _clean_list(anchors.get("pontos_discutidos"))
    return {
        "title": f"Estudo de {_clean(passage_label)}" if _clean(passage_label)
                 else "Estudo da passagem",
        "subtitle": _truncate_text(anchors.get("pergunta_central"), 160),
        "visual_purpose": "",
        "summary": summary,
        "interpretive_context": {
            "literary_context": "",
            "book_context": "",
            "speaker_and_audience": "",
            "historical_cultural_context": "",
            "geographical_context": "",
            "biblical_canonical_context": "",
            "theological_context": "",
            "original_meaning": "",  # nunca copiar a tese: sentido original vazio é omitido na tela
            "interpretive_limits": (
                "; ".join(discussed) if discussed else
                "Pontos em aberto devem ser conferidos no texto antes da "
                "publicação."
            ),
        },
        "development": development,
        "alternative_readings": [],
    }


def _better_candidate(current, current_problems, current_richness,
                      new, new_problems, new_richness):
    """Melhor candidata: menos problemas do portão; empate, a mais rica."""
    if len(new_problems) != len(current_problems):
        return len(new_problems) < len(current_problems)
    return new_richness > current_richness


# ---------------------------------------------------------------------------
# Chamada de etapa com uma correção
# ---------------------------------------------------------------------------

def _canonicalize_payload(value):
    """Tolerância a acentos/aliases nas chaves e selos devolvidos pelo modelo."""
    if isinstance(value, dict):
        result = {}
        for key, item in value.items():
            new_key = _strip_accents(str(key)).strip()
            if new_key in ("grego", "hebraico", "aramaico", "forma_original", "original"):
                new_key = "termo"
            elif new_key == "discordancias_das_ancoras":
                new_key = "discordancia_das_ancoras"
            elif new_key in ("resultados", "verificacoes") and "vereditos" not in value:
                new_key = "vereditos"
            if new_key in ("confianca", "nova_confianca", "veredito") and isinstance(item, str):
                item = _strip_accents(item).strip().casefold()
            result[new_key] = _canonicalize_payload(item)
        return result
    if isinstance(value, list):
        return [_canonicalize_payload(item) for item in value]
    return value



_MAIN_TEXT_KEYS = (
    "texto", "afirmacao", "observacao", "analise", "aplicacao", "descricao",
    "description", "conteudo", "content", "nome", "titulo", "title",
    "posicao", "ponto", "tema", "valor", "value", "resumo", "summary",
)


def _default_for(schema):
    kind = (schema or {}).get("type")
    if kind == "object":
        return {k: _default_for(v) for k, v in (schema.get("properties") or {}).items()}
    if kind == "array":
        return []
    if kind == "integer":
        return 0
    return ""


def _main_text(value):
    """Texto principal de um objeto/lista onde se esperava string."""
    if isinstance(value, dict):
        for key in _MAIN_TEXT_KEYS:
            if isinstance(value.get(key), str) and value[key].strip():
                return value[key]
        for item in value.values():
            if isinstance(item, str) and item.strip():
                return item
        return ""
    if isinstance(value, list):
        parts = [_main_text(item) for item in value]
        return "; ".join(part for part in parts if part)
    if value is None or isinstance(value, bool):
        return ""
    return str(value)


def _is_empty_coerced(value):
    if isinstance(value, dict):
        return all(_is_empty_coerced(v) for v in value.values())
    if isinstance(value, list):
        return not value
    return not str(value or "").strip()


def _coerce_to_schema(value, schema, path, adjustments):
    """Normalização tolerante: formato divergente não derruba a etapa.

    Preenche campo ausente com o padrão do tipo, converte tipos óbvios
    (string única onde espera lista, objeto onde espera string usando o
    campo principal, número onde espera string/inteiro), desembrulha objeto
    aninhado (``{"ancoras": {...}}``) e descarta item de lista malformado ou
    vazio. Cada ajuste é registrado em ``adjustments`` para a proveniência.
    Conteúdo oco continua sendo reprovado pelo portão de completude.
    """
    schema = schema or {}
    kind = schema.get("type")
    label = path or "(raiz)"

    if kind == "object":
        properties = schema.get("properties") or {}
        if isinstance(value, list):
            dicts = [item for item in value if isinstance(item, dict)]
            array_props = [k for k, v in properties.items() if v.get("type") == "array"]
            if len(array_props) == 1 and not (len(dicts) == 1 and len(value) == 1):
                adjustments.append(f"{label}: lista solta embrulhada em '{array_props[0]}'")
                value = {array_props[0]: value}
            elif dicts:
                adjustments.append(f"{label}: lista desembrulhada para objeto")
                value = dicts[0]
            else:
                adjustments.append(f"{label}: lista sem objeto descartada")
                value = {}
        if not isinstance(value, dict):
            if value not in (None, ""):
                adjustments.append(
                    f"{label}: {type(value).__name__} onde esperava objeto; usando padrão vazio"
                )
            value = {}
        # Desembrulha {"ancoras": {...}} / {"resultado": {...}} quando nenhuma
        # chave esperada está presente e há um único objeto aninhado útil.
        if properties and not any(key in value for key in properties):
            nested = [v for v in value.values() if isinstance(v, dict)
                      and any(key in v for key in properties)]
            if len(nested) == 1:
                adjustments.append(f"{label}: objeto aninhado desembrulhado")
                value = nested[0]
        result = {}
        for key, child in properties.items():
            child_path = f"{path}.{key}" if path else key
            if key not in value or value[key] is None:
                adjustments.append(f"{child_path}: campo ausente preenchido com padrão")
                result[key] = _default_for(child)
            else:
                result[key] = _coerce_to_schema(value[key], child, child_path, adjustments)
        extra = [key for key in value if key not in properties]
        if extra:
            adjustments.append(f"{label}: campos desconhecidos descartados: {', '.join(extra)}")
        return result

    if kind == "array":
        item_schema = schema.get("items") or {}
        if isinstance(value, dict):
            adjustments.append(f"{label}: objeto único convertido em lista de um item")
            value = [value]
        elif isinstance(value, str):
            adjustments.append(f"{label}: string única convertida em lista")
            value = [value] if value.strip() else []
        elif value is None:
            value = []
        elif not isinstance(value, list):
            adjustments.append(f"{label}: {type(value).__name__} convertido em lista")
            value = [value]
        result = []
        for index, item in enumerate(value):
            if item is None or (isinstance(item, str) and not item.strip()):
                adjustments.append(f"{label}[{index}]: item malformado/vazio descartado")
                continue
            coerced = _coerce_to_schema(item, item_schema, f"{label}[{index}]", adjustments)
            if _is_empty_coerced(coerced):
                adjustments.append(f"{label}[{index}]: item sem conteúdo aproveitável descartado")
                continue
            result.append(coerced)
        return result

    if kind == "integer":
        if isinstance(value, bool) or value is None:
            adjustments.append(f"{label}: valor inválido convertido para 0")
            return 0
        if isinstance(value, int):
            return value
        try:
            coerced = int(float(str(value).strip()))
        except (TypeError, ValueError):
            adjustments.append(f"{label}: {value!r} não é inteiro; convertido para 0")
            return 0
        adjustments.append(f"{label}: {type(value).__name__} convertido para inteiro")
        return coerced

    # string (e tipos desconhecidos tratados como string)
    if isinstance(value, str):
        return value
    if value is None:
        return ""
    coerced = _main_text(value)
    adjustments.append(
        f"{label}: {type(value).__name__} onde esperava string; usado texto principal"
    )
    return coerced


def _parse_stage(raw, label, schema, adjustments=None):
    cleaned = str(raw or "").strip()
    if cleaned.startswith("```"):
        cleaned = "\n".join(
            line for line in cleaned.splitlines() if not line.strip().startswith("```")
        )
    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"A etapa {label} não retornou JSON válido.") from exc
    if not isinstance(data, (dict, list)):
        raise RuntimeError(f"A etapa {label} retornou formato inválido.")
    local_adjustments = adjustments if adjustments is not None else []
    coerced = _coerce_to_schema(
        _canonicalize_payload(data), schema, "", local_adjustments,
    )
    # _parse/_normalize_value segue como rede final (enums conservadores etc.).
    return _parse(json.dumps(coerced, ensure_ascii=False), label, schema)


def _call_stage(base_url, api_key, model, stage, label, system, user, schema,
                max_tokens, stages_log, format_adjustments=None):
    """Uma chamada + uma correção (JSON inválido ou erro de rede)."""
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ]
    last_error = None
    for attempt in (1, 2):
        started = time.monotonic()
        raw = None
        try:
            raw = chat_completion(
                base_url, api_key, model, messages,
                timeout=300, response_schema=schema, max_completion_tokens=max_tokens,
            )
            stage_adjustments = []
            parsed = _parse_stage(raw, label, schema, stage_adjustments)
            if stage_adjustments and format_adjustments is not None:
                format_adjustments.append({"stage": stage, "ajustes": stage_adjustments})
        except Exception as exc:
            stages_log.append({
                "stage": stage,
                "duration_s": round(time.monotonic() - started, 3),
                "status": "falhou",
                "attempt": attempt,
            })
            last_error = exc
            if attempt == 1:
                if raw is not None:
                    messages = messages + [
                        {"role": "assistant", "content": raw},
                        {"role": "user", "content": (
                            "Corrija somente a resposta anterior. O problema foi: "
                            f"{exc}. Retorne novamente o objeto JSON completo desta "
                            "mesma etapa, no formato pedido, sem texto fora do JSON."
                        )},
                    ]
                continue
            raise
        stages_log.append({
            "stage": stage,
            "duration_s": round(time.monotonic() - started, 3),
            "status": "ok",
            "attempt": attempt,
        })
        return parsed
    raise RuntimeError(f"A etapa {label} falhou: {last_error}")  # pragma: no cover


# ---------------------------------------------------------------------------
# Verificação adversarial + validador de referências
# ---------------------------------------------------------------------------


# Esperas entre novas tentativas da verificação (falha de rede/timeout/5xx).
# Constante de módulo para os testes zerarem a espera via monkeypatch.
VERIFICATION_RETRY_DELAYS = (5.0, 15.0, 30.0)
BLOCK_RETRY_DELAYS = (20.0, 45.0)  # rodadas extras de regeneração de bloco


def _call_verification_with_retry(base_url, api_key, model, stage, label,
                                  system, user, max_tokens, stages_log,
                                  format_adjustments=None):
    """Verificação com retry: falha transitória não descarta conteúdo.

    ``_call_stage`` já tenta uma correção; aqui repetimos a chamada inteira
    com espera crescente. Só levanta após esgotar as tentativas — e quem
    chama decide manter os itens como não verificados, nunca descartá-los.
    """
    last_error = None
    for attempt, delay in enumerate((0.0,) + VERIFICATION_RETRY_DELAYS):
        if delay:
            time.sleep(delay)
        try:
            return _call_stage(
                base_url, api_key, model, stage, label, system, user,
                VERIFICATION_SCHEMA, max_tokens, stages_log, format_adjustments,
            )
        except Exception as exc:
            last_error = exc
    raise last_error


ANCHORS_VERIFICATION_SYSTEM = (
    "Você é um revisor adversarial das âncoras de um estudo. Confira cada "
    "item numerado (entidade, etapa da estrutura, decisão interpretativa ou "
    "ponto discutido) contra o texto integral da passagem, tentando "
    "derrubá-lo: a entidade realmente aparece ou é mencionada, com esse nome "
    "e esse papel? Nome ou dado importado de outro livro/evangelho sem aviso "
    "(ex.: nomear quem o texto não nomeia)? Dois personagens fundidos num só "
    "como se fosse fato, quando o texto não os identifica? Ação atribuída "
    "que o texto não narra (ex.: tocar, dizer ou ir onde não está escrito)? "
    "Referência da estrutura existe e cobre o que o título afirma? Decisão "
    "interpretativa apresentada como dado do texto? "
    'Vereditos: "remove" para item falso ou sem base no texto; "qualifica" '
    "para item aproveitável com ressalva — forneça \"texto_qualificado\" com "
    "a redação cautelosa (para entidade, o papel no texto já qualificado, "
    "avisando o que vem de outro texto ou é identificação discutida); "
    '"mantem" somente para o que sobrevive ao ataque. Um veredito para CADA '
    "índice, com motivo concreto. Somente JSON."
)


def _anchors_verification_items(anchors):
    """Achata âncoras verificáveis numa lista indexada (tipo, índice, texto)."""
    entries = []
    for index, item in enumerate(anchors.get("entidades") or []):
        entries.append({
            "tipo": "entidade", "posicao": index,
            "texto": f"{_clean(item.get('nome'))}: {_clean(item.get('papel_no_texto'))}",
        })
    for index, item in enumerate(anchors.get("estrutura") or []):
        entries.append({
            "tipo": "estrutura", "posicao": index,
            "texto": (f"{_clean(item.get('referencia'))} — {_clean(item.get('titulo'))}: "
                      f"{_clean(item.get('funcao_no_argumento'))}"),
        })
    for index, text in enumerate(anchors.get("decisoes_interpretativas") or []):
        entries.append({"tipo": "decisao_interpretativa", "posicao": index,
                        "texto": _clean(text)})
    for index, text in enumerate(anchors.get("pontos_discutidos") or []):
        entries.append({"tipo": "ponto_discutido", "posicao": index,
                        "texto": _clean(text)})
    for index, item in enumerate(anchors.get("contexto_anterior") or []):
        if isinstance(item, dict):
            entries.append({
                "tipo": "contexto_anterior", "posicao": index,
                "texto": (f"{_clean(item.get('referencia'))} — "
                          f"{_clean(item.get('acontecimento'))} "
                          f"{_clean(item.get('conexao'))}"),
            })
    return entries


def _apply_anchors_verification(anchors, verdicts, provenance, sources, limitations):
    """Aplica vereditos às âncoras: remove/qualifica com registro."""
    entries = _anchors_verification_items(anchors)
    by_index, invalid = {}, 0
    for verdict in verdicts or []:
        try:
            index = int(verdict.get("indice"))
        except (TypeError, ValueError):
            invalid += 1
            continue
        if index in by_index or not (0 <= index < len(entries)):
            invalid += 1
            continue
        by_index[index] = verdict

    stats = {"avaliados": len(entries), "mantidos": 0, "qualificados": 0,
             "removidos": 0, "sem_veredito": 0, "vereditos_invalidos": invalid}
    removed = {"entidade": set(), "estrutura": set(),
               "decisao_interpretativa": set(), "ponto_discutido": set(),
               "contexto_anterior": set()}
    for index, entry in enumerate(entries):
        verdict = by_index.get(index)
        if verdict is None:
            stats["sem_veredito"] += 1
            provenance.append({
                "etapa": "ancoras", "indice": index,
                "evento": "ancora_sem_veredito", "tipo": entry["tipo"],
                "texto": entry["texto"],
            })
            sources.append(
                f"Conferir no texto antes de publicar: {entry['texto']}"
            )
            continue
        decision = _strip_accents(_clean(verdict.get("veredito"))).casefold()
        motivo = _clean(verdict.get("motivo"))
        if decision == "remove":
            stats["removidos"] += 1
            removed[entry["tipo"]].add(entry["posicao"])
            provenance.append({
                "etapa": "ancoras", "indice": index,
                "evento": "ancora_removida_verificacao", "tipo": entry["tipo"],
                "motivo": motivo, "texto": entry["texto"],
            })
            limitations.append(
                "Um dado inicial do estudo foi retirado por não se sustentar "
                "no texto da passagem."
            )
            continue
        if decision == "qualifica":
            stats["qualificados"] += 1
            qualified_text = _clean(verdict.get("texto_qualificado"))
            pos = entry["posicao"]
            if qualified_text:
                if entry["tipo"] == "entidade":
                    anchors["entidades"][pos]["papel_no_texto"] = qualified_text
                elif entry["tipo"] == "estrutura":
                    anchors["estrutura"][pos]["funcao_no_argumento"] = qualified_text
                elif entry["tipo"] == "decisao_interpretativa":
                    anchors["decisoes_interpretativas"][pos] = qualified_text
                elif entry["tipo"] == "contexto_anterior":
                    anchors["contexto_anterior"][pos]["conexao"] = qualified_text
                else:
                    anchors["pontos_discutidos"][pos] = qualified_text
            provenance.append({
                "etapa": "ancoras", "indice": index,
                "evento": "ancora_qualificada_verificacao", "tipo": entry["tipo"],
                "motivo": motivo, "texto": entry["texto"],
                "texto_qualificado": qualified_text,
            })
            sources.append(
                f"Conferir nas fontes antes de publicar: {entry['texto']}"
            )
            continue
        if decision != "mantem":
            stats["vereditos_invalidos"] += 1
        stats["mantidos"] += 1

    anchors["entidades"] = [
        item for i, item in enumerate(anchors.get("entidades") or [])
        if i not in removed["entidade"]
    ]
    anchors["estrutura"] = [
        item for i, item in enumerate(anchors.get("estrutura") or [])
        if i not in removed["estrutura"]
    ]
    anchors["decisoes_interpretativas"] = [
        text for i, text in enumerate(anchors.get("decisoes_interpretativas") or [])
        if i not in removed["decisao_interpretativa"]
    ]
    anchors["pontos_discutidos"] = [
        text for i, text in enumerate(anchors.get("pontos_discutidos") or [])
        if i not in removed["ponto_discutido"]
    ]
    anchors["contexto_anterior"] = [
        item for i, item in enumerate(anchors.get("contexto_anterior") or [])
        if i not in removed["contexto_anterior"]
    ]
    return stats


def _tokens(text):
    normalized = _strip_accents(_clean(text)).casefold()
    return {t for t in re.findall(r"[a-z0-9]+", normalized) if len(t) > 2}


def _text_similarity(a, b):
    """Jaccard simples sobre palavras significativas (deduplicação)."""
    ta, tb = _tokens(a), _tokens(b)
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


_INTERNAL_READER_TOKENS = (
    "portao de completude", "regeneracao", "regenerando", "ancoras",
    "pipeline", "validators.py", "verificacao", "bastidor",
    "generation_metadata", "fallback", "schema", "json", "bloco",
    "sintese", "geracao", "dimensao", "completa-la", "completar antes",
    "etapa", "provedor", "timeout", "nao verificado", "nao verificada",
)


def _reader_clean(lines):
    """Texto do leitor sem linguagem interna de geração (bastidor fica nos
    metadados). Linhas internas são descartadas; o resto é deduplicado."""
    cleaned, seen = [], set()
    for line in _clean_list(lines):
        normalized = _strip_accents(line).casefold()
        if any(token in normalized for token in _INTERNAL_READER_TOKENS):
            continue
        key = normalized
        if key in seen:
            continue
        seen.add(key)
        cleaned.append(line)
    return cleaned


def _reader_clean_context(context):
    """Contexto interpretativo sem bastidor: campo com linguagem interna
    é esvaziado (registro completo fica em generation_metadata)."""
    if not isinstance(context, dict):
        return {}
    cleaned = {}
    for key, value in context.items():
        text = _clean(value)
        normalized = _strip_accents(text).casefold()
        if any(token in normalized for token in _INTERNAL_READER_TOKENS):
            text = ""
        cleaned[key] = text
    return cleaned


_REF_PARSE_RE = re.compile(
    r"^\s*(.+?)\s*(\d{1,3})\s*[:.,]\s*(\d{1,3})(?:\s*[-–]\s*(\d{1,3}))?\s*$"
)


def _parse_reference(reference):
    """(livro normalizado, capítulo, versículo inicial, final) ou None."""
    match = _REF_PARSE_RE.match(_clean(reference))
    if not match:
        return None
    book = _strip_accents(match.group(1)).casefold().replace(" ", "")
    chapter, start = int(match.group(2)), int(match.group(3))
    end = int(match.group(4)) if match.group(4) else start
    return book, chapter, start, max(start, end)


def _apply_verification(block_name, items, verdicts, provenance, sources, limitations):
    spec = BLOCK_SPECS[block_name]
    by_index, invalid = {}, 0
    for verdict in verdicts or []:
        try:
            index = int(verdict.get("indice"))
        except (TypeError, ValueError):
            invalid += 1
            continue
        if index in by_index or not (0 <= index < len(items)):
            invalid += 1
            continue
        by_index[index] = verdict

    kept, stats = [], {"mantidos": 0, "qualificados": 0, "removidos": 0, "sem_veredito": 0}
    for index, item in enumerate(items):
        verdict = by_index.get(index)
        if verdict is None:
            # Sem veredito, a afirmação não foi verificada: entra qualificada,
            # com o fato registrado, em vez de passar como verificada.
            stats["sem_veredito"] += 1
            stats["qualificados"] += 1
            motivo = "verificação adversarial não devolveu veredito para esta afirmação"
            kept.append(item)
            provenance.append({
                "bloco": block_name, "indice": index, "evento": "qualificado_sem_veredito",
                "motivo": motivo, "texto": _item_text(block_name, item),
            })
            sources.append(
                f"Conferir no texto antes de publicar "
                f"({_item_anchor(block_name, item) or 'sem referência'}): "
                f"{_item_text(block_name, item)}"
            )
            limitations.append(
                f"Uma afirmação de {spec['label']} merece conferência "
                "cuidadosa; trate-a com cautela e revise antes de publicar."
            )
            continue

        decision = _strip_accents(_clean(verdict.get("veredito"))).casefold()
        motivo = _clean(verdict.get("motivo"))
        if decision == "remove":
            stats["removidos"] += 1
            provenance.append({
                "bloco": block_name, "indice": index, "evento": "removido_verificacao",
                "motivo": motivo, "texto": _item_text(block_name, item),
            })
            continue
        if decision == "qualifica":
            stats["qualificados"] += 1
            qualified = dict(item)
            qualified_text = _clean(verdict.get("texto_qualificado"))
            if qualified_text and block_name != "tradicoes":
                qualified[spec["main_field"]] = qualified_text
            elif qualified_text:
                # Em tradições o campo principal é o ponto da divergência; a
                # qualificação entra como nota de avaliação, sem reescrever o ponto.
                qualified["_qualificacao"] = qualified_text
            if _clean(verdict.get("nova_confianca")):
                qualified["confianca"] = _canonical_confidence(verdict.get("nova_confianca"))
            if not qualified_text and not _clean(verdict.get("nova_confianca")):
                qualified["_qualificacao"] = motivo
            kept.append(qualified)
            provenance.append({
                "bloco": block_name, "indice": index, "evento": "qualificado_verificacao",
                "motivo": motivo, "texto": _item_text(block_name, qualified),
            })
            sources.append(
                f"Conferir nas fontes antes de publicar "
                f"({_item_anchor(block_name, qualified) or 'sem referência'}): "
                f"{_item_text(block_name, qualified)}"
            )
            limitations.append(
                f"Uma afirmação de {spec['label']} foi ajustada após "
                "conferência com o texto e merece revisão editorial."
            )
            continue
        if decision != "mantem":
            invalid += 1
        stats["mantidos"] += 1
        kept.append(item)
    stats["vereditos_invalidos"] = invalid
    return kept, stats


def _apply_reference_validator(block_name, items, provenance, limitations, state):
    """Referência inexistente apontada pelo validador remove a afirmação."""
    if validate_text_references is None:
        return items, 0
    spec = BLOCK_SPECS[block_name]
    kept, removed = [], 0
    for item in items:
        if state.get("validator_error"):
            kept.append(item)
            continue
        try:
            problems = _problem_strings(
                validate_text_references(_item_full_text(block_name, item))
            )
        except Exception as exc:
            state["validator_error"] = f"{type(exc).__name__}: {exc}"
            limitations.append(
                "As referências citadas neste estudo ainda precisam de "
                "conferência editorial."
            )
            kept.append(item)
            continue
        if problems:
            removed += 1
            provenance.append({
                "bloco": block_name, "evento": "removido_validador_referencias",
                "problemas": problems, "texto": _item_text(block_name, item),
            })
            limitations.append(
                f"Uma afirmação de {spec['label']} foi retirada por citar "
                "referência que não confere com o cânon."
            )
            continue
        kept.append(item)
    return kept, removed


def _extract_cross_references(kept_blocks, provenance, limitations, state,
                              passage_label=""):
    """Referências fora da passagem, deduplicadas (inclusive por contenção:
    Jo 21,24 dentro de Jo 21,24-25 fica só a mais ampla), sem texto de
    bastidor na relação."""
    # Intervalo da própria passagem (livro + capítulos) não é referência cruzada.
    passage_book, passage_chapters = None, set()
    label_match = re.match(r"^\s*(.+?)\s*(\d{1,3})(?:\s*[-–]\s*(\d{1,3}))?",
                           _clean(passage_label))
    if label_match:
        passage_book = _strip_accents(label_match.group(1)).casefold().replace(" ", "")
        first = int(label_match.group(2))
        last = int(label_match.group(3)) if label_match.group(3) else first
        passage_chapters = set(range(first, last + 1))

    found = []  # (parsed, reference)
    seen = set()
    for block_name in BLOCK_ORDER:
        for item in kept_blocks.get(block_name) or []:
            anchor = _item_anchor(block_name, item)
            for match in _REFERENCE_RE.finditer(_item_full_text(block_name, item)):
                reference = " ".join(match.group(0).split())
                normalized = reference.replace(":", ",").casefold()
                if normalized == anchor.replace(":", ",").casefold():
                    continue
                if normalized in seen:
                    continue
                seen.add(normalized)
                parsed = _parse_reference(reference)
                if (parsed and passage_book and parsed[0] == passage_book
                        and parsed[1] in passage_chapters):
                    continue  # Dentro da própria passagem estudada.
                if validate_text_references is not None and not state.get("validator_error"):
                    try:
                        problems = _problem_strings(validate_text_references(reference))
                    except Exception as exc:
                        state["validator_error"] = f"{type(exc).__name__}: {exc}"
                        problems = []
                    if problems:
                        provenance.append({
                            "bloco": block_name,
                            "evento": "referencia_cruzada_removida_validador",
                            "referencia": reference, "problemas": problems,
                        })
                        continue
                found.append((parsed, reference))

    # Contenção: descarta referência contida em outra mais ampla do mesmo
    # livro/capítulo (mantém a mais ampla).
    references = []
    for parsed, reference in found:
        contained = False
        if parsed:
            for other_parsed, other_reference in found:
                if other_reference == reference or not other_parsed:
                    continue
                if (other_parsed[0] == parsed[0]
                        and other_parsed[1] == parsed[1]
                        and other_parsed[2] <= parsed[2]
                        and parsed[3] <= other_parsed[3]
                        and (other_parsed[3] - other_parsed[2])
                        > (parsed[3] - parsed[2])):
                    contained = True
                    break
        if not contained:
            references.append({"reference": reference, "relationship": ""})
    if references and validate_text_references is None:
        limitations.append(
            "As referências cruzadas citadas ainda precisam de conferência "
            "editorial."
        )
    return references


# ---------------------------------------------------------------------------
# Mapeamento para o formato atual
# ---------------------------------------------------------------------------

def _map_blocks(kept_blocks, limitations, sources):
    historical, observations, topics, language_notes = [], [], [], []
    traditions, alternative_from_traditions, pastoral = [], [], []
    geography, narrative_echoes = [], []
    seen_places, seen_echoes = set(), set()

    for item in kept_blocks.get("contexto_historico") or []:
        anchor = _item_anchor("contexto_historico", item)
        historical.append({
            "title": _short_title(item.get("afirmacao"), "Contexto histórico"),
            "content": _with_anchor(item.get("afirmacao"), anchor),
            "confidence": _HISTORICAL_CONFIDENCE[_canonical_confidence(item.get("confianca"))],
        })
        for place in item.get("lugares") or []:
            if not isinstance(place, dict):
                continue
            name = _clean(place.get("nome"))
            if not name or name.casefold() in seen_places:
                continue
            seen_places.add(name.casefold())
            geography.append({
                "place_name": name,
                "modern_equivalent": "",
                "modern_region": "",
                "reference": anchor,
                "note": _clean(place.get("nota")),
                "confidence": "disputed",
                "identification_basis": "biblical_text",
                "geographic_role": "narrative_setting",
            })

    for item in kept_blocks.get("analise_literaria") or []:
        anchor = _item_anchor("analise_literaria", item)
        observations.append({
            "title": _short_title(item.get("observacao"), "Observação literária"),
            "content": _with_anchor(item.get("observacao"), anchor),
            "references": [anchor] if anchor else [],
        })
        for echo in item.get("ecos") or []:
            if not isinstance(echo, dict):
                continue
            earlier = _clean(echo.get("referencia_anterior"))
            current = _clean(echo.get("referencia_atual")) or anchor
            detail = _clean(echo.get("detalhe"))
            key = (earlier.casefold(), current.casefold(), detail.casefold())
            if not (earlier and detail) or key in seen_echoes:
                continue
            seen_echoes.add(key)
            narrative_echoes.append({
                "earlier_reference": earlier,
                "current_reference": current,
                "shared_detail": detail,
                "interpretive_significance": _clean(echo.get("significado")),
                "evidence_level": (
                    "explicit"
                    if _canonical_confidence(item.get("confianca")) == "consenso"
                    else "inference"
                ),
            })

    topic_index = {}
    for item in kept_blocks.get("teologia") or []:
        anchor = _item_anchor("teologia", item)
        topic = _clean(item.get("tema")) or "Tema teológico"
        entry = topic_index.get(topic.casefold())
        if entry is None:
            entry = {"topic": topic, "interpretations": []}
            topic_index[topic.casefold()] = entry
            topics.append(entry)
        entry["interpretations"].append({
            "position": f"Análise ancorada em {anchor}" if anchor else "Análise do texto",
            "explanation": _with_anchor(item.get("analise"), anchor),
        })

    for item in kept_blocks.get("linguas_originais") or []:
        term = _clean(item.get("termo"))
        language = _detect_language(term)
        if language is None:
            limitations.append(
                "Um termo de língua original foi omitido por não vir na "
                "forma original conferível."
            )
            continue
        anchor = _item_anchor("linguas_originais", item)
        language_notes.append({
            "language": language,
            "kind": "lexical",
            "original_text": term,
            "transliteration": _clean(item.get("transliteracao")),
            "grammatical_form": _clean(item.get("forma_gramatical")),
            "contextual_meaning": _clean(item.get("sentido")),
            "translation_note": _clean(item.get("nota_traducao")),
            "interpretive_significance": _clean(item.get("relevancia")),
            "references": [anchor] if anchor else [],
            "confidence": (
                "disputed" if _canonical_confidence(item.get("confianca")) == "discutido"
                else "probable"
            ),
        })

    for item in kept_blocks.get("tradicoes") or []:
        anchor = _item_anchor("tradicoes", item)
        positions = [
            f"{_clean(p.get('posicao'))} ({_clean(p.get('defensores'))})"
            if _clean(p.get("defensores")) else _clean(p.get("posicao"))
            for p in item.get("posicoes") or [] if isinstance(p, dict)
        ]
        description = "; ".join(p for p in positions if p)
        assessment = _clean(item.get("_qualificacao")) or (
            "Divergência registrada sem apresentar uma posição como consenso; "
            "atribuição a verificar nas fontes."
        )
        confidence = _canonical_confidence(item.get("confianca"))
        traditions.append({
            "tradition_or_claim": _clean(item.get("ponto")),
            "description": _with_anchor(description, anchor),
            "earliest_attestation": "",
            "source_type": "",
            "evidence": anchor,
            "assessment": assessment,
            "confidence": "disputed" if confidence == "discutido" else "plausible",
            "references": [],  # fontes bibliográficas: não inventar
        })
        alternative_from_traditions.append({
            "reading": _clean(item.get("ponto")),
            "arguments": description,
            "assessment": assessment,
        })
        sources.append(
            f"Conferir nas fontes a atribuição das posições sobre: "
            f"{_clean(item.get('ponto'))}"
        )

    for item in kept_blocks.get("aplicacao") or []:
        anchor = _item_anchor("aplicacao", item)
        pastoral.append(_with_anchor(item.get("aplicacao"), anchor))

    return {
        "historical_context": historical,
        "text_observations": observations,
        "theological_topics": topics,
        "original_language_notes": language_notes,
        "traditions_and_evidence": traditions,
        "alternative_from_traditions": alternative_from_traditions,
        "pastoral_reflections": pastoral,
        "geography": geography,
        "narrative_echoes": narrative_echoes,
    }


def _assemble_study(anchors, mapped, synthesis, cross_references, limitations,
                    sources, near_context=None):
    # Leituras alternativas: as do bloco de tradições (verificadas) têm
    # prioridade; as da síntese só entram se não duplicarem uma delas
    # (similaridade simples de palavras, não só título idêntico).
    alternative = []
    for item in mapped["alternative_from_traditions"]:
        if _clean(item.get("reading")):
            alternative.append(item)
    for item in synthesis.get("alternative_readings") or []:
        reading = _clean(item.get("reading"))
        if not reading:
            continue
        candidate_text = f"{reading} {_clean(item.get('arguments'))}"
        duplicate = any(
            _text_similarity(
                candidate_text,
                f"{_clean(kept.get('reading'))} {_clean(kept.get('arguments'))}",
            ) >= 0.45
            or _text_similarity(reading, _clean(kept.get("reading"))) >= 0.6
            for kept in alternative
        )
        if not duplicate:
            alternative.append(item)
    study = {
        "title": _clean(synthesis.get("title")),
        "subtitle": _clean(synthesis.get("subtitle")),
        "summary": _clean(synthesis.get("summary")),
        "visual_purpose": _clean(synthesis.get("visual_purpose")),
        "historical_interpretations": [],
        "interpretive_context": _reader_clean_context(
            synthesis.get("interpretive_context") or {}),
        "exegetical_analysis": {
            "central_question": _clean(anchors.get("pergunta_central")),
            "main_thesis": _clean(anchors.get("tese")),
            "development": synthesis.get("development") or [],
            "alternative_readings": alternative,
        },
        "traditions_and_evidence": mapped["traditions_and_evidence"],
        "visual_scenes": [],
        "original_language_notes": mapped["original_language_notes"],
        "text_observations": mapped["text_observations"],
        "historical_context": mapped["historical_context"],
        "structure": [
            {
                "title": _clean(item.get("titulo")),
                "reference": _clean(item.get("referencia")),
                "explanation": _clean(item.get("funcao_no_argumento")),
            }
            for item in anchors.get("estrutura") or []
        ],
        "characters": [
            {
                "name": _clean(item.get("nome")),
                "role": _clean(item.get("papel_no_texto")),
                "notes": _clean(item.get("nota")),
            }
            for item in anchors.get("entidades") or []
        ],
        "theological_topics": mapped["theological_topics"],
        "cross_references": cross_references,
        "pastoral_reflections": mapped["pastoral_reflections"],
        "limitations": _reader_clean(limitations),
        "sources_to_verify": _reader_clean(sources),
        "geography": mapped.get("geography") or [],
        "near_context": near_context or {
            "preceding_events": [],
            "later_developments": [],
            "character_trajectories": [
                {
                    "character": _clean(item.get("nome")),
                    "prior_history": "",
                    "relation_to_passage": _clean(item.get("papel_no_texto")),
                    "textual_emotional_evidence": "",
                    "cautious_inference": _clean(item.get("nota")),
                }
                for item in anchors.get("entidades") or []
                if _clean(item.get("nome"))
            ],
            "narrative_echoes": mapped.get("narrative_echoes") or [],
        },
    }
    return _normalize_value(study, STUDY_RESPONSE_SCHEMA)


# ---------------------------------------------------------------------------
# Pipeline principal
# ---------------------------------------------------------------------------

def generate_block_study(base_url, api_key, model, passage_label, version_name,
                         passages, context_passages, audience_age_group,
                         progress_callback=None):
    """Gera um estudo por blocos no mesmo formato de ``generate_segmented_study``."""
    passage_text = "\n\n".join(
        f"{_clean(p.get('reference'))}\n{_clean(p.get('text'))}"
        for p in passages or [] if _clean(p.get("text"))
    )
    if not passage_text:
        raise RuntimeError("Não foi possível gerar o estudo: texto da passagem vazio.")

    audience = AUDIENCE_GUIDANCE.get(audience_age_group, AUDIENCE_GUIDANCE["adult"])
    system = BASE_SYSTEM + "\n\n" + audience
    # Infantil enxuto: só contexto simples (lugar/costume) e aplicação.
    # Análise, teologia/autores, línguas e tradições nem são gerados —
    # economiza cota e não cria camada acadêmica escondida.
    active_blocks = (
        ["contexto_historico", "aplicacao"]
        if audience_age_group == "child" else list(BLOCK_ORDER))
    header = f"Passagem: {passage_label}"
    if _clean(version_name):
        header += f" (versão {version_name})"
    context_block = ""
    context_items = [
        f"[{_clean(c.get('position')) or 'contexto'}] {_clean(c.get('reference'))}\n"
        f"{_clean(c.get('text'))[:1000]}"
        for c in (context_passages or [])[:3] if _clean(c.get("text"))
    ]
    if context_items:
        context_block = (
            "\n\nContexto próximo (NÃO é a passagem estudada; não atribua este "
            "conteúdo ao texto principal sem avisar):\n" + "\n\n".join(context_items)
        )
    passage_block = f"{header}.\n\nTexto integral da passagem:\n{passage_text}{context_block}"

    stages_log, provenance, limitations, sources = [], [], [], []
    format_adjustments = []
    gate_ignored = []
    validator_state = {}

    # --- Etapa 0: âncoras (com portão de completude) -----------------------
    _notify(progress_callback, "ancoras", "Gerando pergunta central, tese e estrutura")
    anchors_user = f"ETAPA: ancoras\n\n{passage_block}\n\n{ANCHORS_INSTRUCTION}"
    try:
        anchors = _call_stage(
            base_url, api_key, model, "ancoras", "âncoras", system,
            anchors_user, ANCHORS_SCHEMA, 4200, stages_log, format_adjustments,
        )
    except Exception as exc:
        raise RuntimeError(
            f"A etapa de âncoras falhou mesmo após uma correção: {_scrub(exc, api_key)}"
        ) from exc

    problems, ignored = _anchors_gate_problems(anchors)
    gate_ignored.extend(ignored)
    if problems:
        _notify(progress_callback, "ancoras",
                "Âncoras reprovadas no portão de completude; regenerando uma vez")
        correction = (
            "\n\nA tentativa anterior foi reprovada no portão de completude: "
            + "; ".join(problems)
            + ". Gere as âncoras novamente corrigindo esses problemas: pergunta "
              "específica e argumentável (não genérica), tese interpretativa "
              "diferente de resumo e estrutura cobrindo a passagem."
        )
        first_anchors, first_problems = anchors, problems
        try:
            regenerated = _call_stage(
                base_url, api_key, model, "ancoras", "âncoras (regeneração)",
                system, anchors_user + correction, ANCHORS_SCHEMA, 4200, stages_log,
                format_adjustments,
            )
        except Exception as exc:
            regenerated = None
            provenance.append({
                "etapa": "ancoras", "evento": "regeneracao_invalida_mantida_anterior",
                "motivo": _scrub(exc, api_key), "problemas_anterior": first_problems,
            })
            limitations.append(
                "A pergunta central e a tese deste estudo merecem revisão "
                "editorial antes da publicação."
            )
        if regenerated is not None:
            regen_problems, ignored = _anchors_gate_problems(regenerated)
            gate_ignored.extend(ignored)
            if _better_candidate(
                first_anchors, first_problems, _anchors_richness(first_anchors),
                regenerated, regen_problems, _anchors_richness(regenerated),
            ):
                anchors, problems = regenerated, regen_problems
            else:
                anchors, problems = first_anchors, first_problems
                provenance.append({
                    "etapa": "ancoras", "evento": "regeneracao_pior_mantida_anterior",
                    "problemas_anterior": first_problems,
                    "problemas_regeneracao": regen_problems,
                })
                pass  # bastidor: só proveniência
        else:
            anchors, problems = first_anchors, first_problems
        if problems:
            if not _anchors_minimum(anchors):
                raise RuntimeError(
                    "As âncoras reprovaram no portão de completude e nenhuma "
                    "candidata passou no mínimo (pergunta, tese e estrutura): "
                    + "; ".join(problems)
                )
            provenance.append({
                "etapa": "ancoras", "evento": "portao_com_problemas_acima_do_minimo",
                "problemas": problems,
            })
            limitations.append(
                "A pergunta central e a tese deste estudo merecem revisão "
                "editorial antes da publicação."
            )
    # --- Etapa 0b: verificação das âncoras contra o texto ------------------
    _notify(progress_callback, "verificacao:ancoras",
            "Conferindo entidades e estrutura contra o texto")
    anchor_entries = _anchors_verification_items(anchors)
    anchors_verification_stats = {
        "avaliados": len(anchor_entries), "mantidos": 0, "qualificados": 0,
        "removidos": 0, "sem_veredito": 0, "vereditos_invalidos": 0,
        "estado": "nao_verificado",
    }
    if anchor_entries:
        indexed = [
            {"indice": index, "tipo": entry["tipo"], "texto": entry["texto"]}
            for index, entry in enumerate(anchor_entries)
        ]
        user = (
            f"ETAPA: verificacao:ancoras\n\n{passage_block}\n\n"
            "Âncoras do estudo:\n"
            + json.dumps(anchors, ensure_ascii=False)
            + "\n\nItens numerados para conferir:\n"
            + json.dumps(indexed, ensure_ascii=False)
            + '\n\nJSON: {"vereditos": [{"indice": int, '
              '"veredito": "mantem|qualifica|remove", "motivo": str, '
              '"texto_qualificado": str, "nova_confianca": str}]}'
        )
        try:
            verification = _call_verification_with_retry(
                base_url, api_key, model, "verificacao:ancoras",
                "verificação das âncoras",
                ANCHORS_VERIFICATION_SYSTEM + "\n\n" + audience, user,
                3600, stages_log, format_adjustments,
            )
        except Exception as exc:
            # Falha de rede não descarta âncoras: seguem não verificadas,
            # com limitação visível e registro na proveniência.
            provenance.append({
                "etapa": "ancoras", "evento": "verificacao_ancoras_falhou",
                "motivo": _scrub(exc, api_key),
            })
            limitations.append(
                "Os personagens e a estrutura deste estudo não puderam ser "
                "conferidos com o cuidado devido; revise-os contra o texto "
                "antes de publicar."
            )
            sources.append(
                "Conferir personagens e estrutura contra o texto da passagem."
            )
        else:
            anchors_verification_stats = _apply_anchors_verification(
                anchors, verification.get("vereditos"),
                provenance, sources, limitations,
            )
            anchors_verification_stats["estado"] = "verificado"
    anchors_json = json.dumps(anchors, ensure_ascii=False)

    # --- Etapas 1-6: blocos de dimensão ------------------------------------
    # Bloco que falha por rede/temporário não fica incompleto de imediato:
    # entra em fila de regeneração automática (até 2 rodadas extras com
    # espera) antes da verificação/síntese. Só depois disso pode ficar
    # incompleto. Falha não transitória (ex.: formato persistente) também
    # ganha as rodadas — custo baixo perto de perder uma dimensão inteira.
    block_state = {
        name: {"estado": "nao_aplicavel", "items": [], "gerados": 0,
               "discordancias": [], "limites": [], "erro": None,
               "stats": {"mantidos": 0, "qualificados": 0, "removidos": 0,
                         "sem_veredito": 0, "vereditos_invalidos": 0},
               "removidos_validador": 0}
        for name in BLOCK_ORDER if name not in active_blocks
    }

    def attempt_block(block_name):
        spec = BLOCK_SPECS[block_name]
        _notify(progress_callback, f"bloco:{block_name}",
                f"Gerando bloco de {spec['label']}")
        user = (
            f"ETAPA: bloco:{block_name}\n\n{passage_block}\n\n"
            f"Âncoras do estudo (respeite-as):\n{anchors_json}\n\n"
            f"{spec['instruction']}{_BLOCK_COMMON}"
        )
        try:
            block = _call_stage(
                base_url, api_key, model, f"bloco:{block_name}",
                f"bloco {spec['label']}", system, user,
                BLOCK_SCHEMAS[block_name], spec["max_tokens"], stages_log,
                format_adjustments,
            )
        except Exception as exc:
            block_state[block_name] = {
                "estado": "falhou", "items": [], "gerados": 0,
                "discordancias": [], "limites": [],
                "erro": _scrub(exc, api_key),
                "stats": {"mantidos": 0, "qualificados": 0, "removidos": 0,
                          "sem_veredito": 0, "vereditos_invalidos": 0},
                "removidos_validador": 0,
            }
            return False
        items = [
            item for item in block.get(spec["items_key"]) or []
            if _item_text(block_name, item)
        ]
        discordancias = _clean_list(block.get("discordancia_das_ancoras"))
        limites = _clean_list(block.get("limites"))
        block_state[block_name] = {
            "estado": "gerado", "items": items, "gerados": len(items),
            "discordancias": discordancias, "limites": limites, "erro": None,
            "stats": {"mantidos": 0, "qualificados": 0, "removidos": 0,
                      "sem_veredito": 0, "vereditos_invalidos": 0},
            "removidos_validador": 0,
        }
        for discordancia in discordancias:
            limitations.append(
                f"Ponto de leitura em aberto ({spec['label']}): "
                + re.sub(r"\bâncoras\b", "leitura inicial", discordancia,
                         flags=re.IGNORECASE)
            )
        limitations.extend(
            f"Limite de {spec['label']}: {limite}" for limite in limites
        )
        return True

    for block_name in active_blocks:
        attempt_block(block_name)

    for round_index, delay in enumerate(BLOCK_RETRY_DELAYS, start=1):
        failed = [n for n in active_blocks
                  if block_state[n]["estado"] == "falhou"]
        if not failed:
            break
        if delay:
            time.sleep(delay)
        for block_name in failed:
            provenance.append({
                "bloco": block_name, "evento": "regeneracao_automatica",
                "rodada": round_index,
                "erro_anterior": block_state[block_name]["erro"],
            })
            _notify(progress_callback, f"bloco:{block_name}",
                    f"Nova tentativa do bloco de "
                    f"{BLOCK_SPECS[block_name]['label']} "
                    f"(rodada {round_index})")
            if attempt_block(block_name):
                provenance.append({
                    "bloco": block_name,
                    "evento": "regeneracao_automatica_sucesso",
                    "rodada": round_index,
                })

    if all(state["estado"] == "falhou" for state in block_state.values()):
        raise RuntimeError(
            "Todos os blocos de dimensão falharam; estudo não gerado. Erros: "
            + "; ".join(
                f"{name}: {state['erro']}" for name, state in block_state.items()
            )
        )

    # --- Etapa 7: verificação adversarial por bloco -------------------------
    kept_blocks = {name: [] for name in BLOCK_ORDER if name not in active_blocks}
    for block_name in active_blocks:
        state = block_state[block_name]
        if state["estado"] == "falhou":
            kept_blocks[block_name] = []
            continue
        spec = BLOCK_SPECS[block_name]
        _notify(progress_callback, f"verificacao:{block_name}",
                f"Verificando afirmações do bloco de {spec['label']}")
        indexed = [
            {"indice": index, **{k: v for k, v in item.items() if not k.startswith("_")}}
            for index, item in enumerate(state["items"])
        ]
        user = (
            f"ETAPA: verificacao:{block_name}\n\n{passage_block}\n\n"
            f"Âncoras do estudo:\n{anchors_json}\n\n"
            f"Bloco {block_name} ({spec['label']}), afirmações numeradas:\n"
            + json.dumps(indexed, ensure_ascii=False)
            + '\n\nJSON: {"vereditos": [{"indice": int, '
              '"veredito": "mantem|qualifica|remove", "motivo": str, '
              '"texto_qualificado": str, "nova_confianca": str}]}'
        )
        try:
            verification = _call_verification_with_retry(
                base_url, api_key, model, f"verificacao:{block_name}",
                f"verificação do bloco {spec['label']}",
                VERIFICATION_SYSTEM + "\n\n" + audience, user,
                3600, stages_log, format_adjustments,
            )
        except Exception as exc:
            # Falha de rede/timeout/5xx na verificação NUNCA descarta o
            # bloco: os itens seguem marcados como não verificados (ainda
            # passam pelo validador de referências em código), com
            # limitação visível para o leitor/editor.
            state["estado"] = "nao_verificado"
            state["erro"] = f"verificação falhou: {_scrub(exc, api_key)}"
            provenance.append({
                "bloco": block_name, "evento": "verificacao_falhou_itens_mantidos",
                "motivo": _scrub(exc, api_key),
                "itens_mantidos": len(state["items"]),
            })
            limitations.append(
                f"As afirmações de {spec['label']} merecem conferência "
                "cuidadosa no texto; trate-as com cautela e revise antes "
                "de publicar."
            )
            sources.append(
                f"Conferir no texto as afirmações de {spec['label']} "
                "antes de publicar."
            )
            kept, removed_by_validator = _apply_reference_validator(
                block_name, list(state["items"]), provenance, limitations,
                validator_state,
            )
            state["stats"] = {
                "mantidos": 0, "qualificados": 0, "removidos": 0,
                "sem_veredito": len(state["items"]), "vereditos_invalidos": 0,
            }
            state["removidos_validador"] = removed_by_validator
            kept_blocks[block_name] = kept
            continue
        kept, stats = _apply_verification(
            block_name, state["items"], verification.get("vereditos"),
            provenance, sources, limitations,
        )
        kept, removed_by_validator = _apply_reference_validator(
            block_name, kept, provenance, limitations, validator_state,
        )
        state["stats"] = stats
        state["removidos_validador"] = removed_by_validator
        state["estado"] = "verificado"
        kept_blocks[block_name] = kept

    if not any(kept_blocks.values()):
        raise RuntimeError(
            "Nenhuma afirmação sobreviveu à verificação dos blocos; "
            "estudo não gerado."
        )

    incomplete_blocks = [
        name for name in active_blocks if block_state[name]["estado"] == "falhou"
    ]
    unverified_blocks = [
        name for name in active_blocks
        if block_state[name]["estado"] == "nao_verificado"
    ]
    cross_references = _extract_cross_references(
        kept_blocks, provenance, limitations, validator_state,
        passage_label=passage_label,
    )
    mapped = _map_blocks(kept_blocks, limitations, sources)

    # --- Etapa 8: síntese (sem afirmações novas, com portão) ----------------
    # Entrada compacta e limitada: âncoras resumidas + itens verificados em
    # linhas curtas, SEM o texto integral da passagem e sem JSON integral
    # dos blocos (payload grande já rendeu HTTP 400 HTML do provedor).
    # near_context: contexto anterior resumido e verificado nas âncoras
    # (alimenta "Onde estamos na história?") + ecos/trajetórias. O texto
    # bíblico bruto do contexto próximo é entrada da geração, nunca
    # acontecimento gravado para o leitor.
    near_context = {
        "preceding_events": [
            {
                "reference": _clean(item.get("referencia")),
                "event": _clean(item.get("acontecimento")),
                "connection": _clean(item.get("conexao")),
                "evidence_level": "explicit",
            }
            for item in anchors.get("contexto_anterior") or []
            if isinstance(item, dict) and _clean(item.get("acontecimento"))
        ],
        "later_developments": [],
        "character_trajectories": [
            {
                "character": _clean(item.get("nome")),
                "prior_history": "",
                "relation_to_passage": _clean(item.get("papel_no_texto")),
                "textual_emotional_evidence": "",
                "cautious_inference": _clean(item.get("nota")),
            }
            for item in anchors.get("entidades") or []
            if _clean(item.get("nome"))
        ],
        "narrative_echoes": mapped.get("narrative_echoes") or [],
    }
    synthesis_user = _compact_synthesis_prompt(
        anchors, kept_blocks, block_state, incomplete_blocks, header,
    )
    synthesis_fallback = False

    def run_synthesis(extra_instruction=""):
        """Síntese com rodadas extras: falha transitória não perde blocos."""
        last_error = None
        for delay in (0.0,) + SYNTHESIS_RETRY_DELAYS:
            if delay:
                time.sleep(delay)
            try:
                return _call_stage(
                    base_url, api_key, model, "sintese", "síntese", system,
                    synthesis_user + extra_instruction, SYNTHESIS_SCHEMA, 6400,
                    stages_log, format_adjustments,
                )
            except Exception as exc:
                last_error = exc
        raise last_error

    _notify(progress_callback, "sintese", "Costurando âncoras e blocos verificados")
    try:
        synthesis = run_synthesis()
    except Exception as exc:
        # A síntese NUNCA derruba o estudo: após os retries, monta-se a
        # síntese mínima das âncoras e os blocos verificados são mantidos.
        synthesis = _minimal_synthesis(anchors, passage_label)
        synthesis_fallback = True
        provenance.append({
            "etapa": "sintese",
            "evento": "sintese_minima_a_partir_das_ancoras",
            "motivo": _scrub(exc, api_key),
        })
        limitations.append(
            "O resumo e o desenvolvimento deste estudo são uma apresentação "
            "inicial e merecem revisão editorial antes da publicação."
        )
    candidate = _assemble_study(
        anchors, mapped, synthesis, cross_references, limitations, sources,
        near_context=near_context,
    )
    problems, ignored = _synthesis_gate_problems(synthesis, anchors, candidate)
    gate_ignored.extend(ignored)
    if problems and not synthesis_fallback:
        _notify(progress_callback, "sintese",
                "Síntese reprovada no portão de completude; regenerando uma vez")
        correction = (
            "\n\nA síntese anterior foi reprovada no portão de completude: "
            + "; ".join(problems)
            + ". Gere a síntese novamente corrigindo esses problemas, sem "
              "introduzir afirmações novas: resumo diferente da tese, título "
              "preenchido, desenvolvimento costurando os blocos verificados e "
              "contexto interpretativo completo."
        )
        first_synthesis, first_problems = synthesis, problems
        first_candidate = candidate
        try:
            regenerated = run_synthesis(correction)
        except Exception as exc:
            regenerated = None
            provenance.append({
                "etapa": "sintese", "evento": "regeneracao_invalida_mantida_anterior",
                "motivo": _scrub(exc, api_key), "problemas_anterior": first_problems,
            })
            limitations.append(
                "O resumo e o desenvolvimento deste estudo merecem revisão "
                "editorial antes da publicação."
            )
        if regenerated is not None:
            regen_candidate = _assemble_study(
                anchors, mapped, regenerated, cross_references, limitations,
                sources, near_context=near_context,
            )
            regen_problems, ignored = _synthesis_gate_problems(
                regenerated, anchors, regen_candidate,
            )
            gate_ignored.extend(ignored)
            if _better_candidate(
                first_synthesis, first_problems, _synthesis_richness(first_synthesis),
                regenerated, regen_problems, _synthesis_richness(regenerated),
            ):
                synthesis, problems, candidate = regenerated, regen_problems, regen_candidate
            else:
                synthesis, problems, candidate = (
                    first_synthesis, first_problems, first_candidate,
                )
                provenance.append({
                    "etapa": "sintese", "evento": "regeneracao_pior_mantida_anterior",
                    "problemas_anterior": first_problems,
                    "problemas_regeneracao": regen_problems,
                })
                pass  # bastidor: só proveniência
        else:
            synthesis, problems, candidate = first_synthesis, first_problems, first_candidate
        if problems:
            if not _synthesis_minimum(synthesis):
                # Nenhuma candidata no mínimo: síntese mínima das âncoras,
                # nunca perda dos blocos verificados.
                synthesis = _minimal_synthesis(anchors, passage_label)
                synthesis_fallback = True
                provenance.append({
                    "etapa": "sintese",
                    "evento": "sintese_minima_a_partir_das_ancoras",
                    "motivo": (
                        "nenhuma candidata passou no mínimo (título, resumo "
                        "e desenvolvimento): " + "; ".join(problems)
                    ),
                })
                limitations.append(
                    "O resumo e o desenvolvimento deste estudo são uma "
                    "apresentação inicial e merecem revisão editorial antes "
                    "da publicação."
                )
            else:
                provenance.append({
                    "etapa": "sintese", "evento": "portao_com_problemas_acima_do_minimo",
                    "problemas": problems,
                })
                limitations.append(
                    "O resumo e o desenvolvimento deste estudo merecem revisão "
                    "editorial antes da publicação."
                )
            candidate = _assemble_study(
                anchors, mapped, synthesis, cross_references, limitations,
                sources, near_context=near_context,
            )

    study = slim_child_study(candidate) if audience_age_group == "child" else candidate
    verification_summary = {
        "itens_avaliados": sum(s["gerados"] for s in block_state.values()),
        "mantidos": sum(s["stats"]["mantidos"] for s in block_state.values()),
        "qualificados": sum(s["stats"]["qualificados"] for s in block_state.values()),
        "removidos": sum(s["stats"]["removidos"] for s in block_state.values()),
        "removidos_pelo_validador": sum(
            s["removidos_validador"] for s in block_state.values()
        ),
        "sem_veredito": sum(s["stats"]["sem_veredito"] for s in block_state.values()),
        "vereditos_invalidos": sum(
            s["stats"]["vereditos_invalidos"] for s in block_state.values()
        ),
        "validator_available": _validator_available(),
        "validator_error": _scrub(validator_state.get("validator_error"), api_key) or None,
    }
    study["generation_metadata"] = {
        "strategy": "anchors_blocks_verification_synthesis",
        "model": model,
        "passage_label": passage_label,
        "version_name": version_name,
        "audience_age_group": audience_age_group,
        "stages": stages_log,
        "blocks": {
            name: {
                "estado": state["estado"],
                "itens_gerados": state["gerados"],
                "itens_mantidos": len(kept_blocks[name]),
                "itens_removidos_verificacao": state["stats"]["removidos"],
                "itens_qualificados": state["stats"]["qualificados"],
                "itens_removidos_validador": state["removidos_validador"],
                "discordancias_das_ancoras": state["discordancias"],
                "erro": state["erro"],
            }
            for name, state in block_state.items()
        },
        "verification_summary": verification_summary,
        "synthesis": {
            "prompt_chars": len(synthesis_user),
            "prompt_max_chars": SYNTHESIS_PROMPT_MAX_CHARS,
            "fallback_minima": synthesis_fallback,
        },
        "anchors": anchors,
        "anchors_verification": anchors_verification_stats,
        "incomplete_blocks": incomplete_blocks,
        "unverified_blocks": unverified_blocks,
        "provenance": provenance,
        "format_adjustments": format_adjustments,
        "gate_ignored_problems": _clean_list(gate_ignored),
        "validator_available": _validator_available(),
    }
    _notify(progress_callback, "concluido", "Estudo por blocos concluído")
    return study


# ---------------------------------------------------------------------------
# Regeneração de UM bloco (manutenção de estudos)
# ---------------------------------------------------------------------------

BLOCK_LABELS = {name: spec["label"] for name, spec in BLOCK_SPECS.items()}


def regenerate_block(base_url, api_key, model, block_name, passage_label,
                     version_name, passage_text, anchors,
                     audience_age_group="adult", progress_callback=None):
    """Gera/regenera um único bloco reutilizando o pipeline de blocos.

    Mesmas garantias de ``generate_block_study`` para o bloco: prompt restrito
    à dimensão, âncoras respeitadas (discordâncias registradas), verificação
    adversarial contra o texto integral e validador de referências em código.

    Nunca levanta por falha do bloco/verificação: devolve ``estado`` em
    ``{"verificado", "nao_verificado", "falhou"}`` para quem chama decidir
    (falha isolada não derruba o estudo nem apaga o conteúdo anterior).
    Levanta ``ValueError`` apenas para bloco desconhecido ou texto vazio.

    Retorno: dict com ``mapped`` (campos do estudo vindos de ``_map_blocks``
    só com este bloco), contagens, discordâncias, limites, proveniência,
    limitações/fontes em linguagem editorial e duração.
    """
    if block_name not in BLOCK_SPECS:
        raise ValueError(
            "Bloco desconhecido: "
            f"{block_name!r}. Blocos válidos: {', '.join(BLOCK_ORDER)}."
        )
    if not _clean(passage_text):
        raise ValueError("Texto da passagem vazio; não é possível gerar o bloco.")
    spec = BLOCK_SPECS[block_name]
    started = time.monotonic()
    audience = AUDIENCE_GUIDANCE.get(audience_age_group, AUDIENCE_GUIDANCE["adult"])
    system = BASE_SYSTEM + "\n\n" + audience
    header = f"Passagem: {passage_label}"
    if _clean(version_name):
        header += f" (versão {version_name})"
    passage_block = f"{header}.\n\nTexto integral da passagem:\n{passage_text}"
    anchors = anchors if isinstance(anchors, dict) else {}
    anchors_json = json.dumps(anchors, ensure_ascii=False)
    stages_log, provenance, limitations, sources = [], [], [], []
    format_adjustments = []
    validator_state = {}
    result = {
        "block": block_name,
        "label": spec["label"],
        "estado": "falhou",
        "model": model,
        "itens_gerados": 0,
        "itens_mantidos": 0,
        "itens_removidos": 0,
        "itens_qualificados": 0,
        "itens_removidos_validador": 0,
        "discordancias": [],
        "limites": [],
        "erro": None,
        "mapped": {},
        "limitations": limitations,
        "sources_to_verify": sources,
        "provenance": provenance,
        "stages": stages_log,
        "format_adjustments": format_adjustments,
        "validator_available": _validator_available(),
        "duration_s": 0.0,
    }

    _notify(progress_callback, f"bloco:{block_name}",
            f"Gerando bloco de {spec['label']}")
    user = (
        f"ETAPA: bloco:{block_name}\n\n{passage_block}\n\n"
        f"Âncoras do estudo (respeite-as):\n{anchors_json}\n\n"
        f"{spec['instruction']}{_BLOCK_COMMON}"
    )
    try:
        block = _call_stage(
            base_url, api_key, model, f"bloco:{block_name}",
            f"bloco {spec['label']}", system, user,
            BLOCK_SCHEMAS[block_name], spec["max_tokens"], stages_log,
            format_adjustments,
        )
    except Exception as exc:
        result["erro"] = _scrub(exc, api_key)
        result["duration_s"] = round(time.monotonic() - started, 3)
        return result

    items = [
        item for item in block.get(spec["items_key"]) or []
        if isinstance(item, dict) and _item_text(block_name, item)
    ]
    discordancias = _clean_list(block.get("discordancia_das_ancoras"))
    limites = _clean_list(block.get("limites"))
    result.update({
        "itens_gerados": len(items),
        "discordancias": discordancias,
        "limites": limites,
    })
    for discordancia in discordancias:
        limitations.append(
            f"Ponto de leitura em aberto ({spec['label']}): "
            + re.sub(r"\bâncoras\b", "leitura inicial", discordancia,
                     flags=re.IGNORECASE)
        )
    limitations.extend(f"Limite de {spec['label']}: {limite}" for limite in limites)

    if not items:
        result["erro"] = (
            f"O bloco de {spec['label']} voltou sem itens aproveitáveis; "
            "o conteúdo anterior foi preservado."
        )
        result["duration_s"] = round(time.monotonic() - started, 3)
        return result

    _notify(progress_callback, f"verificacao:{block_name}",
            f"Verificando afirmações do bloco de {spec['label']}")
    indexed = [
        {"indice": index, **{k: v for k, v in item.items() if not k.startswith("_")}}
        for index, item in enumerate(items)
    ]
    verification_user = (
        f"ETAPA: verificacao:{block_name}\n\n{passage_block}\n\n"
        f"Âncoras do estudo:\n{anchors_json}\n\n"
        f"Bloco {block_name} ({spec['label']}), afirmações numeradas:\n"
        + json.dumps(indexed, ensure_ascii=False)
        + '\n\nJSON: {"vereditos": [{"indice": int, '
          '"veredito": "mantem|qualifica|remove", "motivo": str, '
          '"texto_qualificado": str, "nova_confianca": str}]}'
    )
    try:
        verification = _call_verification_with_retry(
            base_url, api_key, model, f"verificacao:{block_name}",
            f"verificação do bloco {spec['label']}",
            VERIFICATION_SYSTEM + "\n\n" + audience, verification_user,
            3600, stages_log, format_adjustments,
        )
    except Exception as exc:
        # Falha da verificação nunca descarta o bloco: itens seguem marcados
        # como não verificados (ainda passam pelo validador de referências).
        result["estado"] = "nao_verificado"
        result["erro"] = f"verificação falhou: {_scrub(exc, api_key)}"
        provenance.append({
            "bloco": block_name, "evento": "verificacao_falhou_itens_mantidos",
            "motivo": _scrub(exc, api_key), "itens_mantidos": len(items),
        })
        limitations.append(
            f"As afirmações de {spec['label']} merecem conferência "
            "cuidadosa no texto; trate-as com cautela e revise antes "
            "de publicar."
        )
        sources.append(
            f"Conferir no texto as afirmações de {spec['label']} "
            "antes de publicar."
        )
        kept, removed_by_validator = _apply_reference_validator(
            block_name, list(items), provenance, limitations, validator_state,
        )
        result["itens_removidos_validador"] = removed_by_validator
    else:
        kept, stats = _apply_verification(
            block_name, items, verification.get("vereditos"),
            provenance, sources, limitations,
        )
        kept, removed_by_validator = _apply_reference_validator(
            block_name, kept, provenance, limitations, validator_state,
        )
        result["estado"] = "verificado"
        result["itens_removidos"] = stats["removidos"]
        result["itens_qualificados"] = stats["qualificados"]
        result["itens_removidos_validador"] = removed_by_validator

    result["itens_mantidos"] = len(kept)
    if not kept:
        # Tudo removido na verificação/validador: não apaga o conteúdo
        # anterior do estudo; quem chama registra a falha isolada.
        result["estado"] = "falhou"
        result["erro"] = (
            f"Nenhuma afirmação do bloco de {spec['label']} sobreviveu à "
            "verificação; o conteúdo anterior foi preservado."
        )
        result["duration_s"] = round(time.monotonic() - started, 3)
        return result

    result["mapped"] = _map_blocks({block_name: kept}, limitations, sources)
    result["limitations"] = _reader_clean(limitations)
    result["sources_to_verify"] = _reader_clean(sources)
    result["duration_s"] = round(time.monotonic() - started, 3)
    _notify(progress_callback, f"bloco:{block_name}:concluido",
            f"Bloco de {spec['label']} concluído")
    return result
