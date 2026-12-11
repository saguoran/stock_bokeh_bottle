import hashlib
import hmac
import os

N, R, P = 2**14, 8, 1  # scrypt cost settings (about 16 MB of memory per hash)

def hash_password(password: str) -> str:
    salt = os.urandom(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=N, r=R, p=P)
    return f"scrypt${N}${R}${P}${salt.hex()}${digest.hex()}"

def verify_password(password: str, stored: str) -> bool:
    try:
        _, n, r, p, salt_hex, digest_hex = stored.split("$")
        digest = hashlib.scrypt(
            password.encode(), salt=bytes.fromhex(salt_hex),
            n=int(n), r=int(r), p=int(p),
        )
    except (ValueError, AttributeError):
        return False  # malformed or missing hash (e.g. NULL)
    return hmac.compare_digest(digest.hex(), digest_hex)


#  python -c "
#         from z_auth import verify_password
#         from z_database import get_db
#         with get_db() as c:
#             h = c.execute('SELECT password_hash FROM users WHERE id = 4').fetchone()[0]
#         print(verify_password('jkl8789++', h), verify_password('wrong', h))
#         "
import secrets

SESSION_DAYS = 30

def create_session(conn, user_id):
    token = secrets.token_urlsafe(32)
    conn.execute(
        """INSERT INTO sessions (token, user_id, expires_at)
           VALUES (?, ?, datetime('now', ?))""",
        (token, user_id, f"+{SESSION_DAYS} days"),
    )
    return token

def get_session_user(conn, token):
    if not token:
        return None
    user = conn.execute(
        """SELECT u.id, u.name, u.email, u.selected_events
           FROM sessions s JOIN users u ON u.id = s.user_id
           WHERE s.token = ? AND s.expires_at > datetime('now')""",
        (token,),
    ).fetchone()
    return dict(user) if user else None

def delete_session(conn, token):
    conn.execute("DELETE FROM sessions WHERE token = ?", (token,))

def purge_expired(conn):
    conn.execute("DELETE FROM sessions WHERE expires_at <= datetime('now')")

# create_session: makes a random token with secrets.token_urlsafe(32), which is 256 bits from the operating system's secure random source, so it can't be guessed. It stores the token with the user id and an expiry 30 days out, and returns the token, which the login route will put in a cookie.
# get_session_user: takes the token from the cookie and returns the user if the session exists and hasn't expired, or None otherwise. This is what the guard on /recicle will call.
# delete_session: removes one session, for logout.
# purge_expired: deletes old rows so the table doesn't grow forever. We'll call it occasionally, for example at login.

#  python -c "
#         from z_auth import create_session, get_session_user, delete_session
#         from z_database import get_db

#         with get_db() as c:
#             t = create_session(c, 4)
#         print('token:', t)

#         with get_db() as c:
#             print('valid:', dict(get_session_user(c, t)))
#             delete_session(c, t)

#         with get_db() as c:
#             print('after delete:', get_session_user(c, t))
#         "