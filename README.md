# AI37 UGC Brief QA

[![tests](https://github.com/ansshusingh23-bot/ai37-ugc-brief-qa/actions/workflows/tests.yml/badge.svg)](https://github.com/ansshusingh23-bot/ai37-ugc-brief-qa/actions/workflows/tests.yml)

AI37 UGC Brief QA is a small open-source checker for short-form UGC ad briefs. It helps creators, editors, and small agencies catch missing hooks, weak calls to action, unclear product moments, missing captions, and risky claim language before production.

## Why this exists

Many UGC ads fail before filming or generation because the brief is incomplete. A strong 9:16 brief should name the hook, problem, product moment, proof, caption plan, call to action, disclosure needs, format and duration, and target audience. This tool turns that checklist into a simple local command, so a weak brief gets fixed on paper instead of after an expensive shoot or render.

## Features

- Scores a Markdown or text brief from 0 to 100
- Checks hook, problem, product moment, proof, captions, call to action, AI disclosure, format/duration, and audience
- Flags risky absolute claim words such as guaranteed, miracle, cure, and instant results, using word-boundary matching so "secure" is not flagged as "cure"
- Prints clear fix suggestions for every missing piece
- Scores several briefs in one run, reads from stdin, and prints JSON for scripts and CI
- `--min-score` gate for CI pipelines: exit non-zero when a brief is too weak
- No network calls and no API keys required
- Works with Python 3.10 or newer, zero runtime dependencies

## Quick start

```bash
python3 brief_qa.py examples/good-brief.md
python3 brief_qa.py examples/weak-brief.md
python3 brief_qa.py examples/risky-brief.md
```

Or install it as a command:

```bash
pip install .
brief-qa examples/good-brief.md
```

## Example output

```text
Score: 100/100
Status: READY
Checks passed: hook, problem, product moment, proof, captions, call to action, disclosure, format, audience
Fixes: none
```

A brief is `READY` at 85+ with no risky claim words. Each risky phrase costs 10 points, capped at 30.

## Usage

```bash
# One brief
python3 brief_qa.py brief.md

# Several briefs at once
python3 brief_qa.py briefs/*.md

# JSON for scripts
python3 brief_qa.py brief.md --json

# CI gate: fail the build if any brief scores under 85
python3 brief_qa.py briefs/*.md --min-score 85

# Read a brief from stdin
cat brief.md | python3 brief_qa.py -
```

Exit codes: `0` all briefs ready (or at/above `--min-score`), `1` a brief needs fixes, `2` a file could not be read.

## Use as a library

```python
from brief_qa import score_brief

result = score_brief(open("brief.md").read())
print(result.score, result.status, result.missing, result.risky)
```

## Brief format

Use plain headings or labels in your brief:

```markdown
Hook: My morning routine felt messy until this one step.
Problem: Products pile up and nothing feels simple.
Product moment: Show the jar opening and texture close-up.
Proof: Show the before and after routine board.
Captions: Burned captions, large readable text.
Call to action: Tap to see the routine.
Disclosure: AI presenter. Brand approved claims only.
Format: 9:16 vertical, 20 seconds.
Audience: For women building a simple morning routine.
```

See `examples/` for a good brief, a weak brief, and a risky-claim brief.

## Development

```bash
python3 -m pytest
```

Tests run in GitHub Actions on Python 3.10 to 3.13. See `CHANGELOG.md` for release notes and `CONTRIBUTING.md` to contribute.

## Maintainer

Primary maintainer: Anshu Singh, AI37 Studio.

## License

MIT. See LICENSE.
