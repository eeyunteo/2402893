"""
UI tests driven over plain HTTP (per Q5), against a running instance of the
app started by the ui-tests-http job in .github/workflows/ci.yml.
"""

import os

from playwright.sync_api import sync_playwright

BASE_URL = os.environ.get("APP_BASE_URL", "http://localhost:5000")


def run():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()

        # Home page shows the login form.
        page.goto(BASE_URL + "/")
        assert page.locator('input[name="username"]').count() == 1
        assert page.locator('input[name="password"]').count() == 1
        assert page.locator('button[type="submit"]').count() == 1

        # Signing up with a common password stays on the home page with an error.
        # "123456789" is 9 chars (clears the length check) and is in the NCSC list.
        page.goto(BASE_URL + "/signup")
        page.fill('input[name="username"]', "ui_test_common")
        page.fill('input[name="password"]', "123456789")
        page.click('button[type="submit"]')
        page.wait_for_url(BASE_URL + "/")
        assert "too common" in page.content().lower()

        # Signing up with a strong, unique password reaches the welcome page.
        page.goto(BASE_URL + "/signup")
        page.fill('input[name="username"]', "ui_test_valid_user")
        page.fill('input[name="password"]', "Sw_ci_unique_pw_2402893")
        page.click('button[type="submit"]')
        assert "ui_test_valid_user" in page.content()

        # Logout returns to the home page with the login form again.
        page.click('button:has-text("Logout")')
        page.wait_for_url(BASE_URL + "/")
        assert page.locator('input[name="username"]').count() == 1

        browser.close()
        print("UI tests passed.")


if __name__ == "__main__":
    run()
