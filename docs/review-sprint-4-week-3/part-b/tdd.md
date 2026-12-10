# Test Driven Development

!!! success "Competency level: 4"
    **Level 3 met:** the new behaviour this week was built test-first, with the phase in every commit subject. In [pilah-mobile #324](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/324) and [#327](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/327) each `[GREEN]` commit came only after its `[RED]` commit.

    - **Every changed line is covered:** SonarCloud reports 100% of new code on #327 (39 lines at the head reviewed on 8 Dec) and on #317 (2 lines). #324 changes CI scripts and workflows only, which are tested by the repo's Python workflow tests, so Sonar has no lines to count.
    - **The tests cover the positive case, the refusals and the corners.** See [the table](#positive-negative-and-corner-cases).
    - **[#317](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/317) is test-after, on purpose, and says so.** It adds tests for code that already worked and had never been run by the suite (characterisation tests). It also removes dead code in two `[REFACTOR]` commits that change no behaviour: CI's full suite passed on the PR. Its subjects carry no `[RED]`, because nothing in it changes behaviour.

    **Level 4:** advanced testing methods, for test isolation:

    - **Mocktail fakes with stubbed answers:** `_FakeLocationService.currentLocation` is stubbed to a fixed point, so the location-mode search runs without a device.
    - **A stub API that records requests:** `api.on(...)` answers each route, and `api.last.query` lets a test assert what was *not* sent (no `radius_km` when a keyword is typed).
    - **DI registrations swapped in a test:** a provider is shown to resolve its repository from the DI container by registering one built on the stub API and checking it is `same` instance.
    - **Workflow files tested as data:** the release job's YAML is parsed, and the test asserts the order of its steps, the reports each scan sends, and that its coverage exclusions contain all of CI's.

## When each piece was done

Sprint 4 Week 3 runs from **Wed 2 Dec to Tue 8 Dec** (WIB), the IR due date. Every commit and SonarCloud analysis on this page falls inside that range. #324 and #327 got more commits on 10 Dec, after their reviews. Those belong to the next week and aren't counted here.

| Date (WIB) | Work | Commits |
|---|---|---|
| Thu 3 Dec, 16:32 | [#317](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/317): tests for code never run, two dead-code removals, three browser suites added to CI | [`33dead4`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/33dead47), [`a37b554`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/a37b5547), [`6c74752`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/6c747523), [`85caa0a`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/85caa0a6) |
| Thu 3 Dec, 17:41 | #317: Pascal's review, the stale stubs dropped | [`1c31c7a`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/1c31c7a6) |
| Fri 4 Dec, 16:14–17:03 | [#324](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/324): two red/green pairs | [`e46fb55`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/e46fb559) … [`a692685`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/a6926851) |
| Sat 5 Dec, 15:30–16:49 | [#327](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/327): two red/green pairs | [`e1d37c3`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/e1d37c3d) … [`0ea076c`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/0ea076c2) |
| **Tue 8 Dec** | **Due date** | — |

## Coverage proof at a glance

| MR | Work | Commits (WIB) | New-code coverage | Quality gate |
|---|---|---|---|---|
| pilah-mobile [#317](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/317) | `lib/` to full coverage | 3 Dec, 16:32–17:41 | [100% of 2 lines](https://sonarcloud.io/component_measures?id=bank-sampah-PILAH_pilah-mobile&pullRequest=317&metric=new_coverage&view=list); no uncovered line left in any file it touches | Passed |
| pilah-mobile [#324](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/324) | Release scan with browser coverage | 4 Dec, 16:14–17:03 | No coverable lines (CI scripts and workflows); 0 issues | Passed |
| pilah-mobile [#327](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/327) | Profile entries labelled | 5 Dec, 15:30–16:49 | 100% of 39 lines at [`0ea076c`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/0ea076c2) | Passed |

The figures for #317 are from the SonarCloud API, read on 11 Dec; its last analysis ran on 3 Dec, 18:00. SonarCloud keeps only the latest analysis of a PR's new-code figures, and #324 and #327 were analysed again on 10 Dec. So their figures as of the deadline are the ones Pascal recorded in his reviews on 8 Dec at 11:35, against the heads above: [#324](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/324#pullrequestreview-6234381802) ("0 issues, 0 hotspots, no new coverable lines") and [#327](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/327#pullrequestreview-6234381091) ("100% new-code coverage (39/39 lines)"). The analysis history (`api/measures/search_history`) confirms 0 issues at the 4 Dec and 5 Dec analyses.

**What the coverage work did for the whole project.** Before #317, SonarCloud's `staging` analysis was at 99.8%, with 51 uncovered lines in 15 files. #317 brought `lib/` to full coverage. Then the `v2.3.0` release scan dropped `staging` to 99.1% (224 uncovered), and #324 fixes the cause.

## [pilah-mobile #327](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/327): profile entries that say "Profil"

| Step | Commit | What the red commit's tests failed on |
|---|---|---|
| Red | [`e1d37c3`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/e1d37c3d) | The rail and drawer card showed a name and an email: no "Profil saya", no chevron, no "Profil" on the narrow rail. The email was a line of the card, not its tooltip |
| Green | [`932af42`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/932af427) | `ProfileEntryLabel` in both footers: "Profil saya" in the link green, a chevron, the email as the tooltip |
| Red | [`90c3a15`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/90c3a15f) | The Pengurus dashboard header and the Nasabah Beranda app bar showed a bare initials avatar |
| Green | [`0ea076c`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/0ea076c2) | "Profil" under both avatars, inside the same tap target |

```dart title="test/features/main/profile_entry_test.dart"
testWidgets('keeps the email for a hover, not a line of the card',
    (tester) async {
  await pumpRail(tester, const Size(1440, 900));

  expect(find.text('sari@example.test'), findsNothing);
  expect(find.byTooltip('sari@example.test'), findsOneWidget);
});

testWidgets('shows its label in the screen recording, not the name',
    (tester) async {
  await pumpRail(tester, const Size(1440, 900));

  expect(revealed(find.text('Profil saya')), findsOneWidget);
  expect(revealed(find.text('Sari Dewi')), findsNothing);
});
```

The second test guards privacy as well as wording. The session recording reveals only the fixed label and keeps the name masked.

```dart title="test/features/dashboard/presentation/widgets/dashboard_header_test.dart"
final entry = find.ancestor(
  of: find.byType(CircleAvatar),
  matching: find.byType(AppTapTarget),
);
final label = find.descendant(of: entry, matching: find.text('Profil'));
expect(label, findsOneWidget);
expect(tester.getTopLeft(label).dy,
    greaterThan(tester.getBottomLeft(find.byType(CircleAvatar)).dy - 1));
expect(find.ancestor(of: label, matching: find.byType(RevealInReplay)),
    findsOneWidget);
```

The label has to be **inside** the avatar's tap target and **under** the avatar, so tapping the word opens Profil, and the test checks both.

**Checked beyond the unit tests (5 Dec):** a Playwright run in Chrome against a local backend with a demo dual-role account. The rail card, the Pengurus header avatar and the Nasabah Beranda avatar each opened Profil. Screenshots at desktop, narrow-rail and phone widths are in the PR.

**Open at the deadline.** Gabriel (5 Dec), Heraldo (7 Dec), Tristan and Pascal (8 Dec) raised a text-scale overflow, the narrow rail on short windows, a doubled "Profil" for a Nasabah, and the email missing from the screen-reader label. They were fixed test-first on 10 Dec, which is next week's work.

## [pilah-mobile #324](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/324): the release scan gets CI's browser coverage

| Step | Commit | What the red commit's tests failed on |
|---|---|---|
| Red | [`e46fb55`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/e46fb559) | No `collect_browser_coverage.sh`. CI kept a hand-made list of browser suites, and the release job sent only the VM trace, with an older exclusion list |
| Green | [`bce6993`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/bce6993a) | The shared script, called by both jobs; the release scan sends both reports and CI's exclusions |
| Red | [`143502c`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/143502cc) | A PR that edits only the script didn't count as a web change, so its own browser job was skipped. #324's first CI run did exactly that |
| Green | [`a692685`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/a6926851) | The script joins `WEB_CODE_PATHS` |

```python title="scripts/tests/test_play_release_pipeline.py"
def test_release_scan_sends_the_same_browser_coverage_as_ci(self):
    # A tag carries no branch, so this scan replaces Sonar's main-branch
    # (staging) analysis: without the browser trace every web file reads 0%.
    steps = workflow()["jobs"]["verify"]["steps"]
    names = [step.get("name", "") for step in steps]
    collect = names.index("Collect browser coverage")
    self.assertLess(collect, names.index("SonarCloud scan and quality gate"))
    ...
    for step_id in ("sonar_scan", "sonar_retry"):
        args = next(step for step in steps if step.get("id") == step_id)["with"]["args"]
        self.assertIn(
            "-Dsonar.dart.lcov.reportPaths=coverage/lcov.info,coverage/browser.lcov.info",
            args,
        )
        # Files no test runner can measure are left out the same way CI does.
        self.assertLessEqual(coverage_exclusions(ci_args), coverage_exclusions(args))
```

The last line reads the exclusions from **both** workflows, so the two lists can't drift apart again without a test failing.

**A flaky trace measured, not guessed.** Run in parallel, the browser suites dropped four lines of `posthog_web_client.dart` from the merged trace, although the tests run them. Those were the 4 lines `staging` showed as uncovered. Run one at a time (`--concurrency=1`), all 138 lines were hit in two runs out of two, and the step takes about 27 s instead of 7 s. On 8 Dec Pascal confirmed it from `staging`'s own history: the uncovered count went from 0 to 6 between two pushes that changed only a doc file.

**Checked locally:** 54 workflow tests, both new ones passing; the only failures were the 3 Windows-only ones that also fail on `staging`. actionlint was clean. The script itself ran 133 browser tests, all passing, with the eight measurable files at full line coverage. On CI, [run 47312384033](https://github.com/bank-sampah-PILAH/pilah-mobile/actions/runs/47312384033) passed with the browser job included.

**Open at the deadline.** Rifqi asked (4 Dec) for a test that runs the script, not only reads it, and Tristan (8 Dec) for workflow edits to trigger the browser job. Both were done test-first on 10 Dec, next week.

## [pilah-mobile #317](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/317): `lib/` to full coverage

| Commit | Kind | What it does |
|---|---|---|
| [`33dead4`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/33dead47) | Characterisation tests | Seven tests for code the app runs but the suite never did |
| [`a37b554`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/a37b5547) | `[REFACTOR]` | Removes `getBeranda` and its two models: 18 lines with no caller since the beranda lost its Pengumuman section |
| [`6c74752`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/6c747523) | `[REFACTOR]` | Removes the pre-redesign step layout and its three widgets, which no caller could reach since #183 |
| [`85caa0a`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/85caa0a6) | CI | Three browser suites that cover their files fully (17, 14 and 16 lines) join the CI coverage step |
| [`1c31c7a`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/1c31c7a6) | Test cleanup | Pascal's review: four route tests still stubbed the removed endpoint |

**Removed, not tested.** For each uncovered line the question was whether the app runs it. Lines with no caller were deleted rather than given a test that keeps dead code alive. The removals are refactors: `flutter analyze` was clean, each new test passed on its own, CI's full suite passed on the PR, and the scaffold's signature change touched only its two callers.

```dart title="test/features/cari_bank/presentation/pages/cari_bank_page_test.dart"
testWidgets('a keyword search in location mode says it covers all regions',
    (tester) async {
  final location = di<LocationService>() as _FakeLocationService;
  when(() => location.currentLocation())
      .thenAnswer((_) async => (latitude: -6.362829, longitude: 106.828655));
  api.on('GET', _directory, json: bankSampahPage([bankRow('b1', 'Bank A')]));
  ...
  expect(find.text('Pencarian mencakup semua wilayah'), findsOneWidget);
  // A keyword overrides the radius: the request drops the location trio.
  expect(api.last.query['q'], 'Bank');
  expect(api.last.query['radius_km'], isNull);
});
```

## Mocks, stubs and fakes in this week's tests

| Double | Kind | Replaces | Why it's needed | Used in |
|---|---|---|---|---|
| `_FakeLocationService` | Fake with a stubbed answer (mocktail) | The device's location service | `currentLocation` returns a fixed point, so location mode runs in a test | `cari_bank_page_test.dart` (#317) |
| `api.on(...)`, `api.last` | Stub API and spy | The HTTP layer | Answers each route, and records the last request so the test can assert a parameter was dropped | #317's tests; `dashboard_header_test.dart` (#327) |
| A repository registered in `di` | Real object built on the stub API, swapped into the container | The production repository | Proves `pengumumanProvider` takes its repository from DI: the test registers one and expects `same` instance | `pengumuman_provider_test.dart` (#317) |
| `authNotifierIn(Authenticated(...))` | Fake notifier | The authentication notifier | Puts a signed-in Pengurus in the header without a login | `dashboard_header_test.dart` (#327) |
| The release and CI workflow YAML | Real files, parsed | — | The test reads both workflows, so it checks the real pipeline, not a copy | `test_play_release_pipeline.py` (#324) |

## Positive, negative and corner cases

| Behaviour | Positive | Negative | Corner |
|---|---|---|---|
| Rail and drawer card (#327) | Says "Profil saya", ends in a chevron, opens Profil | The email is no longer a line of the card | The email is still reachable as a tooltip; the recording shows the label and masks the name |
| Narrow rail and phone avatars (#327) | "Profil" under the avatar, inside its tap target; tapping the word opens Profil | — | The label sits below the avatar, not over it |
| Release scan (#324) | Collects the browser trace before both scan attempts and sends both reports | Leaves out at least every file CI leaves out | A PR that edits only the script runs the browser job |
| Coverage sweep (#317) | Each routed page, provider and branch the app runs is now run by a test | Code with no caller is removed, not tested | A keyword in location mode drops the radius; a jadwal still loading shows a spinner, not the empty state |
