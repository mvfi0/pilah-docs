# IR Part A — Cognitive

Evidence for the individual review (IR) Part A: six mandatory competencies and four electives, each assessed over the whole project rather than per week. Each page states the claimed level, the rubric criteria, and the evidence for each one. Where a criterion asks for a verbal explanation, the page writes it down first.

| # | Competency | Level | Summary |
|---|---|---|---|
| 1 | [Software Methodology: TDD](tdd.md) | **3** | Three features built test-first on both backend and app: pencairan, scheduled prices, void a setoran. 50 red → green pairs with commit links and sizes. Coverage per MR and Part B at 3 or above for seven weeks. Positive, negative and corner cases. 11 defects caught by a failing test before merge. Tools, stubs, mocks and dummy data, F.I.R.S.T., a rubric mapping, and test code in the appendix |
| 2 | Best Practice Programming, SOLID | — | Not written yet |
| 3 | [Static Analysis of Program Quality](static-analysis.md) | **1** | How static analysis relates to QA and the shift-left pattern; the linters, CodeQL and SonarCloud in both repos' CI; eight issues followed from identification to resolution with their commits (SonarCloud S3776 ×3, S3358, S1192, mypy strict, ruff format) plus a fix to SonarCloud's setup; 0 open issues on staging |
| 4 | [Team Work with Tools](team-work-with-tools.md) | **2** | The team's tools and workflow; 33 PRs through it, all merged; how disciplined tool use helps the team; problems in how the team uses its tools |
| 5 | [Platform Monitoring](platform-monitoring.md) | **1** | PostHog as the app's main monitoring tool: what it is, why we use it, the events, errors with request ids and masked replays it collects; the platforms PILAH runs on (Cloud Run, Cloud SQL, Fly.io, Firebase, Google Play) and the monitoring each gives without setup; the request-id logs and the database health check PILAH feeds into them, with a live check of staging; `/healthz` is unreachable on Cloud Run, a reserved path |
| 6 | [Secure Programming](secure-programming.md) | **1** | The stack and its security modules; all 10 OWASP Top 10 items, each with where PILAH guards it; Google sign-in checked on the server and our own JWT; role and bank-sampah authorization on the backend, a role table for every route in the app; applied in my own PRs; why a fake frontend gets nothing from our backend; known limits |

See also [IR Part B, starting at Sprint 1 Week 1](../review/index.md) and [IR Part C, softskills](../review-part-c/index.md).
