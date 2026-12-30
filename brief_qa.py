#!/usr/bin/env python3
"""Score a short-form UGC ad brief before production.

AI37 UGC Brief QA checks a Markdown or text brief for the pieces a
9:16 UGC ad needs before filming or generation: hook, problem, product
moment, proof, captions, call to action, disclosure, format/duration,
and audience. It also flags risky absolute claim language.

Local only: no network calls, no API keys. Python 3.10+.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path

__version__ = "0.2.0"

CHECKS: dict[str, list[str]] = {
    "hook": [r"\bhook\b", r"\bfirst (2|two) seconds\b", r"\bopening\b"],
    "problem": [r"\bproblem\b", r"\bpain\b", r"\bstruggle\b"],
    "product moment": [
        r"\bproduct moment\b",
        r"\bclose[- ]?up\b",
        r"\btexture\b",
        r"\bapplication\b",
    ],
    "proof": [r"\bproof\b", r"\bbefore and after\b", r"\bdemo\b", r"\bresult\b"],
    "captions": [r"\bcaption", r"\bon[- ]screen text\b", r"\bsubtitle"],
    "call to action": [
        r"\bcall to action\b",
        r"\bcta\b",
        r"\btap\b",
        r"\bshop now\b",
        r"\blearn more\b",
    ],
    "disclosure": [
        r"\bdisclosure\b",
        r"\bai presenter\b",
        r"\bai[- ]generated\b",
        r"\bsponsored\b",
    ],
    "format": [
        r"\b9:16\b",
        r"\bvertical\b",
        r"\b\d{1,3}\s*(s|sec|secs|seconds)\b",
        r"\bduration\b",
        r"\bruntime\b",
    ],
    "audience": [
        r"\baudience\b",
        r"\btarget\b",
        r"\bfor (women|men|moms|dads|creators|founders|beginners)\b",
        r"\bage[sd]?\s*\d",
    ],
}

RISKY_WORDS = [
    "guaranteed",
    "miracle",
    "cure",
    "cures",
    "instant results",
    "overnight",
    "permanent",
    "clinically proven",
    "doctor approved",
    "100% effective",
    "no side effects",
    "best in the world",
]

FIXES = {
    "hook": "Add a hook for the first 2 seconds.",
    "problem": "Name the buyer problem in simple words.",
    "product moment": "Add a visible product moment or close-up.",
    "proof": "Add a proof moment, demo, or before and after routine.",
    "captions": "Add a caption plan with readable on-screen text.",
    "call to action": "Add one clear call to action.",
    "disclosure": "Add AI or sponsored disclosure where required.",
    "format": "State the format and duration, for example 9:16, 20 seconds.",
    "audience": "Name the target audience the ad is speaking to.",
}

READY_THRESHOLD = 85
RISKY_PENALTY_EACH = 10
RISKY_PENALTY_MAX = 30


@dataclass
class BriefResult:
    """Result of scoring one brief.

    Mapping access (``result["score"]``) is kept for compatibility
    with the 0.1 dict return value.
    """

    score: int
    status: str
    passed: list[str] = field(default_factory=list)
    missing: list[str] = field(default_factory=list)
    risky: list[str] = field(default_factory=list)
    fixes: list[str] = field(default_factory=list)
    source: str | None = None

    def __getitem__(self, key: str):
        return getattr(self, key)

    def to_dict(self) -> dict:
        data = asdict(self)
        if data["source"] is None:
            del data["source"]
        return data


def find_risky_words(text: str) -> list[str]:
    """Return risky claim phrases present in *text*.

    Matching uses word boundaries, so "secure" and "procurement"
    do not flag "cure".
    """
    lower = text.lower()
    found = []
    for phrase in RISKY_WORDS:
        pattern = r"(?<!\w)" + re.escape(phrase) + r"(?!\w)"
        if re.search(pattern, lower):
            found.append(phrase)
    return found


def score_brief(text: str, source: str | None = None) -> BriefResult:
    """Score one brief's text and return a :class:`BriefResult`."""
    lower = text.lower()
    passed: list[str] = []
    missing: list[str] = []
    for name, patterns in CHECKS.items():
        if any(re.search(pattern, lower) for pattern in patterns):
            passed.append(name)
        else:
            missing.append(name)

    risky = find_risky_words(text)
    base = round((len(passed) / len(CHECKS)) * 100)
    penalty = min(RISKY_PENALTY_MAX, len(risky) * RISKY_PENALTY_EACH)
    score = max(0, base - penalty)
    status = "READY" if score >= READY_THRESHOLD and not risky else "NEEDS FIXES"

    fixes = [FIXES[name] for name in missing]
    if risky:
        fixes.append(
            "Remove or substantiate risky claim words: " + ", ".join(risky) + "."
        )

    return BriefResult(
        score=score,
        status=status,
        passed=passed,
        missing=missing,
        risky=risky,
        fixes=fixes,
        source=source,
    )


def format_text(result: BriefResult) -> str:
    lines = []
    if result.source:
        lines.append(f"Brief: {result.source}")
    lines.append(f"Score: {result.score}/100")
    lines.append(f"Status: {result.status}")
    lines.append(
        "Checks passed: " + (", ".join(result.passed) if result.passed else "none")
    )
    if result.missing:
        lines.append("Missing: " + ", ".join(result.missing))
    if result.risky:
        lines.append("Risky claim words: " + ", ".join(result.risky))
    lines.append("Fixes: " + (" ".join(result.fixes) if result.fixes else "none"))
    return "\n".join(lines)


def read_brief(path: str) -> str:
    """Read a brief from *path*, or from stdin when path is '-'."""
    if path == "-":
        return sys.stdin.read()
    return Path(path).read_text(encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="brief-qa",
        description="Score one or more UGC ad briefs before production.",
    )
    parser.add_argument(
        "briefs",
        nargs="+",
        help="Path(s) to Markdown or text briefs, or '-' to read stdin",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print machine-readable JSON instead of text",
    )
    parser.add_argument(
        "--min-score",
        type=int,
        default=None,
        metavar="N",
        help="Exit non-zero if any brief scores below N (0-100)",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    args = parser.parse_args(argv)

    if args.min_score is not None and not 0 <= args.min_score <= 100:
        parser.error("--min-score must be between 0 and 100")

    results: list[BriefResult] = []
    for path in args.briefs:
        try:
            text = read_brief(path)
        except OSError as exc:
            print(f"error: cannot read {path}: {exc.strerror or exc}", file=sys.stderr)
            return 2
        label = None if len(args.briefs) == 1 and path != "-" else path
        results.append(score_brief(text, source=label))

    if args.json:
        payload = [r.to_dict() for r in results]
        print(json.dumps(payload[0] if len(payload) == 1 else payload, indent=2))
    else:
        print("\n\n".join(format_text(r) for r in results))

    if args.min_score is not None:
        return 0 if all(r.score >= args.min_score for r in results) else 1
    return 0 if all(r.status == "READY" for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
