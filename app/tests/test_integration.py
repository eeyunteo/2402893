import re
import secrets

CSRF_RE = re.compile(r'name="csrf_token" value="([^"]+)"')
COMMON_PASSWORD = "123456789"  # 9 chars: long enough to skip the length check, present in the NCSC list


def get_csrf(client, path):
    response = client.get(path)
    match = CSRF_RE.search(response.get_data(as_text=True))
    assert match, f"csrf token not found on {path}"
    return match.group(1)


def unique_password():
    return "Sw_" + secrets.token_urlsafe(16)  # random, not in the common list, 8-64 chars


def test_home_page_has_login_form(client):
    response = client.get("/")
    body = response.get_data(as_text=True)
    assert response.status_code == 200
    assert 'name="username"' in body
    assert 'name="password"' in body
    assert "Login" in body


def test_signup_page_has_form(client):
    response = client.get("/signup")
    body = response.get_data(as_text=True)
    assert response.status_code == 200
    assert 'name="username"' in body
    assert 'name="password"' in body


def test_signup_with_common_password_stays_home(client, db_conn):
    token = get_csrf(client, "/signup")
    response = client.post(
        "/signup",
        data={"username": "pytest_common", "password": COMMON_PASSWORD, "csrf_token": token},
    )
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")

    with db_conn.cursor() as cur:
        cur.execute('SELECT 1 FROM "2402893" WHERE username = %s', ("pytest_common",))
        assert cur.fetchone() is None


def test_signup_with_short_password_stays_home(client):
    token = get_csrf(client, "/signup")
    response = client.post(
        "/signup",
        data={"username": "pytest_short", "password": "abc1", "csrf_token": token},
    )
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")


def test_signup_with_too_long_password_stays_home(client):
    token = get_csrf(client, "/signup")
    response = client.post(
        "/signup",
        data={"username": "pytest_long", "password": "a" * 65, "csrf_token": token},
    )
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")


def test_signup_with_empty_username_stays_home(client):
    token = get_csrf(client, "/signup")
    response = client.post(
        "/signup",
        data={"username": "  ", "password": unique_password(), "csrf_token": token},
    )
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")


def test_signup_with_valid_password_reaches_welcome(client, db_conn):
    token = get_csrf(client, "/signup")
    password = unique_password()
    response = client.post(
        "/signup",
        data={"username": "pytest_user1", "password": password, "csrf_token": token},
    )
    body = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "pytest_user1" in body
    assert password in body

    with db_conn.cursor() as cur:
        cur.execute('SELECT username FROM "2402893" WHERE username = %s', ("pytest_user1",))
        row = cur.fetchone()
        assert row is not None


def test_login_with_common_password_rejected(client):
    token = get_csrf(client, "/")
    response = client.post(
        "/login",
        data={"username": "pytest_login", "password": COMMON_PASSWORD, "csrf_token": token},
    )
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")


def test_login_with_empty_username_stays_home(client):
    token = get_csrf(client, "/")
    response = client.post(
        "/login",
        data={"username": "", "password": unique_password(), "csrf_token": token},
    )
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")


def test_login_with_valid_password_succeeds(client):
    token = get_csrf(client, "/")
    response = client.post(
        "/login",
        data={"username": "pytest_login_ok", "password": unique_password(), "csrf_token": token},
    )
    body = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "pytest_login_ok" in body


def test_logout_clears_session_and_redirects_home(client):
    response = client.get("/logout")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")


def test_signup_rejected_without_csrf_token(client):
    response = client.post(
        "/signup",
        data={"username": "pytest_nocsrf", "password": unique_password(), "csrf_token": "bogus"},
    )
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")


def test_api_check_password_flags_common_password(client):
    token = get_csrf(client, "/signup")
    response = client.post(
        "/api/check-password",
        json={"password": COMMON_PASSWORD},
        headers={"X-CSRFToken": token},
    )
    assert response.status_code == 200
    assert response.get_json()["valid"] is False


def test_api_check_password_accepts_strong_password(client):
    token = get_csrf(client, "/signup")
    response = client.post(
        "/api/check-password",
        json={"password": unique_password()},
        headers={"X-CSRFToken": token},
    )
    assert response.status_code == 200
    assert response.get_json()["valid"] is True
