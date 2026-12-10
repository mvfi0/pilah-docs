# Security

!!! warning "Competency level: 1"
    **No security scan this week.** The OWASP ZAP scan of PIL-541 and PIL-542 should have followed the merge on 30 Nov, as each finished sub-issue's has since 2 Nov. It didn't run, and it is still owed. Without a scan, level 3 (a scan, explained, with a patch plan) isn't met.

    **Three OWASP Top 10 categories are guarded in this week's commits,** each named in the commit message and each with a test behind it: **A01**, **A04** and **A07**. Level 2 needs five, so the week is claimed at level 1.

## OWASP categories in this week's commits

| Category | Guarded by | Check |
|---|---|---|
| **A01 Broken Access Control** | #202 [`cb3d6a8`](https://github.com/bank-sampah-PILAH/pilah-be/commit/cb3d6a8616fe95f798ce0455da79093a2bf65f58), [`6f16313`](https://github.com/bank-sampah-PILAH/pilah-be/commit/6f16313e13293faf36cd4b8c20e65b3c7309f69e); #203 [`2d7d030`](https://github.com/bank-sampah-PILAH/pilah-be/commit/2d7d030dc17ea8fead2407cd4e71d69b5c66d7b8), [`230a21c`](https://github.com/bank-sampah-PILAH/pilah-be/commit/230a21c224dded86eec517f6ba819a387818bd05) | A superadmin and an unfinished profile get 403 on the membership endpoint; a Pengurus can't approve its own application at another bank; Pengurus endpoints stay 403 until a superadmin approves the registered bank; an account already on a team can't join another |
| **A04 Insecure Design** | The same four commits | A role only comes with a flow that proves the right to it, never from a role the client names. A flow that fails after the grant leaves no role behind: two rollback tests, one through a stubbed push failure and one through a member-number collision |
| **A07 Identification and Authentication Failures** | #203 [`2d7d030`](https://github.com/bank-sampah-PILAH/pilah-be/commit/2d7d030dc17ea8fead2407cd4e71d69b5c66d7b8), [`230a21c`](https://github.com/bank-sampah-PILAH/pilah-be/commit/230a21c224dded86eec517f6ba819a387818bd05) | An invalid or expired invite token grants nothing: no role and no bank link |

## The rule this week's code is built around

**Gaining a role is a privilege change, so it can only happen as a side effect of a flow that already proves the right to it.**

| Role gained | The only way to get it | What still holds it back |
|---|---|---|
| Nasabah (PIL-541) | A membership application that passes every check | The membership is pending until that bank's pengurus approves it; a pending membership opens no saldo |
| Pengurus by invite (PIL-542) | A valid, unexpired invite to an active bank | One bank per pengurus |
| Pengurus by registration (PIL-542) | Registering a bank sampah | Every Pengurus endpoint stays closed (`IsActivePengelola`) until a superadmin approves the bank |

The client never names the role it wants, and there is no endpoint that adds one.

## Two gaps found in review, and where they went

Heraldo's [review](https://github.com/bank-sampah-PILAH/pilah-be/pull/203#pullrequestreview-6102088020) raised two points that are about security, not style:

| Gap | Risk today | Where it went |
|---|---|---|
| **A granted role writes no audit row** (A09). `UserRoleChangeLog` records switches, not grants | Nothing answers "who was given a second role, and when". Granting Pengurus is the more sensitive of the two | [PIL-550](https://linear.app/pilah-2/issue/PIL-550/mencatat-dan-mencabut-role-tambahan-audit-grant-revoke-saat-keluar): an append-only grant table, written by both grants |
| **Nothing removes a granted role** (A01). A pengurus removed through `TeamService` keeps `pengelola` in `roles` | None today: `IsActivePengelola` also needs an active bank link, which removal clears. If that rule ever loosens, the stale role becomes access | PIL-550: revoke on removal, or write down why the role is kept |

Neither is claimed as guarded this week. A09 and the removal half of A01 are open until PIL-550 is built.

## Still owed

| Item | Plan |
|---|---|
| **ZAP scan of PIL-541 and PIL-542** | Scan `POST /onboarding/nasabah` as a Pengurus, and `POST /invites/accept` and `POST /onboarding/bank-sampah` as a Nasabah, using the POST-only scanning added on 23 Nov ([report](../../security/zap-2026-11-23.md)). Then check afterwards that no account gained a role it shouldn't have |
