# Development Discipline

!!! success "Competency level: 3"
    Three new merge requests this week, each on a single concern, and all three reviewed:

    - [pilah-mobile #317](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/317) (5 commits): `lib/` to full coverage. Merged on 3 Dec after Pascal's approval, with his one non-blocking point fixed first;
    - [pilah-mobile #324](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/324) (4 commits): the release scan gets CI's browser coverage. Approved by Pascal on 8 Dec;
    - [pilah-mobile #327](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/327) (4 commits): every profile entry says "Profil". Approved by Heraldo on 7 Dec.

    Every commit is a scoped Conventional Commit. Each #324 and #327 subject carries its TDD phase; #317's two refactors carry `[REFACTOR]`, and its test commit says it covers existing code. Each design commit's body names the design issue, the pattern with its GoF category and whether it was introduced or used, the origin, and the SOLID notes. The PR descriptions show the problem with numbers (SonarCloud before and after, a table of what was wrong where), the fix, the tests in commit order, and what was checked locally and on CI.

## Merge requests

| MR | Opened (WIB) | Size | Commits | CI / SonarCloud | Status (8 Dec) |
|---|---|---|---|---|---|
| [#317 — test(coverage): bring lib/ to full coverage](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/317) | 3 Dec, 16:32 | +137 / −408, 21 files | 5 | green, gate passed, 0 issues, 100% of 2 lines | Approved by Pascal (3 Dec, 17:38); **merged 3 Dec** (18:01) |
| [#324 — ci(coverage): give the release Sonar scan CI's browser coverage](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/324) | 4 Dec, 16:57 | +96 / −17, 7 files at the 8 Dec head | 4 | green incl. the browser job, gate passed, 0 issues | **Approved** by Pascal (8 Dec, 11:35); reviewed by Ghani, Heraldo and Tristan. Waiting on Tristan to merge |
| [#327 — fix(profile): make every profile entry say "Profil"](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/327) | 5 Dec, 16:57 | +386 / −138, 10 files at the 8 Dec head | 4 | green, gate passed, 0 issues, 100% of 39 lines | **Approved** by Heraldo (7 Dec, 15:36); reviewed by Gabriel, Tristan and Pascal |

#324 and #327 were reviewed by four teammates each between 4 and 8 Dec. Their findings were answered test-first on 10 Dec, and #327 was merged that day. That is next week's work, and it isn't counted here.

## Planning the week

1. **Read the numbers before writing tests.** #317 started from SonarCloud's `staging` analysis: 51 uncovered lines in 15 files. Each was sorted into "the app runs it" (test it), "nothing calls it" (remove it), or "it's tested, but CI never runs the test" (fix CI). Each kind went into its own commit.
2. **A regression traced to its cause before fixing it.** After the `v2.3.0` release, `staging` dropped to 99.1%. SonarCloud's analysis history showed the release job's tag scan had replaced CI's analysis, so the fix went into the pipeline (#324), not into exclusions.
3. **A user finding turned into a scoped PR the next day.** The 4 Dec usability test found the profile entries didn't look clickable. #327 changes only the contents of the profile entries. It was kept clear of Gabriel's open #326, which moves cards in the same files. Gabriel then merged the two branches himself and confirmed it: "merge-nya bersih, … 417 tes lulus".
4. **One behaviour per red/green pair.** #327: the rail and drawer card, then the phone avatars. #324: the shared script, then the change selector.
5. **Review points that came in before merging were fixed before merging.** Pascal flagged three stale test stubs on #317. The fix, [`1c31c7a`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/1c31c7a6), also caught a fourth he hadn't listed, then #317 was merged.
6. **Checked the way CI checks:** `flutter analyze`, the affected test folders, the 54 workflow tests and actionlint locally. Playwright in Chrome for #327's three entry points, with screenshots at three widths. The Windows-only failures were checked against `staging`.

## Example commit messages

```
ci(coverage): [GREEN] give the release Sonar scan CI's browser coverage

The v2.3.0 tag scan sent only the VM trace. A tag has no branch, so
SonarCloud filed it under its main branch, staging, and replaced CI's
analysis: ten web-only files went to 0% and staging dropped from
100.0% (4 uncovered) to 99.1% (224 uncovered).
...
Design issue: two workflows each kept their own way of measuring the
web code, and the release copy had fallen behind (no browser trace, an
older exclusion list).
Pattern: Facade (GoF, Structural), introduced. One script stands in
front of the Chrome test runner, its flags and the path rewrite; both
workflows call it and know none of that.
Origin: SonarCloud staging measures after the 3 Dec v2.3.0 release.
SOLID: SRP (the script only produces the browser trace; the workflows
only decide when to scan); OCP (a new test/browser/ suite is measured
without editing either workflow).
```

```
refactor(onboarding): [REFACTOR] remove the pre-redesign step layout

Since the registration redesign (#183), both callers of
OnboardingStepScaffold (registration of a bank sampah, and of a nasabah)
pass actions, and both pass an empty footer. The scaffold's other branch,
the old green header, form card and footer in a scroll view, could no longer
be reached.
...
Design issue: dead code and a speculative parameter, an optional actions
whose absence selected a layout no caller uses.
Pattern: Remove Dead Code and Remove Parameter (Fowler). No GoF pattern.
Origin: own refactor, found by the coverage sweep.
```

```
test(main): [RED] the profile card says it opens your profile

Usability test, 4 Dec 2026: clients did not see the card at the foot of
the web rail and drawer (avatar, name, email) as something to click, so
they never found the profile or the role switch behind it. They pointed
at WhatsApp, whose own entry says "You".
...
```
