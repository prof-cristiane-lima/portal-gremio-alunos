import os
import secrets
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured


RAIZ = Path(__file__).resolve().parents[2]
MODO = os.getenv("VOZ_MODO", "local")
if MODO not in {"local", "piloto-local", "producao"}:
    raise ImproperlyConfigured("VOZ_MODO deve ser local, piloto-local ou producao.")
DEBUG = MODO == "local"
PILOTO_LOCAL = MODO == "piloto-local"
PRODUCAO = MODO == "producao"
SECRET_KEY = os.getenv("VOZ_CHAVE")
if not PRODUCAO:
    arquivo_chave = ".chave-piloto" if PILOTO_LOCAL else ".chave-local"
    chave_local = RAIZ / "backend" / arquivo_chave
    if not SECRET_KEY:
        try:
            with chave_local.open("x", encoding="utf-8") as arquivo:
                arquivo.write(secrets.token_urlsafe(64))
        except FileExistsError:
            pass
        SECRET_KEY = chave_local.read_text(encoding="utf-8").strip()
elif not SECRET_KEY or len(SECRET_KEY) < 50:
    raise ImproperlyConfigured("Defina VOZ_CHAVE com pelo menos 50 caracteres aleatórios.")

HOSTS_LOCAIS = ["localhost", "127.0.0.1", "[::1]"]
ALLOWED_HOSTS = HOSTS_LOCAIS if not PRODUCAO else [os.environ["VOZ_HOST"]]
URL_PORTAL = "http://127.0.0.1:8000" if not PRODUCAO else f"https://{ALLOWED_HOSTS[0]}"
CONTATO_PRIVACIDADE = os.getenv("VOZ_CONTATO", "")
DOMINIO_ALUNO = "aluno.edu.pi.gov.br"
INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "casos",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "core.seguranca.politica_de_conteudo",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
if PRODUCAO:
    MIDDLEWARE.insert(1, "whitenoise.middleware.WhiteNoiseMiddleware")

ROOT_URLCONF = "core.urls"
WSGI_APPLICATION = "core.wsgi.application"
TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [RAIZ / "frontend" / "templates"],
    "APP_DIRS": False,
    "OPTIONS": {"context_processors": [
        "django.template.context_processors.request",
        "django.contrib.auth.context_processors.auth",
        "django.contrib.messages.context_processors.messages",
        "casos.contexto.portal",
    ]},
}]
STATIC_URL = "/static/"
STATICFILES_DIRS = [RAIZ / "frontend" / "static"]
STATIC_ROOT = RAIZ / "backend" / "static-publicados"
ARQUIVO_SQLITE = "piloto.sqlite3" if PILOTO_LOCAL else "portal.sqlite3"
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": RAIZ / "backend" / ARQUIVO_SQLITE}}
if PRODUCAO:
    DATABASES["default"] = {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ["VOZ_DB_NOME"],
        "USER": os.environ["VOZ_DB_USUARIO"],
        "PASSWORD": os.environ["VOZ_DB_SENHA"],
        "HOST": os.environ["VOZ_DB_HOST"],
        "PORT": os.getenv("VOZ_DB_PORTA", "5432"),
        "OPTIONS": {"sslmode": os.getenv("VOZ_DB_SSLMODE", "verify-full")},
    }
    if not CONTATO_PRIVACIDADE:
        raise ImproperlyConfigured("Defina VOZ_CONTATO com o canal institucional de privacidade.")

AUTH_USER_MODEL = "casos.Conta"
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 12}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]
LANGUAGE_CODE = "pt-br"
TIME_ZONE = "America/Fortaleza"
USE_TZ = True
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
LOGIN_URL = "entrar"
SESSION_COOKIE_AGE = 60 * 60 * 4
SESSION_EXPIRE_AT_BROWSER_CLOSE = True
SESSION_COOKIE_SECURE = PRODUCAO
CSRF_COOKIE_SECURE = PRODUCAO
SECURE_SSL_REDIRECT = PRODUCAO
if PRODUCAO and os.getenv("VOZ_PROXY_HTTPS") == "1":
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_HSTS_SECONDS = 31536000 if PRODUCAO else 0
SECURE_REFERRER_POLICY = "same-origin"
X_FRAME_OPTIONS = "DENY"
DATA_UPLOAD_MAX_MEMORY_SIZE = 64 * 1024

EMAIL_BACKEND = (
    "django.core.mail.backends.console.EmailBackend" if DEBUG
    else "django.core.mail.backends.smtp.EmailBackend"
)
EMAIL_HOST = os.getenv("VOZ_SMTP_HOST", "")
EMAIL_PORT = int(os.getenv("VOZ_SMTP_PORTA", "587"))
EMAIL_HOST_USER = os.getenv("VOZ_SMTP_USUARIO", "")
EMAIL_HOST_PASSWORD = os.getenv("VOZ_SMTP_SENHA", "")
EMAIL_USE_SSL = EMAIL_PORT == 465
EMAIL_USE_TLS = not EMAIL_USE_SSL
EMAIL_TIMEOUT = 20
DEFAULT_FROM_EMAIL = os.getenv("VOZ_REMETENTE", "portal@example.test" if DEBUG else "")
