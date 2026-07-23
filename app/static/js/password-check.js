// Client-side mirror of the OWASP Proactive Controls C7 (Level 1) password
// rules in app/password_policy.py. This is UX-only: the server always
// re-validates on submit, so nothing here is a security boundary.
(function () {
  "use strict";

  var MIN_LENGTH = 8;
  var MAX_LENGTH = 64;
  var DEBOUNCE_MS = 400;

  var form = document.getElementById("signup-form");
  var passwordInput = document.getElementById("password");
  var feedback = document.getElementById("password-feedback");
  var debounceTimer = null;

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
    fetch("/api/check-password", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ password: password }),
    })
      .then(function (response) {
        return response.json();
      })
      .then(function (result) {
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
    var password = passwordInput.value;

    if (debounceTimer) {
      clearTimeout(debounceTimer);
    }

    var lengthError = checkLength(password);
    if (lengthError) {
      setFeedback(lengthError, false);
      return;
    }

    debounceTimer = setTimeout(function () {
      checkCommonPassword(password);
    }, DEBOUNCE_MS);
  });

  form.addEventListener("submit", function (event) {
    var lengthError = checkLength(passwordInput.value);
    if (lengthError) {
      event.preventDefault();
      setFeedback(lengthError, false);
    }
  });
})();
