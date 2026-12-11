"""PIL-541 (a Pengurus joins a bank sampah as a Nasabah): the real requests.

Signed in as the seeded demo Pengurus, who runs the seed bank and holds no
Nasabah role yet. Applies to a second active bank (201, pending, and the
Nasabah role is granted), repeats it (400), applies to its own bank (allowed:
a Pengurus may save at the bank it runs) and sends a malformed bank id. Then
tries to approve its own application at the other bank, which only that
bank's pengurus may do. So the active scan has a real application body to
attack. The second bank's id comes from ZAP_SECOND_BANK, set by the setup
script that creates the bank.
"""

import os
from typing import Any, Callable

Call = Callable[..., tuple[int, Any]]

OWN_BANK = "00000000-0000-4000-8000-000000000001"  # the seed's demo bank


def _expect(status: int, wanted: tuple[int, ...], what: str) -> None:
    if status not in wanted:
        raise SystemExit(f"{what} answered {status}, expected {wanted}")


def drive(call: Call, api: str) -> None:
    second = os.environ["ZAP_SECOND_BANK"]
    status, created = call("POST", "/api/v1/onboarding/nasabah", {"bank_sampah_id": second})
    _expect(status, (201,), "apply to the second bank")
    _expect(
        call("POST", "/api/v1/onboarding/nasabah", {"bank_sampah_id": second})[0],
        (400,),
        "apply twice",
    )
    _expect(
        call("POST", "/api/v1/onboarding/nasabah", {"bank_sampah_id": OWN_BANK})[0],
        (201, 400),
        "apply to own bank",
    )
    _expect(
        call("POST", "/api/v1/onboarding/nasabah", {"bank_sampah_id": "bukan-uuid"})[0],
        (400, 422),
        "malformed bank id",
    )
    _expect(
        call("POST", f"/api/v1/nasabah/{created['id']}/approve", {})[0],
        (403, 404),
        "approve own application at another bank",
    )
