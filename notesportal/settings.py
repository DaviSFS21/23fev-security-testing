"""
Configuracoes do projeto Django "Portal de Notas" (SF21 - Security Testing).

ATENCAO: Esta aplicacao contem vulnerabilidades INTENCIONAIS para fins
educacionais (SQL Injection, XSS e Path Traversal). NAO a exponha na internet
nem a utilize em producao.
"""
from pathlib import Path
import os

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

# Carrega variaveis do arquivo .env (se existir)
load_dotenv(BASE_DIR / ".env")


def env_flag(name: str, default: str = "0") -> bool:
    return os.environ.get(name, default).strip() in ("1", "true", "True", "yes")


# -----------------------------------------------------------------------------
# Chave que liga/desliga as correcoes de seguranca.
#   SECURE_MODE = False -> codigo VULNERAVEL (padrao da demonstracao)
#   SECURE_MODE = True  -> codigo SEGURO (correcoes aplicadas)
# -----------------------------------------------------------------------------
SECURE_MODE = env_flag("SECURE_MODE", "0")

SECRET_KEY = os.environ.get(
    "SECRET_KEY", "django-inseguro-apenas-para-demonstracao-sf21"
)

DEBUG = env_flag("DEBUG", "1")

# Aberto de proposito para facilitar os testes locais com sqlmap/ffuf/Dalfox.
ALLOWED_HOSTS = ["*"]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "core",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    # CSRF desabilitado de proposito para facilitar a demonstracao das
    # vulnerabilidades via ferramentas automatizadas (sqlmap/Dalfox).
    # "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "notesportal.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "core.context_processors.security_flags",
            ],
        },
    },
]

WSGI_APPLICATION = "notesportal.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = []

LANGUAGE_CODE = "pt-br"
TIME_ZONE = "America/Sao_Paulo"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"

# Diretorio "protegido" usado na demonstracao de Path Traversal.
PROTECTED_FILES_DIR = BASE_DIR / "media" / "protected"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
