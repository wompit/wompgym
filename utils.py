import os
import logging
import random
from logging.handlers import TimedRotatingFileHandler

from config import (
    LOG_TO,
    LOGGER,
)


class Logger(object):
    def __init__(self, file_handler, logger_name):
        self._log = logging.getLogger(logger_name)
        self._log.addHandler(file_handler)
        self._log.setLevel(file_handler.level)

    def __getattr__(self, *args, **kwds):
        return getattr(self._log, *args, **kwds)


fh = TimedRotatingFileHandler(os.path.join(LOG_TO, LOGGER['file']), when='MIDNIGHT', backupCount=30)
fh.setLevel(LOGGER['level'])
fh.setFormatter(LOGGER['formatter'])

logger = Logger(fh, "GymBuddyBot")


def get_base_58_string(length=12):
    symbols = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
    return ''.join([random.choice(symbols) for _ in range(length)])
