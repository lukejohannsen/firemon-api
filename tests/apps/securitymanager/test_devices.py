from firemon_api.apps.securitymanager.access_path import AccessPath
from firemon_api.apps.securitymanager.devices import Device, Devices
from firemon_api.apps.securitymanager.revisions import NormalizedData, Revision
from firemon_api.apps.securitymanager.rulerec import RuleRecommendation


def test_device_parses_config_and_builds_child_endpoints(fake_app, device_config):
    dev = Device(device_config, fake_app)
    assert dev.name == "vSRX-2"
    assert dev.devicePack.id == 105
    assert dev.collectionconfigs is not None
    assert dev.revisions is not None


def test_devices_get_by_id(fake_api, fake_app, device_config, requests_mock):
    devices = Devices(fake_api, fake_app)
    requests_mock.get(f"{devices.url}/21", json=device_config)
    dev = devices.get(21)
    assert isinstance(dev, Device)
    assert dev.name == "vSRX-2"


def test_devices_get_by_name(fake_api, fake_app, device_config, requests_mock):
    devices = Devices(fake_api, fake_app)
    requests_mock.get(f"{devices.url}/name/vSRX-2", json=device_config)
    assert devices.get("vSRX-2").name == "vSRX-2"


def test_devices_create(fake_api, fake_app, device_config, requests_mock):
    devices = Devices(fake_api, fake_app)
    requests_mock.post(devices.url, json=device_config)
    dev = devices.create({"name": "vSRX-2"})
    assert dev.id == 21


def test_device_save_sends_diff_as_put(fake_app, requests_mock, device_config):
    dev = Device(device_config, fake_app)
    dev.name = "vSRX-2-renamed"
    requests_mock.put(dev._url, json={})
    assert dev.save() is True


def test_device_save_noop_when_unchanged(fake_app, device_config):
    dev = Device(device_config, fake_app)
    assert dev.save() is False


def test_device_update_calls_save(fake_app, requests_mock, device_config):
    dev = Device(device_config, fake_app)
    requests_mock.put(dev._url, json={})
    assert dev.update({"name": "renamed"}) is True
    assert dev.name == "renamed"


def test_device_delete(fake_app, requests_mock, device_config):
    dev = Device(device_config, fake_app)
    requests_mock.delete(dev._url, status_code=204)
    assert dev.delete() is True


def test_device_apa_starting_interface(fake_app, requests_mock, device_config):
    dev = Device(device_config, fake_app)
    requests_mock.put(
        f"{dev._url}/apa/starting-interface", json=[{"intfName": "ethernet1/1"}]
    )
    result = dev.apa_starting_interface(
        source_ip="1.1.1.1", dest_ip="2.2.2.2", protocol=6
    )
    assert result[0]["intfName"] == "ethernet1/1"


def test_device_apa_with_explicit_interface(fake_app, requests_mock, device_config):
    dev = Device(device_config, fake_app)
    requests_mock.put(
        f"{dev._url}/apa",
        json={"startingEvent": {"id": 1, "ipPacketResult": {"action": "ACCEPT"}}},
    )
    path = dev.apa(
        source_ip="1.1.1.1", dest_ip="2.2.2.2", protocol=6, interface="ethernet1/1"
    )
    assert isinstance(path, AccessPath)
    assert path.paths[0]["packet_result"] == {"action": "ACCEPT"}


def test_device_rev_export(fake_app, requests_mock, device_config):
    dev = Device(device_config, fake_app)
    requests_mock.get(f"{dev._url}/export", content=b"zipbytes")
    assert dev.rev_export() == b"zipbytes"


def test_device_rev_export_raw(fake_app, requests_mock, device_config):
    dev = Device(device_config, fake_app)
    requests_mock.get(f"{dev._url}/export/config", content=b"rawbytes")
    assert dev.rev_export(meta=False) == b"rawbytes"


def test_device_config_import(fake_app, requests_mock, device_config):
    dev = Device(device_config, fake_app)
    requests_mock.post(f"{dev._url}/rev", json={"ok": True})
    result = dev.config_import(
        [("f.txt", ("f.txt", b"data", "text/plain"))], change_user="tester"
    )
    assert result == {"ok": True}


def test_device_support_import(fake_app, requests_mock, device_config):
    dev = Device(device_config, fake_app)
    requests_mock.post(f"{dev._url}/import", json={"ok": True})
    assert dev.support_import(b"zipbytes") == {"ok": True}


