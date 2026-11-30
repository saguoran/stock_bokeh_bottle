from bottle import route, request, response, template, redirect, get, post
from z_auth import (hash_password, verify_password, create_session,
                  delete_session, purge_expired, SESSION_DAYS, get_session_user)

from z_database import get_db
# Hashed once at startup, so an unknown email costs the same time as a wrong password
DUMMY_HASH = hash_password("not-a-real-password")



@get("/login")
def login_form():
    return template("login", error=None, email="")


@post("/login")
def login_submit():
    email = (request.forms.get("email") or "").strip().lower()
    password = request.forms.get("password") or ""

    with get_db() as conn:
        user = conn.execute(
            "SELECT id, password_hash FROM users WHERE email = ?", (email,)
        ).fetchone()
        ok = verify_password(password, user["password_hash"] if user else DUMMY_HASH)

        if user and ok:
            purge_expired(conn)
            token = create_session(conn, user["id"])
        else:
            token = None

    if token is None:
        response.status = 401
        return template("login", error="Wrong email or password.", email=email)

    response.set_cookie(
        "session", token,
        max_age=SESSION_DAYS * 86400,
        path="/",
        httponly=True,
        samesite="Lax",
        secure=request.urlparts.scheme == "https",
    )
    redirect("/recicle")

@post("/logout")
def logout():
    token = request.get_cookie("session")
    if token:
        with get_db() as conn:
            delete_session(conn, token)
    response.delete_cookie("session", path="/")
    redirect("/login")


def wants_fragment():
    return request.headers.get("X-Requested-With") == "fetch"


def current_user(conn):
    return get_session_user(conn, request.get_cookie("session"))

def load_page(conn, user_id):
    events = conn.execute("SELECT id, name FROM events ORDER BY id").fetchall()
    pins = conn.execute(
        """SELECT e.name AS event,
                  datetime(p.recorded_at, '+8 hours') AS recorded_at
           FROM event_pins p JOIN events e ON e.id = p.event_id
           WHERE p.user_id = ?
             AND datetime(p.recorded_at, '+8 hours')
                 >= date('now', '+8 hours', '-1 day')
           ORDER BY p.id DESC""",
        (user_id,),
    ).fetchall()
    return events, pins


@get("/recicle")
def page():
    with get_db() as conn:
        user = current_user(conn)
        if user:
            events, pins = load_page(conn, user["id"])
    if not user:
        redirect("/login")      # outside the with block, as before
    return template("recicle", user=user, events=events, pins=pins)


@post("/recicle")
def pin():
    fragment = wants_fragment()
    with get_db() as conn:
        user = current_user(conn)
        if user:
            conn.execute(
                "INSERT INTO event_pins (event_id, user_id) VALUES (?, ?)",
                (request.forms.get("event_id", type=int), user["id"]),
            )
            if fragment:
                events, pins = load_page(conn, user["id"])

    if not user:
        if fragment:
            response.status = 401
            return "Session expired"
        redirect("/login")
    if fragment:
        return template("_content", events=events, pins=pins)
    redirect("/recicle")


# curl -i http://127.0.0.1:8000/recicle
# # 302 to /login

# curl -i -c jar.txt -d "email=me@example.com&password=YOURPASS" http://127.0.0.1:8000/login
# curl -i -b jar.txt http://127.0.0.1:8000/recicle
# # 200 with the page

# curl -i -X POST -H "X-Requested-With: fetch" -d event_id=1 http://127.0.0.1:8000/recicle
# # 401

# curl -i -b jar.txt -X POST -H "X-Requested-With: fetch" -d event_id=1 http://127.0.0.1:8000/recicle
# # 200 with the HTML fragment