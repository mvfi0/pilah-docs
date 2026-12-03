# Platform Monitoring

!!! success "Competency level: 1"
    - PILAH runs on four platforms: **Google Cloud** (production backend and web), **Fly.io** (staging backend), **Firebase** (web hosting and push notifications) and **Google Play** (the Android app).
    - This page lists the monitoring each platform gives **without any extra setup**: what it shows and where to find it.
    - It also shows what PILAH already sends to that monitoring, so the data is useful:
        - logs on stdout, each line carrying a request id;
        - a `/healthz` endpoint that checks the database;
        - a health check that runs every 30 s on staging.
    - **A finding:** on production, Cloud Run's own front end answers `/healthz`, so the endpoint can't be checked from outside there.

Contents:

1. [What the rubric asks](#1-what-the-rubric-asks)
2. [Where PILAH runs](#2-where-pilah-runs)
3. [Built-in monitoring per platform](#3-built-in-monitoring-per-platform)
4. [What PILAH sends to it](#4-what-pilah-sends-to-it)
5. [Finding: `/healthz` on Cloud Run](#5-finding-healthz-on-cloud-run)
6. [Mapping to the rubric](#6-mapping-to-the-rubric)

## 1. What the rubric asks

| Level | Criterion |
|---|---|
| **1** | **Knows the built-in monitoring available from the development platform, such as Firebase monitoring or server monitoring from GCP / DigitalOcean / AWS** |
| 2 | Understands how to set up standard error monitoring (e.g. Sentry), log monitoring, user activity monitoring (e.g. Google Analytics) and platform performance monitoring (e.g. New Relic), and has applied it so that data is coming in |
| 3 | Customizes the setup to the project's needs or to a component, e.g. monitoring calls to a specific function. The monitored data matches each individual's work |
| 4 | Advanced use of the tools set up, such as customization and alerting suited to the project's needs, with real benefit |

## 2. Where PILAH runs

| Part | Platform | Set up in |
|---|---|---|
| Backend, production | **Google Cloud Run** (Django in a container, gunicorn), **Cloud SQL** (PostgreSQL), **Cloud Storage** (uploaded files), **Artifact Registry** (images, scanned with Trivy before deploy) | [`deploy-cloud-run.yml`](https://github.com/bank-sampah-PILAH/pilah-be/blob/3b69835a72206158fa3664ee461f2e95172f756f/.github/workflows/deploy-cloud-run.yml) |
| Backend, staging | **Fly.io**, app `pilah-be-staging`, region `sin` (Singapore) | [`fly.toml`](https://github.com/bank-sampah-PILAH/pilah-be/blob/3b69835a72206158fa3664ee461f2e95172f756f/fly.toml) |
| Web dashboard | **Firebase Hosting**, forwarding every path to the Cloud Run service `pilah-web` (`asia-southeast2`, Jakarta) | [`firebase.json`](https://github.com/bank-sampah-PILAH/pilah-mobile/blob/8de4e4f513fe7f2fa0b181dbfd61e0d8ec55002a/firebase.json), `deploy-web.yml` |
| Android app | **Google Play** (signed AAB uploaded to a Play track) | [`cd-production.yml`](https://github.com/bank-sampah-PILAH/pilah-mobile/blob/8de4e4f513fe7f2fa0b181dbfd61e0d8ec55002a/.github/workflows/cd-production.yml) |
| Push notifications | **Firebase Cloud Messaging** | `firebase_messaging` in the app, `apps/notification` in the backend |
| Build and deploy | **GitHub Actions** | `.github/workflows/` in both repos |

## 3. Built-in monitoring per platform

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
| **Crashlytics, Performance Monitoring, Google Analytics for Firebase** | Crash reports, app start time and network timings, and usage events, once the SDKs are in the app. `firebase_crashlytics` is a dependency, but the app sends crashes to PostHog instead (below) |

### Google Play (Android app)

| Tool (Play Console) | What it shows |
|---|---|
| **Android vitals** | Crash rate and ANR (App Not Responding) rate per version and device, against Play's bad-behaviour thresholds; slow starts; battery use |
| **Statistics, Ratings and reviews** | Installs and uninstalls, active devices, ratings and reviews per version |
| **Pre-launch report** | Crashes and accessibility problems found when Google runs each new build on real devices |

### GitHub Actions

Each workflow run shows which build was deployed and whether it passed. After a staging deploy, CI calls `/healthz` up to 12 times, 10 s apart, and fails the job if it never gets a 200 ([`ci.yml`](https://github.com/bank-sampah-PILAH/pilah-be/blob/3b69835a72206158fa3664ee461f2e95172f756f/.github/workflows/ci.yml#L256-L265)).

## 4. What PILAH sends to it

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

**Beyond the built-in tools.** The app also reports errors and usage to **PostHog**, through a single `ErrorReporter` and only after the user gives consent. That is level 2 work (error and user-activity monitoring that someone sets up), and the team built it; it is not part of this claim.

## 5. Finding: `/healthz` on Cloud Run

The same call on production gets **Google's own 404 page**, not Django's JSON. Any other path does reach Django:

```console
$ curl -s -o /dev/null -w "%{http_code}" https://pilah-be-hi6b7cbwta-et.a.run.app/healthz
404        # an HTML page "Error 404 (Not Found)!!1" from Google's front end
$ curl -s -o /dev/null -w "%{http_code}" https://pilah-be-hi6b7cbwta-et.a.run.app/api/v1/auth/me
401        # Django: the app is up, it wants a token
```

Cloud Run reserves some URL paths that end in `z` for itself, and Google recommends avoiding every such path ([Cloud Run known issues](https://cloud.google.com/run/docs/known-issues)). So on production, `/healthz` can't be checked from outside, and an uptime check pointed at it would always fail. Staging on Fly.io does not have this limit, which is why the CI smoke check passes there.

**Fix:** add the same view under a path that doesn't end in `z` (for example `/health`), and point the production uptime check at that.

## 6. Mapping to the rubric

| Level | Criterion | Evidence |
|---|---|---|
| **1** | Knows the built-in monitoring of the development platform | [Section 3](#3-built-in-monitoring-per-platform): Cloud Run, Cloud Logging, Error Reporting, Cloud Monitoring, Cloud SQL, Fly.io, Firebase, Play Console and GitHub Actions, each with what it shows. [Section 4](#4-what-pilah-sends-to-it): how PILAH's logs and health check feed them, with a live check of staging. [Section 5](#5-finding-healthz-on-cloud-run): a platform limit found by checking |
