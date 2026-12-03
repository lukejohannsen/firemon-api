import socket

import pytest

from firemon_api.core.api import FiremonAPI


def test_construct_warns_on_unresolvable_host(monkeypatch):
    def fake_gethostbyname(host):
        raise socket.gaierror("mock: no such host")

    monkeypatch.setattr(socket, "gethostbyname", fake_gethostbyname)

    with pytest.warns(UserWarning, match="does not resolve"):
        fm = FiremonAPI("nonexistent.example")
    assert fm.base_url == "https://nonexistent.example"


def test_auth_full_flow(monkeypatch, requests_mock):
    monkeypatch.setattr(socket, "gethostbyname", lambda h: "127.0.0.1")
    fm = FiremonAPI("fake.example.com")

    requests_mock.post(
        f"{fm.base_url}/securitymanager/api/authentication/login", json={}
    )
    requests_mock.get(
        f"{fm.base_url}/securitymanager/api/version",
        json={"version": "10.0.0", "fmosVersion": "1.2.3", "platformVersion": "9.9"},
    )
    requests_mock.get(
        f"{fm.base_url}/securitymanager/api/domain/1",
        json={"name": "d1", "description": "x"},
    )

    result = fm.auth("user", "pass")

    assert result is fm
    assert fm.version == "10.0.0"
    assert fm.domain_name == "d1"
    assert hasattr(fm, "sm")


def test_auth_cpl_does_not_log_the_login_reply(monkeypatch, requests_mock, caplog):
    monkeypatch.setattr(socket, "gethostbyname", lambda h: "127.0.0.1")
    fm = FiremonAPI("fake.example.com")
    requests_mock.post(
        f"{fm.base_url}:55555/api/login",
        json={"token": "placeholder-login-reply"},
    )
    # ControlPanel() sends this while it is being built (tests/apps/test_wiring.py).
    requests_mock.put(f"{fm.base_url}:55555/api/config/options", json={})

    with caplog.at_level("DEBUG", logger="firemon_api"):
        result = fm.auth_cpl("user", "placeholder-password")

    assert result is fm
    assert "placeholder-login-reply" not in caplog.text
    assert "placeholder-password" not in caplog.text


def test_the_timeout_argument_reaches_every_request(monkeypatch, requests_mock):
    monkeypatch.setattr(socket, "gethostbyname", lambda h: "127.0.0.1")
    fm = FiremonAPI("fake.example.com", timeout=3)
    requests_mock.post(
        f"{fm.base_url}/securitymanager/api/authentication/login", json={}
    )
    requests_mock.get(
        f"{fm.base_url}/securitymanager/api/version",
        json={"version": "10.0.0", "fmosVersion": "1.2.3", "platformVersion": "9.9"},
    )
    requests_mock.get(
        f"{fm.base_url}/securitymanager/api/domain/1",
        json={"name": "d1", "description": "x"},
    )

    fm.auth("user", "pass")

    assert [r.timeout for r in requests_mock.request_history] == [3, 3, 3]


def test_the_default_timeout_is_twenty_seconds(monkeypatch, requests_mock):
    monkeypatch.setattr(socket, "gethostbyname", lambda h: "127.0.0.1")
    fm = FiremonAPI("fake.example.com")
    requests_mock.post(
        f"{fm.base_url}/securitymanager/api/authentication/login", json={}
    )
    requests_mock.get(
        f"{fm.base_url}/securitymanager/api/version",
        json={"version": "10.0.0", "fmosVersion": "1.2.3", "platformVersion": "9.9"},
    )
    requests_mock.get(
        f"{fm.base_url}/securitymanager/api/domain/1",
        json={"name": "d1", "description": "x"},
    )

    fm.auth("user", "pass")

    assert {r.timeout for r in requests_mock.request_history} == {20}
