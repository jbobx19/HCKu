from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify,session
from . import db
from .models import Reporte
from .models import Usuario
from sqlalchemy import func, case
from app import infer_categoria
from werkzeug.security import generate_password_hash, check_password_hash


bp = Blueprint("main", __name__)

# reenvio de emails

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

SMTP_SERVER = 'smtp.gmail.com'
SMTP_PORT = 587
EMAIL_SENDER = 'rodolforperse89@gmail.com'
EMAIL_PASSWORD = 'blfr fhiy anzu wsbv'  # Usa contraseña de aplicación si es Gmail

def enviar_reclamo(destinatario, asunto, cuerpo):
    msg = MIMEMultipart()
    msg['From'] = EMAIL_SENDER
    msg['To'] = destinatario
    msg['Subject'] = asunto

    msg.attach(MIMEText(cuerpo, 'plain'))

    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(EMAIL_SENDER, EMAIL_PASSWORD)
        server.send_message(msg)
        server.quit()
        print("✅ Email enviado correctamente.")
    except Exception as e:
        print(f"❌ Error al enviar email: {e}")

def parse_float(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None

@bp.route("/index", methods=["GET"])
def index():
    reportes = Reporte.query.all()
    puntos = [{
        "id": r.id,
        "correo": r.correo,
        "categoria": r.categoria,
        "descripcion": r.descripcion,
        "latitud": r.latitud,
        "longitud": r.longitud,
        "ciudad": r.ciudad,
        "creado_en": r.creado_en.isoformat() if r.creado_en else None
    } for r in reportes]
    return render_template("index.html", puntos=puntos)

@bp.route("/reporte", methods=["POST"])
def crear_reporte():
    correo = (request.form.get("correo") or "").strip()
    descripcion = (request.form.get("descripcion") or "").strip()
    categoria = (request.form.get("categoria") or "").strip()  # opcional por ahora
    ciudad = (request.form.get("ciudad") or "").strip()
    lat = parse_float(request.form.get("latitud"))
    lon = parse_float(request.form.get("longitud"))

    # Validaciones básicas
    if not correo or "@" not in correo:
        flash("Correo inválido.", "error")
        return redirect(url_for("main.index"))
    if not descripcion:
        flash("Descripción requerida.", "error")
        return redirect(url_for("main.index"))
    if lat is None or lon is None:
        flash("Latitud/Longitud inválidas. Permití ubicación o cargá manualmente.", "error")
        return redirect(url_for("main.index"))
    if not ciudad:
        ciudad = "Desconocida"

    # si viene 'auto' o vacío, inferimos
    cat = request.form.get("categoria") or ""
    if cat.lower() in ("auto", "", "automatica", "automático"):
        cat = infer_categoria(descripcion.lower())  # usa lo de __init__.py
    categoria = cat  # y seguís como ya lo haces

    rep = Reporte(
        correo=correo,
        categoria=categoria or None,
        descripcion=descripcion,
        latitud=lat,
        longitud=lon,
        ciudad=ciudad
    )
    db.session.add(rep)
    db.session.commit()

    # Enviar email
    destinatario = 'emilio.e.b1999@gmail.com'
    asunto = f"Nuevo reclamo desde {ciudad} - {categoria}"
    cuerpo = f"""
    Reclamo recibido:

    Correo: {correo}
    Ciudad: {ciudad}
    Categoría: {categoria}
    Descripción: {descripcion}
    """

    enviar_reclamo(destinatario, asunto, cuerpo)

    flash("¡Reporte creado!", "success")
    return redirect(url_for("main.index"))

@bp.route("/api/reportes", methods=["GET"])
def api_reportes():
    # filtros simples (los usaremos más adelante también para dashboard)
    ciudad = request.args.get("ciudad")
    categoria = request.args.get("categoria")

    q = Reporte.query
    if ciudad:
        q = q.filter(Reporte.ciudad == ciudad)
    if categoria:
        q = q.filter(Reporte.categoria == categoria)

    data = [{
        "id": r.id,
        "correo": r.correo,
        "categoria": r.categoria,
        "descripcion": r.descripcion,
        "latitud": r.latitud,
        "longitud": r.longitud,
        "ciudad": r.ciudad,
        "creado_en": r.creado_en.isoformat()
    } for r in q.all()]
    return jsonify(data)

@bp.route("/dashboard", methods=["GET"])
def dashboard():
    # Filtros (opcionales)
    filtro_ciudad = (request.args.get("ciudad") or "").strip()
    filtro_categoria = (request.args.get("categoria") or "").strip()

    # Lista de ciudades para el select
    ciudades = [c[0] for c in db.session.query(Reporte.ciudad)
                .distinct().order_by(Reporte.ciudad).all()]

    # Query base
    q = db.session.query(
        Reporte.ciudad.label("ciudad"),
        func.count(Reporte.id).label("total"),
        func.sum(case((Reporte.categoria == "Luz", 1), else_=0)).label("luz"),
        func.sum(case((Reporte.categoria == "Agua", 1), else_=0)).label("agua"),
    )

    # Aplico filtros si vienen
    if filtro_ciudad:
        q = q.filter(Reporte.ciudad == filtro_ciudad)
    if filtro_categoria:
        q = q.filter(Reporte.categoria == filtro_categoria)

    q = q.group_by(Reporte.ciudad).order_by(func.count(Reporte.id).desc())
    acumulado = q.all()  # lista de tuplas (ciudad, total, luz, agua)

    return render_template(
        "dashboard.html",
        ciudades=ciudades,
        acumulado=acumulado,
        filtro_ciudad=filtro_ciudad,
        filtro_categoria=filtro_categoria
    )

@bp.route('/')
def login():
    return render_template('login.html')

@bp.route('/registrar', methods=['POST'])
def registrar():
    data = request.form
    nombre = data['nombre']
    correo = data['correo']
    contraseña = generate_password_hash(data['contraseña'])

    if Usuario.query.filter_by(nombre=nombre).first():
        return "Usuario ya existe", 400

    nuevo = Usuario(nombre=nombre, correo=correo, contraseña=contraseña)
    db.session.add(nuevo)
    db.session.commit()
    return redirect(url_for('main.login'))


@bp.route('/validar', methods=['POST'])
def validar():
    data = request.form
    nombre = data['usuario']
    contraseña = data['contraseña']

    usuario = Usuario.query.filter_by(nombre=nombre).first()

    if usuario and check_password_hash(usuario.contraseña, contraseña):
        session['usuario'] = usuario.nombre
        session["correo"]  = usuario.correo
        return redirect(url_for('main.dashboard'))
    else:
        return render_template('login.html', error="Usuario o contraseña incorrectos")
    


@bp.get('/salir')
def salir():
    session.clear()
    return redirect(url_for('.login'))