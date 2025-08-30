# Secure Coding Review — Task 3

**Date:** 2025-08-30 01:30:01 UTC

## Scope
Review of `insecure_app.py` (demo CLI), focusing on common security issues:
- Authentication & credential handling
- Data storage & password hashing
- SQL injection risk
- Command execution
- Serialization / data exchange
- Input validation

## Findings & Risk

1. **Hardcoded & Weak Credentials**
   - *Issue:* `ADMIN_USER` and `ADMIN_PASS` are hardcoded with a weak password.
   - *Risk:* Credential leakage, easy brute force, reuse across environments.
   - *Fix:* Load from environment variables or a secret manager. In `secure_app.py`, admin
     credentials come from env; a strong random secret is generated if absent.

2. **Plaintext Password Storage**
   - *Issue:* Passwords stored in clear text.
   - *Risk:* Full account compromise if DB is leaked.
   - *Fix:* Use salted password hashing (PBKDF2/bcrypt/Argon2). `secure_app.py` uses PBKDF2
     with SHA-256, 200k iterations, 16-byte salt, 32-byte key.

3. **SQL Injection (Critical)**
   - *Issue:* SQL built via string formatting in `login()`.
   - *Risk:* Authentication bypass, data tampering, DB exfiltration.
   - *Fix:* Always use parameterized queries. `secure_app.py` uses `?` placeholders.

4. **Command Injection**
   - *Issue:* `os.system(user_cmd)` executes untrusted input in a shell.
   - *Risk:* Arbitrary command execution.
   - *Fix:* Avoid shell; validate/allowlist commands; use `subprocess.run` with `shell=False`.
     Implemented in `secure_app.py` via a small allowlist.

5. **Insecure Deserialization**
   - *Issue:* `pickle.loads` on untrusted data.
   - *Risk:* Code execution on crafted payloads.
   - *Fix:* Use a safe format (JSON) and validate content. Implemented `load_state_json()`.

6. **Weak Hashing (MD5)**
   - *Issue:* MD5 used to hash user input.
   - *Risk:* Collisions; not suitable for passwords.
   - *Fix:* Use strong password hashing. Demonstrated with PBKDF2; for general checksums,
     use SHA-256 or better—but not for password storage.

7. **Lack of Input Validation & Error Handling**
   - *Issue:* Unvalidated inputs, debug printing of queries.
   - *Risk:* Information leakage, unexpected behavior.
   - *Fix:* Basic validation and reduced error detail. Use structured logging in production.

## Additional Recommendations
- Implement account lockout / rate limiting.
- Use least privilege for DB files and app user.
- Add structured logging and monitoring.
- Consider a proper secrets manager (e.g., HashiCorp Vault) for credentials.
- Write unit tests for auth, DB access, and command execution paths.

## Verification
- Manual tests for login success/failure.
- Attempt SQL injection payloads on `insecure_app.py` (e.g., `' OR '1'='1`) to confirm vulnerability.
- Confirm that `secure_app.py` resists the same payloads and enforces the command allowlist.

---

Prepared as part of CodeAlpha **Task 3: Secure Coding Review**.