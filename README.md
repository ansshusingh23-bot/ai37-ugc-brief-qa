# AI37 UGC Brief QA

AI37 UGC Brief QA is a small open-source checker for short-form UGC ad briefs. It helps creators, editors, and small agencies catch missing hooks, weak calls to action, unclear product moments, missing captions, and risky claim language before production.

## Why this exists

Many UGC ads fail before filming or generation because the brief is incomplete. A strong 9:16 brief should name the hook, problem, product moment, proof, caption plan, call to action, and disclosure needs. This tool turns that checklist into a simple local command.

## Features

- Scores a Markdown or text brief from 0 to 100
- Checks hook, problem, product moment, proof, captions, call to action, and AI disclosure
- Flags risky absolute claim words such as guaranteed, miracle, cure, and instant results
- Prints clear fix suggestions
- No network calls and no API keys required
- Works with Python 3.10 or newer

## Quick start

```bash
python3 brief_qa.py good-brief.md
python3 brief_qa.py weak-brief.md
```

## Example output

```text
Score: 100/100
Status: READY
Checks passed: hook, problem, product moment, proof, captions, call to action, disclosure
Fixes: none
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
```

## Maintainer

Primary maintainer: Anshu Singh, AI37 Studio.

## License

MIT. See LICENSE.
