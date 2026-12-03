# Static Analysis of Program Quality

!!! success "Competency level: 1"
    - **Level 1:** static analysis is part of how PILAH does quality assurance. The same tools run in the editor, before every push, in CI on every PR, and on SonarCloud.
    - **Applied, not only known:** below are **eight worked examples**, each followed from **issue identification to issue resolution**, with the commit that fixed it. Four are SonarCloud rules (`S3776` three times, `S3358`, `S1192`, a split assertion), two come from the CI linters (mypy strict, ruff format), and one fixed the tool setup itself (a file SonarCloud was not analysing).
    - Every fix is mine, and each one is tagged `[REFACTOR]` or explains its rule in the commit message. SonarCloud still keeps the record for three of them: on pilah-mobile #174 it lists the three `dart:S3776` issues as **CLOSED / FIXED** on the day they were raised.
    - Today SonarCloud shows **0 open issues on `staging`** in both repos.

Contents:

1. [What the rubric asks](#1-what-the-rubric-asks)
2. [Static analysis and quality assurance](#2-static-analysis-and-quality-assurance)
3. [The tools and where they run](#3-the-tools-and-where-they-run)
4. [From issue to resolution: worked examples](#4-from-issue-to-resolution-worked-examples)
5. [Current state](#5-current-state)
6. [Mapping to the rubric](#6-mapping-to-the-rubric)

## 1. What the rubric asks

| Level | Criterion |
|---|---|
| **1** | **Knows and understands the relationship between static analysis and quality assurance, and has followed the standard pattern for applying it** |
| 2 | Can explain examples of the application of QA in the development process, from issue identification to issue resolution, by showing the related commit |
| 3 | QA that is regular, measurable and beneficial: CI/CD guarded with a SonarQube report, 100% coverage, and no issues on `staging` and `master` |
| 4 | Uses other tools for program quality analysis and shows the impact on profiling or performance; behavioural analysis, not just static |

## 2. Static analysis and quality assurance

**Quality assurance** is everything the team does to make sure the software meets its standard *before* users see it. **Static analysis** is one part of QA: tools that read the source code **without running it** and report bugs, risky code, code smells, type errors, security issues and style problems.

| | Static analysis | Testing (dynamic) |
|---|---|---|
| Runs the program? | No, it reads the code | Yes |
| Finds | Code smells, complexity, duplication, type errors, unused code, risky patterns, formatting | Wrong behaviour for given inputs |
| Cost per run | Seconds, on every save and every push | Longer; needs the app or a test database |
| In PILAH | Ruff, mypy, Django `check`, CodeQL, `flutter analyze`, `dart format`, SonarCloud | Django tests, Flutter tests, coverage, ZAP |

The two complement each other. Tests tell us the code **does the right thing**. Static analysis tells us the code is **readable, maintainable and free of known mistake patterns**, and it also covers code paths no test reached.

### The standard pattern: shift left, then gate

The earlier an issue is found, the cheaper it is to fix. So the same checks run at every stage, and the last ones block a merge:

```mermaid
flowchart LR
    A["Editor<br/>Dart analyzer, ruff"] --> B["Before push<br/>ruff, mypy, flutter analyze,<br/>dart format"]
    B --> C["CI on every PR<br/>same linters, blocking"]
    C --> D["SonarCloud on every PR<br/>issues, coverage, duplication,<br/>hotspots, quality gate"]
    D --> E["Review<br/>reviewer sees the Sonar comment"]
    E --> F["Merge into staging<br/>staging analysed again"]
```

I follow this on every PR: the linters run locally before a push, CI repeats them, and I read the SonarCloud result on the PR before I ask for review (see the **Local checks** table on each week's Part B Code Quality page).

## 3. The tools and where they run

| Repo | Tool | What it checks | Where |
|---|---|---|---|
| pilah-be | **Ruff** | Lint (pyflakes, bugbear, import order, `FURB`) and formatting, from `pyproject.toml` | CI `ruff check .` and `ruff format --check .`, blocking |
| pilah-be | **mypy `--strict`** | Static types over all first-party code, with Django and DRF stubs | CI, blocking |
| pilah-be | **Django `check` and `check --deploy`** | Framework and production-security settings | CI, blocking |
| pilah-be | **CodeQL** (`security-extended`, `security-and-quality`) | Security and quality queries over Python | Every PR, and weekly |
| pilah-mobile | **`flutter analyze --fatal-infos`** | Dart analyzer with `flutter_lints`; even an *info* fails the job | CI, blocking |
| pilah-mobile | **`dart format --set-exit-if-changed`** | Formatting | CI, blocking |
| both | **SonarCloud** (org `bank-sampah-pilah`) | Bugs, code smells, cognitive complexity, duplication, security hotspots, coverage on new code; a comment and quality gate on every PR | CI, on every PR and on `staging` |
| both | **SonarQube CLI** (`sonar list issues`) | Lists a PR's or branch's issues from the terminal, with rule, file and author | Locally, for checking my own PRs |

[pilah-be CI](https://github.com/bank-sampah-PILAH/pilah-be/blob/3b69835a72206158fa3664ee461f2e95172f756f/.github/workflows/ci.yml), [pilah-mobile CI](https://github.com/bank-sampah-PILAH/pilah-mobile/blob/8de4e4f513fe7f2fa0b181dbfd61e0d8ec55002a/.github/workflows/ci.yml), [Ruff and mypy configuration](https://github.com/bank-sampah-PILAH/pilah-be/blob/3b69835a72206158fa3664ee461f2e95172f756f/pyproject.toml).

## 4. From issue to resolution: worked examples

Each case has the same four steps: **identify** (which tool, which rule, where), **understand** (why it matters), **resolve** (the commit), **verify** (the tool and the tests are green again).

| # | Repo, PR | Tool and rule | Found in | Fixed by |
|---|---|---|---|---|
| 1 | mobile [#174](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/174) | SonarCloud `dart:S3776` cognitive complexity 17 > 15 | `CompleteProfileScreen.build` | [`87f2f0d`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/87f2f0dff02df28b8b68187de4a1f4f8ca344d2a) |
| 2 | mobile [#174](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/174) | SonarCloud `dart:S3776` complexity 18 > 15 | `CompleteProfileScreen.build`, again | [`8bdb1b5`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/8bdb1b54f7c83c804d827d73a1bd7e576d723a3e) |
| 3 | mobile [#174](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/174) | SonarCloud `dart:S3776` complexity 17 > 15 | `RoleSelectionPage.build` | [`a363412`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/a363412f46149e92db5354e2a24a27a6160c9cfe) |
| 4 | mobile [#62](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/62) | SonarCloud `dart:S3358` nested ternary | price save message | [`2ce3dab`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/2ce3dabbb19c44419a1cb0da3ef234b9a24e5e71) |
| 5 | be [#67](https://github.com/bank-sampah-PILAH/pilah-be/pull/67) | SonarCloud `S1192` duplicated string literal | `api/serializers.py` | [`c177fa8`](https://github.com/bank-sampah-PILAH/pilah-be/commit/c177fa8b3ecac4d68101e3f14f8b26cba7e22591) |
| 6 | be [#79](https://github.com/bank-sampah-PILAH/pilah-be/pull/79) | SonarCloud: composite assertion | `test_harga_versi.py` | [`fe5db58`](https://github.com/bank-sampah-PILAH/pilah-be/commit/fe5db58477caf29b7c18df3235e420e7259d13b7) |
| 7 | be [#79](https://github.com/bank-sampah-PILAH/pilah-be/pull/79) | **mypy strict**: validator return type | `HargaBaruSerializer` | [`456eb43`](https://github.com/bank-sampah-PILAH/pilah-be/commit/456eb43f1843d6698ed2c0cb68d41f60d261d357) |
| 8 | be [#177](https://github.com/bank-sampah-PILAH/pilah-be/pull/177) | **ruff format** check | `apps/waste_catalog/views.py` | [`7b7841d`](https://github.com/bank-sampah-PILAH/pilah-be/commit/7b7841dc76ebc6a55ee9b46fe0dd67bc404b74db) |
| + | mobile [#74](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/74) | The **tool setup**: SonarCloud skipped a file | `sonar.exclusions` | [`26fcf40`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/26fcf40e3ce7cbbb1a55a68dfb12cdec45725eb1) |

### Case 1–3: cognitive complexity in a Flutter `build` method (`dart:S3776`)

**Identify.** While building PIL-451 (change the role before onboarding), SonarCloud flagged a **critical** code smell three times on [pilah-mobile #174](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/174):

| Raised (WIB) | Method | Complexity | Raised by my commit | Fixed by |
|---|---|---|---|---|
| 26 Oct | `CompleteProfileScreen.build` | 17 of 15 allowed | [`a1b49bd`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/a1b49bd4f611e48235642e3f7277342c72d90c20), the role note | [`87f2f0d`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/87f2f0dff02df28b8b68187de4a1f4f8ca344d2a) |
| 2 Nov | `CompleteProfileScreen.build` | 18 of 15 | [`3d0a81b`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/3d0a81b3ea709ebb28242215a351fb63a473d129), the role-change check in `ref.listen` | [`8bdb1b5`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/8bdb1b54f7c83c804d827d73a1bd7e576d723a3e) |
| 17 Nov | `RoleSelectionPage.build` | 17 of 15 | [`ef55977`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/ef55977be44f3e888c1b6d42ea4846656f1aa500), the Kembali button | [`a363412`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/a363412f46149e92db5354e2a24a27a6160c9cfe) |

**Understand.** Cognitive complexity counts how hard a method is to follow: each `if`, ternary, `&&` and nesting level adds to it. A `build` method that mixes layout with a business rule ("may this role still be changed?") is hard to read and easy to break.

**Resolve.** Extract Method: the rule moves into a small, named query, and `build` only places the widget. Case 1:

```dart title="complete_profile_screen.dart (87f2f0d)"
// Before: the rule lived inline in build()
-    final authState = ref.watch(authenticationProvider);
-    final account = authState is Authenticated ? authState.authEntity : null;
-    final roleTitle = RoleSelectionPage.titleFor(account?.role);
 ...
-              if (!_isInviteMode &&
-                  roleTitle != null &&
-                  account?.bankSampahStatus == null)
-                _RoleNote(roleTitle: roleTitle),

// After: one named question, and build() just asks it
+  String? _changeableRoleTitle(AuthenticationStates state) {
+    if (_isInviteMode || state is! Authenticated) return null;
+    if (state.authEntity.bankSampahStatus != null) return null;
+    return RoleSelectionPage.titleFor(state.authEntity.role);
+  }
 ...
+    final roleTitle = _changeableRoleTitle(ref.watch(authenticationProvider));
 ...
+              if (roleTitle != null) _RoleNote(roleTitle: roleTitle),
```

**Verify.** No behaviour change: the Lengkapi Profil tests pass before and after (354 onboarding and authentication tests for case 2, 48 for case 3). The next analysis closed each issue. SonarCloud's own record for #174 today:

```console
$ sonar list issues -p bank-sampah-PILAH_pilah-mobile --pull-request 174 --statuses FIXED
dart:S3776  CLOSED/FIXED  role_selection_page.dart      author muhammad.vegard  created 2026-11-16  closed 2026-11-16
dart:S3776  CLOSED/FIXED  complete_profile_screen.dart  author muhammad.vegard  created 2026-11-02  closed 2026-11-02
dart:S3776  CLOSED/FIXED  complete_profile_screen.dart  author muhammad.vegard  created 2026-10-26  closed 2026-10-26
$ sonar list issues -p bank-sampah-PILAH_pilah-mobile --pull-request 174
total: 0
```

(SonarCloud dates are UTC: the 2026-11-16 entry is 17 Nov, 00:52 WIB.)

### Case 4: nested ternary (`dart:S3358`)

**Identify.** SonarCloud on [pilah-mobile #62](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/62) (PIL-304, scheduled prices): the success message after saving a waste type chained two ternaries.

**Understand.** A nested ternary hides three outcomes in one expression. A reader has to work out which `:` belongs to which `?`.

**Resolve.** The choice moved into a pure function with its own tests (test-first: [`2fca502`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/2fca5022) RED, [`47a2160`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/47a21606) GREEN), and the sheet calls it in [`2ce3dab`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/2ce3dabbb19c44419a1cb0da3ef234b9a24e5e71):

```dart title="tambah_jenis_sampah_bottom_sheet.dart"
-        message: !isEditMode
-            ? 'Jenis sampah baru berhasil ditambahkan.'
-            : hargaBerubah && berlakuMulai != null
-                ? 'Harga baru berlaku mulai ${formatTanggalId(berlakuMulai)}.'
-                : 'Jenis sampah berhasil diperbarui.',
+        message: pesanSimpanJenis(
+          isEditMode: isEditMode,
+          hargaBerubah: hargaBerubah,
+          berlakuMulai: berlakuMulai,
+        ),
```

**Verify.** All three messages are pinned by `pesanSimpanJenis`'s tests, and #62 shows 0 open issues.

### Case 5: duplicated string literal (`S1192`)

**Identify.** SonarCloud flagged `"bank_sampah.id"` (4 uses) and `"dicatat_oleh.id"` (3 uses) in `api/serializers.py`.

**Understand.** The same magic string in many places means a rename that misses one copy silently breaks a field.

**Resolve.** First I added tests pinning those ids in each serializer's output ([`80a1aa1`](https://github.com/bank-sampah-PILAH/pilah-be/commit/80a1aa1)). Then one module constant for each ([`c177fa8`](https://github.com/bank-sampah-PILAH/pilah-be/commit/c177fa8b3ecac4d68101e3f14f8b26cba7e22591), [#67](https://github.com/bank-sampah-PILAH/pilah-be/pull/67)):

```python title="api/serializers.py"
+_BANK_SAMPAH_ID = "bank_sampah.id"
+_DICATAT_OLEH_ID = "dicatat_oleh.id"
 ...
-    bank_sampah_id = serializers.UUIDField(source="bank_sampah.id")
+    bank_sampah_id = serializers.UUIDField(source=_BANK_SAMPAH_ID)
-    dicatat_oleh = serializers.UUIDField(source="dicatat_oleh.id")
+    dicatat_oleh = serializers.UUIDField(source=_DICATAT_OLEH_ID)
```

**Verify.** API output unchanged, as the tests show; the issue is gone.

### Case 6: composite assertion in a test

**Identify.** SonarCloud on [pilah-be #79](https://github.com/bank-sampah-PILAH/pilah-be/pull/79): `assert berlaku is not None and terjadwal is not None`.

**Understand.** When it fails, the message can't say *which* of the two values was missing.

**Resolve.** [`fe5db58`](https://github.com/bank-sampah-PILAH/pilah-be/commit/fe5db58477caf29b7c18df3235e420e7259d13b7) splits it in two. They stay plain `assert`s so mypy still narrows both values for the lines after them:

```python title="apps/waste_catalog/test_harga_versi.py"
-        assert berlaku is not None and terjadwal is not None
+        assert berlaku is not None
+        assert terjadwal is not None
```

### Case 7: mypy strict

**Identify.** CI's `mypy --strict` step failed on [#79](https://github.com/bank-sampah-PILAH/pilah-be/pull/79): a DRF field validator is typed to return `None`, but `validasi_harga` returns the value.

**Resolve.** [`456eb43`](https://github.com/bank-sampah-PILAH/pilah-be/commit/456eb43f1843d6698ed2c0cb68d41f60d261d357) runs the check from `validate_harga_per_kg`, the same way the create serializer does:

```python title="apps/waste_catalog/serializers.py"
-    harga_per_kg = serializers.DecimalField(
-        max_digits=11, decimal_places=2, validators=[validasi_harga]
-    )
+    harga_per_kg = serializers.DecimalField(max_digits=11, decimal_places=2)
 ...
+    def validate_harga_per_kg(self, value: Decimal) -> Decimal:
+        return validasi_harga(value)
```

**Verify.** mypy is green, and the price tests still reject an invalid price.

### Case 8: ruff format

**Identify.** In [#177](https://github.com/bank-sampah-PILAH/pilah-be/pull/177), `ruff check --fix` removed an unused import in [`e7ef617`](https://github.com/bank-sampah-PILAH/pilah-be/commit/e7ef617baa8fcb539eb5d264600e2df4ef5e9b1c) and left an empty first line, which CI's `ruff format --check` rejects.

**Resolve.** [`7b7841d`](https://github.com/bank-sampah-PILAH/pilah-be/commit/7b7841dc76ebc6a55ee9b46fe0dd67bc404b74db) drops the line, and the format check passes. A small case, but it shows two tools working together: the linter's auto-fix produced code the formatter refused.

### Extra: a gap in the tool setup

**Identify.** The generated dependency-injection graph `di.config.dart` was excluded from coverage **and** from SonarCloud. A missing dependency there only showed up when the app crashed on launch. In review of [#74](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/74), Tristan pointed out that removing its `coverage:ignore-file` marker had no effect on SonarCloud, because `sonar.exclusions` still dropped the file.

**Resolve.** [`941f24d`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/941f24d2) measures the file's coverage in CI. [`26fcf40`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/26fcf40e3ce7cbbb1a55a68dfb12cdec45725eb1) stops excluding it from SonarCloud, so Sonar now sees the coverage that `di_graph_test` gives it. The CI step *Measure coverage of the generated DI graph* is still in both coverage jobs today.

## 5. Current state

Read with the SonarQube CLI on 3 Dec 2026:

| Scope | Open issues |
|---|---|
| pilah-be `staging` | **0** |
| pilah-mobile `staging` | **0** |
| The PRs above (be #67, #79, #177; mobile #62, #74, #174) | **0** each |

## 6. Mapping to the rubric

| Level | Criterion | Evidence |
|---|---|---|
| **1** | Understands how static analysis relates to QA | [Section 2](#2-static-analysis-and-quality-assurance): what static analysis finds that tests don't, and the reverse |
| **1** | Follows the standard pattern for applying it | [Shift left, then gate](#the-standard-pattern-shift-left-then-gate), and the [tools in CI](#3-the-tools-and-where-they-run) of both repos |
| 2 (beyond the claim) | Explains QA examples from issue identification to resolution, with the commit | [Section 4](#4-from-issue-to-resolution-worked-examples): eight cases plus a fix to the tool setup, each with the rule, why it matters, the fixing commit and how it was verified |

See also the weekly [IR Part B Code Quality](../review/index.md) pages, which give each week's SonarCloud numbers per PR.
