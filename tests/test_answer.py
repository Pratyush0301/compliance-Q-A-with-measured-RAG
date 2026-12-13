from crag.answer import best_gate, is_refusal, label, parse_citations, score


def test_citations_are_parsed_in_common_forms():
    text = "Notify [GDPR Art 33] and [NIS2, Article 23]; see [AIA Annex III] and GDPR Art. 33."
    assert parse_citations(text) == ["GDPR:33", "NIS2:23", "AIA:annex III"]
    assert label("AIA:annex III") == "[AIA Annex III]"
    assert label("GDPR:5") == "[GDPR Art 5]"


def test_refusal_and_scores():
    recs = [
        {"gold": ["GDPR:33"], "retrieved": ["GDPR:33"], "ms": 1000, "answer": "72h [GDPR Art 33]"},
        {"gold": ["GDPR:5"], "retrieved": ["GDPR:5"], "ms": 1000, "answer": "Not covered"},
        {"gold": [], "retrieved": [], "ms": 1000, "answer": "NOT COVERED"},
        {"gold": [], "retrieved": ["DORA:1"], "ms": 1000, "answer": "Yes [DORA Art 9]"},
    ]
    s = score(recs)
    assert is_refusal("not covered.")
    assert s["correct_cite"] == 0.5 and s["false_refusal"] == 0.5
    assert s["refusal_unanswerable"] == 0.5 and s["balanced"] == 0.5
    assert s["cite_precision"] == 1.0  # only answered answerable questions count


def test_best_gate_separates_two_groups():
    t = best_gate([5.0, 6.0, 7.0], [1.0, 2.0])
    assert 2.0 < t < 5.0


def test_refusal_phrase_inside_an_answer_is_not_a_refusal():
    assert is_refusal("[GDPR Art 33] NOT COVERED")
    assert is_refusal("**Not covered.**")
    assert not is_refusal("[DORA Art 2] These firms are not covered by the rules.")


def test_ai_act_spelling_is_parsed():
    assert parse_citations("See [AI Act Art 5].") == ["AIA:5"]


def test_neutral_prompts_have_no_concrete_label():
    from crag.answer import PROMPTS

    assert "GDPR Art" not in PROMPTS["basic_neutral"] + PROMPTS["strict_neutral"]
