import pytest

from firemon_api.apps.controlpanel import Cleanup
from firemon_api.core.errors import ControlPanelError


def test_cleanup_profiles(fake_api, fake_app, requests_mock):
    cleanup = Cleanup(fake_api, fake_app)
    requests_mock.get(f"{cleanup.url}/profiles", json=["p1", "p2"])
    assert cleanup.profiles() == ["p1", "p2"]


def test_cleanup_exec_valid_action(fake_api, fake_app, requests_mock):
    cleanup = Cleanup(fake_api, fake_app)
    # cleanup.url already ends in "/cleanup" (ep_name="cleanup"); exec()'s key is
    # "cleanup/<action>", so the real request URL doubles that segment.
    requests_mock.post(f"{cleanup.url}/cleanup/analyze", json={"ok": True})
    assert cleanup.exec("analyze") == {"ok": True}


def test_cleanup_exec_rejects_invalid_action(fake_api, fake_app):
    cleanup = Cleanup(fake_api, fake_app)
    with pytest.raises(ControlPanelError):
        cleanup.exec("nuke")
