import pytest

from firemon_api.apps.securitymanager.users import (
    Permission,
    User,
    UserGroup,
    UserGroups,
    Users,
    UsersError,
)

USER_CONFIG = {"id": 1, "username": "firemon", "enabled": True, "locked": False}
USER_GROUP_CONFIG = {"id": 3, "name": "admins"}


def test_user_set_password(fake_app, requests_mock):
    user = User(dict(USER_CONFIG), fake_app)
    requests_mock.put(f"{user._url}/password", json={})
    assert user.set_password("newpass") == {}


def test_users_all(fake_api, fake_app, requests_mock):
    users = Users(fake_api, fake_app)
    requests_mock.get(users.url, json=[dict(USER_CONFIG)])
    result = users.all()
    assert result[0].username == "firemon"


def test_users_get_by_id(fake_api, fake_app, requests_mock):
    users = Users(fake_api, fake_app)
    requests_mock.get(f"{users.url}/1", json=dict(USER_CONFIG))
    assert users.get(1).username == "firemon"


def test_users_get_by_username(fake_api, fake_app, requests_mock):
    users = Users(fake_api, fake_app)
    requests_mock.get(users.url, json=[dict(USER_CONFIG)])
    assert users.get("firemon").username == "firemon"


def test_users_get_by_username_raises_when_not_found(fake_api, fake_app, requests_mock):
    users = Users(fake_api, fake_app)
    requests_mock.get(users.url, json=[])
    with pytest.raises(UsersError):
        users.get("nonexistent")


def test_users_create(fake_api, fake_app, requests_mock):
    users = Users(fake_api, fake_app)
    requests_mock.post(users.url, json=dict(USER_CONFIG))
    assert users.create({"username": "firemon"}).username == "firemon"


def test_users_create_system_user_uses_app_url(fake_api, fake_app, requests_mock):
    users = Users(fake_api, fake_app)
    # system_user=True targets app_url + "/user" directly, not the domain-scoped
    # users.url (self.url), since system users aren't domain-scoped.
    requests_mock.post(f"{users.app_url}/user", json=dict(USER_CONFIG))
    assert users.create({"username": "firemon"}, system_user=True).username == "firemon"


def test_users_template(fake_api, fake_app):
    users = Users(fake_api, fake_app)
    template = users.template()
    assert template["username"] is None
    assert template["enabled"] is True
    assert template["authType"] == "LOCAL"


def test_user_group_permission_list(fake_app, requests_mock):
    ug = UserGroup(dict(USER_GROUP_CONFIG), fake_app)
    requests_mock.get(
        f"{fake_app.domain_url}/permissiondefinition",
        json=[{"permissions": [{"id": 1}, {"id": 2}]}],
    )
    perms = ug.permission_list()
    assert [p.id for p in perms] == [1, 2]
    assert all(isinstance(p, Permission) for p in perms)


def test_user_group_permission_show(fake_app, requests_mock):
    ug = UserGroup(dict(USER_GROUP_CONFIG), fake_app)
    requests_mock.get(f"{ug._url}/permissions", json=[{"id": 5}])
    perms = ug.permission_show()
    assert perms[0].id == 5


def test_user_group_permission_set_and_unset(fake_app, requests_mock):
    ug = UserGroup(dict(USER_GROUP_CONFIG), fake_app)
    requests_mock.post(f"{ug._url}/permission/5", json={})
    ug.permission_set(5)
    requests_mock.delete(f"{ug._url}/permission/5", status_code=204)
    ug.permission_unset(5)


def test_user_groups_all(fake_api, fake_app, requests_mock):
    ugs = UserGroups(fake_api, fake_app)
    requests_mock.get(ugs.url, json=[dict(USER_GROUP_CONFIG)])
    result = ugs.all()
    assert result[0].name == "admins"
