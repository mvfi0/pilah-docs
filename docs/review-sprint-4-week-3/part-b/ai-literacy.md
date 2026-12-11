# AI Literacy

!!! success "Competency level: 3"
    AI used critically:

    - **A sudden drop traced before it was fixed:** when `staging` fell to 99.1% after a release, SonarCloud's analysis history was read to find which scan caused it. The fix went into the pipeline. Hiding the drop with coverage exclusions was rejected.
    - **A flaky number measured until it was explained:** four lines that tests do run kept showing as uncovered. Running the browser suites one at a time, twice, showed parallel runs were dropping them.
    - **Uncovered lines sorted, not just covered:** each of SonarCloud's 51 lines was checked for whether the app can run it. Code it can't run was deleted, not given a test.
    - **Claims checked against the source before publishing:** on the Part A pages, a row written from a PR title was checked against the commit, found wrong, and corrected. A PR lookup that returned the wrong PR was rerun.

    Decisions with product or team impact were put to me: how to make the profile entry look clickable (label vs a sixth tab), and what to claim on each Part A page.

Evidence for this week:

- The PRs, reviews and pages linked below, each of which records the checks described here. The prompts themselves aren't published.

## How AI was used this week

- **Tool:** Claude Code as an agent in VS Code, across `pilah-mobile` and `pilah-docs`. GitHub through `gh`; SonarCloud through its API; Playwright for the web checks.
- **Guardrails:** the workspace skills and the rules kept in memory, such as:
    - the TDD phase in every commit subject;
    - the design issue, pattern (with its GoF category, introduced or used), origin and SOLID notes in each commit body;
    - 100% of changed code covered, checked on SonarCloud and not only locally;
    - Playwright E2E with screenshots for a web UI change;
    - a measured performance pass in every peer review.
- **New this week:** three things saved to memory:
    - always commit and push my pilah-docs changes (my instruction, 3 Dec);
    - SonarCloud files a tag scan under `staging`, which is how the release scan overwrote CI's analysis (4 Dec);
    - the usability finding and its fix, with what's still open (5 Dec).
- **My role:** running the usability test with clients (4 Dec), choosing the fix for it, choosing the Part A levels, and deciding when to merge.

## Where verification changed the outcome

| Situation | What happened |
|---|---|
| *3 Dec:* Part A, Secure Programming | Before citing an SSRF guard (A10), it **searched for one** in the code and found the outbound map call's guard. It also removed a `/riwayat` path it hadn't confirmed. |
| *3 Dec:* Part A, Platform Monitoring | A row described PR #208 from its title ("role and environment on every event"). It **read the commit:** the change records the screen-size class, not the role. The row was corrected. A lookup that had returned the newest merge instead of the PR that introduced each commit was **rerun**. |
| *3 Dec:* The coverage sweep (#317) | It **sorted the 51 uncovered lines** into code the app runs (tested), code with no caller (deleted, 18 + 1 lines and three widgets), and suites CI never ran (20 lines, fixed in CI). Writing tests for everything would have kept dead code alive. |
| *4 Dec:* `staging` at 99.1% after the release | It **read SonarCloud's analysis history** and found the `v2.3.0` tag scan had replaced CI's analysis. The ten web files at 0% were measured in Chrome by CI, but not by the release job. Excluding the files would have hidden the cause, so #324 fixes the release job. |
| *4 Dec:* Four lines uncovered that tests do run | It **ran the suites one at a time, twice:** all 138 lines were hit both times. So parallel runs were dropping them. `--concurrency=1` went into the script, with the cost (27 s instead of 7 s) stated in the PR. |
| *4 Dec:* #324's own CI skipped the browser job | It **noticed the PR wasn't testing itself.** The change selector didn't count the script as web code. A red test, then the fix. |
| *5 Dec:* Gabriel's #326 | From the PIL-541 and PIL-542 work in memory, it **knew accounts gain a second role after login** and checked what #326 does for them: the picker would come back. It posted this as a finding, with the scenario step by step. |
| *5 Dec:* The usability fix (#327) | It **offered me the options** (a label in place of the email, labels on the avatars, or a sixth bottom-bar tab), with the five-tab guideline against the last. I chose. It kept the PR to the card's contents so it wouldn't clash with #326. Gabriel confirmed it by merging both branches. |
| *7 Dec:* Rechecking #326 | Each finding was **checked against Gabriel's fix commit and SonarCloud** before approving. It also noticed Gabriel's 760 px limit was measured before #327 adds a caption, and took the re-measurement on itself. |

## Memory as working data

- **Rules applied unprompted:** the conventions above shaped every commit, PR and review this week.
- **Rules that changed this week's output:**
    - the 28 Nov GoF rule: #324's Facade is labelled "introduced", and the Programming page keeps introduced and used apart;
    - the 28 Nov performance rule: the #326 review has a performance section with the rebuild count;
    - "full coverage, checked on SonarCloud": #317 started from SonarCloud's uncovered lines, not a local report;
    - "Playwright for web UI PRs": #327's three entry points were checked in Chrome, with screenshots.
- **Saved from what happened this week:** the three notes above, so the next sudden coverage drop starts at the analysis history.
