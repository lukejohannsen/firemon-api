import uuid

from firemon_api.apps.securitymanager.usertags import UserTag, UserTags

USER_TAG_CONFIG = {"id": 1, "name": "Production", "color": "#FF0000", "domainId": 1}


def test_usertag_save_sends_put_to_ep_url(fake_app, requests_mock):
    tag = UserTag(dict(USER_TAG_CONFIG), fake_app)
    tag.name = "Production-renamed"
    # save() is overridden here: PUT goes to the bare collection URL (self._ep_url),
    # not the per-id URL (self._url) that the base Record.save() would use.
    requests_mock.put(tag._ep_url, json={})
    assert tag.save() is True


def test_usertag_save_noop_when_unchanged(fake_app):
    tag = UserTag(dict(USER_TAG_CONFIG), fake_app)
    assert tag.save() is False


def test_usertags_get_by_id(fake_api, fake_app, requests_mock):
    tags = UserTags(fake_api, fake_app)
    requests_mock.get(f"{tags.url}/1", json=dict(USER_TAG_CONFIG))
    assert tags.get(1).name == "Production"


def test_usertags_filter_by_name_maps_to_q(fake_api, fake_app, requests_mock):
    tags = UserTags(fake_api, fake_app)
    requests_mock.get(tags.url, json=[dict(USER_TAG_CONFIG)])
    result = tags.filter(name="Production")
    assert result[0].name == "Production"


def test_usertags_filter_falls_back_to_base_filter_for_unrecognized_kwargs(
    fake_api, fake_app, requests_mock
):
    tags = UserTags(fake_api, fake_app)
    requests_mock.get(tags.url, json=[dict(USER_TAG_CONFIG)])
    result = tags.filter(mgmtip="1.2.3.4")
    assert result[0].name == "Production"


def test_usertags_create(fake_api, fake_app, requests_mock):
    tags = UserTags(fake_api, fake_app)
    requests_mock.post(tags.url, json=dict(USER_TAG_CONFIG))
    tag = tags.create("Production", description="Prod systems", color="#FF0000")
    assert tag.name == "Production"


def test_usertags_template(fake_api, fake_app):
    tags = UserTags(fake_api, fake_app)
    assert tags.template() == {
        "name": None,
        "description": None,
        "color": None,
        "sharedUserGroups": [],
    }


def test_usertags_associate(fake_api, fake_app, requests_mock):
    tags = UserTags(fake_api, fake_app)
    tag = UserTag(dict(USER_TAG_CONFIG), fake_app)
    requests_mock.put(f"{tags.app_url}/{tags.ep_name}/association", json=True)
    result = tags.associate(
        [tag], "NDNETWORK", uuid.UUID("123e4567-e89b-12d3-a456-426614174000")
    )
    assert result is True
