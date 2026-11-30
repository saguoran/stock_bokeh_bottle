from bottle import route, request, response, template
from z_database import get_db
import sqlite3


@route("/users")
def list_users():
    with get_db() as conn:
        rows = conn.execute("SELECT id, name, email FROM users").fetchall()
    return {"users": [dict(r) for r in rows]}

@route("/users/<user_id:int>")
def get_user(user_id):
    with get_db() as conn:
        row = conn.execute(
            "SELECT id, name, email FROM users WHERE id = ?", (user_id,)
        ).fetchone()
    if row is None:
        response.status = 404
        return {"error": "not found"}
    return dict(row)

@route("/users", method="POST")
def add_user():
    data = request.json or {}
    name, email = data.get("name"), data.get("email")
    if not name or not email:
        response.status = 400
        return {"error": "name and email required"}
    try:
        with get_db() as conn:
            cur = conn.execute(
                "INSERT INTO users (name, email) VALUES (?, ?)", (name, email)
            )
    except sqlite3.IntegrityError:
        response.status = 409
        return {"error": "email already exists"}
    response.status = 201
    return {"id": cur.lastrowid, "name": name, "email": email}

@route("/events", method="POST")
def add_event():
    name = (request.forms.get("name") or "").strip()
    if not name:
        response.status = 400
        return {"error": "name required"}
    try:
        with get_db() as conn:
            cur = conn.execute("INSERT INTO events (name) VALUES (?)", (name,))
    except sqlite3.IntegrityError:
        response.status = 409
        return {"error": "event already exists"}
    response.status = 201
    return {"id": cur.lastrowid, "name": name}

@route("/events")
def list_events():
    with get_db() as conn:
        rows = conn.execute("SELECT id, name FROM events").fetchall()
    return {"events": [dict(r) for r in rows]}

@route("/events/<event_id:int>/pins", method="POST")
def add_pin(event_id):
    user_id = request.forms.get("user_id", type=int)
    if user_id is None:
        response.status = 400
        return {"error": "user_id required"}
    with get_db() as conn:
        if not conn.execute("SELECT 1 FROM events WHERE id = ?", (event_id,)).fetchone():
            response.status = 404
            return {"error": "event not found"}
        if not conn.execute("SELECT 1 FROM users WHERE id = ?", (user_id,)).fetchone():
            response.status = 404
            return {"error": "user not found"}
        cur = conn.execute(
            "INSERT INTO event_pins (event_id, user_id) VALUES (?, ?)",
            (event_id, user_id),
        )
        row = conn.execute(
            "SELECT id, event_id, user_id, recorded_at FROM event_pins WHERE id = ?",
            (cur.lastrowid,),
        ).fetchone()
    response.status = 201
    return dict(row)

@route("/events/<event_id:int>/pins")
def list_pins(event_id):
    with get_db() as conn:
        rows = conn.execute(
            """SELECT p.id, p.recorded_at, u.id AS user_id, u.name AS user_name
                FROM event_pins p JOIN users u ON u.id = p.user_id
                WHERE p.event_id = ? ORDER BY p.recorded_at""",
            (event_id,),
        ).fetchall()
    return {"pins": [dict(r) for r in rows]}
