-- Common-password corpus used by the OWASP Proactive Controls C7 (Level 1)
-- password check (see app/password_policy.py).
CREATE TABLE IF NOT EXISTS common_passwords (
    password TEXT PRIMARY KEY
);

\copy common_passwords(password) FROM '/docker-entrypoint-initdb.d/100k-most-used-passwords-NCSC.txt'

-- Created-account log (Q4i). No password is ever stored here.
CREATE TABLE IF NOT EXISTS "2402893" (
    id SERIAL PRIMARY KEY,
    username TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
