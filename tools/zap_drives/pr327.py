"""pilah-mobile #327 (every profile entry says "Profil"): the real requests.

#327 changes no request: it labels the entry, in the web rail, drawer and
dashboard header, that opens the profile and the role switch behind it. So
this drive sends what that entry leads to, signed in as the seeded demo
Pengurus, given the Nasabah role as well (as PIL-541 does): the account and
its bank, then the role switch. A role the account doesn't hold (403) and
one that doesn't exist (422) first, then a switch to each role it holds
(200), so the active scan attacks a valid switch body.
"""

from typing import Any, Callable

Call = Callable[..., tuple[int, Any]]


def _expect(status: int, wanted: tuple[int, ...], what: str) -> None:
    if status not in wanted:
        raise SystemExit(f"{what} answered {status}, expected {wanted}")


def drive(call: Call, api: str) -> None:
    status, me = call("GET", "/api/v1/auth/me")
    _expect(status, (200,), "own account")
    _expect(call("GET", "/api/v1/bank-sampah/me")[0], (200,), "own bank")
    switch = "/api/v1/auth/switch-role"
    _expect(call("POST", switch, {"role": "superadmin"})[0], (403,), "a role it doesn't hold")
    _expect(call("POST", switch, {"role": "bukan-role"})[0], (422,), "a role that doesn't exist")
    _expect(call("POST", switch, {"role": "nasabah"})[0], (200,), "switch to Nasabah")
    _expect(call("POST", switch, {"role": "pengelola"})[0], (200,), "switch back to Pengurus")
