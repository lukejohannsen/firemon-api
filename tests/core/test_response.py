import types

import pytest

from firemon_api.core.response import Record, JsonField, get_return


class Widget(Record):
    _ep_name = "widget"


def test_record_parses_nested_dict_as_record(fake_app):
    w = Widget(
        {"id": 1, "name": "widget-1", "meta": {"id": 2, "name": "meta"}}, fake_app
    )
    assert w.name == "widget-1"
    assert isinstance(w.meta, Record)
    assert w.meta.name == "meta"


def test_json_field_stays_raw_dict(fake_app):
    class W2(Record):
        extra = JsonField

    w = W2({"id": 1, "extra": {"a": 1}}, fake_app)
    assert w.extra == {"a": 1}
    assert not isinstance(w.extra, Record)


@pytest.mark.parametrize(
    "lookup,expected",
    [({"name": "foo", "id": 5}, "foo"), ({"id": 5}, 5), ("literal", "literal")],
)
def test_get_return(lookup, expected):
    assert get_return(lookup) == expected


def test_record_delete_calls_delete_endpoint(fake_app, requests_mock):
    w = Widget({"id": 1, "name": "widget-1"}, fake_app)
    requests_mock.delete(w._url, status_code=204)
    assert w.delete() is True


def test_record_save_noop_when_unchanged(fake_app, requests_mock):
    w = Widget({"id": 1, "name": "widget-1"}, fake_app)
    # No PUT registered: save() must not fire a request when nothing changed.
    assert w.save() is False


def test_record_iter_and_dict_cast(fake_app):
    w = Widget(
        {"id": 1, "name": "widget-1", "meta": {"id": 2, "name": "meta"}}, fake_app
    )
    d = dict(w)
    assert d["name"] == "widget-1"
    assert d["meta"] == {"id": 2, "name": "meta"}


def test_record_equality_and_hash(fake_app):
    a = Widget({"id": 1, "name": "widget-1"}, fake_app)
    b = Widget({"id": 1, "name": "widget-1"}, fake_app)
    c = Widget({"id": 2, "name": "widget-2"}, fake_app)
    assert a == b and hash(a) == hash(b)
    assert a != c


def test_attr_set_and_unset(fake_app):
    w = Widget({"id": 1, "name": "widget-1"}, fake_app)
    w.attr_set("description", "new description")
    assert w.description == "new description"
    w.attr_unset("description")
    assert not hasattr(w, "description")


def test_record_update_sets_attrs_and_saves(fake_app, requests_mock):
    w = Widget({"id": 1, "name": "widget-1"}, fake_app)
    requests_mock.put(w._url, json={})
    assert w.update({"name": "widget-2"}) is True
    assert w.name == "widget-2"


def test_list_of_dicts_with_id_parsed_as_records(fake_app):
    w = Widget(
        {
            "id": 1,
            "name": "widget-1",
            "children": [{"id": 2, "name": "c1"}, {"id": 3, "name": "c2"}],
        },
        fake_app,
    )
    assert [c.name for c in w.children] == ["c1", "c2"]
    assert all(isinstance(c, Record) for c in w.children)


def test_base_record_falls_back_to_private_attrs_when_app_has_no_session():
    app_double = types.SimpleNamespace(
        session=None,
        _session=None,
        _base_url="https://fake.example.com",
        _app_url="https://fake.example.com/securitymanager/api",
        _domain_url="https://fake.example.com/securitymanager/api/domain/1",
    )
    w = Widget({"id": 1, "name": "widget-1"}, app_double)
    assert w._base_url == "https://fake.example.com"
