# Test Driven Development

!!! success "Competency level: 4"
    **Level 3 met:** both MRs this week were built test-first, with the phase in every commit subject. In [pilah-be #202](https://github.com/bank-sampah-PILAH/pilah-be/pull/202) and [#203](https://github.com/bank-sampah-PILAH/pilah-be/pull/203) the `[GREEN]` commit came only after its `[RED]` commit, and each `[RED]` commit was run and seen to fail before the code changed.

    - Every changed line is covered: SonarCloud reports 100% of new code on both, 16 lines on #202 and 19 on #203. Locally, diff-cover reported 100% of the 113 and 149 changed lines, tests included.
    - The tests cover the positive case, each refusal and the corner cases (see [the table](#positive-negative-and-corner-cases)).
    - **Old tests that pinned the old rule were changed in the red commit, not deleted.** Four existing tests said "a Pengurus is always refused" or "a Nasabah can't join a team". Each now pins the case that is still refused (a superadmin), or the new rule.

    **Level 4:** advanced testing methods, for test isolation:

    - **A stub that fails on purpose:** `unittest.mock.patch` replaces `queue_push` with one that raises, so a bank registration fails *after* the role was granted. The test then proves the role, the bank link and the bank are all rolled back.
    - **A failure forced through real data, not a mock:** a row numbered `NAS-0002` makes every member number collide, so the save gives up after the grant, and the test proves the role is gone.
    - **Real JWTs and a real database** everywhere else, because the rules under test live in the transaction and the permission classes.

## When each piece was done

Sprint 4 Week 2 runs from **Wed 25 Nov to Tue 1 Dec** (WIB), the IR due date. Every commit and every SonarCloud analysis on this page falls inside that range.

| Date (WIB) | Work | Commits |
|---|---|---|
| Wed 25 Nov, 23:46 – Thu 26 Nov, 00:00 | [#202](https://github.com/bank-sampah-PILAH/pilah-be/pull/202), PIL-541: red, then green | [`cb3d6a8`](https://github.com/bank-sampah-PILAH/pilah-be/commit/cb3d6a8616fe95f798ce0455da79093a2bf65f58), [`6f16313`](https://github.com/bank-sampah-PILAH/pilah-be/commit/6f16313e13293faf36cd4b8c20e65b3c7309f69e) |
| Thu 26 Nov, 00:07–00:20 | [#203](https://github.com/bank-sampah-PILAH/pilah-be/pull/203), PIL-542: red, then green | [`2d7d030`](https://github.com/bank-sampah-PILAH/pilah-be/commit/2d7d030dc17ea8fead2407cd4e71d69b5c66d7b8), [`230a21c`](https://github.com/bank-sampah-PILAH/pilah-be/commit/230a21c224dded86eec517f6ba819a387818bd05) |
| Mon 30 Nov, 19:34 | Both: `staging` merged in after #184 landed, so CI ran against it | [`576d74f`](https://github.com/bank-sampah-PILAH/pilah-be/commit/576d74f2), [`08b2686`](https://github.com/bank-sampah-PILAH/pilah-be/commit/08b2686b) |
| **Tue 1 Dec** | **Due date** | — |

**Every app commit belongs to a PR.** The commits outside a PR are in this documentation repo, which is pushed straight to `main`.

## Coverage proof at a glance

| MR | Work | Commits (WIB) | Last SonarCloud analysis (WIB) | New-code coverage | Quality gate |
|---|---|---|---|---|---|
| pilah-be [#202](https://github.com/bank-sampah-PILAH/pilah-be/pull/202) | PIL-541: a Pengurus joins as a Nasabah | 25 Nov, 23:46 – 26 Nov, 00:00 | 30 Nov, 19:39 | [100% of 16 lines](https://sonarcloud.io/component_measures?id=bank-sampah-PILAH_pilah-be&pullRequest=202&metric=new_coverage&view=list) | Passed |
| pilah-be [#203](https://github.com/bank-sampah-PILAH/pilah-be/pull/203) | PIL-542: a Nasabah becomes a Pengurus | 26 Nov, 00:07–00:20 | 30 Nov, 19:41 | [100% of 19 lines](https://sonarcloud.io/component_measures?id=bank-sampah-PILAH_pilah-be&pullRequest=203&metric=new_coverage&view=list) | Passed |

Read from the SonarCloud API on 11 Dec (`api/measures/component`, `api/qualitygates/project_status`, and `api/measures/search_history` for the analysis dates). Both last analyses are of the branches after the `staging` merge, so they cover the code as merged, and both ran before the 1 Dec deadline.

## [pilah-be #202](https://github.com/bank-sampah-PILAH/pilah-be/pull/202), PIL-541

| Step | Commit | What the red commit's tests failed on |
|---|---|---|
| Red | [`cb3d6a8`](https://github.com/bank-sampah-PILAH/pilah-be/commit/cb3d6a8616fe95f798ce0455da79093a2bf65f58) | The endpoint's `IsNasabah` gate answered 403 to every Pengurus token, and `register_nasabah` raised `PermissionError` for an account without the Nasabah role |
| Green | [`6f16313`](https://github.com/bank-sampah-PILAH/pilah-be/commit/6f16313e13293faf36cd4b8c20e65b3c7309f69e) | `IsMembershipApplicant` on the endpoint, and `_grant_nasabah_role` inside `register_nasabah`'s transaction, after every check has passed |

The new file is `tests/regression/nasabah/test_pengurus_joins_as_nasabah.py`, nine tests. The two existing tests that pinned "a Pengurus is always refused" now pin a superadmin, because that is the rule PIL-541 keeps.

```python title="tests/regression/nasabah/test_pengurus_joins_as_nasabah.py"
def test_an_application_that_fails_while_saving_rolls_the_role_back(self) -> None:
    # The bank holds one row numbered NAS-0002, so every number derived
    # from its row count collides and the save gives up after the role
    # was already granted.
    Nasabah.objects.create(
        bank_sampah=self.other_bank,
        nomor="NAS-0002",
        nama="Lama",
        no_hp="+628111111111",
        email="lama@example.com",
        alamat="Jl. A",
    )

    response = self.apply(self.other_bank)

    self.assertEqual(response.status_code, 400)
    self.assertEqual(response.data, {"error": "Gagal membuat nomor nasabah, silakan coba lagi"})
    self.assertEqual(self.roles(), [PENGELOLA])
    self.assertFalse(Nasabah.objects.filter(user=self.user).exists())
```

The grant happens before the membership is saved, so this is the test that proves the grant is inside the transaction. Heraldo singled it out in his [approval](https://github.com/bank-sampah-PILAH/pilah-be/pull/202#pullrequestreview-6102087946): "the assertion I would have asked for".

## [pilah-be #203](https://github.com/bank-sampah-PILAH/pilah-be/pull/203), PIL-542

| Step | Commit | What the red commit's tests failed on |
|---|---|---|
| Red | [`2d7d030`](https://github.com/bank-sampah-PILAH/pilah-be/commit/2d7d030dc17ea8fead2407cd4e71d69b5c66d7b8) | Both endpoints sat behind `IsPengelola`, and both services raised `PermissionError` for an account without the Pengurus role. All six new tests failed, and so did the three updated ones |
| Green | [`230a21c`](https://github.com/bank-sampah-PILAH/pilah-be/commit/230a21c224dded86eec517f6ba819a387818bd05) | `CanBecomePengurus` on both endpoints, and `_grant_pengurus_role` saved in the same `user.save()` as the bank link |

The new file is `tests/regression/identity/test_nasabah_becomes_pengurus.py`, six tests. The red commit also changes three existing tests that pinned the old rule, including one from #184 (`test_invite_http_endpoints_require_active_pengelola_role`), which now checks both invite URLs from both sessions. The PR description says why that rule had to change.

```python title="tests/regression/identity/test_nasabah_becomes_pengurus.py"
def test_a_bank_registration_that_fails_midway_adds_no_role(self) -> None:
    User.objects.create_user(email="admin@example.com", role=User.Role.SUPERADMIN)

    with (
        patch("apps.bank_sampah.services.queue_push", side_effect=RuntimeError("push down")),
        self.assertRaises(RuntimeError),
    ):
        BankOnboardingService.register_bank_sampah(self.customer, self.bank_payload())

    customer = self.refreshed()
    self.assertEqual(customer.roles, [NASABAH])
    self.assertIsNone(customer.bank_sampah_id)
    self.assertFalse(BankSampah.objects.filter(nama="Bank Sampah Warga").exists())
```

`queue_push` runs last, after the bank is saved and the role is granted, so a push that fails is the latest point a registration can fail. Heraldo, in his [approval](https://github.com/bank-sampah-PILAH/pilah-be/pull/203#pullrequestreview-6102088020): "the right test to have".

## Mocks, stubs and real collaborators

| Double | Kind | Replaces | Why | Used in |
|---|---|---|---|---|
| `patch("apps.bank_sampah.services.queue_push", side_effect=RuntimeError(...))` | Stub (`unittest.mock`) | The push to the superadmins | Makes the registration fail at its last step, after the grant, without breaking anything real | `test_nasabah_becomes_pengurus.py` |
| A `NAS-0002` row | Real data arranged to collide | — | Every derived member number collides, so the save loop gives up after the grant. A mock here would skip the retry loop under test | `test_pengurus_joins_as_nasabah.py` |

**Where nothing is faked, on purpose.** Every other test runs on a real database and signs in with real JWTs. The rules under test are a permission class reading the token's role, a row lock and a transaction. Faking any of them would test nothing.

## Checked before pushing

| Check | #202 | #203 |
|---|---|---|
| Changed lines (diff-cover against `feature/pil-251`) | 113, 100% | 149, 100% |
| ruff check and format | clean | clean |
| `makemigrations --check` | no changes | no changes |
| mypy `--strict` | only the 4 Windows-only `tests/load` errors, the same as on the base | same |
| Full suite | the same 16 Windows-only failures as on the base branch, in the load-runner and deploy-workflow tests | same |

On 30 Nov both PRs were merged together onto Rifqi's updated `feature/pil-251` and all 1,215 backend tests were run on PostgreSQL 16: again only the same 16 Windows-only failures. After the retarget, CI ran on Linux against `staging` and passed.

## Positive, negative and corner cases

| Behaviour | Positive | Negative | Corner |
|---|---|---|---|
| A Pengurus applies as a Nasabah (#202) | At its own bank and at another; the membership waits as pending | A duplicate is a 400; only the other bank's pengurus can approve; a superadmin and an unfinished profile get 403 | No role after an early refusal, a missing address, or a failure while saving; a plain Nasabah keeps one role |
| A Nasabah joins a team by invite (#203) | Joins that bank as a regular pengurus and appears in its team list | An invalid or expired invite adds no role; an account already on a team can't join another | The Nasabah membership, saldo and riwayat are unchanged after a real setoran |
| A Nasabah registers a bank (#203) | Becomes the Pengurus Utama of a pending bank | A superadmin is refused by the endpoint and the service | Pengurus endpoints stay 403 until the superadmin approves; a push failure rolls back the role, link and bank |
