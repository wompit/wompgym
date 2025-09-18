import os
import sys

import celery as celery_module
from celery.signals import after_setup_logger, after_setup_task_logger
from celery_once import QueueOnce

from models import db as db_wrapper

# add your path to the sys path
sys.path.append(os.getcwd())


def create_celery():
    celery_app = celery_module.Celery()

    import tasks.celeryconfig as celeryconfig

    celery_app.config_from_object(celeryconfig)

    TaskBase = celery_app.Task

    class ContextTask(TaskBase):
        abstract = True

        def __call__(self, *args, **kwargs):
            with db_wrapper.connection_context():
                return TaskBase.__call__(self, *args, **kwargs)

    celery_app.Task = ContextTask

    class ContextQueueOnce(QueueOnce):
        def __call__(self, *args, **kwargs):
            with db_wrapper.connection_context():
                return super().__call__(*args, **kwargs)

    celery_app.QueueOnce = ContextQueueOnce

    return celery_app


celery = create_celery()
