import io

import pytest

from firemon_api.apps.securitymanager.devicepacks import (
    ArtifactFile,
    DevicePack,
    DevicePackError,
    DevicePacks,
)

DEVICE_PACK_CONFIG = {
    "id": 105,
    "groupId": "com.fm.sdk.dp",
    "artifactId": "juniper_srx",
    "deviceName": "Juniper SRX",
    "type": "FIREWALL",
    "deviceType": "FIREWALL",
    "version": "1.24.10",
}


def test_device_pack_parses_config_and_builds_artifacts(fake_app):
    dp = DevicePack(dict(DEVICE_PACK_CONFIG, artifacts=[{"name": "dc.zip"}]), fake_app)
    assert dp.name == "juniper_srx"
    assert dp._url.endswith("/plugin/com.fm.sdk.dp/juniper_srx")
    assert len(dp.artifacts) == 1
    assert isinstance(dp.artifacts[0], ArtifactFile)


def test_device_pack_layout(fake_app, requests_mock):
    dp = DevicePack(dict(DEVICE_PACK_CONFIG, artifacts=[]), fake_app)
    requests_mock.post(f"{dp._url}/layout", json={"ok": True})
    assert dp.layout() == {"ok": True}


def test_device_pack_get_artifact_blob(fake_app, requests_mock):
    dp = DevicePack(dict(DEVICE_PACK_CONFIG, artifacts=[]), fake_app)
    requests_mock.get(f"{dp._url}/dc.zip", content=b"zipbytes")
    assert dp.get("dc.zip") == b"zipbytes"


def test_device_pack_template_builds_extended_settings_from_layout(
    fake_app, requests_mock
):
    dp = DevicePack(dict(DEVICE_PACK_CONFIG, artifacts=[]), fake_app)
    requests_mock.post(
        f"{dp._url}/layout",
        json=[
            {"key": "password", "defaultValue": "secret"},
            {"key": "advanced.timeout", "defaultValue": 30},
        ],
    )
    template = dp.template()
    assert template["devicePack"]["artifactId"] == "juniper_srx"
    assert template["extendedSettingsJson"]["password"] == "secret"
    assert template["extendedSettingsJson"]["advanced"]["timeout"] == 30


def test_device_pack_template_handles_missing_layout(fake_app, requests_mock):
    dp = DevicePack(dict(DEVICE_PACK_CONFIG, artifacts=[]), fake_app)
    requests_mock.post(f"{dp._url}/layout", status_code=404)
    assert dp.template()["extendedSettingsJson"] == {}


def test_artifact_file_get(fake_app, requests_mock):
    dp = DevicePack(dict(DEVICE_PACK_CONFIG, artifacts=[{"name": "dc.zip"}]), fake_app)
    artifact = dp.artifacts[0]
    requests_mock.get(artifact._url, content=b"filebytes")
    assert artifact.get() == b"filebytes"


def test_device_packs_all(fake_api, fake_app, requests_mock):
    dps = DevicePacks(fake_api, fake_app)
    requests_mock.get(
        f"{dps.url}/list/DEVICE_PACK", json=[dict(DEVICE_PACK_CONFIG, artifacts=[])]
    )
    assert isinstance(dps.all()[0], DevicePack)


def test_device_packs_get_by_artifact_id(fake_api, fake_app, requests_mock):
    dps = DevicePacks(fake_api, fake_app)
    requests_mock.get(
        f"{dps.url}/list/DEVICE_PACK", json=[dict(DEVICE_PACK_CONFIG, artifacts=[])]
    )
    assert dps.get("juniper_srx").artifactId == "juniper_srx"


def test_device_packs_get_raises_when_not_found(fake_api, fake_app, requests_mock):
    dps = DevicePacks(fake_api, fake_app)
    requests_mock.get(f"{dps.url}/list/DEVICE_PACK", json=[])
    with pytest.raises(DevicePackError):
        dps.get("nonexistent")


def test_device_packs_upload(fake_api, fake_app, requests_mock):
    dps = DevicePacks(fake_api, fake_app)
    requests_mock.post(dps.url, json={"ok": True})
    assert dps.upload(b"jarbytes") == {"ok": True}
    body = requests_mock.last_request.body
    assert b'name="file"' in body
    assert b'form-data; name="file"; filename="devicepack.jar"' in body
    assert b"application/java-archive" in body
    assert b"jarbytes" in body


def test_device_packs_upload_tuple_keeps_filename(fake_api, fake_app, requests_mock):
    dps = DevicePacks(fake_api, fake_app)
    requests_mock.post(dps.url, json={"ok": True})
    assert dps.upload(("srx.jar", io.BytesIO(b"jarbytes"))) == {"ok": True}
    body = requests_mock.last_request.body
    assert b'name="file"; filename="srx.jar"' in body
    assert b"application/java-archive" in body
