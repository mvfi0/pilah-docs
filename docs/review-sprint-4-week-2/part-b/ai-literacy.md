# AI Literacy

!!! success "Competency level: 3"
    AI used critically:

    - **A reviewer's suggestion weighed, not applied by reflex:** an audit row for each granted role sounded like a quick add. Checked against the migration graph, it would have raced a teammate's open migration stack, so it went to its own issue with the reason.
    - **A review claim measured before it was posted:** the #294 performance finding was backed by a scratch test that counted the SQL statements and the outstanding tokens, not by reading the code alone.
    - **Failures compared, not dismissed:** "only Windows-only failures" was checked by running the base branch and matching the failures one for one (16 and 16; 4 and 4 mypy errors).
    - **Labels checked against history:** before GoF patterns were added to the Sprint 4 Week 1 page, each one was checked for whether that week's code introduced it or only used it. All four were existing, and the page says so.

    Decisions with product or team impact were put to me: stacking on Ghani's PR, whether PIL-543 could start yet, and when to merge.

Evidence for this week:

- The PRs, the review, the replies and the issue linked below, each of which records the checks described here. The prompts themselves aren't published.

## How AI was used this week

- **Tool:** Claude Code as an agent in VS Code, across `pilah-be`, `pilah-mobile` and `pilah-docs`. Linear through Composio, GitHub through `gh`, SonarCloud through its API, PostgreSQL 16 through `pgserver`.
- **Guardrails:** the workspace skills and the rules kept in memory, such as:
    - the TDD phase in every commit subject;
    - the design issue, pattern, origin, OWASP and SOLID notes in each commit body;
    - only suggesting issues that can start now;
    - merging only approved PRs, and checking a merge by the PR's state.
- **New this week:** two rules I gave on 28 Nov, saved to memory:
    - introduce a GoF pattern in a commit when the work calls for one, across all three categories each week, and never force one;
    - give teammates' PRs a measured performance pass in review.
- **My role:** choosing the issues, deciding to stack on #184, asking for the review of #294, and deciding when to merge.

## Where verification changed the outcome

| Situation | What happened |
|---|---|
| *25 Nov:* "Can we stack on Ghani's #184 while it's in review?" | It **read #184's open findings first** (a Django admin crash and the `/auth/me` role) and checked that neither touched the code PIL-541 and PIL-542 change, before saying yes. |
| *25 Nov:* The full suite on Windows | 16 failures. It **ran the base branch** and matched them one for one, all in the deploy and load-test script tests. It did the same for mypy (4 and 4) before calling the run clean. |
| *25 Nov:* Memory before more test runs | It **checked free memory first** (about 2.5 GB of commit memory), remembering the 16 Nov crash, and looked for leftover processes from the last scan. |
| *27 Nov:* "How about PIL-543?" | It **checked what PIL-543 would sit on**, and found that Tristan had just asked for a redesign of the exact Profil UI it extends. So it advised against stacking there yet. |
| *28 Nov:* GoF patterns for the S4W1 page | It **checked each pattern against the code's history**. All four were already in the codebase, so the page labels them "used", not "introduced". That led to the 28 Nov rule. |
| *30 Nov:* Heraldo's audit-row note | It started on the audit row, then **stopped**: a grant can't be written into `UserRoleChangeLog`, a new table needs a migration, and the PIL-326 stack was adding migrations up to `0045`. It told me why, stated the gap in both PRs, and created PIL-550. |
| *30 Nov:* The #294 performance finding | It **measured before posting:** a scratch test on #195's backend, `CaptureQueriesContext` for the SQL, and the token tables for outstanding refresh tokens. The comment shows the numbers, not a guess. |
| *30 Nov:* After #184 merged | It **checked how #184 was merged** (a regular merge, not a squash) before retargeting. It also knew a retarget doesn't rerun CI, so it merged `staging` into both PRs and waited for green before merging. |

## Memory as working data

- **Rules applied unprompted:** the conventions above shaped every commit, PR and reply this week.
- **Rules that changed this week's output:**
    - "only issues that can start now" decided which issues were proposed on 25 and 27 Nov;
    - the 16 Nov memory lesson decided to check free memory before the test runs;
    - the 28 Nov performance rule produced the measured #294 finding two days later.
- **Saved from what happened this week:**
    - the two 28 Nov rules (GoF patterns; performance in reviews);
    - the PIL-541 and PIL-542 progress, including the owed ZAP scan, so it isn't forgotten (it ran on 11 Dec, [report](../../security/zap-2026-12-11.md));
    - the updated list of Windows-only failures (5 became 16 on `feature/pil-251`).
