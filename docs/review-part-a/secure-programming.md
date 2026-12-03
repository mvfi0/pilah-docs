# Secure Programming

!!! success "Competency level: 1"
    - **Level 1:** I name the OWASP Top 10 items and where PILAH guards each one. My commits have named them since Sprint 2 (`OWASP A01`, `A04`, …).
    - **Applied, not only known:** PILAH applies authentication and authorization on **both the backend and the app**:
        - **Authentication:** sign in with Google (OAuth 2.0 / OpenID Connect). The backend checks Google's ID token itself, then issues its own signed JWT.
        - **Backend authorization:** every endpoint is closed by default. Each one names the roles it allows, and every query is limited to the caller's own bank sampah.
        - **App authorization:** every route has a role table that refuses any route not listed in it, and the session tokens live in encrypted storage.
    - Section 5 shows the features where I applied these myself. Section 6 answers *"can someone build a fake frontend and connect it to our backend?"*

Contents:

1. [What the rubric asks](#1-what-the-rubric-asks)
2. [The stack: what the backend and frontend are built with](#2-the-stack)
3. [OWASP Top 10](#3-owasp-top-10)
4. [Authentication: sign in with Google](#4-authentication-sign-in-with-google)
5. [Authorization on the backend and the app](#5-authorization-on-the-backend-and-the-app)
6. [Can a fake frontend use our backend?](#6-can-a-fake-frontend-use-our-backend)
7. [Known limits](#7-known-limits)
8. [Mapping to the rubric](#8-mapping-to-the-rubric)

## 1. What the rubric asks

| Level | Criterion |
|---|---|
| **1** | **Knows about OWASP and can name at least 3 of the 10 OWASP Top 10 items** |
| 2 | Applies standard security practices, such as authentication and authorization, on both the backend and the frontend |
| 3 | Uses a security screening tool (Metasploit or similar) to show vulnerabilities in the system |
| 4 | Shows the before and after of code fixed from the screening results |

## 2. The stack

| Part | Built with | Security-related modules |
|---|---|---|
| **Backend** (`pilah-be`) | Python 3.12, **Django 6.0** + **Django REST Framework 3.18**, PostgreSQL, deployed on Google Cloud Run (gunicorn) | `djangorestframework_simplejwt` 5.5 (JWT access and refresh tokens, refresh blacklist), `google-auth` 2.55 (checks Google ID tokens), `django-cors-headers`, Django's `SecurityMiddleware`, CSRF, clickjacking middleware, password validators, and our own CSP middleware |
| **Frontend** (`pilah-mobile`) | **Flutter** (Dart), one codebase for the **Android app and the web app**. Riverpod for state, `dio` for HTTP, `go_router` for routes | `google_sign_in` 7.2 (Google login on Android and web), `flutter_secure_storage` 11 (encrypted token storage), `go_router` redirects (route guards) |

Both talk over HTTPS. The app sends `Authorization: Bearer <access token>` on every request, and the backend uses no cookie sessions for its API.

## 3. OWASP Top 10

The [OWASP Top 10](https://owasp.org/Top10/) lists the ten most critical web application security risks. My commit messages use the **2021** edition, the one current when the project started. OWASP published a 2025 edition later; Broken Access Control is still number 1 in it.

| # | Risk (2021) | What it means | Where PILAH guards it |
|---|---|---|---|
| A01 | **Broken Access Control** | Users can act outside their permissions: read or change someone else's data, or use a function meant for another role | Role permission classes on every view, and every query limited to the caller's bank sampah ([section 5](#5-authorization-on-the-backend-and-the-app)) |
| A02 | Cryptographic Failures | Sensitive data is not protected by cryptography, or the cryptography is weak: plain HTTP, weak or leaked keys, secrets stored unencrypted | HTTPS only. JWTs signed with a secret key that must be set outside development. Tokens in encrypted storage on the device |
| A03 | Injection | Untrusted input is sent to an interpreter as part of a command, e.g. SQL injection or cross-site scripting (XSS) | Django ORM (parameterized SQL). Input validated by serializers, and NUL bytes and malformed UUIDs rejected with 422 |
| A04 | Insecure Design | A flaw in the design itself, so even perfect code is unsafe: a missing rule, a missing limit, or trusting the client | Server-side rules the client cannot skip: one membership per bank, a role change only before onboarding commits, row locks against races |
| A05 | Security Misconfiguration | An insecure setup: debug mode on in production, default accounts, missing security headers, too much shown in errors | The app refuses to start with fake Google tokens unless `DEBUG` is on. `SECRET_KEY` is required in production. Security headers and CSP are set |
| A06 | Vulnerable and Outdated Components | Libraries or frameworks with known vulnerabilities, or ones no longer maintained or updated | Pinned dependency versions in `requirements.txt` and `pubspec.lock`. Swagger UI pinned with SRI hashes |
| A07 | **Identification and Authentication Failures** | Weak login or session handling: guessable passwords, no brute-force limit, sessions that never expire or aren't invalidated | Google ID token checked on the server. Password login throttled at 5/min with a generic error. Logout blacklists the refresh token |
| A08 | Software and Data Integrity Failures | Code or data that is trusted without checking it wasn't changed, e.g. unsigned tokens or updates, or an untrusted CDN | Signed JWTs and signed registration tokens: any change breaks the signature |
| A09 | Security Logging and Monitoring Failures | Attacks go unnoticed because important events aren't logged, or the logs are never watched | Refused role switches logged on `pilah.security.role_switch`. A request id on every log line. Tokens redacted from app logs |
| A10 | Server-Side Request Forgery | The server can be made to send requests to a URL the attacker chooses, reaching internal systems | A pasted Google Maps short link is followed one redirect at a time, and each hop is checked against a list of allowed Google hosts ([`tautan.py`](https://github.com/bank-sampah-PILAH/pilah-be/blob/3b69835a72206158fa3664ee461f2e95172f756f/apps/bank_sampah/tautan.py#L12-L18)). The OAuth `next` redirect is limited to paths on our own site |

My commits name the item they guard, for example [`b97596a`](https://github.com/bank-sampah-PILAH/pilah-be/commit/b97596a79a231a0e546e3cf97470de2869e2e711) *"cover that only the second bank's pengurus decides the application (OWASP A01)"* and [`df45397`](https://github.com/bank-sampah-PILAH/pilah-be/commit/df45397f9d09795ff977e3e930c8b66b5baa5fff) *"serialize role changes with onboarding writes on the account row (PIL-451, OWASP A04)"*.

## 4. Authentication: sign in with Google

PILAH has no sign-up form with a password. Users sign in with their **Google account**, through Google's OAuth 2.0 / OpenID Connect. Google proves who the user is, and the backend decides what that user may do.

```mermaid
sequenceDiagram
    participant U as User
    participant A as PILAH app (Flutter)
    participant G as Google
    participant B as PILAH backend (Django)
    U->>A: Tap "Masuk dengan Google"
    A->>G: google_sign_in: authenticate()
    G-->>A: Google ID token (signed by Google, aud = PILAH client id)
    A->>B: POST /api/v1/auth/google {id_token}
    B->>G: verify signature with Google's public keys
    B->>B: check aud, iss, expiry, email_verified
    B-->>A: PILAH access token + refresh token (JWT, signed with our SECRET_KEY)
    A->>A: store the pair in flutter_secure_storage
    A->>B: later requests: Authorization: Bearer <access token>
```

### Backend

| Practice | Where |
|---|---|
| The Google ID token is checked **on the server**, never trusted from the client: Google's signature, `iss`, expiry, and **audience = our own Google client id**. An unverified Google email is refused | [`services.py` `_verify_google_token`](https://github.com/bank-sampah-PILAH/pilah-be/blob/3b69835a72206158fa3664ee461f2e95172f756f/apps/authentication/services.py#L478-L525) |
| The backend then issues **its own JWT**: access token (24 h) and refresh token (30 days), signed with `SECRET_KEY`. The access token carries `user_id` and the **active role** | [`_session_response`](https://github.com/bank-sampah-PILAH/pilah-be/blob/3b69835a72206158fa3664ee461f2e95172f756f/apps/authentication/services.py#L355-L393), [`SIMPLE_JWT`](https://github.com/bank-sampah-PILAH/pilah-be/blob/3b69835a72206158fa3664ee461f2e95172f756f/config/settings.py#L290-L295) |
| Every request's token is checked by `RoleJWTAuthentication`: valid signature, not expired, and its role must be one the account **still owns** | [`shared_kernel/authentication.py`](https://github.com/bank-sampah-PILAH/pilah-be/blob/3b69835a72206158fa3664ee461f2e95172f756f/shared_kernel/authentication.py), [`roles.py` `token_role`](https://github.com/bank-sampah-PILAH/pilah-be/blob/3b69835a72206158fa3664ee461f2e95172f756f/shared_kernel/roles.py#L9-L14) |
| Superadmin only for emails on a server-side allowlist, even when the account has the role | [`permissions.py` `IsSuperAdmin`](https://github.com/bank-sampah-PILAH/pilah-be/blob/3b69835a72206158fa3664ee461f2e95172f756f/shared_kernel/permissions.py#L165-L171) |
| Password login, only for seeded review and demo accounts (the app has no way to set a password): rate limited at **5 per minute**, shared across Cloud Run instances. One generic error for a wrong email or a wrong password. A dummy hash for unknown emails, so timing does not reveal which emails exist | [`PasswordLoginView`](https://github.com/bank-sampah-PILAH/pilah-be/blob/3b69835a72206158fa3664ee461f2e95172f756f/apps/authentication/views.py#L76-L92), [`login_with_password`](https://github.com/bank-sampah-PILAH/pilah-be/blob/3b69835a72206158fa3664ee461f2e95172f756f/apps/authentication/services.py#L289-L307) |
| Logout **blacklists the refresh token**, so it can't mint new access tokens | [`LogoutView`](https://github.com/bank-sampah-PILAH/pilah-be/blob/3b69835a72206158fa3664ee461f2e95172f756f/apps/authentication/views.py#L243-L253) |
| The dev shortcut that accepts fake Google tokens **refuses to start** unless `DEBUG` is on, so it cannot reach production | [`settings.py`](https://github.com/bank-sampah-PILAH/pilah-be/blob/3b69835a72206158fa3664ee461f2e95172f756f/config/settings.py#L350-L354) |

### Frontend

| Practice | Where |
|---|---|
| Google login through the official `google_sign_in` plugin. On Android, Google gives a token only to the app signed with our key; on web, only to our registered web origin | [`login_button.dart`](https://github.com/bank-sampah-PILAH/pilah-mobile/blob/8de4e4f513fe7f2fa0b181dbfd61e0d8ec55002a/lib/features/authentication/presentation/widgets/login_button.dart#L40-L58) |
| The token pair is stored in **`flutter_secure_storage`** (Android Keystore encryption on the phone), never in plain preferences | [`secure_database.dart`](https://github.com/bank-sampah-PILAH/pilah-mobile/blob/8de4e4f513fe7f2fa0b181dbfd61e0d8ec55002a/lib/core/database/secure_database.dart), [`session_tokens.dart`](https://github.com/bank-sampah-PILAH/pilah-mobile/blob/8de4e4f513fe7f2fa0b181dbfd61e0d8ec55002a/lib/core/client/session_tokens.dart) |
| Network logs redact `Authorization`, cookies and every `/auth/` response body | [`network_service.dart`](https://github.com/bank-sampah-PILAH/pilah-mobile/blob/8de4e4f513fe7f2fa0b181dbfd61e0d8ec55002a/lib/core/client/network_service.dart#L318-L324) |
| A response that comes back for an **older session** (after logout or a role switch) is dropped | [`network_service.dart`](https://github.com/bank-sampah-PILAH/pilah-mobile/blob/8de4e4f513fe7f2fa0b181dbfd61e0d8ec55002a/lib/core/client/network_service.dart#L31-L53) |
| Logout sends the refresh token to be blacklisted, signs out of Google on web, and clears the stored tokens. A stored session the backend rejects at startup is cleared the same way | `auth_remote_data_sources.dart` `logout`, `authentication_provider.dart` `logout` and `checkSession` |

## 5. Authorization on the backend and the app

Authentication answers *who are you*. Authorization answers *what may you do, and on which data*. PILAH has three roles, **Nasabah** (customer), **Pengurus/Pengelola** (bank staff) and **Superadmin**, and many bank sampah that must never see each other's data.

### Backend: the real gate

1. **Closed by default.** `DEFAULT_PERMISSION_CLASSES = IsAuthenticated` ([settings](https://github.com/bank-sampah-PILAH/pilah-be/blob/3b69835a72206158fa3664ee461f2e95172f756f/config/settings.py#L235-L256)). An endpoint is open only where it says `AllowAny` (login, refresh).
2. **By role.** Each view names its permission class: `IsActivePengelola`, `IsNasabah`, `IsSuperAdmin`, `IsMembershipApplicant`, … ([`permissions.py`](https://github.com/bank-sampah-PILAH/pilah-be/blob/3b69835a72206158fa3664ee461f2e95172f756f/shared_kernel/permissions.py)). The role comes from the token, and the token's role is rechecked against the account on every request.
3. **By organisation (object level).** Every query starts from the caller's own bank sampah. A Pengurus who asks for another bank's setoran, even with its real id, gets **404**:

```python title="apps/ledger/views.py (TransaksiViewSet)"
class TransaksiViewSet(viewsets.GenericViewSet):
    permission_classes = [IsActivePengelola]          # role gate
    ...
    def get_queryset(self) -> TransaksiQuerySet:
        qs = Transaksi.objects.filter(bank_sampah=current_bank(self.request))  # org gate
```

4. **Ids that can't be guessed.** Every primary key is a random **UUID v4**, not 1, 2, 3, so ids can't be enumerated. This is only an extra layer: point 3 still refuses a correct id from another bank.
5. **Who acts comes from the session, never from the request body.** For example, a membership application sends only `bank_sampah_id`. The applicant is `request.user`.

### Frontend: the same rules in the UI

| Practice | Where |
|---|---|
| A **role table for every route**. A path with no entry is refused ("fails closed"), so a new screen stays shut until it is given roles. `/transaksi-baru`, `/harga` and `/laporan` are Pengurus-only; `/cari-bank-sampah` and `/perbandingan-harga` are Nasabah-only | [`route_access.dart`](https://github.com/bank-sampah-PILAH/pilah-mobile/blob/8de4e4f513fe7f2fa0b181dbfd61e0d8ec55002a/lib/core/router/route_access.dart#L24-L94), applied in [`app_router_config.dart`](https://github.com/bank-sampah-PILAH/pilah-mobile/blob/8de4e4f513fe7f2fa0b181dbfd61e0d8ec55002a/lib/core/router/app_router_config.dart#L582-L586) |
| Signed-out users are sent to `/login` from any protected path, including when the browser's Back button returns to the dashboard after logout | [`auth_routing.dart` `signedOutRedirect`](https://github.com/bank-sampah-PILAH/pilah-mobile/blob/8de4e4f513fe7f2fa0b181dbfd61e0d8ec55002a/lib/core/router/auth_routing.dart) |
| Actions are shown only to the role that may use them. For example, **Hapus** (void a setoran) appears only on Pengurus screens | PIL-428, [pilah-mobile #193](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/193) |

The frontend checks make the app usable and keep users away from screens they can't use. They are **not** the security boundary: anyone can change code that runs on their own device. The backend repeats every check.

### Where I applied this myself

| Feature | Backend | App | What is guarded |
|---|---|---|---|
| **Void a setoran** (PIL-428) | [#145](https://github.com/bank-sampah-PILAH/pilah-be/pull/145) | [#193](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/193) | Only an active Pengurus (`IsActivePengelola`), only their own bank's setoran. Tests: [another bank's setoran → 404](https://github.com/bank-sampah-PILAH/pilah-be/blob/3b69835a72206158fa3664ee461f2e95172f756f/apps/ledger/test_setoran_void.py#L86-L101), and a Nasabah can't void even their own setoran |
| **Role change before onboarding** (PIL-451) | [#137](https://github.com/bank-sampah-PILAH/pilah-be/pull/137) | [#174](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/174) | Only `IsRegistrationRole`, and only while nothing is committed. A row lock stops a race from linking a bank under the wrong role: [`df45397`](https://github.com/bank-sampah-PILAH/pilah-be/commit/df45397f9d09795ff977e3e930c8b66b5baa5fff), [`d19cb8d`](https://github.com/bank-sampah-PILAH/pilah-be/commit/d19cb8df90583fe129d21c7819ccebefc0fd3324) (A04, A01) |
| **Join a second bank** (PIL-539) | [#185](https://github.com/bank-sampah-PILAH/pilah-be/pull/185) | [#276](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/276) | Only the second bank's Pengurus can decide the application ([`b97596a`](https://github.com/bank-sampah-PILAH/pilah-be/commit/b97596a79a231a0e546e3cf97470de2869e2e711), A01). The app sends only a bank id; who applies comes from the session ([`b34db8b`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/b34db8be2a040aaa760e0f0bc447740e9672be73), A04) |
| **Second role** (PIL-541, PIL-542) | [#202](https://github.com/bank-sampah-PILAH/pilah-be/pull/202), [#203](https://github.com/bank-sampah-PILAH/pilah-be/pull/203) | | A role is granted **only by the server**, inside the transaction that passed its checks ([`6f16313`](https://github.com/bank-sampah-PILAH/pilah-be/commit/6f16313e13293faf36cd4b8c20e65b3c7309f69e), [`230a21c`](https://github.com/bank-sampah-PILAH/pilah-be/commit/230a21c224dded86eec517f6ba819a387818bd05)). The client can't ask for a role it doesn't own |
| **Malformed id filter** (PIL-482) | [`5c2f7fc`](https://github.com/bank-sampah-PILAH/pilah-be/commit/5c2f7fc2e8bbdf1d78938d960dcac7c1f118e66c) | | `nasabah_id` that isn't a UUID → 422, not a 500 (found by my ZAP scan) |

## 6. Can a fake frontend use our backend?

**Short answer: it can send requests, but it gets nothing.** The backend is a public HTTPS API, so anyone can write their own frontend, or use `curl`, and call it. Hiding the API is not the protection. What protects the data is that **every request must carry a token that only our backend can sign, issued for a real user, and checked on every call**.

| What the attacker tries | What happens | Why |
|---|---|---|
| Call an endpoint with no token | **401** | Every endpoint needs authentication unless it says otherwise |
| Call the API from JavaScript on the fake site | The browser won't let the page read the answer | Staging and production deploy with `CORS_ALLOW_ALL_ORIGINS=false` and list only their own web origin ([Cloud Run deploy](https://github.com/bank-sampah-PILAH/pilah-be/blob/3b69835a72206158fa3664ee461f2e95172f756f/.github/workflows/deploy-cloud-run.yml#L106), [`fly.toml`](https://github.com/bank-sampah-PILAH/pilah-be/blob/3b69835a72206158fa3664ee461f2e95172f756f/fly.toml#L11-L12)). Allowing every origin is only the default for CI and local runs. CORS is a browser rule, though, so `curl` can still call the API, and it gets the 401 above |
| Write their own JWT, or change `role` or `user_id` in a real one | **401** | The JWT is signed with our `SECRET_KEY`, which exists only on the server. Any change breaks the signature. Even a validly signed token with a role the account doesn't own is refused ([test](https://github.com/bank-sampah-PILAH/pilah-be/blob/3b69835a72206158fa3664ee461f2e95172f756f/apps/authentication/test_multirole.py#L258-L270)) |
| Put a "Login with Google" button on the fake site and send us the Google token | **401** | Google gives a token for **our client id** only to our registered web origin and to the Android app signed with our key. A token the fake site gets for its own client id has the wrong `aud`, and the backend refuses it ([test](https://github.com/bank-sampah-PILAH/pilah-be/blob/3b69835a72206158fa3664ee461f2e95172f756f/tests/regression/identity/test_oauth.py#L174-L198)) |
| Read the token from the real app | Not possible from another site | The tokens are in encrypted storage that belongs to our app (Android) or our origin (web). The browser's same-origin policy stops another site from reading them, and the app never logs them |
| Get the user's browser to send a request with their session (CSRF) | No effect | The API uses a Bearer header, not cookies. The browser doesn't attach it by itself, so a fake page has nothing to ride on |
| Log in as a real user of bank A, then ask for bank B's data | **404** | UUID ids can't be guessed. Even with a correct id, every query is limited to the caller's own bank sampah ([test](https://github.com/bank-sampah-PILAH/pilah-be/blob/3b69835a72206158fa3664ee461f2e95172f756f/apps/ledger/test_setoran_void.py#L86-L101)) |
| Log in as a Nasabah and call a Pengurus endpoint | **403** | Role permission classes such as `IsActivePengelola` |

**So where do the UUID and the token fit?** The **token** proves who is calling and in which role. Only our server can make one, and only after Google has confirmed the user. The **UUID** makes a record's address impossible to guess. The **bank scoping** makes even a known address useless to anyone outside that bank.

**What a fake frontend *can* still do** is phishing: copy our look and trick a user into typing a password. That is why regular users sign in with Google, where the password is typed only on Google's own page. Password login is kept only for seeded review and demo accounts, and it is rate limited.

## 7. Known limits

These are written down so they can be fixed, not hidden:

| Limit | Effect | Fix |
|---|---|---|
| The access token lives for 24 h, and logout blacklists only the refresh token | A stolen access token works until it expires | Shorter access lifetime, or check a token version on each request |

## 8. Mapping to the rubric

| Level | Criterion | Evidence |
|---|---|---|
| **1** | Knows OWASP, names at least 3 items | [OWASP Top 10](#3-owasp-top-10): all 10 named, each with where PILAH guards it, and named in my commit messages |
| 2 (beyond the claim) | Authentication on the backend and frontend | [Section 4](#4-authentication-sign-in-with-google): Google ID token checked on the server, our own JWT, rate-limited password login, blacklist on logout; Google sign-in and encrypted token storage in the app |
| 2 (beyond the claim) | Authorization on the backend and frontend | [Section 5](#5-authorization-on-the-backend-and-the-app): closed by default, role permission classes, bank-scoped queries, UUID ids; a role table for every route in the app. Applied in my own PRs (#137, #145, #185, #202, #203; app #174, #193, #276) |
| 2 (beyond the claim) | Identifies possible security holes in the application | [Section 6](#6-can-a-fake-frontend-use-our-backend) and [section 7](#7-known-limits) |

Beyond the claim: the OWASP ZAP and Metasploit scans of PILAH are in [Security scans](../security/index.md).
