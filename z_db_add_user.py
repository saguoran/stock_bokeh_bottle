import sys
from getpass import getpass

from z_auth import hash_password
from z_database import get_db, init_db

def main():
    if len(sys.argv) != 3:
        sys.exit("usage: python add_user.py NAME EMAIL")
    name, email = sys.argv[1], sys.argv[2].strip().lower()

    password = getpass("Password: ")
    if len(password) < 8:
        sys.exit("Password must be at least 8 characters.")
    if password != getpass("Repeat password: "):
        sys.exit("Passwords don't match.")

    init_db()
    with get_db() as conn:
        conn.execute(
            """INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)
               ON CONFLICT(email) DO UPDATE SET
                   name = excluded.name,
                   password_hash = excluded.password_hash""",
            (name, email, hash_password(password)),
        )
    print(f"Saved user {email}.")

if __name__ == "__main__":
    main()

    # jkl8789++