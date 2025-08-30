# secure_app.py — mitigated version of the demo for Secure Coding Review (Task 3)
import os
import sqlite3
import json
import hashlib
import secrets
import getpass
import base64
import subprocess

DB_PATH = "users.db"
# Secrets are taken from environment or generated if missing
ADMIN_USER = os.environ.get("APP_ADMIN_USER", "admin")
# Use salted hashing for stored password
_ADMIN_PW_ENV = os.environ.get("APP_ADMIN_PASS")
if _ADMIN_PW_ENV is None:
    # generate random strong secret if not provided
    _ADMIN_PW_ENV = base64.urlsafe_b64encode(secrets.token_bytes(24)).decode()

# Password hashing parameters
ALG = "sha256"
ITER = 200_000
SALT_BYTES = 16
DKLEN = 32

def hash_password(password: str, salt: bytes = None) -> tuple[str, str]:
    if salt is None:
        salt = os.urandom(SALT_BYTES)
    dk = hashlib.pbkdf2_hmac(ALG, password.encode(), salt, ITER, dklen=DKLEN)
    return base64.b64encode(salt).decode(), base64.b64encode(dk).decode()

def verify_password(password: str, salt_b64: str, hash_b64: str) -> bool:
    salt = base64.b64decode(salt_b64)
    dk = hashlib.pbkdf2_hmac(ALG, password.encode(), salt, ITER, dklen=DKLEN)
    return secrets.compare_digest(base64.b64encode(dk).decode(), hash_b64)

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            salt TEXT NOT NULL,
            pw_hash TEXT NOT NULL
        )
    """)
    # create admin if missing using parameterized queries
    cur.execute("SELECT 1 FROM users WHERE username = ?", (ADMIN_USER,))
    if cur.fetchone() is None:
        salt, pw_hash = hash_password(_ADMIN_PW_ENV)
        cur.execute("INSERT INTO users (username, salt, pw_hash) VALUES (?, ?, ?)", (ADMIN_USER, salt, pw_hash))
    conn.commit()
    conn.close()

def login(username, password):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT salt, pw_hash FROM users WHERE username = ?", (username,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return False
    salt, pw_hash = row
    return verify_password(password, salt, pw_hash)

def run_command_safely(args: list[str]):
    # No shell; split arguments; allowlist basic commands for demo
    allow = {"echo", "whoami", "date"}
    if not args or args[0] not in allow:
        raise ValueError("Command not allowed. Allowed: echo, whoami, date")
    # Execute safely
    result = subprocess.run(args, capture_output=True, text=True, check=False)
    return result.stdout + result.stderr

def load_state_json(json_text: str):
    # Use JSON for data exchange, with basic validation
    data = json.loads(json_text)
    if not isinstance(data, dict):
        raise ValueError("State must be a JSON object")
    # minimal validation example
    for k in data.keys():
        if not isinstance(k, str):
            raise ValueError("Invalid key type")
    return data

def main():
    init_db()
    print("== Secure Demo App ==")
    user = input("Username: ")
    pw = getpass.getpass("Password: ")
    if login(user, pw):
        print("Welcome", user)
        try:
            raw = input("Enter a safe command (echo/ whoami/ date) with args: ").strip()
            # simple split; in production use shlex.split
            args = [a for a in raw.split(" ") if a]
            output = run_command_safely(args)
            print(output)
        except Exception as e:
            print("Command error:", e)

        try:
            jtxt = input("Paste JSON state (e.g., {\"theme\": \"dark\"}): ").strip()
            state = load_state_json(jtxt)
            print("Loaded state:", state)
        except Exception as e:
            print("State error:", e)
    else:
        print("Invalid credentials.")

if __name__ == "__main__":
    main()