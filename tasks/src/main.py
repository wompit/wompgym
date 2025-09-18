from celery import group
from celery.utils.log import get_task_logger
from datetime import datetime, timedelta

from tasks.app import celery
from managers.analyzer import Analyzer
from managers.end_training import TrainingController
from managers.program_reminder import ProgramRemind
from models import (
    db,
    Training,
    User,
    Program,
)

logger = get_task_logger(__name__)

QueueOnce = celery.QueueOnce

import asyncio


@celery.task(base=QueueOnce)
def send_analytics(user_id: int, period: int) -> None:
    loop = asyncio.get_event_loop()
    analyzer = Analyzer(user_id, period)
    loop.run_until_complete(asyncio.ensure_future(analyzer.call()))


@celery.task(base=QueueOnce)
def end_training_task(training_id) -> None:
    loop = asyncio.get_event_loop()
    analyzer = TrainingController(training_id)
    loop.run_until_complete(asyncio.ensure_future(analyzer.call()))


@celery.task(ignore_result=True)
def end_trainings() -> None:
    with db.atomic():
        trainings = (
            Training.select()
            .where(
                Training.end.is_null(True),
                Training.created <= datetime.now() - timedelta(hours=3)
            )
            .order_by(Training.created)
        )

    jobs = group(
        end_training_task.s(tr.id) for tr in trainings
    )
    jobs.apply_async(ignore_result=True)


@celery.task(base=QueueOnce)
def program_new_day_remind_task(user_id) -> None:
    loop = asyncio.get_event_loop()
    reminder = ProgramRemind(user_id)
    loop.run_until_complete(asyncio.ensure_future(reminder.call()))


@celery.task(ignore_result=True)
def program_new_day_remind() -> None:
    with db.atomic():
        users = (
            User
            .select()
            .join(Program, on=(User.program == Program.id))
            .order_by(User.last_interacted)
        )
    needed_users = []
    today = datetime.strptime(datetime.now().strftime('%Y-%m-%d'), '%Y-%m-%d')
    for user in users:
        if user.extra_data.get('last_program_day'):
            next_day = datetime.strptime(user.extra_data['last_program_day'], '%Y-%m-%d')
            if next_day >= today:
                needed_users.append(user.id)

    jobs = group(
        program_new_day_remind_task.s(u) for u in needed_users
    )
    jobs.apply_async(ignore_result=True)


