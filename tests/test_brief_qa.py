import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import io
import json
import sys

import pytest

from brief_qa import find_risky_words, main, score_brief

GOOD_BRIEF = """
Hook: My routine felt messy.
Problem: Too many products.
Product moment: Texture close-up.
Proof: Before and after routine board.
Captions: Burned captions.
Call to action: Tap to see the routine.
Disclosure: AI presenter.
Format: 9:16 vertical, 20 seconds.
Audience: For women building a simple morning routine.
"""


def test_good_brief_is_ready():
    result = score_brief(GOOD_BRIEF)
    assert result.score == 100
    assert result.status == "READY"
    assert result.missing == []
    assert result.risky == []


def test_result_keeps_dict_style_access():
    result = score_brief(GOOD_BRIEF)
    assert result["score"] == 100
    assert result["status"] == "READY"


def test_risky_claims_are_flagged():
    result = score_brief("Hook: Miracle cure with guaranteed instant results. Tap now.")
    assert "miracle" in result.risky
    assert "cure" in result.risky
    assert "guaranteed" in result.risky
    assert result.status == "NEEDS FIXES"


def test_risky_matching_uses_word_boundaries():
    # "secure" and "procurement" contain "cure" but are not claims.
    assert find_risky_words("A secure checkout and simple procurement.") == []
    assert find_risky_words("This will cure it.") == ["cure"]


def test_risky_penalty_is_capped():
    text = GOOD_BRIEF + "\nMiracle cure, guaranteed, permanent, overnight."
    result = score_brief(text)
    assert result.score == 70  # 100 - capped 30 point penalty
    assert result.status == "NEEDS FIXES"


def test_empty_brief_scores_zero():
    result = score_brief("")
    assert result.score == 0
    assert result.status == "NEEDS FIXES"
    assert len(result.missing) == 9
    assert len(result.fixes) == 9


def test_missing_format_and_audience_are_reported():
    text = GOOD_BRIEF.replace("Format: 9:16 vertical, 20 seconds.", "").replace(
        "Audience: For women building a simple morning routine.", ""
    )
    result = score_brief(text)
    assert "format" in result.missing
    assert "audience" in result.missing
    assert result.status == "NEEDS FIXES"


def test_cli_json_output(tmp_path, capsys):
    brief = tmp_path / "brief.md"
    brief.write_text(GOOD_BRIEF, encoding="utf-8")
    assert main([str(brief), "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["score"] == 100
    assert payload["status"] == "READY"


def test_cli_multiple_files(tmp_path, capsys):
    good = tmp_path / "good.md"
    weak = tmp_path / "weak.md"
    good.write_text(GOOD_BRIEF, encoding="utf-8")
    weak.write_text("Make a nice video.", encoding="utf-8")
    assert main([str(good), str(weak), "--json"]) == 1
    payload = json.loads(capsys.readouterr().out)
    assert [item["score"] for item in payload] == [100, 0]
    assert payload[0]["source"] == str(good)


def test_cli_min_score(tmp_path, capsys):
    brief = tmp_path / "brief.md"
    brief.write_text("Hook: Hello. Tap now.", encoding="utf-8")
    assert main([str(brief), "--min-score", "10"]) == 0
    capsys.readouterr()
    assert main([str(brief), "--min-score", "90"]) == 1


def test_cli_missing_file_returns_2(capsys):
    assert main(["does-not-exist.md"]) == 2
    assert "cannot read" in capsys.readouterr().err


def test_cli_reads_stdin(monkeypatch, capsys):
    monkeypatch.setattr(sys, "stdin", io.StringIO(GOOD_BRIEF))
    assert main(["-"]) == 0
    assert "Score: 100/100" in capsys.readouterr().out


def test_cli_rejects_bad_min_score():
    with pytest.raises(SystemExit):
        main(["-", "--min-score", "101"])
