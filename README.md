# Task 3 — Secure Coding Review (CodeAlpha)

This package includes an intentionally **vulnerable** Python script and a **secured** version,
plus a written review of the vulnerabilities and the mitigations applied.

## Contents
- `insecure_app.py` — vulnerable demo (for educational purposes).
- `secure_app.py` — mitigated version with secure practices.
- `REVIEW.md` — detailed code review with findings & remediation.
- `users.db` — will be created at runtime when the apps execute.

## How to run
```bash
python3 insecure_app.py
python3 secure_app.py
```

> For `secure_app.py`, you can set environment variables to control the admin user/password:
```bash
export APP_ADMIN_USER=admin
export APP_ADMIN_PASS="StrongRandomSecret!"
python3 secure_app.py
```

## Notes
- Do **NOT** deploy `insecure_app.py` anywhere—it's intentionally unsafe.
- The secure version demonstrates safer patterns (parameterized SQL, PBKDF2 password hashing,
  avoiding shell, safe JSON parsing, minimal validation).
- See `REVIEW.md` for a full analysis.