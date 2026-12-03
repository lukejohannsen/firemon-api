import pytest

from firemon_api.apps.orchestration import (
    OrcChanges,
    OrcChangeRequest,
    OrchRuleRecommendation,
)


def test_orc_changes_filter_requires_status(fake_api, fake_app):
    changes = OrcChanges(fake_api, fake_app)
    with pytest.raises(ValueError):
        changes.filter()


def test_orc_changes_filter_by_status(fake_api, fake_app, requests_mock):
    changes = OrcChanges(fake_api, fake_app)
    requests_mock.get(changes.url, json={"results": [{"id": 1}]})
    result = changes.filter(status="PENDING")
    assert isinstance(result[0], OrcChangeRequest)


def test_orc_changes_device_rule_rec(fake_api, fake_app, requests_mock):
    changes = OrcChanges(fake_api, fake_app)
    # device_rule_rec builds its Request off self.domain_url directly (not self.url).
    requests_mock.put(f"{changes.domain_url}/change/device/7/rulerec", json={})
    result = changes.device_rule_rec(7, requirement={"foo": "bar"})
    assert isinstance(result, OrchRuleRecommendation)


def test_orc_changes_rule_rec(fake_api, fake_app, requests_mock):
    changes = OrcChanges(fake_api, fake_app)
    requests_mock.post(f"{changes.domain_url}/change/rulerec", json={})
    result = changes.rule_rec(requirement={"foo": "bar"})
    assert isinstance(result, OrchRuleRecommendation)
