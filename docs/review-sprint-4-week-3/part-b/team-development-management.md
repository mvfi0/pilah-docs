# Team Development Management

!!! success "Competency level: 3"
    **A review of Gabriel's [pilah-mobile #326](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/326)** (clearer role switching for a Pengurus who is also a Nasabah, on the web), then a recheck and an approval:

    - **5 Dec, [the review](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/326#pullrequestreview-6201584274):**
        - **A correctness bug, against the PR's own goal.** An account that gains its second role later still has the role picker come back on refresh, which is the problem #326 fixes.
        - **Coverage at 93.3%,** with a concrete test for each of the 7 uncovered lines.
        - **A usability finding** from the 4 Dec test, scoped so it wouldn't clash with his PR.
        - **A performance pass,** with what was checked and why it's fine.
    - **7 Dec, [recheck and approval](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/326#pullrequestreview-6217300449):** each finding checked against Gabriel's fix commit, and one non-blocking note left for my own follow-up.

    Gabriel fixed all of it: the bug with a test of the exact scenario, and coverage to 100% of 110 lines. Level 3 is detailed comments with feasible improvement suggestions.

## The review, 5 Dec

Reviewed at [`c12b6e1`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/c12b6e12cb916e3bc379e393ba697e24f51dc3fd), as a comment review in Bahasa Indonesia, with six inline comments.

### 1. A role gained later never gets `role_confirmed`

The [inline comment on `_persistSession`](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/326#discussion_r4809940159) walks through the scenario:

1. A single-role Pengurus logs in. The session is stored with `role_confirmed: false`, the default.
2. They apply for a membership and gain the Nasabah role (PIL-541, [#202](https://github.com/bank-sampah-PILAH/pilah-be/pull/202), my own backend work from the week before).
3. `reloadOwnedRoles` now sees two roles, but the stored flag is still `false`.
4. On the next refresh, "Masuk sebagai" opens again: exactly what #326 set out to stop.

Many of the team's dual-role accounts are made this way, through a membership, an invite or a bank registration (PIL-541 and PIL-542). Knowing that backend work is what made this case visible.

### 2. Coverage, 93.3% (for information)

SonarCloud had 7 of 105 new lines uncovered. Each got an inline comment with the test that would cover it:

| File | Lines | Suggested test |
|---|---|---|
| [`main_page.dart`](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/326#discussion_r4809940165) | 343, 370, 373 | Drive the switch from the shell in `role_navigation_switch_test.dart` |
| [`role_switch_observer.dart`](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/326#discussion_r4809940170) | 68 | One observer test without `onSuccess`: finish a switch, `pumpToast(tester)`, expect "Peran aktif: Nasabah". Every existing test passed `onSuccess`, so the toast the app uses never ran |
| [`authentication_interactor.dart`](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/326#discussion_r4809940173) | 48–49 | An interactor test with a mock repository: `when(() => repo.isActiveRoleConfirmed()).thenAnswer((_) async => true)` |
| [`preview_authentication.dart`](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/326#discussion_r4809940175) | 43 | One `expect(await auth.isActiveRoleConfirmed(), isTrue)` in the existing preview test |

### 3. The usability test, 4 Dec

Clients still struggled to find the role switch. The profile card at the foot of the rail didn't look clickable, and they compared it with WhatsApp, whose profile entry says what it is. The [inline comment](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/326#discussion_r4809940176) says I would fix it in a separate PR that changes only the card's contents, so it wouldn't clash with Gabriel's. I [linked #327](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/326#discussion_r4810391085) in the thread once it was open.

### Performance

Two things were checked, and the review says why neither needs a change:

- **Rebuilds:** `_ShellContent` watches `roleSwitchProvider`, so the shell's chrome rebuilds twice per switch (busy on, busy off). The page body is passed in as a built widget, so the page itself doesn't rebuild.
- **Startup:** `_restoreSession` adds one keystore read per cold start, and only for dual-role accounts.

## The recheck, 7 Dec

[Approved](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/326#pullrequestreview-6217300449) at [`386ca62`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/386ca6235e1a4118b06bf3b7724978e75e9161ec), after checking each finding against its fix:

| Finding | Fix | Checked |
|---|---|---|
| A role gained later | [`66716b3`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/66716b3fd839386f6d18377b2c643d9368708cae) | `role_confirmation_test.dart` tests the exact bug with the real repository, interactor and notifier: log in with one role, `/auth/me` returns two, refresh, still Pengurus, no picker. The opposite case is tested too: an account that logged in with two roles still sees the picker |
| Coverage | Tests added | SonarCloud: 100% of 110 new lines, quality gate OK. All four places I flagged are covered |
| The rail on short windows (Gabriel's own addition, not one of my findings) | [`386ca62`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/386ca6235e1a4118b06bf3b7724978e75e9161ec) | Good: the limit is measured and kept as a constant in `LayoutBreakpoint`. One non-blocking note: the 760 px was measured before #327 adds a "Profil" caption (about 20 px). I took the follow-up on myself, to re-measure in #327 once #326 merged |

Performance again: nothing to change. `hasRoomForRoleCaption` reads `MediaQuery.sizeOf`, so the rail rebuilds only when the window size changes.

## Review threads received on my own MRs

My MRs this week were reviewed by Pascal (#317, #324, #327), Heraldo (#324, #327), Gabriel (#327), Ghani (#324) and Tristan (#324, #327). Pascal's point on #317 was fixed and merged on 3 Dec. The findings on #324 and #327 arrived between 4 and 8 Dec and were answered on 10 Dec, in the next week. The rubric scores reviews given, so they are listed here only for completeness.
