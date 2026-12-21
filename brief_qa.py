#!/usr/bin/env python3
"""Score a short-form UGC ad brief before production."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

CHECKS = {
    "hook": [r"\bhook\b", r"\bfirst (2|two) seconds\b", r"\bopening\b"],
    "problem": [r"\bproblem\b", r"\bpain\b", r"\bstruggle\b"],
    "product moment": [r"\bproduct moment\b", r"\bclose[- ]?up\b", r"\btexture\b", r"\bapplication\b"],
    "proof": [r"\bproof\b", r"\bbefore and after\b", r"\bdemo\b", r"\bresult\b"],
    "captions": [r"\bcaption", r"\bon[- ]screen text\b", r"\bsubtitle"],
    "call to action": [r"\bcall to action\b", r"\bcta\b", r"\btap\b", r"\bshop now\b", r"\blearn more\b"],
    "disclosure": [r"\bdisclosure\b", r"\bai presenter\b", r"\bai[- ]generated\b", r"\bsponsored\b"],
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
]

FIXES = {
    "hook": "Add a hook for the first 2 seconds.",
    "problem": "Name the buyer problem in simple words.",
    "product moment": "Add a visible product moment or close-up.",
    "proof": "Add a proof moment, demo, or before and after routine.",
    "captions": "Add a caption plan with readable on-screen text.",
    "call to action": "Add one clear call to action.",
    "disclosure": "Add AI or sponsored disclosure where required.",
}


def score_brief(text: str) -> dict:
    lower = text.lower()
    passed = []
    missing = []
    for name, patterns in CHECKS.items():
        if any(re.search(pattern, lower) for pattern in patterns):
            passed.append(name)
        else:
            missing.append(name)
    risky = [word for word in RISKY_WORDS if word in lower]
    base = round((len(passed) / len(CHECKS)) * 100)
    penalty = min(30, len(risky) * 10)
    score = max(0, base - penalty)
    status = "READY" if score >= 85 and not risky else "NEEDS FIXES"
    fixes = [FIXES[name] for name in missing]
    if risky:
        fixes.append("Remove or substantiate risky claim words: " + ", ".join(risky) + ".")
    return {
        "score": score,
        "status": status,
        "passed": passed,
        "missing": missing,
        "risky": risky,
        "fixes": fixes,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Score a UGC ad brief.")
    parser.add_argument("brief", help="Path to a Markdown or text brief")
    args = parser.parse_args(argv)
    text = Path(args.brief).read_text(encoding="utf-8")
    result = score_brief(text)
    print(f"Score: {result['score']}/100")
    print(f"Status: {result['status']}")
    print("Checks passed: " + (", ".join(result["passed"]) if result["passed"] else "none"))
    if result["missing"]:
        print("Missing: " + ", ".join(result["missing"]))
    if result["risky"]:
        print("Risky claim words: " + ", ".join(result["risky"]))
    print("Fixes: " + (" ".join(result["fixes"]) if result["fixes"] else "none"))
    return 0 if result["status"] == "READY" else 1


if __name__ == "__main__":
    sys.exit(main())
