# IR Part B Sprint 4 Week 3

Evidence for the individual review (IR), organised by competency. Each page states the competency level and the dated evidence behind it, with commit and PR links.

Part B — Hardskills: Best Practice, for Sprint 4 week 3.

!!! note "What this page covers"
    [Sprint 4 Week 2](../review-sprint-4-week-2/index.md) claims work up to 1 Dec. This page covers **Wed 2 – Tue 8 Dec**, up to the Tuesday it was due. The second round on #324 and #327 (answering their reviews, 10 Dec) and the merge of #327 belong to the next week.

    - **Coverage the project can trust,** on pilah-mobile:
        - [#317](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/317) (3 Dec): `lib/` back to full line coverage on SonarCloud. Code nothing called was removed instead of tested, the missing tests were added, and three browser suites CI never ran now run;
        - [#324](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/324) (4 Dec): the `v2.3.0` release scan had dropped `staging` from 100.0% to 99.1%, because it sent no browser coverage. One shared script now measures the web code for CI and the release job alike.
    - **A usability finding, fixed test-first:** in the usability test with clients on 4 Dec, the profile entries didn't look clickable, so clients couldn't find the role switch. [#327](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/327) (5 Dec) labels every one of them.
    - **A review of Gabriel's [#326](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/326)** (5 Dec) that found a bug the PR set out to fix, then a recheck and approval (7 Dec).

| Competency | Level | Status (8 Dec) |
|---|---|---|
| [Test Driven Development](part-b/tdd.md) | **4** | #324 and #327: two `[RED]` → `[GREEN]` pairs each. #317 adds tests for existing code, and its two `[REFACTOR]` commits remove dead code under a green suite. SonarCloud new-code coverage 100% on #317 and #327; #324 changes no app code. Mocktail fakes, a stub API that records requests, and DI registrations swapped in a test |
| [Programming](part-b/programming.md) | **3** | One script in front of the browser test runner for both pipelines (Facade, introduced); dead code and a speculative parameter removed; one shared label for every profile entry. GoF patterns from all three categories, each labelled introduced or used. SOLID shown with code |
| [Development Discipline](part-b/development-discipline.md) | **3** | Three new MRs: #317 merged after review, #324 approved, #327 approved. Each is a single concern. Every subject in #324 and #327 carries its TDD phase; every body names the design issue, pattern and origin |
| [Team Development Management](part-b/team-development-management.md) | **3** | Gabriel's #326: a correctness bug that would have brought back the very prompt the PR removes, 7 uncovered lines with a test suggested for each, a usability note, and a performance pass. A recheck against each finding, then approval |
| [Code Quality](part-b/code-quality.md) | **3** | 0 open SonarCloud issues, 0 hotspots and 0.0% duplication on all three MRs; quality gates passed. Two of the three MRs raise the project's own quality checks: full coverage on `staging`, and a release scan that can't lower it again |
| [Security](part-b/security.md) | **3** | Four OWASP categories with a test behind them (A04, A05, A08, A09). **The ZAP scan of #327 ran late, on 11 Dec** ([report](../security/zap-2026-12-11-pr-327.md)): the web build and the API behind the profile entry, no High alert, no 5xx, two role-claim checks by hand, and a full web CSP planned. Level 1 if late evidence doesn't count |
| [AI Literacy](part-b/ai-literacy.md) | **3** | A sudden coverage drop traced to the scan that caused it, not "fixed" with exclusions; a parallel-run flake measured until it was explained; a review finding checked against the shipped code before it was posted; Part A pages checked against the code, and a row written from a PR title corrected after reading the commit |

Work this week:

- **IR Part A** (3 Dec): Static Analysis, Secure Programming and Platform Monitoring pages.
- **Coverage:** #317 (3 Dec, merged the same day after Pascal's approval) and #324 (4 Dec).
- **Usability test with clients** (4 Dec), then #327 (5 Dec).
- **Review** of Gabriel's #326 (5 Dec), recheck and approval (7 Dec).
