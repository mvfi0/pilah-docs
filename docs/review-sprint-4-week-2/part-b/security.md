# Security

!!! warning "Competency level: 3 (the scan ran late, on 11 Dec)"
    **The OWASP ZAP scan of PIL-541 and PIL-542 ran on 11 Dec, ten days after this week's 1 Dec due date.** It should have followed the merge on 30 Nov, as each finished sub-issue's has since 2 Nov. Until 11 Dec this page claimed level 1. With the scan done it has a scan, explained, with a patch plan: [OWASP ZAP per sub-issue, 11 Dec](../../security/zap-2026-12-11.md). If late evidence doesn't count for this week, the claim is level 1.

    **Three OWASP Top 10 categories are guarded in this week's commits,** each named in the commit message and each with a test behind it: **A01**, **A04** and **A07**.

    **The scan found one gap in this week's own code:** a Pengurus can approve its own membership application at the bank it runs ([finding 1](../../security/zap-2026-12-11.md#1-a-pengurus-can-approve-its-own-membership-application-new-from-the-manual-check)). ZAP didn't find it; the manual check afterwards did.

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

## The ZAP scan (run late, 11 Dec)

Full report: [OWASP ZAP per sub-issue, 11 Dec](../../security/zap-2026-12-11.md). Two scans, each signed in as the role that takes the path: `POST /onboarding/nasabah` as the demo Pengurus (PIL-541), and `POST /invites/accept`, `POST /bank-sampah/invite/join` and `POST /onboarding/bank-sampah` as the demo Nasabah (PIL-542). All four were scanned from their recorded requests, with the drive's real bodies.

| What | Result |
|---|---|
| ZAP alerts | No High, and no new ZAP finding: the known CSP wildcard (26 Oct) and the dev server's banner |
| Attacks on the four role-granting paths | About 1,500, **no 5xx**. A changed invite token was refused (400); bank registration stopped at validation (422, no photo) |
| Database afterwards | Exactly the roles and memberships the drives created. No attack gave an account a role, a membership or a team |
| Manual check after the scan | **A Pengurus can apply at its own bank and approve itself** (200). A04 with A01. Fix planned test-first: refuse a decision on one's own application (403), and take the single-pengurus case to the team |
| Not covered | Bank registration past validation: the scan script can't send a file yet (plan item 3) |

Where the gaps go:

| Gap | Where it went |
|---|---|
| Self-approval (finding 1) | [Patch plan](../../security/zap-2026-12-11.md#patch-plan) item 1: to be raised with the team and filed in Linear |
| Role grants not audited (A09, from Heraldo's review) | PIL-550, as above; plan item 2 |
| Bank registration only scanned up to validation | Plan item 3: multipart support in `tools/zap_scan.py` |
