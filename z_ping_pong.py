from bottle import route, redirect, template
from z_database import get_db
from z_recicle import current_user, render, login_required

@route("/ping_pong")
@login_required
def ping_pong():
    with get_db() as conn:
        user = current_user(conn)
        return render("ping_pong", user=user, users=[dict(r) for r in conn.execute("SELECT id, name, email FROM users where id != ?", (user['id'],)).fetchall()])




@route("/test/ping_pong")
def ping_pong():
    return template("tests/ping_pong_scoreboard")