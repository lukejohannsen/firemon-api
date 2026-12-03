from firemon_api.core.utils import Hashabledict, _find_dicts_with_key, _build_dict


def test_hashabledict_is_hashable_and_still_a_dict():
    d = Hashabledict({"a": 1, "b": 2})
    assert hash(d) == hash(frozenset(d))
    assert d["a"] == 1


def test_find_dicts_with_key_searches_nested_dicts_and_lists():
    data = {"a": {"b": {"target": 1}}, "c": [{"target": 2}, {"other": 3}]}
    found = list(_find_dicts_with_key("target", data))
    assert {"target": 1} in found
    assert {"target": 2} in found
    assert len(found) == 2


def test_find_dicts_with_key_no_match_returns_empty():
    assert list(_find_dicts_with_key("missing", {"a": 1})) == []


def test_build_dict_indexes_by_key_and_records_position():
    seq = [{"id": "a", "val": 1}, {"id": "b", "val": 2}]
    result = _build_dict(seq, "id")
    assert result["a"] == {"id": "a", "val": 1, "index": 0}
    assert result["b"]["index"] == 1
