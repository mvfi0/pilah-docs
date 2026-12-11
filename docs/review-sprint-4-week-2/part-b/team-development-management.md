# Team Development Management

!!! success "Competency level: 3"
    **One review of a teammate's MR this week:** Ghani's [pilah-mobile #294](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/294) (PIL-494, choose an assigned role after login), on 30 Nov. The [review](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/294#pullrequestreview-6110828852) has:

    - **Correctness, confirmed with permalinks:** the three guards that stop a late or stale response from restoring a logged-out session, each linked to its lines.
    - **A performance finding, measured:** choosing the role the login token already carries still calls `switch-role`. A scratch Django test against the backend it calls showed **one extra round trip, 12 SQL statements, and a second refresh token** while the login's own is never blacklisted. The [inline comment](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/294#discussion_r4738111733) gives a three-line fix and the test that would pin it.
    - **A backend follow-up,** put where it belongs: the same stray refresh token when the *other* role is chosen, which is a change to #195, not to #294.

    Level 3 is detailed comments with feasible suggestions. The finding is concrete and measured, with a fix small enough to apply in the PR.

## The review

| | |
|---|---|
| MR | [pilah-mobile #294](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/294), Ghani: a multi-role account chooses its role after login |
| Reviewed | 30 Nov, 17:51 WIB, at [`02615cd`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/02615cda7beb34a69e03c4701a950da45d8ff4d0) |
| Verdict | Comment: "the flow is correct as it is"; the finding is non-blocking |
| What happened next | Merged on 1 Dec without the short-circuit. The finding is still on the thread, with its fix |

### What it confirmed

- The session revision guards in [`selectRole`](https://github.com/bank-sampah-PILAH/pilah-mobile/blob/02615cda7beb34a69e03c4701a950da45d8ff4d0/lib/features/authentication/presentation/providers/authentication_provider.dart#L69-L87) and [`refreshUser`](https://github.com/bank-sampah-PILAH/pilah-mobile/blob/02615cda7beb34a69e03c4701a950da45d8ff4d0/lib/features/authentication/presentation/providers/authentication_provider.dart#L250-L260) stop a late activation or a stale refresh from restoring a logged-out session.
- [`_queueTokenWrite`](https://github.com/bank-sampah-PILAH/pilah-mobile/blob/02615cda7beb34a69e03c4701a950da45d8ff4d0/lib/features/authentication/data/auth_repository_impl.dart#L27-L31) serialises token writes, so a logout can't be overwritten by a slower login.
- The router keeps `/select-role` in front of every URL until a role is active.

### The performance finding

The login response is saved with a valid token for the account's primary role. When the user then picks that same role, the app still calls `POST /auth/switch-role`. To measure what that costs, a scratch test was run against #195, the backend PR that serves `switch-role`: a dual-role account logs in, then switches to the role its login token already carries. `CaptureQueriesContext` counted the SQL, and SimpleJWT's `OutstandingToken` and `BlacklistedToken` tables showed the tokens.

| | Login | Switch to the same role |
|---|---|---|
| HTTP requests | 1 | **1 extra round trip** |
| SQL statements | 9 | **12**: a `SELECT … FOR UPDATE` on the user row, a throttle-cache read and write, and an `OutstandingToken` insert |
| Refresh tokens left outstanding | 1 | **2**, none blacklisted: the login's refresh token stays valid until it expires |

It also spends one of the account's ten switches a minute (`switch_role: 10/min`). Suggested fix, before the revision bump in `selectRole`:

```dart
// The persisted login session already carries this role.
if (role == current.authEntity.role) {
  _emitAuthenticated(current.authEntity);
  return;
}
```

And the test, next to the existing duplicate-activation one: select the login's role, expect `Authenticated`, and `verifyNever(() => useCases.selectRole(any()))`.

**Why it matters more than one request:** it happens on every login where the user keeps their primary role, which is the common case. And the refresh token it leaves outstanding is a valid credential for longer than it needs to be.

## Review threads received and answered

| MR | Reviewer | Finding | Answer |
|---|---|---|---|
| [pilah-be #202](https://github.com/bank-sampah-PILAH/pilah-be/pull/202), [#203](https://github.com/bank-sampah-PILAH/pilah-be/pull/203) | Heraldo ([approval](https://github.com/bank-sampah-PILAH/pilah-be/pull/202#pullrequestreview-6102087946), 29 Nov), two notes | 1. Granting a role writes no audit row, unlike `change_role`; 2. nothing removes the role if the membership is rejected or the pengurus is removed | Agreed on both. `UserRoleChangeLog` records a switch (from → to); a grant has no "from", so it needs its own table and a migration, which would clash with the open PIL-326 stack. Stated in both PR descriptions, and moved to [PIL-550](https://linear.app/pilah-2/issue/PIL-550/mencatat-dan-mencabut-role-tambahan-audit-grant-revoke-saat-keluar) ([reply on #202](https://github.com/bank-sampah-PILAH/pilah-be/pull/202#issuecomment-7276230904), [reply on #203](https://github.com/bank-sampah-PILAH/pilah-be/pull/203#issuecomment-7276231674), 30 Nov) |

## Reviews of my MRs this week

| MR | Reviewer | Verdict |
|---|---|---|
| [pilah-be #202](https://github.com/bank-sampah-PILAH/pilah-be/pull/202) | Heraldo, 29 Nov | [Approved](https://github.com/bank-sampah-PILAH/pilah-be/pull/202#pullrequestreview-6102087946), after checking that the grant appends to the row `lock_account` reloaded, not a stale copy |
| [pilah-be #203](https://github.com/bank-sampah-PILAH/pilah-be/pull/203) | Heraldo, 29 Nov | [Approved](https://github.com/bank-sampah-PILAH/pilah-be/pull/203#pullrequestreview-6102088020): "Folding `roles` into the same `save()` as `bank_sampah` is what makes the pair atomic" |
