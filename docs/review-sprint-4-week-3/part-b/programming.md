# Programming

!!! success "Competency level: 3"
    Standard principles applied and shown in this week's code, in [pilah-mobile #317](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/317), [#324](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/324) and [#327](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/327):

    - **One entry point in front of a fiddly tool:** a shared script measures the web code in Chrome for both CI and the release job, so the two can't drift apart again (Facade, introduced).
    - **Dead code removed, not tested:** a repository method and two models with no caller, and a scaffold branch no caller could reach, together with the optional parameter that chose it (Remove Dead Code, Remove Parameter).
    - **One source for the wording:** every profile entry takes its words from `ProfileEntryLabel`, so the wording can't drift between the rail, the drawer and the phone headers.
    - **Privacy kept by construction:** fixed wording is revealed in session recordings, and names and initials stay masked.
    - **SOLID,** each principle with the code it applies to. See [SOLID in this week's code](#solid-in-this-weeks-code).
    - **GoF patterns from all three categories:** Facade (structural) **introduced** in #324. Singleton via DI (creational), Composite (structural) and Strategy (behavioural, a loose fit) are **used**. See [GoF patterns this week](#gof-patterns-this-week).

## The design issues in brief

- **Two pipelines, two ways of measuring the same code.** CI listed its browser suites by hand; the release job sent no browser trace at all. When the release scan ran, it replaced `staging`'s analysis and every web-only file read 0%. *Fix:* one script, called by both.
- **Dead code, counted as uncovered.** 18 lines of a repository method and two models with no caller since the beranda lost its Pengumuman section. *Fix:* removed.
- **A speculative parameter.** `OnboardingStepScaffold` took an optional `actions`. Leaving it out selected the old layout, which neither caller used any more. *Fix:* `actions` required, `footer` and the old branch removed.
- **A profile entry that didn't say what it was.** Clients in the 4 Dec usability test didn't see an avatar, a name and an email as a button. And each footer drew its own copy of the text, so a wording fix would have had to be made twice. *Fix:* one label class, used by every entry.
- **The change selector couldn't see the script the browser job runs.** *Fix:* the script is listed as web code.

## Before and after

| What | Pattern | Before | After | The difference it made |
|---|---|---|---|---|
| Browser coverage ([`bce6993`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/bce6993a)) | **Facade** (GoF, structural), introduced | CI ran a hand-kept list of browser suites in parallel; the release job sent only the VM trace | `collect_browser_coverage.sh` runs every `test/browser/` suite one at a time and makes the paths relative; both jobs call it | `staging` stops dropping to 0% on web files after a release, and four lines lost by parallel runs are counted again |
| Beranda summary ([`a37b554`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/a37b5547)) | **Remove Dead Code** (Fowler) | `getBeranda`, `PengumumanBeranda`, `PengumumanBerandaItem`: no caller | Removed | 18 fewer uncovered lines, and nothing left to maintain |
| Onboarding scaffold ([`6c74752`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/6c747523)) | **Remove Dead Code** and **Remove Parameter** (Fowler) | `actions` optional; leaving it out chose the old header, form card and footer | `actions` required, `footer` gone; the body is always `OnboardingFlowLayout`. Three unused widgets removed | The scaffold asks only for what both callers give |
| Profile card ([`932af42`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/932af427)) | **Composite** (used); one source of truth for the wording | The rail and drawer each drew a name and an email | Both footers compose one `ProfileEntryLabel`: the name, then "Profil saya", and a chevron | The card reads as a link, and the wording changes in one place |
| Phone avatars ([`0ea076c`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/0ea076c2)) | Shared constants (`ProfileEntryLabel.shortLabel`) | A bare initials avatar in the Pengurus header and the Nasabah Beranda | "Profil" under each avatar, inside the same tap target | On a phone, a Pengurus's only way to Profil, and the role switch, now says so |

## Design issues and the patterns that address them

| Code | Design issue | Pattern / principle | Type | Origin |
|---|---|---|---|---|
| [`collect_browser_coverage.sh`](#one-script-for-both-pipelines-bce6993) | **Duplicated pipeline logic** that had drifted | Facade | GoF Structural, **introduced** | SonarCloud `staging` after the `v2.3.0` release |
| [`WEB_CODE_PATHS`](#the-change-selector-sees-the-script-a692685) | **The change selector couldn't see the script** the browser job runs | One entry in a path table, no new branch in the logic | Technique (table-driven); loosely Strategy, used | #324's own first CI run skipped the browser job |
| [`getBeranda` and its models](#dead-code-removed-a37b554-6c74752) | **Dead code** left behind after a feature was removed | Remove Dead Code | Refactoring (Fowler) | Own coverage sweep |
| [`OnboardingStepScaffold`](#dead-code-removed-a37b554-6c74752) | **A speculative parameter** selecting an unreachable layout | Remove Parameter, Remove Dead Code | Refactoring (Fowler); Principle (ISP) | Own coverage sweep |
| [`ProfileEntryLabel`](#one-label-for-every-profile-entry-932af42-0ea076c) | **A UI that didn't say what it does**, drawn twice | One shared widget composed into each footer | GoF Structural (Composite), used; Principle (SRP, DRY) | Usability test with clients, 4 Dec |

## One script for both pipelines — [`bce6993`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/bce6993a)

```bash title="scripts/collect_browser_coverage.sh"
#!/usr/bin/env bash
# Measures the web-only code in Chrome and writes one LCOV trace for Sonar.
#
# CI and the release job both call this, so the two Sonar scans see the same
# browser coverage. Every suite under test/browser/ is plain `dart test` and is
# measured. Code that draws on Flutter cannot be compiled by `dart test` and
# Flutter records no coverage on the web, so those files are listed in
# sonar.coverage.exclusions instead.
#
# Usage: scripts/collect_browser_coverage.sh [output path]
set -euo pipefail

out="${1:-coverage/browser.lcov.info}"

# Suites that load the same file in parallel drop some of its lines from the
# merged trace, so they run one at a time.
dart run test --platform chrome \
  --concurrency=1 \
  --dart2js-args=-O0 \
  --coverage-path="$out" \
  test/browser/*_test.dart \
  test/core/analytics/analytics_props_test.dart

# Chrome records absolute paths; Sonar resolves only repo-relative ones.
sed -i "s|^SF:$PWD/|SF:|" "$out"
```

Both workflows now have the same one-line step, `bash scripts/collect_browser_coverage.sh coverage/browser.lcov.info`. Neither knows about Chrome, the flags or the path rewrite. That is the Facade: a simple entry point in front of a subsystem with several moving parts. A new suite in `test/browser/` is measured by both pipelines with no workflow edit.

## The change selector sees the script — [`a692685`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/a6926851)

```python title="scripts/select_ci_changes.py"
WEB_CODE_PATHS = {
    ...
    "lib/main_production.dart",
    # The browser job runs this script; a change to it has to run it too.
    "scripts/collect_browser_coverage.sh",
}
```

`is_web_diff` decides whether the browser job runs. This change adds data, not logic: one path in the table it already reads. The commit calls it Strategy, because the workflow delegates the decision to this function. It is closer to a table-driven predicate, so it is listed here as a loose fit.

## Dead code removed — [`a37b554`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/a37b5547), [`6c74752`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/6c747523)

```diff title="lib/features/onboarding/presentation/widgets/onboarding_step_scaffold.dart"
     required this.formFields,
-    required this.footer,
-    this.actions,
+    required this.actions,
     this.notice,
   });
 ...
-        body: actions != null
-            ? OnboardingFlowLayout(
-                ...
-                actions: actions!,
-                ...
-              )
-            : SingleChildScrollView(child: content),
+          body: OnboardingFlowLayout(
+            ...
+            actions: actions,
+            ...
+          )),
```

Since the registration redesign (#183), both callers passed `actions` and an empty `footer`. So the `null` branch, the old header, form card and footer, could never run. Making `actions` required removes the branch, and the compiler now refuses a caller that would have reached it. `OnboardingHeader`, `OnboardingStepper` and `OnboardingFormCard` had no other user and went with it; `OnboardingFormField` is still used and stays.

**Removed, not tested.** For each of SonarCloud's uncovered lines, the first question was whether the app runs it. Code the app runs got a test. Code it can't run was deleted, because a test would only have kept it alive.

## One label for every profile entry — [`932af42`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/932af427), [`0ea076c`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/0ea076c2)

```dart title="lib/features/main/presentation/widgets/profile_entry_label.dart"
class ProfileEntryLabel extends StatelessWidget {
  const ProfileEntryLabel({super.key, required this.name});

  /// The card's second line.
  static const label = 'Profil saya';

  /// Under the avatar on the narrow rail, where a line has room for one word.
  static const shortLabel = 'Profil';

  /// The card ends in this, as a row that leads somewhere does.
  static const chevron =
      Icon(Icons.chevron_right, size: 20, color: AppColors.inkSoft);

  final String name;

  @override
  Widget build(BuildContext context) => Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        mainAxisSize: MainAxisSize.min,
        children: [
          Text(name, maxLines: 1, overflow: TextOverflow.ellipsis, ...),
          FixedText(label, maxLines: 1, overflow: TextOverflow.ellipsis, ...),
        ],
      );
}
```

- **The name is a plain `Text`, so session recordings mask it. The label is a `FixedText`, so they reveal it.** A test checks both.
- **The rail footer, the drawer footer, the narrow rail, the Pengurus dashboard header and the Beranda app bar** all take their words from here.
- **The email moved to the card's tooltip:** hover on the web, long press on a phone. It is no longer on screen all the time.

## SOLID in this week's code

| Principle | Where | How |
|---|---|---|
| **Single responsibility** | `collect_browser_coverage.sh`; `ProfileEntryLabel` | The script only produces the browser trace, and the workflows only decide when to scan. The label says what the card opens; each footer keeps its own layout, tap target and selected state. |
| **Open/closed** | The script's `test/browser/*_test.dart` glob; `WEB_CODE_PATHS` | A new browser suite is measured without editing either workflow. The selector learned about the script through one table entry, not a new branch. |
| **Liskov substitution** | `OnboardingStepScaffold`'s two callers | Both still get the same scaffold behaviour (exit, back handling, sign-out listener). Only the dead layout is gone. |
| **Interface segregation** | `OnboardingStepScaffold` | Its constructor asks only for what both callers give: `actions` required, `footer` removed. |
| **Dependency inversion** | `pengumumanProvider` → `di<PengumumanRepository>()` | The provider depends on the abstract repository, resolved from the container. #317's test registers one built on a stub API and checks the provider gets that very instance. |

## GoF patterns this week

| Category | Pattern | Where + commit | What it does | Introduced or used |
|---|---|---|---|---|
| **Structural** | **Facade** | `scripts/collect_browser_coverage.sh` ([`bce6993`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/bce6993a)) | One call stands in front of the Chrome test runner, its flags, its concurrency and the path rewrite | **Introduced** (the file is new in #324) |
| **Structural** | **Composite** | `ProfileEntryLabel` composed into `_ProfileFooter` in the rail and the drawer ([`932af42`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/932af427)) | Flutter's widget tree is a Composite: a footer, a `Column` and a `Text` are all widgets, built and laid out the same way. The label is one more part, composed into two parents | **Used** (Flutter's own structure) |
| **Creational** | **Singleton via DI** | `@LazySingleton(as: PengumumanRepository)`, `@LazySingleton(as: JadwalRepository)`, checked by #317's provider tests ([`33dead4`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/33dead47)) | The container creates one repository on first use and returns that one afterwards; the test proves the provider receives it | **Used** (existing, container-managed) |
| **Behavioural** | **Strategy**, loosely | `is_web_diff` and its path tables ([`a692685`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/a6926851)) | The workflow delegates "does this diff touch web code?" to one function; #324 extends its data | **Used**, a loose fit |

The #327 commit [`0ea076c`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/0ea076c2) also names Flyweight for the shared `const` label strings and chevron. Dart does share one instance of each `const` value. But nothing in this code manages intrinsic and extrinsic state, which is what Flyweight is about, so it isn't claimed here.

**Labelled as what they are, not GoF:**

- **Remove Dead Code** and **Remove Parameter** (Fowler): #317's two refactors.
- **A single source of truth** for UI wording: `ProfileEntryLabel`.
- **Table-driven configuration:** `WEB_CODE_PATHS`.
