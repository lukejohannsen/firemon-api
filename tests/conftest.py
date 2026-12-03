import types

import pytest
import requests


@pytest.fixture
def session():
    s = requests.Session()
    s.verify = True
    return s


@pytest.fixture
def fake_api(session):
    """Stands in for FiremonAPI wherever code only reads .session/.base_url/.domain_id
    (BaseEndpoint.__init__ in core/endpoint.py; App.__init__ in core/app.py).

    ._cpl_proxy is required by ControlPanel.__init__ (apps/__init__.py), which branches
    on it to pick the port-55555 URL vs. the __fmos-cpl__ proxy URL.
    """
    return types.SimpleNamespace(
        session=session,
        base_url="https://fake.example.com",
        domain_id=1,
        _cpl_proxy=False,
    )


@pytest.fixture
def fake_app(session, fake_api):
    """Stands in for App wherever code only reads .session/.base_url/.app_url/.domain_url
    (BaseRecord.__init__ in core/response.py; BaseEndpoint.__init__ in core/endpoint.py).

    .api must be a real fake_api double (not just a session/domain_id stub) because
    Device.__init__ builds child Endpoints via `CollectionConfigs(self._app.api, ...)`,
    and BaseEndpoint.__init__ reads api.session AND api.base_url.
    """
    return types.SimpleNamespace(
        session=session,
        base_url="https://fake.example.com",
        app_url="https://fake.example.com/securitymanager/api",
        domain_url="https://fake.example.com/securitymanager/api/domain/1",
        api=fake_api,
    )


@pytest.fixture
def device_config():
    """Minimal-but-valid Device JSON. devicePack.id is required -- Device.__init__
    builds child Endpoints from config["devicePack"]["id"] (apps/securitymanager/devices.py).
    """
    return {
        "id": 21,
        "domainId": 1,
        "name": "vSRX-2",
        "description": "regression test SRX",
        "devicePack": {
            "id": 105,
            "groupId": "com.fm.sdk.dp",
            "artifactId": "juniper_srx",
            "deviceName": "Juniper SRX",
            "artifacts": [],
        },
        "extendedSettingsJson": {"password": "secret"},
        "parents": [],
        "children": [],
    }
