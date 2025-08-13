from flask import Flask
from flask_sqlalchemy import SQLAlchemy


# al inicio del archivo, con otros imports
try:
    from transformers import pipeline
    _clf = pipeline(
        "zero-shot-classification",
        model="joeddav/xlm-roberta-large-xnli"  # multilingüe, va bien en español
    )
except Exception as e:
    _clf = None
    print("⚠️ IA de categorías no disponible:", e)

CANDIDATAS = ["Luz", "Agua",'LUZ','AGUA']

def infer_categoria(texto: str) -> str:
    if not _clf or not texto:
        return "Otro"
    try:
        res = _clf(
            texto,
            candidate_labels=CANDIDATAS,
            hypothesis_template="Este reclamo es de {}."
        )
        return res["labels"][0] if res and "labels" in res else "Otro"
    except Exception as e:
        print("⚠️ Error IA:", e)
        return "Otro"


db = SQLAlchemy()

def create_app():
    app = Flask(__name__)
    
    app.config["SECRET_KEY"] = "dev"  # para flashes simples
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///reclamos.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    # Importa modelos y vistas
    from . import models, app as views  # noqa

    with app.app_context():
        db.create_all()

    # 2) Importar y registrar blueprints DESPUÉS de init_app
    from .app import bp as main_bp
    app.register_blueprint(main_bp)

    from .auth import bp as auth_bp
    app.register_blueprint(auth_bp)

    return app