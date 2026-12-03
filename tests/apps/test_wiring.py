from firemon_api.apps import (
    ControlPanel,
    Orchestration,
    PolicyOptimizer,
    PolicyPlanner,
    SecurityManager,
)
from firemon_api.apps.securitymanager import (
    CentralSyslogConfigs,
    CentralSyslogs,
    CollectionConfigs,
    Collectors,
    CollectorGroups,
    DeviceClusters,
    DeviceGroups,
    Devices,
    DevicePacks,
    ElasticSearch,
    License,
    Logging,
    Maps,
    NetworkSegments,
    NetworkSegmentNodes,
    Revisions,
    Users,
    UserGroups,
    UserTags,
    Routes,
    Siql,
    Zones,
    FmZones,
)
from firemon_api.apps.orchestration import OrcChanges
from firemon_api.apps.policyplanner import SiqlPP, Tasks, Workflows
from firemon_api.apps.controlpanel import CertAuth, Cleanup, Config, Database, DiagPkg


def test_security_manager_wires_up_endpoints(fake_api):
    sm = SecurityManager(fake_api)
    expected = {
        "centralsyslogconfigs": CentralSyslogConfigs,
        "centralsyslogs": CentralSyslogs,
        "collectionconfigs": CollectionConfigs,
        "collectors": Collectors,
        "collectorgroups": CollectorGroups,
        "deviceclusters": DeviceClusters,
        "devicegroups": DeviceGroups,
        "devices": Devices,
        "dp": DevicePacks,
        "es": ElasticSearch,
        "license": License,
        "logging": Logging,
        "maps": Maps,
        "networksegments": NetworkSegments,
        "networksegmentnodes": NetworkSegmentNodes,
        "revisions": Revisions,
        "users": Users,
        "usergroups": UserGroups,
        "usertags": UserTags,
        "routes": Routes,
        "siql": Siql,
        "zones": Zones,
        "fmzones": FmZones,
    }
    for attr, cls in expected.items():
        assert isinstance(getattr(sm, attr), cls), attr


def test_orchestration_wires_up_endpoints(fake_api):
    orch = Orchestration(fake_api)
    assert isinstance(orch.changes, OrcChanges)


def test_policy_optimizer_has_no_endpoints(fake_api):
    po = PolicyOptimizer(fake_api)
    assert po.name == "policyoptimizer"


def test_policy_planner_wires_up_endpoints(fake_api):
    pp = PolicyPlanner(fake_api)
    assert isinstance(pp.siql, SiqlPP)
    assert isinstance(pp.tasks, Tasks)
    assert isinstance(pp.workflows, Workflows)


def test_control_panel_wires_up_endpoints(fake_api, requests_mock):
    # Config.__init__ (controlpanel/config.py) calls self.options(), which fires a
    # real PUT to <app_url>/config/options -- must be mocked or ControlPanel()
    # construction makes a live network call.
    requests_mock.put("https://fake.example.com:55555/api/config/options", json={})
    cpl = ControlPanel(fake_api)
    assert isinstance(cpl.ca, CertAuth)
    assert isinstance(cpl.cleanup, Cleanup)
    assert isinstance(cpl.config, Config)
    assert isinstance(cpl.db, Database)
    assert isinstance(cpl.diagpkg, DiagPkg)


def test_control_panel_uses_port_55555_url_by_default(fake_api, requests_mock):
    requests_mock.put("https://fake.example.com:55555/api/config/options", json={})
    cpl = ControlPanel(fake_api)
    assert cpl.app_url == "https://fake.example.com:55555/api"
    assert cpl.domain_url is None


def test_control_panel_uses_proxy_url_when_cpl_proxy(fake_api, requests_mock):
    fake_api._cpl_proxy = True
    requests_mock.put(
        "https://fake.example.com/__fmos-cpl__/api/config/options", json={}
    )
    cpl = ControlPanel(fake_api)
    assert cpl.app_url == "https://fake.example.com/__fmos-cpl__/api"
