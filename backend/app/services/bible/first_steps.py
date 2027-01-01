"""Trilha Primeiros Passos — novos convertidos.

Área separada dos estudos por faixa etária e do plano 365: não é idade,
é maturidade na fé. Linguagem adulta simples, sem questões exegéticas
nem textos originais. O conteúdo de cada passo mora em
``first_steps_content`` (semente na migração 020, editável depois);
aqui fica só a ordem, a passagem e a ponte para o estudo aprofundado
publicado que cruza o capítulo, quando existir.

O prompt de geração desta trilha é próprio e separado: ele NÃO altera
nem reaproveita os prompts de estudo adulto/jovem/infantil.
"""

TOTAL_STEPS = 10

# book_order/chapter servem só para ligar o estudo aprofundado publicado
# que cruza a passagem (mesma leitura do plano 365).
STEPS = [
    {"step": 1, "title": "Quem é Jesus", "reference": "João 1,1-14",
     "book_order": 43, "chapter_start": 1, "chapter_end": 1},
    {"step": 2, "title": "Arrependimento e fé", "reference": "Marcos 1,14-20",
     "book_order": 41, "chapter_start": 1, "chapter_end": 1},
    {"step": 3, "title": "Nascer de novo", "reference": "João 3,1-16",
     "book_order": 43, "chapter_start": 3, "chapter_end": 3},
    {"step": 4, "title": "Orar como filho", "reference": "Mateus 6,5-15",
     "book_order": 40, "chapter_start": 6, "chapter_end": 6},
    {"step": 5, "title": "Ler a Bíblia e ouvir Deus",
     "reference": "Salmo 119,105; 2 Timóteo 3,14-17",
     "book_order": 19, "chapter_start": 119, "chapter_end": 119},
    {"step": 6, "title": "Igreja: família da fé", "reference": "Atos 2,41-47",
     "book_order": 44, "chapter_start": 2, "chapter_end": 2},
    {"step": 7, "title": "Batismo: sinal de vida nova",
     "reference": "Romanos 6,1-11",
     "book_order": 45, "chapter_start": 6, "chapter_end": 6},
    {"step": 8, "title": "Ceia: lembrar e pertencer",
     "reference": "1 Coríntios 11,23-29",
     "book_order": 46, "chapter_start": 11, "chapter_end": 11},
    {"step": 9, "title": "Espírito Santo e vida nova",
     "reference": "Gálatas 5,16-25",
     "book_order": 48, "chapter_start": 5, "chapter_end": 5},
    {"step": 10, "title": "Perseverar e testemunhar",
     "reference": "Hebreus 12,1-3; Mateus 28,18-20",
     "book_order": 58, "chapter_start": 12, "chapter_end": 12},
]

STEPS_BY_NUMBER = {entry["step"]: entry for entry in STEPS}


def build_first_steps_prompt(step: int) -> dict:
    """Prompt separado da trilha, para gerar um passo numa IA externa.

    Não toca nos prompts de estudo: é texto próprio, curto, para adulto
    novo convertido, sem exegese nem línguas originais.
    """
    entry = STEPS_BY_NUMBER.get(step)
    if entry is None:
        raise ValueError("Passo fora da trilha Primeiros Passos.")
    prompt = f"""Gere o conteúdo do passo {entry['step']} da trilha Primeiros Passos do Bereia, para novos convertidos.

Tema: {entry['title']}
Passagem: {entry['reference']} (ARA como referência de leitura)

Público: adulto novo convertido, linguagem simples e acolhedora, sem infantilizar. Explique todo termo teológico na primeira vez que aparecer. Sem questões exegéticas, sem textos originais, sem debates acadêmicos e sem autores como selo: centro devocional claro, a Palavra no centro, sem espetáculo e sem omitir o centro do texto.

Exemplos de vida real de recomeço e pertencimento são bem-vindos, pensando também em quem está longe de casa, sem promessa de prosperidade, documento ou sucesso como troca pela fé.

Entregue somente um JSON com estes campos:
- "objective": objetivo do passo em uma frase simples.
- "introduction": breve introdução do que a passagem mostra (2 a 3 parágrafos curtos).
- "practical_truth": a verdade prática central, em linguagem de hoje.
- "weekly_practice": uma prática concreta para a semana.
- "questions": 3 perguntas para conversar com quem discipula.
"""
    return {
        "step": entry["step"],
        "title": entry["title"],
        "reference": entry["reference"],
        "file_name": f"prompt-bereia-primeiros-passos-{entry['step']:02d}.txt",
        "prompt": prompt,
    }
