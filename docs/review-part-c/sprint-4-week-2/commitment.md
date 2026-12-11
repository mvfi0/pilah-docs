# Commitment, Work Ethic

!!! warning "Competency level: 1"
    **5 h 51 min** of logged work across Sprint 4 Week 2 (Wed 25 Nov – Tue 1 Dec, the IR due date). That's **below the 17-hour minimum**, so this week is level 1:

    - **3 h 21 min** of measured session time;
    - **2 h 30 min** for the PPL class session on 1 Dec, 13:00–15:30 (self-reported).

    The output was:

    - PIL-541 and PIL-542 finished: two test-first backend MRs (#202, #203), reviewed and merged;
    - a measured review of a teammate's MR (#294);
    - the follow-up issue PIL-550;
    - the Sprint 4 Week 1 IR pages.

    But the hours fell well short. 29 Nov and 1 Dec had no measured PILAH work, and most days had under 30 minutes.

The rubric's level 1 is under 17 hours a week; level 3 is disciplined, quality work equivalent to 17 hours a week.

## Time allocation

The work blocks are in the Work Log: [Week of 25 Nov – 1 Dec](../../logs/index.md#week-of-25-nov-1-dec-sprint-4-week-2).

| Part of the week | Logged |
|---|---|
| 25 – 26 Nov, 23:36–01:22: **PIL-541 and PIL-542** (#202, #203) test-first, stacked on #184; then the **IR pages for Sprint 4 Week 1**, Part B and C | 1 h 46 min |
| 26 Nov, 02:08–02:09: open PRs checked; Part C claim notes for Sprint 4 Week 1 | 2 min |
| 26 Nov, 12:45: the 3P standup update | under 1 min |
| 27 Nov, 08:57–09:03: Linear checked for the next issue; whether PIL-543 can be stacked yet | 6 min |
| 28 Nov, 19:57–20:06: claim notes and the presentation script for Sprint 4 Week 1; claim notes for Sprint 2 Week 3 and Sprint 3 Week 1 | 9 min |
| 28 Nov, 21:01–21:30: GoF patterns added to the Sprint 4 Week 1 Programming page; the script updated; two working rules saved (GoF patterns, performance in reviews) | 30 min |
| 30 Nov, 17:43–18:01: **review of Ghani's #294**, with a measured performance finding; Heraldo's notes answered; PIL-550 created; #202 and #203 tested on the updated #184 | 18 min |
| 30 Nov, 19:32–20:02: #184 landed; #202 and #203 retargeted, `staging` merged in, CI green, **both merged**; `staging`'s CI and deploy watched | 29 min |
| 1 Dec, 13:00–15:30: **PPL class session** (self-reported) | 2 h 30 min |
| **Sprint 4 Week 2** | **5 h 51 min** |

The rows are rounded to the minute; the total is from the exact timestamps.

How the figures were measured:

- **Session time:** from the Claude Code session and commit timestamps, split into blocks at gaps over 30 minutes. Every commit this week falls inside a block.
- **The class session** is self-reported, with no session behind it.
- **Days with measured work:** 25, 26, 27, 28 and 30 Nov.

## Output of that time

- **PIL-541 and PIL-542, a second role for an account:**
    - [pilah-be #202](https://github.com/bank-sampah-PILAH/pilah-be/pull/202): a Pengurus who applies for a membership gets the Nasabah role. Approved by Heraldo and merged;
    - [pilah-be #203](https://github.com/bank-sampah-PILAH/pilah-be/pull/203): a Nasabah who accepts an invite or registers a bank gets the Pengurus role. Approved by Heraldo and merged;
    - both test-first, 100% of new code covered, 0 SonarCloud issues.
- **Review:** [pilah-mobile #294](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/294), with a performance finding measured in a scratch test.
- **Follow-up:** [PIL-550](https://linear.app/pilah-2/issue/PIL-550/mencatat-dan-mencabut-role-tambahan-audit-grant-revoke-saat-keluar), auditing and revoking a granted role.
- **IR documentation:** Sprint 4 Week 1 Part B and C, and its GoF section.

**Not done this week:** the ZAP scan of PIL-541 and PIL-542. It ran late, on 11 Dec ([report](../../security/zap-2026-12-11.md)), and its time isn't counted in this week's hours.

Details per competency are in [IR Part B, Sprint 4 Week 2](../../review-sprint-4-week-2/index.md).
