from bottle import route, request, response, template, redirect, get, post
from z_auth import (hash_password, verify_password, create_session,
                  delete_session, purge_expired, SESSION_DAYS, get_session_user)

from z_database import get_db
# Hashed once at startup, so an unknown email costs the same time as a wrong password
DUMMY_HASH = hash_password("not-a-real-password")
import z_i18n

NEXT_PATHS = {"recicle": "/recicle", "login": "/login"}

@get("/lang/<code>")
def set_lang(code):
    if code in z_i18n.SUPPORTED:
        response.set_cookie(
            "lang", code,
            max_age=365 * 86400,
            path="/",
            httponly=True,
            samesite="Lax",
        )
    redirect(NEXT_PATHS.get(request.query.get("next"), "/recicle"))



@get("/confess")
def confess():
    return template("confess")

@get("/login")
def login_form():
    notice = z_i18n.t(get_lang(), "expired") if request.query.get("expired") else None
    return render("login", error=None, username="", notice=notice)


@post("/login")
def login_submit():
    username = (request.forms.get("username") or "").strip().lower()
    print(username)
    password = request.forms.get("password") or ""

    with get_db() as conn:
        user = conn.execute(
            "SELECT id, password_hash FROM users WHERE email = ?", (username,)
        ).fetchone()
        ok = verify_password(password, user["password_hash"] if user else DUMMY_HASH)

        if user and ok:
            purge_expired(conn)
            token = create_session(conn, user["id"])
        else:
            token = None

    if token is None:
        response.status = 401
        return render("login", error=z_i18n.t(get_lang(), "bad_login"), username=username, notice=None)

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

def get_lang():
    return z_i18n.pick_language(
        request.get_cookie("lang"),
        request.headers.get("Accept-Language"),
    )

def render(name, **ctx):
    lang = get_lang()
    return template(
        name,
        lang=lang,
        lang_names=tuple(z_i18n.LANG_NAMES.items()),
        t=lambda key, **kw: z_i18n.t(lang, key, **kw),
        fdate=lambda d: z_i18n.format_date(lang, d),
        ftime=lambda c: z_i18n.format_time(lang, c),
        label=lambda ev: z_i18n.event_label(lang, ev),
        **ctx,
    )

def current_user(conn):
    return get_session_user(conn, request.get_cookie("session"))

def load_page(conn, user_id):
    events = conn.execute("SELECT id, name FROM events ORDER BY id").fetchall()
    pins = conn.execute(
        """SELECT e.name AS event,
              datetime(p.recorded_at, '+8 hours') AS local_time
       FROM event_pins p JOIN events e ON e.id = p.event_id
       WHERE p.user_id = ?
         AND date(p.recorded_at, '+8 hours') >= date('now', '+8 hours', '-3 days')
           ORDER BY p.recorded_at ASC""",
        (user_id,),
    ).fetchall()
    return events, z_i18n.group_by_day(pins)


@get("/recicle")
def page():
    with get_db() as conn:
        user = current_user(conn)
        if user:
            events, pins = load_page(conn, user["id"])
    if not user:
        redirect("/login")      # outside the with block, as before
    return render("recicle", user=user, events=events, days=pins)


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
                events, days = load_page(conn, user["id"])

    if not user:
        if fragment:
            response.status = 401
            return "Session expired"
        redirect("/login")
    if fragment:
        return render("_content", events=events, days=days)
    redirect("/recicle")


# curl -i http://127.0.0.1:8000/recicle
# # 302 to /login

# curl -i -c jar.txt -d "email=saguoran@163.com&password=jkl8789++" http://127.0.0.1:8000/login 


# curl -i -c jar.txt \
#   --data-urlencode "email=saguoran@163.com" \
#   --data-urlencode "password=jkl8789++" \
#   http://127.0.0.1:8000/login
# --data-urlencode escapes special characters for you, so + is sent as %2B.

# curl -i -b jar.txt http://127.0.0.1:8000/recicle
# # 200 with the page

# Command 4: press a button, without the cookie
# curl -i -X POST -H "X-Requested-With: fetch" -d event_id=1 http://127.0.0.1:8000/recicle
# # 401
# Command 4: press a button, with the cookie
# curl -i -b jar.txt -X POST -H "X-Requested-With: fetch" -d event_id=1 http://127.0.0.1:8000/recicle
# # 200 with the HTML fragment