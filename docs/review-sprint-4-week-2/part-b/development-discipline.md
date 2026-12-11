# Development Discipline

!!! success "Competency level: 3"
    Two merge requests this week, both reviewed, approved and merged:

    - [pilah-be #202](https://github.com/bank-sampah-PILAH/pilah-be/pull/202) (PIL-541, 2 commits and a `staging` merge): one red/green pair;
    - [pilah-be #203](https://github.com/bank-sampah-PILAH/pilah-be/pull/203) (PIL-542, 2 commits and a `staging` merge): one red/green pair.

    Every commit is a scoped Conventional Commit with its TDD phase in the subject. Each body says what the tests pin or what changed and why, then names the design issue, the pattern, its origin, the SOLID principles and the OWASP categories it guards. The PR descriptions have a before-and-after table, permalinks to the changed code, the local checks with their results, and what was left out and why.

    Heraldo's two post-approval notes were answered in each PR with the reason, and moved into their own issue rather than squeezed into these PRs.

## Merge requests

| MR | Opened (WIB) | Size | Commits | CI / SonarCloud | Status (1 Dec) |
|---|---|---|---|---|---|
| [#202 — PIL-541: give a Pengurus the Nasabah role when it joins a bank sampah](https://github.com/bank-sampah-PILAH/pilah-be/pull/202) | 26 Nov, 00:01 | +233 / −16, 7 files | 2 + 1 merge | green, gate passed, 0 issues, 100% of 16 lines | Approved by Heraldo (29 Nov); **merged 30 Nov** (19:43) |
| [#203 — PIL-542: give a Nasabah the Pengurus role by invite or bank registration](https://github.com/bank-sampah-PILAH/pilah-be/pull/203) | 26 Nov, 00:21 | +292 / −33, 6 files | 2 + 1 merge | green, gate passed, 0 issues, 100% of 19 lines | Approved by Heraldo (29 Nov); **merged 30 Nov** (19:43) |

## Why each MR has three commits

Each MR is one small issue, so its history is one TDD cycle and one merge:

| Commit | #202 | #203 | What it is |
|---|---|---|---|
| **[RED]** | [`cb3d6a8`](https://github.com/bank-sampah-PILAH/pilah-be/commit/cb3d6a8616fe95f798ce0455da79093a2bf65f58), 25 Nov 23:46 | [`2d7d030`](https://github.com/bank-sampah-PILAH/pilah-be/commit/2d7d030dc17ea8fead2407cd4e71d69b5c66d7b8), 26 Nov 00:07 | The failing tests that specify the behaviour: who may gain the role, and that a failure after the grant leaves no role behind |
| **[GREEN]** | [`6f16313`](https://github.com/bank-sampah-PILAH/pilah-be/commit/6f16313e13293faf36cd4b8c20e65b3c7309f69e), 26 Nov 00:00 | [`230a21c`](https://github.com/bank-sampah-PILAH/pilah-be/commit/230a21c224dded86eec517f6ba819a387818bd05), 26 Nov 00:20 | The code that makes them pass |
| Merge of `staging` | [`576d74f`](https://github.com/bank-sampah-PILAH/pilah-be/commit/576d74f2), 30 Nov 19:34 | [`08b2686`](https://github.com/bank-sampah-PILAH/pilah-be/commit/08b2686b), 30 Nov 19:34 | Not a code change. It made CI and SonarCloud run again against `staging` after the retarget (see item 6 below) |

- **No [REFACTOR] commit, because GREEN was already clean.** The one cleanup this change needed was one rule shared by two flows (accepting an invite and registering a bank): `_grant_pengurus_role` and `_may_become_pengurus`. Both flows needed it from their first passing line, so it was written as a shared function in GREEN, not extracted afterwards. A refactor commit would have had nothing left to change.
- **No fix-up commits, because the review asked for none.** Heraldo approved both MRs on 29 Nov. His two notes, an audit row for each granted role and a way to revoke a role, needed a new table and a migration, which would clash with his own PIL-326 stack. They were answered with that reason and moved to [PIL-550](https://linear.app/pilah-2/issue/PIL-550/mencatat-dan-mencabut-role-tambahan-audit-grant-revoke-saat-keluar), not added to these MRs (item 5 below).
- **The evidence is in what each commit contains,** not in how many there are. Every commit can be reviewed on its own. Its subject carries the TDD phase, and its body names the design issue, the pattern, SOLID and the OWASP categories. The two pairs give 100% new-code coverage, a stub that fails the push after the grant, and a real data collision for the retry loop. Splitting the same work into more commits would add history, not testing.

## Planning the week

1. **Only issues that can start now.** On 25 Nov, Linear was checked for unassigned issues in the active cycle. PIL-541 and PIL-542 depended only on Ghani's #184 (the `roles` field), which was in review, and their findings didn't touch the code these two change.
2. **Stacked, not blocked.** Both PRs target `feature/pil-251`, #184's branch. Each PR says so in its first line, and that it will be retargeted when #184 lands. The two are independent of each other (different files), so either could merge first.
3. **One issue per MR, one behaviour per red/green pair.**
4. **CI's own checks run locally before each push:** ruff check and format, `makemigrations --check`, strict mypy, diff-cover on the changed lines and the full suite. The Windows-only failures were compared with the base branch, failure for failure, before calling a run clean.
5. **A reviewer's note weighed against the rest of the repo.** Heraldo asked for an audit row for each granted role. That needs a new table and a migration, and Heraldo's own PIL-326 stack was still adding migrations up to `0045`. A second migration chain would have clashed, as one did on PIL-451. So the gap is stated in both PR descriptions, and the work is in [PIL-550](https://linear.app/pilah-2/issue/PIL-550/mencatat-dan-mencabut-role-tambahan-audit-grant-revoke-saat-keluar), linked to both issues ([reply on #202](https://github.com/bank-sampah-PILAH/pilah-be/pull/202#issuecomment-7276230904), [reply on #203](https://github.com/bank-sampah-PILAH/pilah-be/pull/203#issuecomment-7276231674)).
6. **Re-tested before merging, not after.** Retargeting a PR doesn't start a new CI run, and `staging` had gained #195, PIL-448, #207 and #209 since the last run. So `staging` was merged into each branch, CI and SonarCloud ran again, and only then were the PRs merged: #202 first, then #203 after checking it still merged cleanly. The `staging` CI run on the final merge commit passed and deployed to the staging server.

## Keeping stacked PRs mergeable

| Date (WIB) | Commit | What it carried |
|---|---|---|
| 30 Nov, 19:34 | [`576d74f`](https://github.com/bank-sampah-PILAH/pilah-be/commit/576d74f2) (#202), [`08b2686`](https://github.com/bank-sampah-PILAH/pilah-be/commit/08b2686b) (#203) | `staging` after #184 landed (19:28, as a regular merge, so each PR was left with only its own red and green commits), plus #195, PIL-448, #207 and #209. No conflicts. CI, CodeQL and SonarCloud passed on both, and the approvals stayed |

## Example commit messages

```
test(pil-542): [RED] a Nasabah becomes a Pengurus by invite or bank registration

Pin the PIL-542 contract before the code changes, on the existing
POST /api/v1/invites/accept and POST /api/v1/onboarding/bank-sampah,
called from a Nasabah session (active role nasabah):
...
Fails now: both endpoints sit behind IsPengelola, and both services
raise PermissionError for an account without the Pengurus role.

OWASP Top 10 guarded by these tests:
- A01 Broken Access Control: Pengurus endpoints stay closed until the
  registered bank is approved; a superadmin can't take either path; an
  account on a team can't join a second one.
- A04 Insecure Design: the Pengurus role only comes from a valid invite
  or a bank registration, never from a role the client asks for.
- A07 Identification and Authentication Failures: an invalid or expired
  invite token grants nothing.
```

```
feat(pil-541): [GREEN] give a Pengurus the Nasabah role when it joins a bank
...
Design issue: the role rule lived in two places that both said
"Nasabah only": the view's permission and the service. Widening it
needed to keep one owner for the rule.
Pattern: Strategy (DRF permission_classes): the endpoint swaps in its
own gate instead of IsNasabah changing for every caller; and Unit of
Work (transaction.atomic): the role grant and the membership commit or
roll back together.
Origin: designed in, from the PIL-541 scope ("satu transaksi").

SOLID:
- SRP: the permission only screens the session's role; register_nasabah
  owns who may hold the Nasabah role and grants it.
- OCP: a new permission class, not a wider IsNasabah, so other users of
  that class keep their behaviour.
```

The merge commits say why they exist: `Merge origin/staging into feature/pil-541: retarget onto staging after #184 merged`.