def test_device_retrieval_exec(fake_app, requests_mock, device_config):
    dev = Device(device_config, fake_app)
    requests_mock.post(f"{dev._url}/manualretrieval", json={"ok": True})
    assert dev.retrieval_exec() == {"ok": True}


def test_device_rule_usage(fake_app, requests_mock, device_config):
    dev = Device(device_config, fake_app)
    requests_mock.get(f"{dev._url}/ruleusagestat/total", json={"totalHits": 5})
    assert dev.rule_usage() == {"totalHits": 5}


def test_device_nd_problem(fake_app, requests_mock, device_config):
    dev = Device(device_config, fake_app)
    # nd_problem() builds its Request off self._app_url directly, not self._url.
    requests_mock.get(f"{fake_app.app_url}/device/21/nd/problem", json={"problems": []})
    assert dev.nd_problem() == {"problems": []}


def test_device_nd_latest_get(fake_app, requests_mock, device_config):
    dev = Device(device_config, fake_app)
    requests_mock.get(f"{dev._url}/rev/latest/nd/all", json={"revisionId": 77})
    nd = dev.nd_latest_get()
    assert isinstance(nd, NormalizedData)
    assert nd.revisionId == 77


def test_device_rev_latest_get(fake_app, requests_mock, device_config):
    dev = Device(device_config, fake_app)
    requests_mock.get(
        f"{dev._url}/rev/latest", json={"id": 50, "domainId": 1, "deviceId": 21}
    )
    # Revision.__init__ itself fires a second real request (_files_load) for its
    # attached file descriptors -- must be mocked too or construction raises.
    requests_mock.get(f"{fake_app.app_url}/rev/50/nd/file", json=[])
    rev = dev.rev_latest_get()
    assert isinstance(rev, Revision)
    assert rev.id == 50


def test_device_ssh_key_remove(fake_app, requests_mock, device_config):
    dev = Device(device_config, fake_app)
    requests_mock.put(f"{dev._url}/sshhostkey", json={})
    dev.ssh_key_remove()


def test_device_capabilities(fake_app, requests_mock, device_config):
    dev = Device(device_config, fake_app)
    requests_mock.get(f"{dev._url}/capabilities", json={"foo": "bar"})
    assert dev.capabilities() == {"foo": "bar"}


def test_device_status(fake_app, requests_mock, device_config):
    dev = Device(device_config, fake_app)
    requests_mock.get(f"{dev._url}/status", json={"status": "MANAGED"})
    assert dev.status() == {"status": "MANAGED"}


def test_device_health(fake_app, requests_mock, device_config):
    dev = Device(device_config, fake_app)
    requests_mock.get(f"{dev._url}/health", json={"testSuites": [{"name": "x"}]})
    assert dev.health() == [{"name": "x"}]


def test_device_license_add(fake_app, requests_mock, device_config):
    dev = Device(device_config, fake_app)
    requests_mock.post(f"{fake_app.domain_url}/device/license/21/product/SM", json=True)
    assert dev.license_add("SM") is True


def test_device_license_add_returns_true_when_already_licensed(
    fake_app, requests_mock, device_config
):
    dev = Device(device_config, fake_app)
    requests_mock.post(
        f"{fake_app.domain_url}/device/license/21/product/SM", status_code=409
    )
    assert dev.license_add("SM") is True


def test_device_license_del(fake_app, requests_mock, device_config):
    dev = Device(device_config, fake_app)
    requests_mock.delete(
        f"{fake_app.domain_url}/device/license/21/product/SM", status_code=204
    )
    assert dev.license_del("SM") is True


def test_device_ruledoc_update(fake_app, requests_mock, device_config):
    dev = Device(device_config, fake_app)
    requests_mock.put(f"{dev._url}/ruledoc", json={"ok": True})
    assert dev.ruledoc_update({"some": "config"}) == {"ok": True}


def test_device_ruledoc_get(fake_app, requests_mock, device_config):
    dev = Device(device_config, fake_app)
    requests_mock.get(f"{dev._url}/rule/abc-123/ruledoc", json={"doc": "x"})
    assert dev.ruledoc_get("abc-123") == {"doc": "x"}


def test_device_rule_rec(fake_app, requests_mock, device_config):
    dev = Device(device_config, fake_app)
    requests_mock.put(f"{dev._url}/rulerec", json={})
    result = dev.rule_rec({"some": "requirement"})
    assert isinstance(result, RuleRecommendation)
