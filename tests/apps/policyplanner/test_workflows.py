from firemon_api.apps.policyplanner import Packets, Workflow, Workflows

WORKFLOW_CONFIG = {"id": 5, "name": "wf1", "createDateSortDir": False}


def test_workflow_parses_config_and_builds_tickets_endpoint(fake_app):
    wf = Workflow(dict(WORKFLOW_CONFIG), fake_app)
    assert wf.name == "wf1"
    assert isinstance(wf.tickets, Packets)


def test_workflow_save_sends_diff_as_put(fake_app, requests_mock):
    wf = Workflow(dict(WORKFLOW_CONFIG), fake_app)
    wf.name = "wf1-renamed"
    requests_mock.put(f"{wf._url}/config", json={})
    assert wf.save() is True


def test_workflow_save_noop_when_unchanged(fake_app):
    wf = Workflow(dict(WORKFLOW_CONFIG), fake_app)
    assert wf.save() is False


def test_workflow_disable_and_enable(fake_app, requests_mock):
    wf = Workflow(dict(WORKFLOW_CONFIG), fake_app)
    requests_mock.put(f"{wf._url}/disable", json={})
    assert wf.disable() is True
    requests_mock.put(f"{wf._url}/enable", json={})
    assert wf.enable() is True


def test_workflow_start_properties_and_tasks(fake_app, requests_mock):
    wf = Workflow(dict(WORKFLOW_CONFIG), fake_app)
    requests_mock.get(f"{wf._url}/start-properties", json={"foo": "bar"})
    assert wf.start_properties() == {"foo": "bar"}
    requests_mock.get(f"{wf._url}/tasks", json={"results": []})
    assert wf.tasks() == []


def test_workflows_create_posts_then_fetches(fake_api, fake_app, requests_mock):
    workflows = Workflows(fake_api, fake_app)
    requests_mock.post(
        f"{workflows.url}/plugin/com.fm.wf.pp/access-request", json={"id": 5}
    )
    requests_mock.get(f"{workflows.url}/5", json=WORKFLOW_CONFIG)
    wf = workflows.create("wf1")
    assert isinstance(wf, Workflow)
    assert wf.name == "wf1"


def test_workflows_default(fake_api, fake_app, requests_mock):
    workflows = Workflows(fake_api, fake_app)
    requests_mock.get(f"{workflows.url}/default", json=WORKFLOW_CONFIG)
    assert workflows.default().name == "wf1"


def test_workflows_default_returns_none_when_missing(fake_api, fake_app, requests_mock):
    workflows = Workflows(fake_api, fake_app)
    requests_mock.get(f"{workflows.url}/default", status_code=404)
    assert workflows.default() is None
