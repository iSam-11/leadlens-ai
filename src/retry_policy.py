from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
    before_sleep_log
)

import logging

from src.config import settings
from src.exceptions import (
    PageTimeoutError,
    ServerError
)
from src.logger import get_logger


logger = get_logger("retry_policy")


def crawl_retry(function):

    return retry(
        stop=stop_after_attempt(
            settings.max_retry_attempts
        ),

        wait=wait_exponential(
            multiplier=settings.retry_min_wait,
            min=settings.retry_min_wait,
            max=settings.retry_max_wait
        ),

        retry=retry_if_exception_type((
            PageTimeoutError,
            ServerError
        )),

        before_sleep=before_sleep_log(
            logger,
            logging.WARNING
        ),

        reraise=True

    )(function)