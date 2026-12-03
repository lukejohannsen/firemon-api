import pytest

from firemon_api.apps.securitymanager.routes import Route, Routes, RoutesError

ROUTE_CONFIG = {"matchId": "abc-123", "deviceid": 21, "destination": "10.0.0.0/8"}


def test_routes_all_sorted_by_deviceid(fake_api, fake_app, requests_mock):
    routes = Routes(fake_api, fake_app)
    requests_mock.get(
        f"{fake_app.domain_url}/routeobject/paged-search",
        json=[{"matchId": "a", "deviceid": 5}, {"matchId": "b", "deviceid": 9}],
    )
    result = routes.all()
    assert [r.deviceid for r in result] == [9, 5]


def test_routes_all_scoped_to_device(fake_api, fake_app, requests_mock):
    routes = Routes(fake_api, fake_app, device_id=21)
    requests_mock.get(
        f"{fake_app.domain_url}/device/21/routeobject/paged-search",
        json=[dict(ROUTE_CONFIG)],
    )
    result = routes.all()
    assert isinstance(result[0], Route)


def test_routes_get_by_match_id(fake_api, fake_app, requests_mock):
    routes = Routes(fake_api, fake_app)
    requests_mock.get(
        f"{fake_app.domain_url}/routeobject/paged-search", json=[dict(ROUTE_CONFIG)]
    )
    assert routes.get("abc-123").deviceid == 21


def test_routes_get_raises_when_not_found(fake_api, fake_app, requests_mock):
    routes = Routes(fake_api, fake_app)
    requests_mock.get(f"{fake_app.domain_url}/routeobject/paged-search", json=[])
    with pytest.raises(RoutesError):
        routes.get("missing")
