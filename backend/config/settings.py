import os
from typing import Any

import structlog
from environs import Env

env = Env()
env.read_env()

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DEBUG = env.bool("DEBUG", default=False)

# SECURITY WARNING: keep the secret key used in production secret!
if DEBUG:
    SECRET_KEY = env.str("SECRET_KEY", default="insecure-local-development-key")
else:
    SECRET_KEY = env.str("SECRET_KEY")

# Required by POST /scrape/. Left unset, that endpoint rejects every request.
SCRAPE_TOKEN = env.str("SCRAPE_TOKEN", default="")

ALLOWED_HOSTS = [
    "127.0.0.1",
    "hpseven.pythonanywhere.com",
    "localhost",
]

# Application definition

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "weather_tracker",
    "corsheaders",
    "django_structlog",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "django_structlog.middlewares.RequestMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"


DATABASES = {
    "default": env.dj_db_url(
        "DATABASE_URL",
        conn_max_age=600,
        conn_health_checks=True,
        ssl_require=not DEBUG,
    ),
}

LOG_LEVEL = os.getenv("DJANGO_LOG_LEVEL", "INFO")
ENV = os.getenv("DJANGO_ENV", "local")
IS_LOCAL = ENV.lower() == "local"

LOGGING: dict[str, Any] = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "plain_console": {
            "()": structlog.stdlib.ProcessorFormatter,
            "processor": structlog.dev.ConsoleRenderer(),
        },
        "key_value": {
            "()": structlog.stdlib.ProcessorFormatter,
            "processor": structlog.processors.KeyValueRenderer(
                key_order=["timestamp", "level", "event", "logger"]
            ),
        },
    },
    "handlers": {
        "null": {
            "class": "logging.NullHandler",
        },
    },
    "loggers": {
        "django.server": {
            "handlers": ["null"],
            "propagate": False,
        },
    },
}

if IS_LOCAL:
    LOGGING["handlers"].update(
        {
            "console": {
                "class": "logging.StreamHandler",
                "formatter": "plain_console",
            }
        }
    )
    LOGGING["loggers"].update(
        {
            "django_structlog": {
                "handlers": ["console"],
                "level": LOG_LEVEL,
                "propagate": False,
            },
            "": {
                "handlers": ["console"],
                "level": LOG_LEVEL,
                "propagate": False,
            },
        }
    )

else:
    LOGGING["handlers"].update(
        {
            "file": {
                "class": "logging.handlers.RotatingFileHandler",
                "filename": f"{BASE_DIR}/django.log",
                "maxBytes": 10 * 1024 * 1024,
                "backupCount": 5,
                "formatter": "key_value",
            }
        }
    )
    LOGGING["loggers"].update(
        {
            "django_structlog": {
                "handlers": ["file"],
                "level": LOG_LEVEL,
                "propagate": False,
            },
            "": {
                "handlers": ["file"],
                "level": LOG_LEVEL,
                "propagate": False,
            },
        }
    )

structlog.configure(
    processors=[
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.filter_by_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.stdlib.ProcessorFormatter.wrap_for_formatter,  # <-- hands off to stdlib
    ],
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

CORS_ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "https://lake-weather-tracker.vercel.app",
    # The old address, while links to it are still around
    "https://lake-superior-weather-tracker.vercel.app",
]

# Internationalization
# https://docs.djangoproject.com/en/6.0/topics/i18n/

LANGUAGE_CODE = "en-us"

TIME_ZONE = "UTC"

USE_I18N = True

USE_TZ = True

# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/6.0/howto/static-files/

STATIC_URL = "static/"

CSRF_COOKIE_SECURE = False
