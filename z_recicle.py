from xyzservices import data

from bottle import route, request, response, template, redirect, get, post
from z_auth import (hash_password, verify_password, create_session,
                  delete_session, purge_expired, SESSION_DAYS, get_session_user)

from z_database import get_db
# Hashed once at startup, so an unknown email costs the same time as a wrong password
DUMMY_HASH = hash_password("not-a-real-password")
import z_i18n
import json

def current_user(conn):
    return get_session_user(conn, request.get_cookie("session"))
NEXT_PATHS = {"recicle": "/recicle", 
              "login": "/login",
              "routes": "/routes",
              "settings": "/settings",
              "ping_pong": "/ping_pong",
              }

@route("/lang/<code>")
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

from functools import wraps
from urllib.parse import quote, urlsplit
from bottle import request, redirect

def safe_next(target, default="/"):
    """Accept only same-site paths like /ping_pong?x=1."""
    if not target:
        return default
    if not target.startswith("/") or target.startswith("//"):
        return default
    if "\\" in target or any(ord(c) < 32 for c in target):
        return default
    parts = urlsplit(target)
    if parts.scheme or parts.netloc:
        return default
    return target

def current_path():
    qs = request.query_string
    return request.path + ("?" + qs if qs else "")

def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        with get_db() as conn:
            if current_user(conn) is None:
                nxt = current_path() if request.method == "GET" else "/"
                redirect("/login?next=" + quote(nxt, safe=""))
        return view(*args, **kwargs)
    return wrapper


@route("/settings")
def settings():
    with get_db() as conn:
        events = []
        user_events = []
        user = current_user(conn)
        print(user)
        if not user:
            redirect("/login")
        events = [dict(row) for row in conn.execute("SELECT id, name FROM events ORDER BY id").fetchall()]
        if 'selected_events' in user and user['selected_events'] != 'null' and user['selected_events']:
            user_events = [int(x) for x in json.loads(user['selected_events'])]
            order = {int(event_id): i for i, event_id in enumerate(user_events)}
            events = sorted(
                events,
                key=lambda event: order.get(event['id'], float('inf'))
            )
        return render("settings", user=user, user_events=user_events, events=events)


@post("/save_events")
def save_events():
    data = json.loads(request.forms.get('events', '[]'))
    print(data)
    with get_db() as conn:
        user = current_user(conn)
        if not user:
            redirect("/login")
        conn.execute(
            'UPDATE users SET selected_events = ? WHERE id = ?',
            (json.dumps(data), user["id"])
        )
    print("redirecting to /recicle")
    redirect("/recicle")


@route("/login")
def login_form():
    nxt = safe_next(request.query.getunicode("next"))
    notice = z_i18n.t(get_lang(), "expired") if request.query.get("expired") else None
    return render("login", error=None, username="", notice=notice, next=nxt)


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
    nxt = safe_next(request.query.getunicode("next"))
    redirect(nxt or "/recicle")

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


def load_page(conn, user_id):
    pins = conn.execute(
        """SELECT e.name AS event,
              datetime(p.recorded_at, '+8 hours') AS local_time
       FROM event_pins p JOIN events e ON e.id = p.event_id
       WHERE p.user_id = ?
         AND date(p.recorded_at, '+8 hours') >= date('now', '+8 hours', '-7 days')
           ORDER BY p.recorded_at ASC""",
        (user_id,),
    ).fetchall()
    user = current_user(conn)
    print(user)
    if not user:
        redirect("/login")
    events = [dict(row) for row in conn.execute("SELECT id, name FROM events ORDER BY id").fetchall()]
    events_id = {event['id']: event for event in events}
    print(user)
    if 'selected_events' in user and user['selected_events'] != 'null' and user['selected_events']:
        user_events = [int(x) for x in json.loads(user['selected_events'])]
        events = map(lambda e: events_id[e], user_events)
    return events, z_i18n.group_by_day(pins)


@route("/")
@route("/recicle")
@login_required
def recicle():
    with get_db() as conn:
        user = current_user(conn)
        if user:
            events, pins = load_page(conn, user["id"])
    # if not user:
    #     redirect("/login")      # outside the with block, as before
    print("rendering recicle page")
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


# @get("/settings")
# def settings():
#     user_id = current_user()          # your session lookup; None if not logged in
#     if user_id is None:
#         redirect("/login")

#     db = get_db()
#     events = db.execute("SELECT id, name FROM events ORDER BY id").fetchall()

#     selected = get_selected_events(db, user_id)
#     if selected is None:                 # never saved: opt-out default
#         selected = {row[0] for row in events}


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