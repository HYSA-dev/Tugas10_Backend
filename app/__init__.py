import os
import logging
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from app.utils.error_handlers import register_error_handlers

# 1. Inisialisasi db DULUAN di atas sebelum import routes/models agar tidak Circular Import
db = SQLAlchemy()


def configure_logging():
    os.makedirs("logs", exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.FileHandler("logs/app_error.log", encoding="utf-8"),
            logging.StreamHandler()
        ]
    )


def create_app():
    # 2. Panggil configure_logging() agar folder logs & app_error.log aktif
    configure_logging()

    app = Flask(__name__)
    app.config.from_object("app.config.Config")

    db.init_app(app)

    # 3. Import seluruh Blueprint DI DALAM create_app() setelah db siap
    from app.routes.owner_routes import owner_bp
    from app.routes.land_routes import land_bp
    from app.routes.crop_routes import crop_bp
    from app.routes.advanced_routes import advanced_bp
    from app.routes.mongo_log_routes import mongo_bp
    from app.routes.validation_routes import val_bp

    app.register_blueprint(owner_bp)
    app.register_blueprint(land_bp)
    app.register_blueprint(crop_bp)
    app.register_blueprint(advanced_bp)
    app.register_blueprint(mongo_bp)
    app.register_blueprint(val_bp)

    # 4. Aktifkan Global Error Handlers (400, 404, 405, 500) secara terpusat
    register_error_handlers(app)

    with app.app_context():
        db.create_all()

    return app