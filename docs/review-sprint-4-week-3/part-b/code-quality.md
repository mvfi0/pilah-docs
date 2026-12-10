# Code Quality

!!! success "Competency level: 3"
    No open SonarCloud issue on any of this week's three merge requests. All three pass the quality gate with 0 security hotspots and 0.0% duplication on new code. [pilah-mobile #317](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/317) and [#327](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/327) have 100% of new code covered; [#324](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/324) changes CI only.

    Two of the three MRs are about the quality tooling itself:

    - **#317 brought `staging` from 99.8% (51 uncovered lines in 15 files) to 100.0%, with 4 lines left that #324 then explained,** by testing the code the app runs, deleting the code it can't run, and making CI run three browser suites it had been skipping.
    - **#324 makes the release scan measure what CI measures.** The `v2.3.0` tag scan had replaced `staging`'s analysis with one that had no browser trace, so `staging` read 99.1% with 224 uncovered lines. Both pipelines now share one script, and a test keeps their exclusion lists in step.

## SonarCloud, per merge request

| Scope | Open issues | New-code coverage | Duplication on new code | Security hotspots | Quality gate | Source |
|---|---|---|---|---|---|---|
| pilah-mobile [#317](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/317) | 0 | 100% of 2 lines | 0.0% | 0 | Passed | SonarCloud API, last analysis 3 Dec, 18:00 WIB |
| pilah-mobile [#324](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/324) | 0 | no coverable lines | — | 0 | Passed | [Pascal's review](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/324#pullrequestreview-6234381802) at `a692685`, 8 Dec |
| pilah-mobile [#327](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/327) | 0 | 100% of 39 lines | 0.0% | 0 | Passed | [Pascal's review](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/327#pullrequestreview-6234381091) at `0ea076c`, 8 Dec |

SonarCloud keeps only the latest new-code figures for a PR, and #324 and #327 were analysed again on 10 Dec. So for those two, the figures as of the deadline are the ones Pascal read off SonarCloud in his reviews. The analysis history confirms 0 issues at the 4 Dec and 5 Dec analyses.

**Next week, for the record:** a refactor on 10 Dec in #327 briefly added one issue (S3776, cognitive complexity 16 against a limit of 15). It was fixed by extracting a method in the next commit, before the merge.

## `staging`, before and after this week's work

| Analysis on SonarCloud `staging` | Coverage | Uncovered lines |
|---|---|---|
| 2 Dec, before #317 | 99.8% | 51, in 15 files |
| 4 Dec, 01:15 WIB: CI on `cd429fc`, after #317 | 100.0% | 4, all in `posthog_web_client.dart`, dropped by parallel browser runs |
| 4 Dec, 05:34 WIB: the `v2.3.0` release scan, filed under `staging` | 99.1% | 224: ten web-only files at 0% |
| After #324 | Fixes both causes: the release scan sends the browser trace, and the suites run one at a time | — |

## Kept out of the code

- **Tests that keep dead code alive.** The fastest way to 100% would have been tests for `getBeranda` and the old onboarding layout. Nothing calls them, so they were deleted instead: −408 lines in #317.
- **Exclusions instead of a fix.** The release scan's drop could have been hidden by excluding the web files. #324 sends the real trace instead. The only files excluded are ones no test runner can measure, and the PR says why for each.
- **Two copies of the same wording.** All the profile entries take their words from `ProfileEntryLabel`.
- **Design-lint violations.** The design lints fail on Windows for path-separator reasons, so #327's added lines were checked by hand: no hard-coded font sizes, radii, colours or raw buttons.

## Local checks before every push

| MR | Suite | Linters |
|---|---|---|
| #317 (3 Dec) | Each new test on its own; the three browser suites in Chrome | `flutter analyze`: no issues |
| #324 (4 Dec) | 54 workflow tests, the 2 new ones passing; only the 3 Windows-only failures, which also fail on `staging`. The script itself: 133 browser tests, all passing | actionlint on both workflows: clean |
| #327 (5 Dec) | 365 tests in `dashboard`, `beranda`, `main` and `profil_nasabah_test`, plus 57 shell and replay tests; Playwright in Chrome for the three entry points | `flutter analyze`: no issues; design lints by hand |
