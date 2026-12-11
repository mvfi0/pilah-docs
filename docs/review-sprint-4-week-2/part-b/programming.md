# Programming

!!! success "Competency level: 3"
    Standard principles applied and shown in this week's code, in [pilah-be #202](https://github.com/bank-sampah-PILAH/pilah-be/pull/202) (PIL-541) and [#203](https://github.com/bank-sampah-PILAH/pilah-be/pull/203) (PIL-542):

    - **The gate and the rule in separate layers:** a permission class screens only the session's role; the service decides who may hold a role and grants it.
    - **A new gate per endpoint, not a wider shared one:** `IsMembershipApplicant` and `CanBecomePengurus` are added, and `IsNasabah` and `IsPengelola` stay as they were for every other endpoint (Strategy, Open/closed).
    - **One write, all or nothing:** the role grant lives inside the flow's transaction, so a flow that fails later leaves no role behind (Unit of Work).
    - **A role only from a flow that proves the right to it:** a membership application, a valid invite, or a bank registration. There is still no endpoint that adds a role by itself.
    - **SOLID,** each principle with the code it applies to. See [SOLID in this week's code](#solid-in-this-weeks-code).
    - **GoF, all three categories:** Strategy (behavioural) **introduced**, with three new concrete strategies. Facade (structural) and Factory Method, loosely (creational), are **used**, not introduced. See [GoF patterns this week](#gof-patterns-this-week).

## The design issues in brief

- **A rule written twice, both saying "only".** The view's permission said "Nasabah only", and so did the service. Widening one without the other would either still refuse the request or let it through unchecked. *Fix:* the permission checks only the session, and the service owns the rule.
- **Widening a shared gate would widen it everywhere.** `IsNasabah` and `IsPengelola` guard many endpoints. *Fix:* a new permission class for the endpoints that change.
- **A role written before a step that can still fail.** The grant comes before the membership is numbered and saved, and before the superadmins are notified. *Fix:* the grant is written inside the same transaction, and both tests prove the rollback.
- **Two flows granting the same role.** An invite and a bank registration both make the account a Pengurus. *Fix:* one `_grant_pengurus_role`, called by both after their own checks.

## Before and after

| What | Pattern | Before | After | The difference it made |
|---|---|---|---|---|
| The membership endpoint's gate ([`6f16313`](https://github.com/bank-sampah-PILAH/pilah-be/commit/6f16313e13293faf36cd4b8c20e65b3c7309f69e)) | **Strategy** (DRF `permission_classes`) | `RegisterNasabahView` used `IsNasabah`: a Pengurus token got 403 | `IsMembershipApplicant`: an active role of Nasabah or Pengurus, with a complete profile | The endpoint opens to a Pengurus; every other `IsNasabah` endpoint is untouched |
| The Nasabah grant (`6f16313`) | **Unit of Work** (`transaction.atomic`) | `register_nasabah` refused any account without the Nasabah role | `_grant_nasabah_role` runs after every check, inside `register_nasabah`'s transaction | A failure while saving takes the role back with it |
| The team gates ([`230a21c`](https://github.com/bank-sampah-PILAH/pilah-be/commit/230a21c224dded86eec517f6ba819a387818bd05)) | **Strategy**, and a subclass that keeps the contract (Liskov) | Both endpoints used `IsPengelola`; `CanAcceptInvite` extended it | `CanBecomePengurus(IsRegistrationRole)` on the registration; `CanAcceptInvite` now extends it and changes only its message | A Nasabah session can take either path without switching role first |
| The Pengurus grant (`230a21c`) | **Unit of Work**; **Extract Function** for the shared grant | `register_bank_sampah` and `accept_invite` refused any account without the Pengurus role | `_may_become_pengurus` screens, `_grant_pengurus_role` adds the role, and the role is saved in the same `user.save()` as the bank link | The role and the bank link change together or not at all |

## Design issues and the patterns that address them

| Code | Design issue | Pattern / principle | Type | Origin |
|---|---|---|---|---|
| [`IsMembershipApplicant`](#a-gate-for-the-session-6f16313) | **A rule in two layers**, and a shared gate that couldn't widen without widening everywhere | A new concrete strategy in DRF's `permission_classes` | GoF Behavioural (Strategy), introduced: new strategy classes | Designed in (PIL-541) |
| [`_grant_nasabah_role`](#the-grant-inside-the-transaction-6f16313) | **A role written before a step that can fail** | Unit of Work: the grant joins `register_nasabah`'s transaction | Architectural (PoEAA), used via `transaction.atomic` | Designed in, from the issue's "satu transaksi" |
| [`CanBecomePengurus`, `CanAcceptInvite`](#two-gates-one-contract-230a21c) | **The same widening on two endpoints** | Strategy, with a subclass that only changes its message | GoF Behavioural (Strategy), introduced; Principle (LSP) | Designed in (PIL-542) |
| [`_grant_pengurus_role`](#one-grant-two-flows-230a21c) | **Two flows granting the same role** | Extract Function, saved with the bank link in one write | Refactoring; Architectural (Unit of Work) | Designed in |

## A gate for the session — [`6f16313`](https://github.com/bank-sampah-PILAH/pilah-be/commit/6f16313e13293faf36cd4b8c20e65b3c7309f69e)

```python title="shared_kernel/permissions.py"
class IsMembershipApplicant(BasePermission):
    """A Nasabah, or a Pengurus joining a bank sampah as one (PIL-541).

    Only the session's role is screened here. Whether the account may hold
    the Nasabah role, and granting it, is `register_nasabah`'s job.
    """

    APPLICANT_ROLES = (User.Role.NASABAH, User.Role.PENGELOLA)
    message = "Endpoint ini hanya untuk nasabah atau pengurus dengan profil lengkap"

    def has_permission(self, request: Request, view: APIView) -> bool:
        return (
            request.user.is_authenticated
            and active_role(request) in self.APPLICANT_ROLES
            and request.user.is_profile_complete
        )
```

```python title="apps/nasabah/views.py"
class RegisterNasabahView(APIView):
    permission_classes = [IsMembershipApplicant]
```

`IsNasabah` is left exactly as it was. After this PR it has no production user, but #184's tests still reference it, so it stays for a later cleanup. The PR description says so.

## The grant inside the transaction — [`6f16313`](https://github.com/bank-sampah-PILAH/pilah-be/commit/6f16313e13293faf36cd4b8c20e65b3c7309f69e)

```python title="apps/authentication/services.py"
@staticmethod
@transaction.atomic
def register_nasabah(user: User, payload: Mapping[str, Any]) -> Nasabah:
    OnboardingService.lock_account(user)
    if User.Role.NASABAH not in user.roles and User.Role.PENGELOLA not in user.roles:
        raise PermissionError("Hanya nasabah atau pengurus yang dapat mengajukan keanggotaan")
    ...  # address, bank, duplicate and phone checks
    OnboardingService._grant_nasabah_role(user)
    nasabah = Nasabah(...)
    ...

@staticmethod
def _grant_nasabah_role(user: User) -> None:
    """A Pengurus joining a bank sampah becomes a Nasabah too (PIL-541).

    The role comes only with a membership application, after its checks
    pass. It is written in `register_nasabah`'s transaction, so an
    application that fails afterwards leaves `roles` as it was.
    """
    if User.Role.NASABAH in user.roles:
        return
    user.roles = [*user.roles, User.Role.NASABAH]
    user.save(update_fields=["roles", "updated_at"])
```

`lock_account` reloads the user row under `select_for_update` first, so the list the grant appends to is the locked one, not a stale copy. Heraldo checked this in his review.

## Two gates, one contract — [`230a21c`](https://github.com/bank-sampah-PILAH/pilah-be/commit/230a21c224dded86eec517f6ba819a387818bd05)

```python title="apps/bank_sampah/views.py"
class CanBecomePengurus(IsRegistrationRole):
    """A Pengurus session, or a Nasabah one taking on the Pengurus role
    (PIL-542). Only the session's role is screened here: whether the account
    may become a Pengurus, and granting the role, is `BankOnboardingService`'s
    job."""

    message = "Hanya pengelola atau nasabah yang dapat bergabung dengan bank sampah"


class RegisterBankSampahView(APIView):
    permission_classes = [CanBecomePengurus]
    ...


class CanAcceptInvite(CanBecomePengurus):
    message = "Hanya pengelola atau nasabah yang dapat menerima undangan"
```

`CanAcceptInvite` only changes the message the client sees. Wherever a `CanBecomePengurus` is expected, it behaves the same, which is the Liskov row in the SOLID table below.

## One grant, two flows — [`230a21c`](https://github.com/bank-sampah-PILAH/pilah-be/commit/230a21c224dded86eec517f6ba819a387818bd05)

```python title="apps/bank_sampah/services.py"
@staticmethod
def _may_become_pengurus(user: User) -> bool:
    """A Pengurus, or a Nasabah taking on the Pengurus role (PIL-542)."""
    return User.Role.PENGELOLA in user.roles or User.Role.NASABAH in user.roles

@staticmethod
def _grant_pengurus_role(user: User) -> None:
    """Add the Pengurus role to an account that is joining a bank's team.

    Called only by the two flows that prove the right to it, a valid
    invite and a bank registration, after their checks pass. The caller
    saves it with the bank link in its own transaction, so `roles` and
    `bank_sampah` change together or not at all. Pengurus features still
    need an active bank (`IsActivePengelola`).
    """
    if User.Role.PENGELOLA not in user.roles:
        user.roles = [*user.roles, User.Role.PENGELOLA]
```

```python title="apps/bank_sampah/services.py, in register_bank_sampah"
user.bank_sampah = bank
user.is_primary_pengelola = True
BankOnboardingService._grant_pengurus_role(user)
user.save(update_fields=["bank_sampah", "is_primary_pengelola", "roles", "updated_at"])
```

Unlike the Nasabah grant, this one doesn't save by itself: each caller adds `roles` to the `update_fields` of the save it already makes. So the role and the bank link are one write.

## SOLID in this week's code

| Principle | Where | How |
|---|---|---|
| **Single responsibility** | `IsMembershipApplicant`, `CanBecomePengurus`; `register_nasabah`, `BankOnboardingService` | The permission classes only screen the session's role. The services own who may hold a role, and grant it. |
| **Open/closed** | The new permission classes | The endpoints that change get new classes. `IsNasabah` and `IsPengelola`, which every other endpoint uses, are not edited. |
| **Liskov substitution** | `CanAcceptInvite(CanBecomePengurus)` | The subclass changes only its message. It admits and refuses exactly the same sessions. |
| **Interface segregation** | The two `_grant_*` helpers | Each takes only the user. They don't know which flow called them or what else the flow saves. |
| **Dependency inversion** | The views → the services | The views call `OnboardingService` and `BankOnboardingService` and map their `PermissionError` and `ValueError` to 403 and 400. They never touch `roles` themselves. |

## GoF patterns this week

| Category | Pattern | Where + commit | What it does | Introduced or used |
|---|---|---|---|---|
| **Behavioural** | **Strategy** | `IsMembershipApplicant` ([`6f16313`](https://github.com/bank-sampah-PILAH/pilah-be/commit/6f16313e13293faf36cd4b8c20e65b3c7309f69e)); `CanBecomePengurus`, and `CanAcceptInvite` re-based on it ([`230a21c`](https://github.com/bank-sampah-PILAH/pilah-be/commit/230a21c224dded86eec517f6ba819a387818bd05)) | DRF asks each view for its `permission_classes` and calls `has_permission` on each, without knowing which check it runs. Each endpoint swaps in its own check | **Introduced:** three new concrete strategies. The slot itself is DRF's |
| **Structural** | **Facade** | `apps.notification.api.queue_push`, called by `register_bank_sampah` after the grant ([`230a21c`](https://github.com/bank-sampah-PILAH/pilah-be/commit/230a21c224dded86eec517f6ba819a387818bd05)); patched in the rollback test ([`2d7d030`](https://github.com/bank-sampah-PILAH/pilah-be/commit/2d7d030dc17ea8fead2407cd4e71d69b5c66d7b8)) | One function stands in front of the notify context (push records, device tokens, WhatsApp). The bank registration calls it without knowing how a push is delivered, and the test fails the push through that one seam | **Used:** the port existed before this week. This week's code relies on it, and the rollback test depends on it |
| **Creational** | **Factory Method**, loosely | `AccessToken.for_user(user)` in the PIL-542 tests' `auth_with_role` ([`2d7d030`](https://github.com/bank-sampah-PILAH/pilah-be/commit/2d7d030dc17ea8fead2407cd4e71d69b5c66d7b8)) | SimpleJWT's class-method constructor builds a token with the user's claims filled in. The test then overrides `role` to open a Nasabah or Pengurus session | **Used**, from the library. A loose fit: a class-method constructor, not a subclass that overrides a creation hook |

The rule to *introduce* a pattern from each category every week was set on 28 Nov, after these commits (25–26 Nov). So only Strategy is introduced here; the other two categories are patterns these commits use.

```python
# apps/bank_sampah/services.py, register_bank_sampah (230a21c): the role is granted,
# then the superadmins are told through the notify context's facade
BankOnboardingService._grant_pengurus_role(user)
user.save(update_fields=["bank_sampah", "is_primary_pengelola", "roles", "updated_at"])
for admin in User.objects.with_role(User.Role.SUPERADMIN).filter(is_active=True):
    queue_push(
        admin,
        ...
    )

# tests/regression/identity/test_nasabah_becomes_pengurus.py (2d7d030)
def auth_with_role(self, user: User, role: str) -> None:
    token = AccessToken.for_user(user)   # the library's factory
    token["role"] = role
    self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
```

**Labelled as what they are, not GoF:**

- **Unit of Work** (Fowler, PoEAA): `transaction.atomic`, used.
- **Extract Function** (Fowler): `_grant_pengurus_role` and `_may_become_pengurus`, shared by both flows.
- **`@transaction.atomic`** is a Python decorator, not the GoF Decorator pattern.
