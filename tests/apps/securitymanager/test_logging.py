import pytest

from firemon_api.apps.securitymanager.logging import Logger, Logging, SmLoggingError

LOGGER_CONFIG = {"name": "com.fm.sm", "logger": "com.fm.sm", "level": "INFO"}


def test_logger_url_uses_name(fake_app):
    logger = Logger(dict(LOGGER_CONFIG), fake_app)
    assert logger._url.endswith("/logging/com.fm.sm")


def test_logger_url_falls_back_to_logger_key_when_no_name(fake_app):
    config = {"logger": "com.fm.sm.other", "level": "DEBUG"}
    logger = Logger(config, fake_app)
    assert logger._url.endswith("/logging/com.fm.sm.other")


def test_logger_set_level(fake_app, requests_mock):
    logger = Logger(dict(LOGGER_CONFIG), fake_app)
    requests_mock.post(f"{logger._url}/DEBUG", json={})
    logger.set_level("debug")


def test_logger_reset(fake_app, requests_mock):
    logger = Logger(dict(LOGGER_CONFIG), fake_app)
    requests_mock.delete(logger._url, status_code=204)
    logger.reset()


def test_logging_all(fake_api, fake_app, requests_mock):
    logging_ep = Logging(fake_api, fake_app)
    requests_mock.get(
        f"{logging_ep.url}/merged", json={"loggingLevels": [dict(LOGGER_CONFIG)]}
    )
    result = logging_ep.all()
    assert isinstance(result[0], Logger)
    assert result[0].name == "com.fm.sm"


def test_logging_get_by_name(fake_api, fake_app, requests_mock):
    logging_ep = Logging(fake_api, fake_app)
    requests_mock.get(f"{logging_ep.url}/com.fm.sm", json=dict(LOGGER_CONFIG))
    assert logging_ep.get("com.fm.sm").name == "com.fm.sm"


def test_logging_get_raises_when_not_found(fake_api, fake_app, requests_mock):
    logging_ep = Logging(fake_api, fake_app)
    requests_mock.get(f"{logging_ep.url}/missing", json=[])
    with pytest.raises(SmLoggingError):
        logging_ep.get("missing")


def test_logging_filter(fake_api, fake_app, requests_mock):
    logging_ep = Logging(fake_api, fake_app)
    requests_mock.get(
        f"{logging_ep.url}/merged",
        json={
            "loggingLevels": [
                dict(LOGGER_CONFIG),
                {"name": "com.fm.other", "logger": "com.fm.other", "level": "WARN"},
            ]
        },
    )
    result = logging_ep.filter(logger="com.fm.sm")
    assert len(result) == 1
    assert result[0].name == "com.fm.sm"


def test_logging_reset(fake_api, fake_app, requests_mock):
    logging_ep = Logging(fake_api, fake_app)
    requests_mock.delete(f"{logging_ep.url}/reset", status_code=204)
    logging_ep.reset()
