# Changelog

## 0.2.0

- Added format/duration and audience checks (9 checks total).
- Fixed risky-word matching to use word boundaries, so words like
  "secure" no longer flag "cure".
- Added risky phrases: "100% effective", "no side effects",
  "best in the world".
- CLI now scores multiple briefs in one run, reads stdin with `-`,
  prints JSON with `--json`, and gates CI with `--min-score`.
- Missing files now print a clear error and exit with code 2.
- `score_brief` returns a typed `BriefResult`; dict-style access
  (`result["score"]`) still works.
- Added `pyproject.toml` packaging with a `brief-qa` console script,
  a GitHub Actions test workflow (Python 3.10-3.13), a risky-brief
  example, and a much larger test suite.

## 0.1.0

- Initial public release: 7 checks, risky claim flags, fix
  suggestions, examples, and tests.
