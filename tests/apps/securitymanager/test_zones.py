import pytest

from firemon_api.apps.securitymanager.zones import FmZones, Zone, Zones, ZonesError

ZONE_CONFIG = {"name": "trust", "deviceid": 21, "type": "ANY"}


def test_zones_all_sorted_by_deviceid(fake_api, fake_app, requests_mock):
    zones = Zones(fake_api, fake_app)
    requests_mock.get(
        f"{fake_app.domain_url}/zoneobject/paged-search",
        json=[{"name": "z1", "deviceid": 5}, {"name": "z2", "deviceid": 9}],
    )
    result = zones.all()
    assert [z.deviceid for z in result] == [9, 5]


def test_zones_all_scoped_to_device(fake_api, fake_app, requests_mock):
    zones = Zones(fake_api, fake_app, device_id=21)
    requests_mock.get(
        f"{fake_app.domain_url}/device/21/zoneobject/paged-search",
        json=[dict(ZONE_CONFIG)],
    )
    result = zones.all()
    assert isinstance(result[0], Zone)


def test_zones_get_by_name(fake_api, fake_app, requests_mock):
    zones = Zones(fake_api, fake_app)
    requests_mock.get(
        f"{fake_app.domain_url}/zoneobject/paged-search", json=[dict(ZONE_CONFIG)]
    )
    assert zones.get("trust").deviceid == 21


def test_zones_get_raises_when_not_found(fake_api, fake_app, requests_mock):
    zones = Zones(fake_api, fake_app)
    requests_mock.get(f"{fake_app.domain_url}/zoneobject/paged-search", json=[])
    with pytest.raises(ZonesError):
        zones.get("missing")


def test_fm_zones_all(fake_api, fake_app, requests_mock):
    fmzones = FmZones(fake_api, fake_app)
    requests_mock.get(fmzones.url, json=[{"id": 1, "name": "fmzone1"}])
    result = fmzones.all()
    assert result[0].name == "fmzone1"
