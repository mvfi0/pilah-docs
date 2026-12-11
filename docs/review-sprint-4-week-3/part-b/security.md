# Security

!!! warning "Competency level: 1"
    **No security scan this week**, and the ZAP scan of PIL-541 and PIL-542 from the week before was still owed at this week's deadline (it ran on 11 Dec, after it). So level 3, a scan with a patch plan, isn't met.

    **Four OWASP Top 10 categories are guarded in this week's commits,** each with a test behind it: **A04**, **A05**, **A08** and **A09**. The commit messages in #324 and #327 go through all ten categories. Six of those lines only state that the change doesn't touch a risk ("no new package", "no request made"). That shows the risk was considered, but nothing was guarded, so they aren't counted. Level 2 needs five guarded categories, so the week is claimed at level 1.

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

## Still owed

| Item | Plan |
|---|---|
| **ZAP scan of PIL-541 and PIL-542** (from Sprint 4 Week 2) | Scan the role-granting endpoints, each signed in as the role that takes the path, using the POST-only scanning added on 23 Nov ([report](../../security/zap-2026-11-23.md)), and check afterwards that no account gained a role it shouldn't have. **Done on 11 Dec, after this week's deadline:** [report](../../security/zap-2026-12-11.md), counted under Sprint 4 Week 2 |
| A test that runs the coverage script | Ghani asked for it on #324 (4 Dec): a stand-in `dart` on `PATH`, to check that the script fails before rewriting paths when the tests fail. Done on 10 Dec, next week |
