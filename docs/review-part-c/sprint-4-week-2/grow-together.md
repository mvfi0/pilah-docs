# Grow Together, Communication, Knowledge Sharing

!!! success "Competency level: 2"
    Worked well with the team this week and caused no issues that held the project back. Knowledge was shared in writing along the way:

    - **A teammate's open PR built on, without blocking it:** #202 and #203 were stacked on Ghani's #184 while it was in review, and retargeted the day it landed.
    - **A review that teaches as well as finds:** the #294 review explains how the cost was measured, and puts the backend half of the problem where the backend owner will see it.
    - **A reviewer's notes turned into a tracked issue,** not lost in a closed PR: PIL-550.

The rubric's level 2 is working well as a team without causing issues that hinder the project. Level 3 adds knowledge sharing or comparable team activities. I'm claiming level 2: the sharing this week was written (PR descriptions, a review, replies, an issue), and there was no knowledge-sharing session.

## This week (Sprint 4 Week 2, 25 Nov – 1 Dec)

- **Building on Ghani's #184 without getting in its way.** PIL-541 and PIL-542 needed #184's `roles` field. Before stacking, #184's open findings were read to check they didn't touch my code. Each PR's first line says it's stacked and will be retargeted, so no one merged it into the wrong base. When #184 landed on 30 Nov, both PRs were retargeted, re-tested against `staging` and merged within the hour.
- **The #294 review, written so it could be acted on.** The [review](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/294#pullrequestreview-6110828852) confirms what was right, with permalinks. It explains how the performance cost was measured, and gives the fix and its test. The part that belongs in Ghani's backend PR (#195) was named as a follow-up for #195, not pushed into the mobile PR.
- **Replies that explain the decision.** Heraldo's two notes on [#202](https://github.com/bank-sampah-PILAH/pilah-be/pull/202#issuecomment-7276230904) and [#203](https://github.com/bank-sampah-PILAH/pilah-be/pull/203#issuecomment-7276231674) were answered with why they didn't fit these PRs: a migration that would race Heraldo's own PIL-326 stack. Both PR descriptions now state the gap, and [PIL-550](https://linear.app/pilah-2/issue/PIL-550/mencatat-dan-mencabut-role-tambahan-audit-grant-revoke-saat-keluar) holds the work, linked to both issues.
- **A rule changed in the open.** #203 changes a rule one of #184's tests pinned: a Nasabah session may now accept an invite. The PR description names the test, explains why PIL-542 needs the opposite, and shows how the test was rewritten rather than deleted.
- **Standup updates written for the team** (26 Nov), in Bahasa Indonesia: Progress, Plans, Problems.
