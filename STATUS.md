# status

state: archived
goal: personal
remote: github-public
updated: 2026-10-14
stale-after-days: 30

## kpi
| kpi | target | current | as-of |
|---|---|---|---|

## focus
- Published and complete: round-based synthetic generator, analysis notebook, README with the findings, tests and CI. Local main and origin/main are both 61a1724 (the tests and CI were pushed on 2026-08-24); 9 tests pass and the dataset regenerates byte for byte on Python 3.10, 3.11 and 3.13.
- Review of 2026-09-29 (`REVIEW-2026-09-29.md`, local and untracked) found two content errors: the generated calendar runs Wednesday to Sunday, not Monday to Friday (39% of the deliveries fall on a weekend), and the notebook and README call FC the most expensive zone per item while their own table shows FE. Also a pandas floor that is too low (2.1, not 2.0), a CI that does not run the notebook, and a route_id parse that breaks with 10 vans.
- Six patches in `review-2026-09-29/` (untracked, not applied; 11 tests pass with all of them). GitHub Actions results for the pushed commits are not verified.

## next
- Owner: read the notebook diff of patches 0004-0006 (cells 4, 11, 16 and 19 change wording), apply 0002-0005 and, if wanted, 0006 (recalculates every published number), push normally and check `gh run list`.
- After the push: update `CLAUDE.md` (pandas 2.1 and the dataset counts) and delete the review files.

## blockers
- none

## archived
- 2026-10-14, Nicola: "non mi serve". Moved to D:\_archive\transport-performance-analysis.
