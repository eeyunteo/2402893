# 2402893 Coursework

A Dockerized stack demonstrating OWASP Top 10 Proactive Controls (2024) C7 -
Secure Digital Identities (Level 1, Passwords), with a local git server,
GitHub Actions CI, and local SonarQube scanning.

## What's here

| Service | URL | Credentials |
|---|---|---|
| Web app (via nginx, self-signed TLS) | https://127.0.0.1/ | n/a (public login/signup) |
| Gitea (local git server) | http://127.0.0.1:3001/ | `admin` / `2402893@SIT.singaporetech.edu.sg` |
| SonarQube | http://127.0.0.1:9000/ | `admin` / `2402893@SIT.singaporetech.edu.sg` |
| Postgres (app DB) | internal only, not published to host | see `.env` |

All credentials are also in `.env` at the repo root (intentionally committed
for local grading reproducibility — this is a closed local sandbox, not a
deployed service).

**Note on the Q1 admin/password instruction:** plain nginx has no login
concept, and putting HTTP Basic Auth in front of it would block the login
form the app is meant to serve (and break the automated UI tests in Q5). I
applied that admin/password pair to the two services that actually have an
admin account instead: **Gitea** (Q3) and **SonarQube** (Q7, which repeats
the same instruction explicitly).

## Quick start

This is genuinely a one-command setup — unzip/copy this folder anywhere with
Docker installed and run:

```bash
sudo docker-compose up -d      # or: docker compose up -d
```

That single command brings up the app/db/nginx stack **and** bootstraps
everything else automatically via a handful of one-shot init services (they
run once, do their job, then exit — `docker compose ps -a` will show them as
`Exited (0)`, that's expected, not a failure):

- `gitea-admin-init` — creates the Gitea admin account (Q3)
- `gitea-push` — creates the `2402893-webapp` repo in Gitea and pushes this
  project's actual commit history into it (Q5l)
- `sonar-init` — sets the required SonarQube admin password and mints a
  scanner token (Q7; Community Edition has no env var for this, so it goes
  through the Web API)
- `test-coverage` — runs the pytest suite with coverage
- `sonar-scan` — runs the SonarQube scan once the above two are done (Q8/Q9)

The self-signed TLS cert (`nginx/certs/`) is already generated and committed
— nothing to run for that. (`scripts/gen-cert.sh` still exists if you ever
need to regenerate it.)

First boot takes a few minutes (pulling images, SonarQube warming up, the
99,840-row password list loading into Postgres). Everything is idempotent:
running `docker compose up -d` again on an already-bootstrapped stack is a
no-op for the init services — they only re-run against a fresh/empty volume
(e.g. after `docker compose down -v`).

Visit **https://127.0.0.1/** — your browser will warn about the
self-signed certificate ("Your connection is not private" / NET::ERR_CERT_AUTHORITY_INVALID).
This is expected for a self-signed cert; click "Advanced" → "Proceed" once.

The standalone scripts (`scripts/setup-gitea.sh`, `scripts/setup-sonar.sh`,
`scripts/run-sonar-scan.sh`) still work too and are handy for re-running a
scan on demand after making further code changes, without tearing down the
whole stack.

## App behaviour (Q4)

- `/` — login form (username + password)
- `/signup` — account creation form
- Password rule (OWASP C7, Level 1): 8–64 characters, no forced
  upper/lower/digit/symbol mix, rejected if it exactly matches an entry in
  the NCSC 100k common-password list (loaded into Postgres on first boot —
  `db/init/100k-most-used-passwords-NCSC.txt`, ~99,840 entries)
- Enforced identically on the frontend (`app/static/js/password-check.js`,
  UX only) and the backend (`app/password_policy.py`, authoritative —
  the frontend can always be bypassed, so every request is re-checked
  server-side)
- Failed signup → redirected back to `/` with an error, nothing written to
  the DB
- Successful signup → `INSERT INTO "2402893" (username, created_at)` (no
  password ever stored) → welcome page showing the username/password just
  submitted + a logout button, per the spec
- **Login limitation, by design:** since no password is ever persisted (per
  spec item i), there's nothing to authenticate a returning user against.
  `/login` reuses the same password-policy check for consistency but isn't
  a real authentication system — there was no requirement for one, and MFA
  was explicitly out of scope (item d).

## SonarQube scan result (Q8/Q9)

Final scan (`http://127.0.0.1:9000/dashboard?id=2402893-webapp`): **0 bugs,
0 vulnerabilities, 0 security hotspots, 0 code smells, 0 duplications**,
100% test coverage on the app code. Issues found and fixed along the way:

- Dockerfile ran as root → added a dedicated non-root `appuser`
- Dockerfile did a recursive `COPY . .` → replaced with explicit file/dir copies
- Flask app had no CSRF protection configured → switched to `Flask-WTF`'s
  `CSRFProtect` (was a hand-rolled session-token check before)
- Three routes didn't declare explicit HTTP methods → added `methods=["GET"]`
- A dead `app.run(host="0.0.0.0", ...)` dev entrypoint (unused — gunicorn is
  the real entrypoint) → removed
- `password-check.js` used `var` throughout → switched to `let`/`const`
- A duplicated string literal → pulled into a constant
- (Also found and fixed independently: my own integration/UI tests for
  "common password rejected" were using a 6-character password, so they were
  actually only exercising the length check, not the common-password lookup
  — fixed to use a 9-character password that's genuinely in the NCSC list.)

The Quality Gate still reports `ERROR` on one condition:
`new_coverage < 80%`. That's SonarQube's default "Sonar way" gate condition
on newly-changed lines, not something Q9 asked about — Q9 only asks for
bugs/vulnerabilities/hotspots to be clean, which they are.

## Manual steps you still need to do

1. **Push to your actual GitHub account** (per your choice — this session has
   no GitHub credentials). From the repo root:
   ```bash
   git remote add github https://github.com/<your-username>/<repo-name>.git
   git push -u github main
   ```
   Windows Git Credential Manager will pop up a browser window for you to
   log in — that's expected.
2. **Confirm the Actions run went green.** Open the "Actions" tab on your
   GitHub repo after pushing. There are 4 jobs: `integration-tests`,
   `dependency-check`, `eslint-security`, `ui-tests-http`.
3. **Click through the self-signed cert warning** the first time you visit
   https://127.0.0.1/ in a browser.
4. If `docker compose up` ever fails on the SonarQube container with an
   Elasticsearch bootstrap-check error (uncommon — `SONAR_ES_BOOTSTRAP_CHECKS_DISABLE=true`
   is already set to avoid this), run in an elevated PowerShell:
   ```
   wsl -d docker-desktop sysctl -w vm.max_map_count=524288
   ```

## Repo layout

See `docker-compose.yml` for the 5 services (nginx, app, db, gitea,
sonarqube) and `scripts/` for the one-off setup scripts referenced above.
`.github/workflows/ci.yml` has the GitHub Actions pipeline (Q5/Q6).
