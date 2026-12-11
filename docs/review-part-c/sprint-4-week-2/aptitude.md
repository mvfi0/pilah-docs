# Aptitude, Applying Knowledge

!!! success "Competency level: 3"
    Two new learnings from outside the class material, each applied in the PILAH project this week (Sprint 4 Week 2, 25 Nov – 1 Dec) and linked to the code or review that shows it:

    1. **Measuring what a client flow costs the server:** counting a request's SQL statements, and reading how SimpleJWT keeps track of refresh tokens;
    2. **A transaction as the boundary of a privilege change:** how Django rolls back writes, including a savepoint inside a transaction, and how to prove a rollback by failing on purpose after the change.

The rubric's level 3 is one or two new learnings outside the class material, applied in the project. Things the course already covers are left out: basic TDD, Git branching, SonarQube.

## Learnings applied this week

| # | Learning | Applied in | Evidence |
|---|---|---|---|
| 1 | **Measuring a request's cost on the server.** The parts I learned and used: <ul><li>Django's `CaptureQueriesContext` records every SQL statement a block of code sends, so a scratch test can count what one HTTP call costs: 9 statements for a login, 12 for a role switch;</li><li>SimpleJWT writes an `OutstandingToken` row for every refresh token it issues, and a token stays valid until it expires unless a `BlacklistedToken` row points at it;</li><li>so a second session issued "for free" leaves the first refresh token valid: a credential that lives longer than it needs to;</li><li>measuring on the teammate's backend branch, in a separate worktree, so the review's numbers are the ones the app will actually see.</li></ul> | The review of Ghani's pilah-mobile #294: picking the role the login already carries costs a second round trip, 12 SQL statements and a stray refresh token | [Inline comment on #294](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/294#discussion_r4738111733) |
| 2 | **A transaction around a privilege change.** The parts I learned and used: <ul><li>`@transaction.atomic` on a service method rolls back every write inside it when an exception leaves it, including a role appended earlier in the method;</li><li>a nested `with transaction.atomic()` is a savepoint: the member-number retry loop can catch an `IntegrityError` and try again without aborting the outer transaction;</li><li>putting the role into the same `save(update_fields=[...])` as the bank link makes the pair one write;</li><li>proving the rollback: fail on purpose *after* the grant, with `patch(..., side_effect=RuntimeError)` on the last step, or with data that makes every member number collide, then assert the role is gone.</li></ul> | PIL-541 and PIL-542: an account gains a second role only if the whole flow succeeds | [`6f16313`](https://github.com/bank-sampah-PILAH/pilah-be/commit/6f16313e13293faf36cd4b8c20e65b3c7309f69e), [`230a21c`](https://github.com/bank-sampah-PILAH/pilah-be/commit/230a21c224dded86eec517f6ba819a387818bd05), and the rollback tests in [`cb3d6a8`](https://github.com/bank-sampah-PILAH/pilah-be/commit/cb3d6a8616fe95f798ce0455da79093a2bf65f58) and [`2d7d030`](https://github.com/bank-sampah-PILAH/pilah-be/commit/2d7d030dc17ea8fead2407cd4e71d69b5c66d7b8) |

## How each one changed the work

- **Measuring turned an opinion into a finding.** "This calls the server twice" is easy to dismiss. "One extra round trip, 12 SQL statements, a row lock, and a refresh token that stays valid", with a three-line fix, is a finding a teammate can act on. It also put the backend half of the problem (#195) where it belongs, instead of in the mobile PR.
- **Knowing where the transaction ends decided where the grant goes.** A grant before the membership is saved is safe only because both are in one transaction. Both PRs have a test that proves it, and Heraldo singled out those two tests in his approvals.

## Also used

- **Stacked PRs on a teammate's branch, then a retarget when it lands.** I claimed stacked PRs in Sprint 2 Week 1. New this time: #184 landed as a regular merge, not a squash, so the retarget left only my own commits; and a retarget doesn't rerun CI, so `staging` was merged in first. Used again, so it isn't claimed.
- **Why DRF permission classes are interchangeable.** Each view lists its own, so a new class changes one endpoint only. That's the framework working as documented, not a new learning.
