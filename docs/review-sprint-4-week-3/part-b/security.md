# Security

!!! warning "Competency level: 3 (the scan ran late, on 11 Dec)"
    **The OWASP ZAP scan of #327 ran on 11 Dec, three days after this week's 8 Dec due date** ([report](../../security/zap-2026-12-11-pr-327.md)). It covers the web build at #327's merge, and the API behind the entry #327 relabels: the account, its bank and the role switch. It has no High alert and no new finding, the results are explained, and there's a patch plan. Two role-claim checks were done by hand. Until 11 Dec this page claimed level 1. If late evidence doesn't count for this week, the claim is level 1.

    **Four OWASP Top 10 categories are guarded in this week's commits,** each with a test behind it: **A04**, **A05**, **A08** and **A09**. The commit messages in #324 and #327 go through all ten categories. Six of those lines only state that the change doesn't touch a risk ("no new package", "no request made"). That shows the risk was considered, but nothing was guarded, so they aren't counted.

    #317 and #324 change tests and CI, with nothing to scan; #327 is the week's only change to the app.

## OWASP categories guarded in this week's commits

| Category | Guarded by | Check |
|---|---|---|
| **A04 Insecure Design** | #327 [`932af42`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/932af427) | The email left the always-visible profile card, so a shared or projected screen no longer shows it. It is in the tooltip, on hover or long press. `profile_entry_test`: the email text is not on the card, and the tooltip holds it |
| **A09 Security Logging and Monitoring Failures** | #327 [`932af42`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/932af427), [`0ea076c`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/0ea076c2) | Personal data kept out of session recordings (CWE-532, sensitive data in logs, maps to A09). The new labels are revealed in recordings, and names and initials stay masked. `profile_entry_test` and `dashboard_header_test` check both |
| **A08 Software and Data Integrity Failures** | #324 [`bce6993`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/bce6993a) | The CI/CD pipeline's integrity. The release job's quality gate judged a partial coverage trace, and its result replaced `staging`'s analysis. Now it collects the same browser trace as CI, before either scan attempt. `test_play_release_pipeline`: step order and both reports |
| **A05 Security Misconfiguration** | #324 [`bce6993`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/bce6993a) | The release scan's exclusion list had fallen behind CI's. A test now reads both workflows and fails if the release list ever leaves out a file CI excludes |

## Considered, but not counted

| Category | What the commit says | Why it isn't counted |
|---|---|---|
| A07 Identification and Authentication Failures | #324: `SONAR_TOKEN` stays in the scan action's environment and never reaches the new script | True of the code, but no test checks it |
| A03 Injection | #324: the script takes one path argument, always quoted; #327: names are plain `Text` | The quoting is real, but untested this week; plain `Text` is how the app already worked |
| A01, A02, A06, A10 | "No new route", "no secrets", "no new package", "no request made" | They say the change doesn't touch the risk. Nothing new is guarded |

## The ZAP scan of #327 (run late, 11 Dec)

Full report: [OWASP ZAP for pilah-mobile #327, 11 Dec](../../security/zap-2026-12-11-pr-327.md).

| What | Result |
|---|---|
| Web build | Release build at #327's merge, spidered and passively scanned. Header alerts are from the local static server; the deployed nginx container sends `X-Frame-Options`, `nosniff` and `frame-ancestors 'none'`, pinned by a test |
| API behind the entry | `GET /auth/me`, `GET /bank-sampah/me` and `POST /auth/switch-role`, signed in as a Pengurus that also holds the Nasabah role. **No 5xx.** A switch to a role the account doesn't hold: 403. The switch throttle answered 216 of 225 attacks |
| By hand | A forged `superadmin` claim: 401. A Nasabah token after the role is taken away: 401 on the next request |
| Gap planned | The deployed CSP has `frame-ancestors` only, no `script-src`: a full CSP for the web build, test first, A05 (plan item 1, for the team) |

## Still owed

| Item | Plan |
|---|---|
| **ZAP scan of PIL-541 and PIL-542** (from Sprint 4 Week 2) | Scan the role-granting endpoints, each signed in as the role that takes the path, using the POST-only scanning added on 23 Nov ([report](../../security/zap-2026-11-23.md)), and check afterwards that no account gained a role it shouldn't have. **Done on 11 Dec, after this week's deadline:** [report](../../security/zap-2026-12-11.md), counted under Sprint 4 Week 2 |
| A test that runs the coverage script | Ghani asked for it on #324 (4 Dec): a stand-in `dart` on `PATH`, to check that the script fails before rewriting paths when the tests fail. Done on 10 Dec, next week |
