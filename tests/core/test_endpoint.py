import pytest

from firemon_api.core.endpoint import Endpoint
from firemon_api.core.response import Record


class Widget(Record):
    pass


class Widgets(Endpoint):
    ep_name = "widget"


def test_endpoint_all(fake_api, fake_app, requests_mock):
    ep = Widgets(fake_api, fake_app, record=Widget)
    requests_mock.get(ep.url, json={"results": [{"id": 1}, {"id": 2}]})
    assert [w.id for w in ep.all()] == [1, 2]


def test_endpoint_get_by_id(fake_api, fake_app, requests_mock):
    ep = Widgets(fake_api, fake_app, record=Widget)
    requests_mock.get(f"{ep.url}/1", json={"id": 1, "name": "one"})
    assert ep.get(1).name == "one"


def test_endpoint_get_raises_on_multiple_filter_matches(
    fake_api, fake_app, requests_mock
):
    ep = Widgets(fake_api, fake_app, record=Widget)
    requests_mock.get(ep.url, json={"results": [{"id": 1}, {"id": 2}]})
    with pytest.raises(ValueError):
        ep.get(name="dup")


def test_endpoint_create(fake_api, fake_app, requests_mock):
    ep = Widgets(fake_api, fake_app, record=Widget)
    requests_mock.post(ep.url, json={"id": 1, "name": "created"})
    assert ep.create(name="created").name == "created"


def test_endpoint_count(fake_api, fake_app, requests_mock):
    ep = Widgets(fake_api, fake_app, record=Widget)
    requests_mock.get(ep.url, json={"total": 7})
    assert ep.count() == 7


def test_make_filters(fake_api, fake_app):
    ep = Widgets(fake_api, fake_app, record=Widget)
    assert ep._make_filters({"name": "foo", "id": 1}) == {
        "filter": ["name=foo", "id=1"]
    }


def test_filter_with_positional_arg_becomes_name_filter(
    fake_api, fake_app, requests_mock
):
    ep = Widgets(fake_api, fake_app, record=Widget)
    requests_mock.get(ep.url, json={"results": [{"id": 1, "name": "foo"}]})
    assert ep.filter("foo")[0].name == "foo"


def test_filter_without_args_raises(fake_api, fake_app):
    ep = Widgets(fake_api, fake_app, record=Widget)
    with pytest.raises(ValueError):
        ep.filter()


def test_endpoint_cpl_builds_url(fake_api, fake_app):
    from firemon_api.core.endpoint import EndpointCpl

    class Widgets2(EndpointCpl):
        ep_name = "widget"

    ep = Widgets2(fake_api, fake_app)
    assert ep.url.endswith("/widget")
