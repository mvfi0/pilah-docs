# Code Quality

!!! success "Competency level: 3"
    No open SonarCloud issue on either of this week's merge requests. Both pass the quality gate with 0 security hotspots and 0.0% duplication on new code, and 100% of new code covered: [pilah-be #202](https://github.com/bank-sampah-PILAH/pilah-be/pull/202) 16 lines, [#203](https://github.com/bank-sampah-PILAH/pilah-be/pull/203) 19 lines.

    - **The repo's own linters clean before every push:** ruff (check and format), strict mypy, and `makemigrations --check`.
    - **No widened shared code:** the two shared gates every other endpoint uses, `IsNasabah` and `IsPengelola`, weren't edited. New classes were added beside them.
    - **No duplicated grant:** the Pengurus grant is one function called by both flows.

## SonarCloud, per merge request

| Scope | Open issues | New-code coverage | Duplication on new code | Security hotspots | Quality gate | Last analysis (WIB) |
|---|---|---|---|---|---|---|
| pilah-be [#202](https://github.com/bank-sampah-PILAH/pilah-be/pull/202) (PIL-541) | 0 | 100% of 16 lines | 0.0% | 0 | Passed | 30 Nov, 19:39 |
| pilah-be [#203](https://github.com/bank-sampah-PILAH/pilah-be/pull/203) (PIL-542) | 0 | 100% of 19 lines | 0.0% | 0 | Passed | 30 Nov, 19:41 |

Read from the SonarCloud API on 11 Dec (`api/measures/component`, `api/qualitygates/project_status`, `api/measures/search_history`). Each PR was analysed twice, on 26 Nov against `feature/pil-251` and on 30 Nov after the `staging` merge. Both analyses had 0 issues. The figures above are from the second, which covers the code as merged, before the 1 Dec deadline.

## Kept out of the code

- **A wider shared gate.** The quickest change was to let a Pengurus through `IsNasabah`. That would have opened every Nasabah endpoint to Pengurus sessions. A new class changes only the endpoint that needed it.
- **A second copy of the role rule.** The permission classes say only who the session is; the services say who may hold the role. Each rule is written once.
- **A dead class left unexplained.** After #202, `IsNasabah` has no production user, but #184's tests still reference it. Removing it would have touched a teammate's open PR's tests, so it stays, and the PR description says why.
- **A migration added to a crowded graph.** The audit table Heraldo suggested would have been a migration racing the PIL-326 stack's. It went to PIL-550 instead.

## Local checks before every push

| MR | Suite | Linters |
|---|---|---|
| #202 (26 Nov) | The affected suites, 404 tests, then the full suite: only the 16 Windows-only failures, the same as on the base | ruff check and format clean; strict mypy: only the 4 Windows-only `tests/load` errors, the same as on the base; `makemigrations --check`: no changes |
| #203 (26 Nov) | The full suite: the same 16 Windows-only failures | Same as #202 |
| Both (30 Nov) | Merged onto Rifqi's updated `feature/pil-251`: 1,215 tests on PostgreSQL 16, the same 16 failures only | — |

The 16 failures are in the deploy-workflow, cloud bootstrap and load-test script tests. They fail on Windows on file modes and shell paths, and pass on Linux CI.
