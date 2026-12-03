from firemon_api.apps.securitymanager.devicegroups import DeviceGroup, DeviceGroups

DEVICE_GROUP_CONFIG = {"id": 9, "name": "my group"}


def test_device_group_assign_and_unassign(fake_app, requests_mock):
    dg = DeviceGroup(dict(DEVICE_GROUP_CONFIG), fake_app)
    requests_mock.post(f"{dg._url}/device/21", json={})
    dg.assign(21)
    requests_mock.delete(f"{dg._url}/device/21", status_code=204)
    dg.unassign(21)


def test_device_group_devices(fake_app, requests_mock, device_config):
    dg = DeviceGroup(dict(DEVICE_GROUP_CONFIG), fake_app)
    requests_mock.get(f"{dg._url}/device", json=[device_config])
    devices = dg.devices()
    assert devices[0].name == "vSRX-2"


def test_device_group_rule_rec_devices(fake_app, requests_mock, device_config):
    dg = DeviceGroup(dict(DEVICE_GROUP_CONFIG), fake_app)
    requests_mock.put(f"{dg._url}/rulerec", json=[{"recs": [{"device": {"id": 21}}]}])
    # DeviceGroup.rule_rec_devices() re-fetches each recommended device via a
    # fresh Devices(self._app.api, self._app) endpoint -- domain_url + "/device".
    requests_mock.get(f"{fake_app.domain_url}/device/21", json=device_config)
    result = dg.rule_rec_devices(requirement={"foo": "bar"})
    assert result[0].name == "vSRX-2"


def test_device_groups_get_by_id(fake_api, fake_app, requests_mock):
    dgs = DeviceGroups(fake_api, fake_app)
    requests_mock.get(f"{dgs.url}/9", json=DEVICE_GROUP_CONFIG)
    assert dgs.get(9).name == "my group"


def test_device_groups_get_by_name(fake_api, fake_app, requests_mock):
    dgs = DeviceGroups(fake_api, fake_app)
    requests_mock.get(f"{dgs.url}/name/my group", json=DEVICE_GROUP_CONFIG)
    assert dgs.get("my group").name == "my group"
