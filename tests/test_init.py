import logging
import warnings

import firemon_api


def test_add_stderr_logger_attaches_handler():
    logger = logging.getLogger("firemon_api")
    before = list(logger.handlers)
    try:
        handler = firemon_api.add_stderr_logger()
        assert isinstance(handler, logging.StreamHandler)
        assert handler in logger.handlers
    finally:
        logger.handlers = before


def test_disable_warnings_filters_user_warnings():
    with warnings.catch_warnings(record=True) as caught:
        warnings.resetwarnings()
        firemon_api.disable_warnings()
        warnings.warn("should be filtered", UserWarning)
        assert len(caught) == 0
