# IR Part B Sprint 4 Week 2

Evidence for the individual review (IR), organised by competency. Each page states the competency level and the dated evidence behind it, with commit and PR links.

Part B — Hardskills: Best Practice, for Sprint 4 week 2.

!!! note "What this page covers"
    [Sprint 4 Week 1](../review-sprint-4-week-1/index.md) claims work up to 24 Nov. This page covers **Wed 25 Nov – Tue 1 Dec**, up to the Tuesday it was due. The coverage and usability work of 3–5 Dec (pilah-mobile #317, #324, #327) belongs to [the next week](../review-sprint-4-week-3/index.md).

    - **A second role for an account, from the two flows that prove the right to it**, on the backend:
        - [PIL-541](https://linear.app/pilah-2/issue/PIL-541) → [pilah-be #202](https://github.com/bank-sampah-PILAH/pilah-be/pull/202): a Pengurus who applies for a Nasabah membership gets the Nasabah role;
        - [PIL-542](https://linear.app/pilah-2/issue/PIL-542) → [pilah-be #203](https://github.com/bank-sampah-PILAH/pilah-be/pull/203): a Nasabah who accepts a team invite, or registers a bank sampah, gets the Pengurus role.
    - Both were built test-first (25–26 Nov), stacked on Ghani's [#184](https://github.com/bank-sampah-PILAH/pilah-be/pull/184) while it was in review, approved by Heraldo (29 Nov), then retargeted to `staging` and merged once #184 landed (30 Nov).
    - **A review of Ghani's [pilah-mobile #294](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/294)** (30 Nov), with a measured performance finding: picking the role the login already carries costs a second session.
    - **Heraldo's two notes** (no audit row for a granted role, and no way to remove it) answered with the reason they don't fit these PRs, and moved to a new issue, [PIL-550](https://linear.app/pilah-2/issue/PIL-550/mencatat-dan-mencabut-role-tambahan-audit-grant-revoke-saat-keluar).

| Competency | Level | Status (1 Dec) |
|---|---|---|
| [Test Driven Development](part-b/tdd.md) | **4** | Two `[RED]` → `[GREEN]` pairs, one per MR. SonarCloud new-code coverage 100% on both (16 and 19 lines). A stub that fails the superadmin push halfway through a bank registration proves the role and the bank link roll back together |
| [Programming](part-b/programming.md) | **3** | The session check and the business rule kept in separate layers: a new DRF permission class per endpoint (Strategy), the grant inside the service's transaction (Unit of Work). GoF patterns from all three categories: Strategy introduced; Facade and Factory Method (loosely) used. SOLID shown with code |
| [Development Discipline](part-b/development-discipline.md) | **3** | Two MRs, each a single issue and a single red/green pair. Every subject carries its TDD phase; every body names the design issue, pattern, origin, SOLID and the OWASP categories. Stacked, retargeted and re-tested against `staging` before merging |
| [Team Development Management](part-b/team-development-management.md) | **3** | A review of Ghani's #294: three correctness points confirmed with permalinks, and one performance finding measured in a scratch test (1 extra round trip, 12 SQL statements, a refresh token never blacklisted), with a three-line fix and the test for it |
| [Code Quality](part-b/code-quality.md) | **3** | 0 open SonarCloud issues, 0 hotspots and 0.0% duplication on new code on both MRs; quality gates passed. ruff, strict mypy and the migration check clean |
| [Security](part-b/security.md) | **3** | Three OWASP categories (A01, A04, A07) named in the commits, each with a test behind it. **The ZAP scan of PIL-541 and PIL-542 ran late, on 11 Dec** ([report](../security/zap-2026-12-11.md)): no 5xx in about 1,500 attacks, and no role gained beyond the drives'. The manual check after it found that a Pengurus can approve its own application; a test-first fix is planned. Level 1 if late evidence doesn't count |
| [AI Literacy](part-b/ai-literacy.md) | **3** | A reviewer's suggestion weighed against the migration graph instead of applied by reflex; Windows-only failures checked against the base branch; a review claim measured before it was posted; GoF labels checked against the commit that introduced them |

Work this week:

- **PIL-541 and PIL-542** (25–26 Nov): #202 and #203, test-first, stacked on #184.
- **IR documentation:** Sprint 4 Week 1 Part B and C (26 Nov), the GoF patterns on its Programming page (28 Nov).
- **Review** of Ghani's pilah-mobile #294 (30 Nov).
- **Merges** (30 Nov): Heraldo's notes answered and moved to PIL-550; #202 and #203 retargeted to `staging`, re-tested and merged after #184 landed.
