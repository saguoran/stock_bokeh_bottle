from bottle import get, template
from z_recicle import render


@get("/test/overlay")
def overlay():
    return render("tests/overlay")


@get("/test/confess")
def confess():
    return render("tests/confess")
