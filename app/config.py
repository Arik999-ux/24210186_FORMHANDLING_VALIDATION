import os
from datetime import timedelta

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class BaseConfig:
    SECRET_KEY                  = os.environ.get("SECRET_KEY", "siregma-secret-2025-ganti-di-produksi")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SESSION_COOKIE_HTTPONLY     = True
    PERMANENT_SESSION_LIFETIME  = timedelta(hours=2)

    # Mail (isi sesuai SMTP kamu, default pakai Mailtrap untuk dev)
    MAIL_SERVER   = os.environ.get("MAIL_SERVER",   "smtp.mailtrap.io")
    MAIL_PORT     = int(os.environ.get("MAIL_PORT",  "587"))
    MAIL_USE_TLS  = True
    MAIL_USERNAME = os.environ.get("MAIL_USERNAME",  "")
    MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD",  "")
    MAIL_DEFAULT_SENDER = ("SIREGMA", os.environ.get("MAIL_USERNAME", "noreply@siregma.ac.id"))

    UPLOAD_FOLDER    = os.path.join(BASE_DIR, "..", "static", "img", "uploads")
    MAX_CONTENT_LENGTH = 2 * 1024 * 1024  # 2 MB
    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}


class DevelopmentConfig(BaseConfig):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.join(BASE_DIR, "..", "siregma.db")


class ProductionConfig(BaseConfig):
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "postgresql://user:password@localhost/siregma_prod"
    )


config_map = {
    "development": DevelopmentConfig,
    "production":  ProductionConfig,
}
