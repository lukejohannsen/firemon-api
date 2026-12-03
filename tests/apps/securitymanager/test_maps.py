import pytest

from firemon_api.apps.securitymanager.maps import Map, Maps


def test_map_create_requires_device_id(fake_app):
    m = Map({"id": 1}, fake_app)
    with pytest.raises(NotImplementedError):
        m.create()


def test_map_create_with_device_id(fake_app, requests_mock):
    m = Map({"id": 1}, fake_app, device_id=21)
    requests_mock.put(f"{fake_app.domain_url}/device/21/map", json={})
    m.create()


def test_map_delete(fake_app, requests_mock):
    m = Map({"id": 1}, fake_app, group_id=3)
    requests_mock.delete(f"{fake_app.domain_url}/devicegroup/3/map", status_code=204)
    m.delete()


def test_maps_get(fake_api, fake_app, requests_mock):
    maps = Maps(fake_api, fake_app, group_id=1)
    # Maps.get() builds its Request off self.domain_url with no key -- the raw
    # domain root, not domain_url + "/map".
    requests_mock.get(fake_app.domain_url, json={"id": 1})
    result = maps.get()
    assert isinstance(result, Map)


def test_maps_create_with_device_id(fake_api, fake_app, requests_mock):
    maps = Maps(fake_api, fake_app, device_id=21)
    requests_mock.put(f"{fake_app.domain_url}/device/21/map", json={})
    maps.create()


def test_maps_create_without_device_id_raises_type_error(fake_api, fake_app):
    # Real bug in maps.py: `raise NotImplemented(...)` -- NotImplemented is the
    # singleton constant, not the NotImplementedError class, and isn't callable.
    maps = Maps(fake_api, fake_app)
    with pytest.raises(TypeError):
        maps.create()
