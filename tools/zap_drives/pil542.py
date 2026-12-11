"""PIL-542 (a Nasabah joins a bank sampah's team as a Pengurus): the real
requests.

Signed in as the seeded demo Nasabah, approved at the seed bank and on no
team. Sends a made-up invite token (400), then the second bank's real one
(200, joins its team and gains the Pengurus role), the same again on the
older route (already a member), and a bank registration without its photo
(422: the JSON drive can't send a file, so validation stops it first).
So the active scan has real invite and registration bodies. The token comes
from ZAP_INVITE_TOKEN, set by the setup script that creates the invite.
"""

import os
from typing import Any, Callable

Call = Callable[..., tuple[int, Any]]


def _expect(status: int, wanted: tuple[int, ...], what: str) -> None:
    if status not in wanted:
        raise SystemExit(f"{what} answered {status}, expected {wanted}")


def drive(call: Call, api: str) -> None:
    token = os.environ["ZAP_INVITE_TOKEN"]
    _expect(
        call("POST", "/api/v1/invites/accept", {"token": "bukan-token-undangan"})[0],
        (400,),
        "made-up invite token",
    )
    status, joined = call("POST", "/api/v1/invites/accept", {"token": token})
    _expect(status, (200, 201), "accept the real invite")
    if joined.get("outcome") != "join_success":
        raise SystemExit(f"first accept answered outcome {joined.get('outcome')!r}")
    status, again = call("POST", "/api/v1/bank-sampah/invite/join", {"invite_token": token})
    _expect(status, (200, 201), "accept again on the older route")
    if again.get("outcome") != "already_member":
        raise SystemExit(f"second accept answered outcome {again.get('outcome')!r}")
    _expect(
        call(
            "POST",
            "/api/v1/onboarding/bank-sampah",
            {"nama": "Bank Sampah ZAP Ketiga", "alamat": "Jl. ZAP No. 3", "kota": "Depok",
             "no_hp_pic": "+628555555555"},
        )[0],
        (400, 403, 422),
        "register a bank while on a team",
    )
