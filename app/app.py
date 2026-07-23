import os

from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from flask_wtf import CSRFProtect
from flask_wtf.csrf import CSRFError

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

csrf = CSRFProtect(app)


@app.errorhandler(CSRFError)
def handle_csrf_error(_error):
    session["error"] = "Invalid submission. Please try again."
    return redirect(url_for("home"))


@app.route("/", methods=["GET"])
def home():
    error = session.pop("error", None)
    return render_template("home.html", error=error)


@app.route("/signup", methods=["GET"])
def signup_form():
    error = session.pop("error", None)
    return render_template("signup.html", error=error)


@app.route("/signup", methods=["POST"])
def signup_submit():
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")

    if not username:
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

    if not username:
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


@app.route("/logout", methods=["GET"])
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/api/check-password", methods=["POST"])
@csrf.exempt  # read-only lookup, no state change: nothing for CSRF to protect
def api_check_password():
    data = request.get_json(silent=True) or {}
    password = data.get("password", "")

    conn = get_connection()
    try:
        ok, message = validate_password(password, conn)
    finally:
        conn.close()

    return jsonify({"valid": ok, "message": message})
