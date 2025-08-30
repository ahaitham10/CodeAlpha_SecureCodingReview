# insecure_app.py — intentionally vulnerable demo for Secure Coding Review (Task 3)
import os
import sqlite3
import pickle
import hashlib

DB_PATH = "users.db"
# hardcoded secrets (bad)
ADMIN_USER = "admin"
ADMIN_PASS = "admin123"  # weak & hardcoded

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, password TEXT)")
    # store plaintext (bad)
    cur.execute("INSERT OR IGNORE INTO users (id, username, password) VALUES (1, ?, ?)", (ADMIN_USER, ADMIN_PASS))
    conn.commit()
    conn.close()

def login(username, password):
    # SQL injection vulnerability (string concatenation)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    query = f"SELECT id FROM users WHERE username = '{username}' AND password = '{password}'"
    print("[DEBUG] Executing:", query)
    cur.execute(query)  # vulnerable!
    row = cur.fetchone()
    conn.close()
    return row is not None

def run_command(user_cmd):
    # Command injection (shell=True via os.system)
    print("[!] Running command (unsafe):", user_cmd)
    os.system(user_cmd)  # vulnerable!

def load_state(state_blob):
    # Insecure deserialization with pickle
    return pickle.loads(state_blob)  # vulnerable!

def weak_hash(data):
    # MD5 is considered broken for password hashing
    return hashlib.md5(data.encode()).hexdigest()

def main():
    init_db()
    print("== Insecure Demo App ==")
    user = input("Username: ")
    pw = input("Password: ")
    if login(user, pw):
        print("Welcome", user)
        cmd = input("Enter command to run: ")
        run_command(cmd)
        # Simulate loading user state (untrusted data)
        b64 = input("Paste base64-encoded state blob: ")
        try:
            state = load_state(base64.b64decode(b64))
            print("Loaded state:", state)
        except Exception as e:
            print("Failed to load state:", e)
        print("Weak hash of your password:", weak_hash(pw))
    else:
        print("Invalid credentials.")

if __name__ == "__main__":
    import base64
    main()