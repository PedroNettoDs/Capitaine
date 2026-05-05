from pathlib import Path
from decouple import config

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = config("SECRET_KEY", default="django-insecure-dev-key-troque-em-producao")
DEBUG = config("DEBUG", default=True, cast=bool)
ALLOWED_HOSTS = config("ALLOWED_HOSTS", default="localhost,127.0.0.1").split(",")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "apps.produtos",
    "apps.fiscal",
    "apps.integracoes",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "pt-br"
TIME_ZONE = "America/Sao_Paulo"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Chave Fernet para criptografar senha do certificado A1
FERNET_KEY = config("FERNET_KEY", default="")

# Dados do emitente (lidos do .env.local)
NFE_CNPJ_EMITENTE = config("NFE_CNPJ_EMITENTE", default="12345678000190")
NFE_RAZAO_SOCIAL = config("NFE_RAZAO_SOCIAL", default="Empresa Teste LTDA")
NFE_NOME_FANTASIA = config("NFE_NOME_FANTASIA", default="")
NFE_INSCRICAO_ESTADUAL = config("NFE_INSCRICAO_ESTADUAL", default="")
NFE_ENDERECO_LOGRADOURO = config("NFE_ENDERECO_LOGRADOURO", default="")
NFE_ENDERECO_NUMERO = config("NFE_ENDERECO_NUMERO", default="")
NFE_ENDERECO_BAIRRO = config("NFE_ENDERECO_BAIRRO", default="")
NFE_ENDERECO_MUNICIPIO = config("NFE_ENDERECO_MUNICIPIO", default="3550308")
NFE_ENDERECO_CEP = config("NFE_ENDERECO_CEP", default="")
NFE_UF = config("NFE_UF", default="SP")
NFE_REGIME_TRIBUTARIO = config("NFE_REGIME_TRIBUTARIO", default=3, cast=int)
NFE_AMBIENTE = config("NFE_AMBIENTE", default=2, cast=int)  # 2=Homologação, 1=Produção
NFE_CERTIFICADO_CAMINHO = config("NFE_CERTIFICADO_CAMINHO", default="./certs/certificado.p12")
NFE_CERTIFICADO_SENHA = config("NFE_CERTIFICADO_SENHA", default="")

# Mercado Livre OAuth2
ML_APP_ID = config("ML_APP_ID", default="")
ML_CLIENT_SECRET = config("ML_CLIENT_SECRET", default="")
ML_REDIRECT_URI = config("ML_REDIRECT_URI", default="http://localhost:8000/integracoes/ml/callback/")

# Shopee Open Platform v2
SHOPEE_PARTNER_ID = config("SHOPEE_PARTNER_ID", default=0, cast=int)
SHOPEE_PARTNER_KEY = config("SHOPEE_PARTNER_KEY", default="")
SHOPEE_REDIRECT_URI = config("SHOPEE_REDIRECT_URI", default="http://localhost:8000/integracoes/shopee/callback/")
