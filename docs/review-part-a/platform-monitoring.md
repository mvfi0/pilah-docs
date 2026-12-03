# Platform Monitoring

!!! success "Competency level: 1"
    - **PostHog is PILAH's main monitoring tool for the app.** It shows what Pengurus do (events, screens, session replays, heatmaps) and the errors they hit, on both Android and web, and only after they consent. [Section 2](#2-posthog-our-main-monitoring-tool) explains what it is, why we picked it, and what the app sends to it.
    - **The server side uses each platform's built-in monitoring.** PILAH runs on Google Cloud (production backend and web), Fly.io (staging backend), Firebase (web hosting and push) and Google Play (the Android app). [Section 4](#4-built-in-monitoring-per-platform) lists what each one shows without any setup.
    - **The two are linked by one request id.** Every error PostHog receives carries the id of the request that failed, and the backend writes the same id on each of its log lines, so a user's error can be found in the server log.
    - **A finding:** on production, Cloud Run's own front end answers `/healthz`, so the endpoint can't be checked from outside there.

Contents:

1. [What the rubric asks](#1-what-the-rubric-asks)
2. [PostHog: our main monitoring tool](#2-posthog-our-main-monitoring-tool)
3. [Where PILAH runs](#3-where-pilah-runs)
4. [Built-in monitoring per platform](#4-built-in-monitoring-per-platform)
5. [What PILAH sends to it](#5-what-pilah-sends-to-it)
6. [Finding: `/healthz` on Cloud Run](#6-finding-healthz-on-cloud-run)
7. [Mapping to the rubric](#7-mapping-to-the-rubric)

## 1. What the rubric asks

| Level | Criterion |
|---|---|
| **1** | **Knows the built-in monitoring available from the development platform, such as Firebase monitoring or server monitoring from GCP / DigitalOcean / AWS** |
| 2 | Understands how to set up standard error monitoring (e.g. Sentry), log monitoring, user activity monitoring (e.g. Google Analytics) and platform performance monitoring (e.g. New Relic), and has applied it so that data is coming in |
| 3 | Customizes the setup to the project's needs or to a component, e.g. monitoring calls to a specific function. The monitored data matches each individual's work |
| 4 | Advanced use of the tools set up, such as customization and alerting suited to the project's needs, with real benefit |

## 2. PostHog: our main monitoring tool

### What PostHog is

[PostHog](https://posthog.com) is an open-source **product analytics platform**. One SDK and one dashboard cover several kinds of monitoring that would otherwise need several tools:

| PostHog feature | What it answers | The usual separate tool |
|---|---|---|
| **Product analytics** (events, funnels, trends) | What do users do, how often, and where do they drop out? | Google Analytics |
| **Error tracking** | Which errors happen, on which screen and version, and how often? | Sentry, Firebase Crashlytics |
| **Session replay** | What exactly did the user see and tap before getting stuck? | Hotjar, LogRocket |
| **Heatmaps** | Where on a page do users click and scroll? | Hotjar |
| Feature flags, experiments, surveys | Turning features on for some users, A/B tests, in-app questions | LaunchDarkly, Optimizely (PILAH doesn't use these) |

PILAH uses **PostHog Cloud** (US region, `us.i.posthog.com`). Staging and production share one PostHog project, and every event carries an `environment` property (`staging` or `production`) so they can be told apart.

### Why we use it

| Reason | Why it matters for PILAH |
|---|---|
| **One tool for errors *and* user activity** | An error report shows the steps leading to it. The team watches one dashboard instead of three |
| **Works on Flutter web and Android** | PILAH's dashboard is a Flutter **web** app as well as an Android app. Firebase Crashlytics has no web support, which is why `firebase_crashlytics` is in `pubspec.yaml` but never called: errors go to PostHog on both platforms |
| **Session replay and heatmaps** | Bank sampah staff are not tech-savvy. A replay shows where a Pengurus hesitates in the setoran form, which no error log can |
| **Control over what leaves the app** | Recording starts only after consent, and the SDK's automatic collection can be switched off, so only what the app names is sent (see below) |
| **Free tier and open source** | Enough for a student project at no cost, and it could be self-hosted later |

### How PILAH uses it

The integration was built by Pascal Hafidz Fajri, starting with [pilah-mobile #198](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/198) ([`0578872`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/0578872e98e1653f8d12f11ef324eb1623018776)) on 5 Nov; the full list of commits is [below](#where-it-came-from-the-integration-commits) ([`lib/core/analytics/`](https://github.com/bank-sampah-PILAH/pilah-mobile/tree/8de4e4f513fe7f2fa0b181dbfd61e0d8ec55002a/lib/core/analytics), [`lib/core/errors/`](https://github.com/bank-sampah-PILAH/pilah-mobile/tree/8de4e4f513fe7f2fa0b181dbfd61e0d8ec55002a/lib/core/errors)).

**1. Nothing is sent before consent.** A **Pengurus** is asked once, the first time it applies, with an "Analitik penggunaan" switch in the profile to change their mind. Nasabah are not recorded. Before consent the PostHog SDK isn't even set up (on web, its script isn't loaded). Withdrawing consent stops it. When the Pengurus signs out or another account signs in, recording stops and `reset()` is called, so the next user on the device isn't linked to the previous one.

**2. Events: what a Pengurus did, not who they are.** Each feature has its own event file (`lib/features/*/analytics/`). For example:

| Feature | Events |
|---|---|
| Recording a setoran | `setoran_dimulai`, `setoran_nasabah_dipilih`, `setoran_item_diisi`, `setoran_simpan_ditekan`, `validasi_gagal`, `setoran_disimpan`, `setoran_dibatalkan` |
| Prices and schedule | `harga_form_dibuka`, `harga_disimpan`, `jadwal_dibuat`, `jadwal_status_diubah` |
| History and dashboard | `riwayat_filter_diubah`, `riwayat_diekspor`, `dashboard_dimuat`, `dashboard_periode_diubah` |
| Search | `pencarian_dimulai`, `pencarian_dipilih`, `pencarian_ditinggalkan` |

Their properties are counts, durations and steps, such as `jumlah_item`, `durasi_detik` and `langkah_terakhir`. `AnalyticsProps` lists every property name an event may carry and refuses any other, and it rejects values that look like personal data, such as an email address or a phone number. A user is identified only by the id the backend gave them, never by name, email or phone.

**3. Screens and drop-offs.** The screen tracker reports each screen by its **route pattern** (`nasabah/:id`, not the real id) and how long the previous screen stayed open. `FormAbandonment` reports a form that was opened but never saved, once, together with the last step reached. That shows where a Pengurus gives up.

**4. Errors, with the request that failed.** Every uncaught error, whether in the Flutter framework, the platform dispatcher or the app's zone, goes through one `ErrorReporter` to PostHog's error tracking. Each report is sent with:

- the screen, the flow, and the app version;
- for a network error, the **request id**, the status code and the endpoint.

The error message is replaced by the error's type name, because a message can contain what the user typed. On web, the deploy uploads source maps to PostHog, so stack traces show the real file and function instead of minified code.

**5. Session replay, with everything personal masked.** On Android and web, every text and image is masked in the replay, so PostHog sees the layout and the taps, never a name, a balance or a photo. Charts are hidden as well. Only the app's fixed wording (field captions, page titles, button labels) is shown. Heatmaps are on for the web dashboard.

### Where it came from: the integration commits

All by Pascal Hafidz Fajri. The squash-merged PRs show the date of their commit; #279 and #298 were merged on 28 Nov and 2 Dec.

| Date | PR | Commit | What it added |
|---|---|---|---|
| 5 Nov | [#198](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/198) (PIL-415) | [`0578872`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/0578872e98e1653f8d12f11ef324eb1623018776) | **The PostHog client and its configuration.** `ENABLE_ANALYTICS`, `POSTHOG_API_KEY`, `POSTHOG_HOST`, `POSTHOG_ENVIRONMENT`; a no-op client when analytics is off; the web client that loads PostHog's library only on `start` |
| 5 Nov | [#201](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/201) (PIL-454) | [`5243095`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/5243095c1eaf5a75cc1d4eb8536a2cd7c0870b6b) | Ask for consent before analytics starts |
| 5 Nov | [#206](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/206) (PIL-457) | [`e0989f9`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/e0989f9d5e628002c8b940eb3d6b6fec535c1aa9) | Usage events and screen views; the `AnalyticsProps` property allowlist |
| 5 Nov | [#208](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/208) (PIL-455) | [`f31a531`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/f31a53141583cb97eb59b60a2ef9f0fcb101bc03) | Identify the user by their backend id (never a name, email or phone), and record the screen-size class of the window they use |
| 5 Nov | [#219](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/219) (PIL-460) | [`02019d7`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/02019d754654b4d153947fb0c03a8df2ce688f78) | The setoran events (create and edit) |
| 5 Nov | [#220](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/220) (PIL-459) | [`08524b6`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/08524b62753e8e56fd7879e743b01d68b45730eb) | The jadwal events, and `FormAbandonment` |
| 5 Nov | [#227](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/227) (PIL-416) | [`95b7410`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/95b7410bf6aab37d21248fe71ba2d12fc2b1e530) | **`posthog_flutter`**: the native client for the Android and iOS apps |
| 5 Nov | [#228](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/228) (PIL-473) | [`c16efaf`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/c16efafc19fa11f214d02fdd04e668d2f853cc57) | Session replay on mobile and web, with every text and image masked |
| 19 Nov | pilah-be, pushed to `staging` | [`82b5a00`](https://github.com/bank-sampah-PILAH/pilah-be/commit/82b5a00993f0c389d45190e425fb6df4a0ddf478) test, [`2e70721`](https://github.com/bank-sampah-PILAH/pilah-be/commit/2e707219cd0747a03af807b9c13e6ace9c48af24) code | **Backend:** every request gets an id, which is returned in `X-Request-Id` and written on each log line |
| 24 Nov | [#279](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/279) (PIL-235) | [`3a25332`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/3a253328f7553ceb9ad4405b908ca651b96fdfb8), [`a01ffd3`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/a01ffd3a29cdd856e8ba42ee5d79eb2f40edf438), [`94edd9c`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/94edd9c126a2dc6a3cb307f926fc607eb1e6adef) | **Error tracking:** the `ErrorReporter` that follows consent; the app sends `X-Request-Id` and reports it with server errors; web source maps and Android debug symbols uploaded to PostHog on deploy |
| 25 Nov | [#298](https://github.com/bank-sampah-PILAH/pilah-mobile/pull/298) | [`22c755d`](https://github.com/bank-sampah-PILAH/pilah-mobile/commit/22c755d9aff0e66cb93019b78fc6bea98c2139bf) | Heatmaps on the web, given the app's scroll position |

### How PostHog and the server logs connect

```mermaid
sequenceDiagram
    participant A as PILAH app (Pengurus)
    participant B as Backend (Cloud Run / Fly.io)
    participant L as Cloud Logging / fly logs
    participant P as PostHog
    A->>B: request with X-Request-Id: 7f3c…
    B->>L: every log line of that request: [7f3c…]
    B-->>A: 500
    A->>P: $exception (screen, flow, version, request id 7f3c…, status 500)
    Note over P,L: the team takes 7f3c… from PostHog and searches the server logs for it
```

PostHog shows *what the user saw*, and the platform logs show *what the server did*. The request id joins the two.

## 3. Where PILAH runs

| Part | Platform | Set up in |
|---|---|---|
| Backend, production | **Google Cloud Run** (Django in a container, gunicorn), **Cloud SQL** (PostgreSQL), **Cloud Storage** (uploaded files), **Artifact Registry** (images, scanned with Trivy before deploy) | [`deploy-cloud-run.yml`](https://github.com/bank-sampah-PILAH/pilah-be/blob/3b69835a72206158fa3664ee461f2e95172f756f/.github/workflows/deploy-cloud-run.yml) |
| Backend, staging | **Fly.io**, app `pilah-be-staging`, region `sin` (Singapore) | [`fly.toml`](https://github.com/bank-sampah-PILAH/pilah-be/blob/3b69835a72206158fa3664ee461f2e95172f756f/fly.toml) |
| Web dashboard | **Firebase Hosting**, forwarding every path to the Cloud Run service `pilah-web` (`asia-southeast2`, Jakarta) | [`firebase.json`](https://github.com/bank-sampah-PILAH/pilah-mobile/blob/8de4e4f513fe7f2fa0b181dbfd61e0d8ec55002a/firebase.json), `deploy-web.yml` |
| Android app | **Google Play** (signed AAB uploaded to a Play track) | [`cd-production.yml`](https://github.com/bank-sampah-PILAH/pilah-mobile/blob/8de4e4f513fe7f2fa0b181dbfd61e0d8ec55002a/.github/workflows/cd-production.yml) |
| Push notifications | **Firebase Cloud Messaging** | `firebase_messaging` in the app, `apps/notification` in the backend |
| Build and deploy | **GitHub Actions** | `.github/workflows/` in both repos |

## 4. Built-in monitoring per platform

### Google Cloud (production backend and web)

| Tool (Google Cloud console) | What it shows without any setup | Useful for PILAH |
|---|---|---|
| **Cloud Run → Metrics** | Request count by response code (2xx/4xx/5xx), request latency (p50, p95, p99), number of container instances, CPU and memory use, billable time, startup latency | Is the API slow or failing? Did a deploy raise the 5xx rate? Are cold starts slowing the first request? |
| **Cloud Run → Logs** (Cloud Logging) | Everything the container writes to stdout and stderr, plus a request log per call: method, path, status, latency, size | Find the server-side reason for an error a user saw |
| **Cloud Run → Revisions** | Every deployed revision and its traffic share | Which deploy was live when a problem started |
| **Error Reporting** | Groups exceptions with stack traces found in the logs, counts them, and marks new ones | A new crash after a deploy shows up as a new group |
| **Cloud Monitoring** | Dashboards over all of the above, **alerting policies** (e.g. 5xx rate over a threshold) and **uptime checks** (a probe from several regions) | Being told about a problem, rather than finding it by chance |
| **Cloud SQL → Overview, Query Insights** | Database CPU, memory, storage, connections; slowest queries and their load | Whether slowness is in Django or in the database |
| **Cloud Storage → Observability** | Requests, bandwidth, storage used per bucket | Growth of uploaded photos and documents |

### Fly.io (staging backend)

| Tool | What it shows |
|---|---|
| **Health checks** (`fly status`, `fly checks list`, the dashboard) | Pass or fail for each check that `fly.toml` defines, per machine |
| **Live logs** (`fly logs`, Monitoring tab) | The app's stdout and stderr, as they happen |
| **Metrics** (Grafana at `fly-metrics.net`, built on Prometheus) | Requests, response times and status codes from Fly's proxy, plus each machine's CPU, memory and network |

### Firebase (web hosting and push)

| Tool (Firebase console) | What it shows |
|---|---|
| **Hosting → Usage** | Storage and bandwidth per day, and the release history |
| **Cloud Messaging → Reports** | Messages sent, received and opened |
| **Crashlytics, Performance Monitoring, Google Analytics for Firebase** | Crash reports, app start time and network timings, and usage events, once the SDKs are in the app. `firebase_crashlytics` is a dependency, but it is never called: errors go to PostHog instead, because Crashlytics has no web support ([section 2](#2-posthog-our-main-monitoring-tool)) |

### Google Play (Android app)

| Tool (Play Console) | What it shows |
|---|---|
| **Android vitals** | Crash rate and ANR (App Not Responding) rate per version and device, against Play's bad-behaviour thresholds; slow starts; battery use |
| **Statistics, Ratings and reviews** | Installs and uninstalls, active devices, ratings and reviews per version |
| **Pre-launch report** | Crashes and accessibility problems found when Google runs each new build on real devices |

### GitHub Actions

Each workflow run shows which build was deployed and whether it passed. After a staging deploy, CI calls `/healthz` up to 12 times, 10 s apart, and fails the job if it never gets a 200 ([`ci.yml`](https://github.com/bank-sampah-PILAH/pilah-be/blob/3b69835a72206158fa3664ee461f2e95172f756f/.github/workflows/ci.yml#L256-L265)).

## 5. What PILAH sends to it

The built-in tools only show what the app gives them. PILAH gives them three things:

**1. Logs on stdout, with a request id on every line.** Cloud Run and Fly both collect stdout as they find it, so the backend logs there ([`LOGGING` in `settings.py`](https://github.com/bank-sampah-PILAH/pilah-be/blob/3b69835a72206158fa3664ee461f2e95172f756f/config/settings.py)):

```python title="config/settings.py"
"formatters": {
    "dengan_id": {
        "format": "%(asctime)s %(levelname)s %(name)s [%(request_id)s] %(message)s",
    },
},
"root": {"handlers": ["console"], "level": "WARNING"},
"loggers": {"pilah.security.role_switch": {"level": "INFO", ...}},
```

The app sends a random `X-Request-Id` with every call, and the backend writes it on every log line of that request ([`request_id.py`](https://github.com/bank-sampah-PILAH/pilah-be/blob/3b69835a72206158fa3664ee461f2e95172f756f/shared_kernel/request_id.py)). When a user reports an error, its id can be pasted into Cloud Logging's search to find the server side of it. An id that looks malformed is replaced, so it can't be used to forge log lines.

**2. A health check that touches the database.** `/healthz` runs `SELECT 1` and answers `200 {"status": "ok"}`, or `503 {"status": "degraded"}` when the app is up but its database is not ([`health.py`](https://github.com/bank-sampah-PILAH/pilah-be/blob/3b69835a72206158fa3664ee461f2e95172f756f/shared_kernel/health.py)).

**3. Fly polls it every 30 s on staging:**

```toml title="fly.toml"
  [[http_service.checks]]
    grace_period = "60s"
    interval = "30s"
    path = "/healthz"
```

Checked on staging on 3 Dec 2026, sending my own request id:

```console
$ curl -s -D - https://pilah-be-staging.fly.dev/healthz -H "X-Request-Id: ir-part-a-healthz-check"
HTTP/1.1 200 OK
server: Fly/9bb2ac9a88 (2026-11-23)
x-request-id: ir-part-a-healthz-check
via: 1.1 fly.io
fly-request-id: 01M8XCM08P8DW5HB2AF4ZJH6KD-sin
{"status": "ok", "database": true}
```

The database is reachable, the request id comes back, and Fly's proxy adds its own id (`…-sin`), which matches the line in Fly's logs.

**PostHog fills in what the platforms can't see:** the app side. [Section 2](#2-posthog-our-main-monitoring-tool) covers it.

## 6. Finding: `/healthz` on Cloud Run

The same call on production gets **Google's own 404 page**, not Django's JSON. Any other path does reach Django:

```console
$ curl -s -o /dev/null -w "%{http_code}" https://pilah-be-hi6b7cbwta-et.a.run.app/healthz
404        # an HTML page "Error 404 (Not Found)!!1" from Google's front end
$ curl -s -o /dev/null -w "%{http_code}" https://pilah-be-hi6b7cbwta-et.a.run.app/api/v1/auth/me
401        # Django: the app is up, it wants a token
```

Cloud Run reserves some URL paths that end in `z` for itself, and Google recommends avoiding every such path ([Cloud Run known issues](https://cloud.google.com/run/docs/known-issues)). So on production, `/healthz` can't be checked from outside, and an uptime check pointed at it would always fail. Staging on Fly.io does not have this limit, which is why the CI smoke check passes there.

**Fix:** add the same view under a path that doesn't end in `z` (for example `/health`), and point the production uptime check at that.

## 7. Mapping to the rubric

| Level | Criterion | Evidence |
|---|---|---|
| **1** | Knows the built-in monitoring of the development platform | [Section 4](#4-built-in-monitoring-per-platform): Cloud Run, Cloud Logging, Error Reporting, Cloud Monitoring, Cloud SQL, Fly.io, Firebase, Play Console and GitHub Actions, each with what it shows. [Section 5](#5-what-pilah-sends-to-it): how PILAH's logs and health check feed them, with a live check of staging. [Section 6](#6-finding-healthz-on-cloud-run): a platform limit found by checking |
| 2 (context, not claimed) | Error and user-activity monitoring set up so that data comes in | [Section 2](#2-posthog-our-main-monitoring-tool): PostHog, set up by Pascal; this page explains what it is, why the team uses it and what it collects |
