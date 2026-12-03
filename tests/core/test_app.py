from firemon_api.core.app import App, DynamicApi


class DummyApp(App):
    name = "widgetapp"


def test_app_builds_urls_from_api(fake_api):
    app = DummyApp(fake_api)
    assert app.app_url == "https://fake.example.com/widgetapp/api"
    assert app.domain_url == "https://fake.example.com/widgetapp/api/domain/1"


def test_app_request_builds_request_without_executing_http(fake_api):
    app = DummyApp(fake_api)
    req = app.request(key="device", use_domain=True)
    assert req.base == app.domain_url
    assert req.url == f"{app.domain_url}/device"


def test_app_request_defaults_to_app_url(fake_api):
    app = DummyApp(fake_api)
    req = app.request(key="device")
    assert req.base == app.app_url


def test_app_get_api(fake_api, requests_mock):
    app = DummyApp(fake_api)
    requests_mock.get(f"{app.app_url}/openapi.json", json={"paths": {}})
    assert app.get_api() == {"paths": {}}


def test_dynamic_api_builds_methods_from_openapi_paths(fake_api, requests_mock):
    app = DummyApp(fake_api)
    spec = {"paths": {"/widget/{id}": {"get": {"operationId": "get_widget_by_id"}}}}
    dynamic = DynamicApi(spec, fake_api.session, app.app_url)
    assert hasattr(dynamic, "get_widget_by_id")

    requests_mock.get(f"{app.app_url}/widget/5", json={"id": 5})
    assert dynamic.get_widget_by_id(id=5) == {"id": 5}


def test_app_set_api_attaches_exec(fake_api, requests_mock):
    app = DummyApp(fake_api)
    requests_mock.get(f"{app.app_url}/openapi.json", json={"paths": {}})
    app.set_api()
    assert isinstance(app.exec, DynamicApi)
