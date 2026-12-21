from brief_qa import score_brief


def test_good_brief_is_ready():
    text = """
    Hook: My routine felt messy.
    Problem: Too many products.
    Product moment: Texture close-up.
    Proof: Before and after routine board.
    Captions: Burned captions.
    Call to action: Tap to see the routine.
    Disclosure: AI presenter.
    """
    result = score_brief(text)
    assert result["score"] == 100
    assert result["status"] == "READY"


def test_risky_claims_are_flagged():
    result = score_brief("Hook: Miracle cure with guaranteed instant results. Tap now.")
    assert "miracle" in result["risky"]
    assert result["status"] == "NEEDS FIXES"
