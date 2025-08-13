from . import db
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

class Reporte(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    correo = db.Column(db.String(120), nullable=False)
    categoria = db.Column(db.String(20), nullable=True)  # "Luz" | "Agua" | None (luego IA)
    descripcion = db.Column(db.Text, nullable=False)
    latitud = db.Column(db.Float, nullable=False)
    longitud = db.Column(db.Float, nullable=False)
    ciudad = db.Column(db.String(120), nullable=False)
    confianza_categoria = db.Column(db.Float, nullable=True)  # lo usamos luego
    creado_en = db.Column(db.DateTime, default=datetime.utcnow)


class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), unique=True, nullable=False)
    correo = db.Column(db.String(100), unique=True, nullable=False)
    contraseña = db.Column(db.String(200), nullable=False)

    def set_password(self, plain): self.contraseña = generate_password_hash(plain)
    def check_password(self, plain): return check_password_hash(self.contraseña, plain)
