-- Common-password corpus used by the OWASP Proactive Controls C7 (Level 1)
-- password check (see app/password_policy.py). Populated by
-- 02-load-passwords.sh (kept separate because \copy's source path differs
-- between the docker-compose init flow and CI, see .github/workflows/ci.yml).
CREATE TABLE IF NOT EXISTS common_passwords (
    password TEXT PRIMARY KEY
);

-- Created-account log (Q4i). No password is ever stored here.
CREATE TABLE IF NOT EXISTS "2402893" (
    id SERIAL PRIMARY KEY,
    username TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
