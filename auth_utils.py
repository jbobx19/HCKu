# auth_utils.py
from functools import wraps
from flask import session, redirect, url_for

def login_requerido(f):
    @wraps(f)
    def _wrap(*args, **kwargs):
        if "usuario" not in session:
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return _wrap
