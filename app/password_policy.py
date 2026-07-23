"""
Password rules per OWASP Top 10 Proactive Controls (2024), C7 - Secure
Digital Identities, Level 1 "Passwords" requirements:
  - minimum length 8, maximum length 64 (no forced composition rules)
  - reject passwords found in a known common/breached password corpus

This module is the single source of truth; app.py calls it for every
password check (signup and login), and static/js/password-check.js mirrors
only the length rule client-side for instant UX feedback.
"""

from db import is_common_password

MIN_LENGTH = 8
MAX_LENGTH = 64


def validate_password(password, conn):
    if len(password) < MIN_LENGTH:
        return False, f"Password must be at least {MIN_LENGTH} characters long."
    if len(password) > MAX_LENGTH:
        return False, f"Password must be at most {MAX_LENGTH} characters long."
    if is_common_password(password, conn):
        return False, "This password is too common. Please choose a different one."
    return True, None
