"""Trilha Primeiros Passos: ordem, prompt separado e não-mexida nos
prompts de estudo existentes."""
from app.services.bible.first_steps import (
    STEPS, STEPS_BY_NUMBER, TOTAL_STEPS, build_first_steps_prompt,
)
from app.services.studies.external_prompt import build_external_study_prompt


def test_ten_steps_in_order():
    assert TOTAL_STEPS == 10
    assert [entry["step"] for entry in STEPS] == list(range(1, 11))
    assert STEPS[0]["title"] == "Quem é Jesus"
    assert STEPS[-1]["title"] == "Perseverar e testemunhar"
    assert all(entry["reference"] for entry in STEPS)


def test_prompt_is_separate_and_simple():
    result = build_first_steps_prompt(8)
    prompt = result["prompt"]
    assert "Primeiros Passos" in prompt
    assert "novo convertido" in prompt
    assert "Sem questões exegéticas" in prompt
    assert "sem textos originais" in prompt
    assert "weekly_practice" in prompt
    assert result["file_name"].endswith("-08.txt")


def test_prompt_outside_trail_fails():
    try:
        build_first_steps_prompt(11)
    except ValueError:
        return
    raise AssertionError("passo 11 deveria falhar")


def test_study_prompts_do_not_carry_the_trail():
    # Requisito do Lucas: a trilha é separada e não mexe no prompt dos
    # estudos. O prompt adulto continua o de estudo aprofundado, sem
    # bloco de novos convertidos.
    for audience in ("adult", "youth", "child"):
        prompt = build_external_study_prompt(
            "Gênesis 17", audience, "ARA", "ARA")["prompt"]
        assert "Primeiros Passos" not in prompt
        assert "novo convertido" not in prompt
