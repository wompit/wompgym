import re
import datetime

from celery.schedules import schedule, crontab
from config import TZ, CELERY

CELERY_TIMEZONE = TZ

ENV_CONFIG = CELERY

BROKER_URL = ENV_CONFIG["BROKER"]
CELERY_RESULT_BACKEND = ENV_CONFIG["BACKEND"]

CELERY_IMPORTS = ("tasks.src.main",)

CELERY_STORE_ERRORS_EVEN_IF_IGNORED = True

ONCE = {
    "backend": "celery_once.backends.Redis",
    "settings": {"url": CELERY_RESULT_BACKEND, "default_timeout": 60 * 3},  # 3 minutes
}

CELERYBEAT_SCHEDULE = {
    "end_trainings": {
        "task": "tasks.src.main.end_trainings",
        "schedule": schedule(run_every=datetime.timedelta(hours=1)),
    },
    "program_remind": {
        "task": "tasks.src.main.program_new_day_remind",
        "schedule": crontab(hour='10'),
    },
}

CELERY_ROUTES = (
    [
        # all other tasks run in main queue
        (re.compile(r"^tasks\.src\.(?!carousel.*$).*"), {"queue": "main"}),
    ],
)
