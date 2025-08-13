# auth.py
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from . import db
from .models import Usuario

bp = Blueprint("auth", __name__)

@bp.get("/login")
def login():
    # Si ya está logueado, mandalo al dashboard
    if session.get("usuario"):
        return redirect(url_for("main.dashboard"))
    return render_template("login.html")

@bp.post("/registrar")
def registrar():
    nombre = request.form.get("nombre", "").strip()
    correo = request.form.get("correo", "").strip()
    contrasena = request.form.get("contraseña", "")

    if not nombre or not correo or not contrasena:
        flash("Todos los campos son obligatorios", "error")
        return redirect(url_for("auth.login"))

    # ¿Existe ya?
    if Usuario.query.filter((Usuario.nombre == nombre) | (Usuario.correo == correo)).first():
        flash("Usuario o correo ya registrado", "error")
        return redirect(url_for("auth.login"))

    u = Usuario(nombre=nombre, correo=correo)
    u.set_password(contrasena)
    db.session.add(u)
    db.session.commit()

    flash("Registro exitoso. Ahora iniciá sesión.", "ok")
    return redirect(url_for("auth.login"))



@bp.get("/salir")
def salir():
    session.clear()
    return redirect(url_for("auth.login"))
