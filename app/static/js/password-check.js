// Client-side mirror of the OWASP Proactive Controls C7 (Level 1) password
// rules in app/password_policy.py. This is UX-only: the server always
// re-validates on submit, so nothing here is a security boundary.
(function () {
  "use strict";

  const MIN_LENGTH = 8;
  const MAX_LENGTH = 64;
  const DEBOUNCE_MS = 400;

  const form = document.getElementById("signup-form");
  const passwordInput = document.getElementById("password");
  const feedback = document.getElementById("password-feedback");
  let debounceTimer = null;

  if (!form || !passwordInput || !feedback) {
    return;
  }

  function setFeedback(message, ok) {
    feedback.textContent = message;
    feedback.style.color = ok ? "green" : "red";
  }

  function checkLength(password) {
    if (password.length < MIN_LENGTH) {
      return "Password must be at least " + MIN_LENGTH + " characters long.";
    }
    if (password.length > MAX_LENGTH) {
      return "Password must be at most " + MAX_LENGTH + " characters long.";
    }
    return null;
  }

  function checkCommonPassword(password) {
    const csrfInput = form.querySelector('input[name="csrf_token"]');
    fetch("/api/check-password", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": csrfInput ? csrfInput.value : "",
      },
      body: JSON.stringify({ password: password }),
    })
      .then(function (response) {
        return response.json();
      })
      .then(function (result) {
        // Not a secret comparison: just checking the field hasn't changed
        // since this debounced request was sent (both values already live
        // in the browser).
        // eslint-disable-next-line security/detect-possible-timing-attacks
        if (passwordInput.value !== password) {
          return; // stale response, input changed since the request was sent
        }
        setFeedback(result.message || "Password looks good.", result.valid);
      })
      .catch(function () {
        // Network/server issue: say nothing client-side, backend still
        // enforces the rule authoritatively on submit.
      });
  }

  passwordInput.addEventListener("input", function () {
    const password = passwordInput.value;

    if (debounceTimer) {
      clearTimeout(debounceTimer);
    }

    const lengthError = checkLength(password);
    if (lengthError) {
      setFeedback(lengthError, false);
      return;
    }

    debounceTimer = setTimeout(function () {
      checkCommonPassword(password);
    }, DEBOUNCE_MS);
  });

  form.addEventListener("submit", function (event) {
    const lengthError = checkLength(passwordInput.value);
    if (lengthError) {
      event.preventDefault();
      setFeedback(lengthError, false);
    }
  });
})();
