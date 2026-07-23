import os
import secrets

from flask import Flask, render_template, request, redirect, url_for, session, jsonify

from db import get_connection, log_created_user
from password_policy import validate_password

app = Flask(__name__)
app.secret_key = os.environ["FLASK_SECRET_KEY"]

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    # Disabled only for the GitHub Actions "UI testing over http" job via env var.
    SESSION_COOKIE_SECURE=os.environ.get("SESSION_COOKIE_SECURE", "true").lower() == "true",
)


def get_csrf_token():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_urlsafe(32)
    return session["csrf_token"]


def csrf_valid(submitted_token):
    expected = session.get("csrf_token")
    return bool(expected) and bool(submitted_token) and secrets.compare_digest(expected, submitted_token)


@app.route("/")
def home():
    error = session.pop("error", None)
    return render_template("home.html", csrf_token=get_csrf_token(), error=error)


@app.route("/signup")
def signup_form():
    error = session.pop("error", None)
    return render_template("signup.html", csrf_token=get_csrf_token(), error=error)


@app.route("/signup", methods=["POST"])
def signup_submit():
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")

    if not csrf_valid(request.form.get("csrf_token")) or not username:
        session["error"] = "Invalid submission. Please try again."
        return redirect(url_for("home"))

    conn = get_connection()
    try:
        ok, message = validate_password(password, conn)
        if not ok:
            session["error"] = message
            return redirect(url_for("home"))

        log_created_user(username, conn)
    finally:
        conn.close()

    return render_template("welcome.html", username=username, password=password)


@app.route("/login", methods=["POST"])
def login_submit():
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")

    if not csrf_valid(request.form.get("csrf_token")) or not username:
        session["error"] = "Invalid submission. Please try again."
        return redirect(url_for("home"))

    conn = get_connection()
    try:
        ok, message = validate_password(password, conn)
    finally:
        conn.close()

    if not ok:
        session["error"] = message
        return redirect(url_for("home"))

    return render_template("welcome.html", username=username, password=None)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/api/check-password", methods=["POST"])
def api_check_password():
    data = request.get_json(silent=True) or {}
    password = data.get("password", "")

    conn = get_connection()
    try:
        ok, message = validate_password(password, conn)
    finally:
        conn.close()

    return jsonify({"valid": ok, "message": message})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
