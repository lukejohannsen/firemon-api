import pytest
import requests

from firemon_api.core.query import Request, RequestError, url_param_builder, calc_pages


def test_url_param_builder():
    assert url_param_builder({"a": 1, "b": "x y"}) == "?a=1&b=x+y"


@pytest.mark.parametrize(
    "page_size,total,expected",
    [(100, 250, 3), (100, 100, 1), (100, 150, 2)],
)
def test_calc_pages(page_size, total, expected):
    assert calc_pages(page_size, total) == expected


def test_request_get_success(requests_mock):
    requests_mock.get(
        "https://fake.example.com/api/device/1",
        json={"id": 1, "name": "dev1"},
    )
    req = Request(
        base="https://fake.example.com/api", session=requests.Session(), key="device/1"
    )
    assert req.get() == {"id": 1, "name": "dev1"}


def test_request_get_raises_request_error_on_404(requests_mock):
    requests_mock.get("https://fake.example.com/api/device/999", status_code=404)
    req = Request(
        base="https://fake.example.com/api",
        session=requests.Session(),
        key="device/999",
    )
    with pytest.raises(RequestError):
        req.get()


def test_request_delete_returns_true_on_success(requests_mock):
    requests_mock.delete("https://fake.example.com/api/device/1", status_code=204)
    req = Request(
        base="https://fake.example.com/api", session=requests.Session(), key="device/1"
    )
    assert req.delete() is True


def test_request_get_paginates_and_concatenates_results(requests_mock):
    # total=250, pageSize=100 -> calc_pages == 3: the initial call plus two
    # concurrent follow-up calls (Request.get -> concurrent_get, core/query.py).
    responses = [
        {
            "json": {
                "results": [{"id": i} for i in range(100)],
                "total": 250,
                "pageSize": 100,
            }
        },
        {"json": {"results": [{"id": i} for i in range(100, 200)]}},
        {"json": {"results": [{"id": i} for i in range(200, 250)]}},
    ]
    requests_mock.get("https://fake.example.com/api/device", responses)
    req = Request(
        base="https://fake.example.com/api", session=requests.Session(), key="device"
    )
    assert len(req.get()) == 250


def test_request_error_message_includes_json_body(requests_mock):
    requests_mock.get(
        "https://fake.example.com/api/device/1", status_code=500, json={"error": "boom"}
    )
    req = Request(
        base="https://fake.example.com/api", session=requests.Session(), key="device/1"
    )
    with pytest.raises(RequestError, match="boom"):
        req.get()


def test_request_error_message_falls_back_when_body_not_json(requests_mock):
    requests_mock.get(
        "https://fake.example.com/api/device/1", status_code=500, text="not json"
    )
    req = Request(
        base="https://fake.example.com/api", session=requests.Session(), key="device/1"
    )
    with pytest.raises(RequestError, match="more specific"):
        req.get()


def test_normalize_url_strips_trailing_slash():
    req = Request(base="https://fake.example.com/api/", session=requests.Session())
    assert req.base == "https://fake.example.com/api"


def test_normalize_url_adds_trailing_slash_when_requested():
    req = Request(
        base="https://fake.example.com/api",
        session=requests.Session(),
        trailing_slash=True,
    )
    assert req.base == "https://fake.example.com/api/"


def test_normalize_key_strips_leading_slash():
    # Note: self.key is normalized, but self.url is built from the raw `key`
    # argument (see Request.__init__ in core/query.py) -- this only exercises
    # normalize_key() itself via the resulting `key` attribute.
    req = Request(
        base="https://fake.example.com/api", session=requests.Session(), key="/device/5"
    )
    assert req.key == "device/5"


def test_get_returns_raw_content_when_response_is_not_json(requests_mock):
    requests_mock.get("https://fake.example.com/api/file", content=b"binarydata")
    req = Request(
        base="https://fake.example.com/api", session=requests.Session(), key="file"
    )
    assert req.get() == b"binarydata"


def test_post_with_files_sends_multipart_with_boundary(requests_mock):
    # A hand-set "multipart/form-data" has no boundary, and the server refuses it.
    requests_mock.post("https://fake.example.com/api/upload", status_code=200)
    req = Request(
        base="https://fake.example.com/api", session=requests.Session(), key="upload"
    )
    assert req.post(files=[("f", ("f.txt", b"data", "text/plain"))]) is True
    content_type = requests_mock.last_request.headers["Content-Type"]
    assert content_type.startswith("multipart/form-data; boundary=")


@pytest.mark.parametrize("verb", ["post", "put"])
def test_post_and_put_without_files_send_json_header(requests_mock, verb):
    getattr(requests_mock, verb)("https://fake.example.com/api/x", status_code=200)
    req = Request(
        base="https://fake.example.com/api", session=requests.Session(), key="x"
    )
    assert getattr(req, verb)(json={"a": 1}) is True
    assert requests_mock.last_request.headers["Content-Type"] == "application/json;"


def test_get_count(requests_mock):
    requests_mock.get("https://fake.example.com/api/device", json={"total": 42})
    req = Request(
        base="https://fake.example.com/api", session=requests.Session(), key="device"
    )
    assert req.get_count() == 42


def test_get_content_success(requests_mock):
    requests_mock.get("https://fake.example.com/api/export", content=b"zipbytes")
    req = Request(
        base="https://fake.example.com/api", session=requests.Session(), key="export"
    )
    assert req.get_content() == b"zipbytes"


def test_get_content_raises_on_error(requests_mock):
    requests_mock.get("https://fake.example.com/api/export", status_code=500)
    req = Request(
        base="https://fake.example.com/api", session=requests.Session(), key="export"
    )
    with pytest.raises(RequestError):
        req.get_content()


def test_post_cpl_auth_success(requests_mock):
    requests_mock.post("https://fake.example.com:55555/api/login", json={"ok": True})
    req = Request(
        base="https://fake.example.com:55555",
        session=requests.Session(),
        key="api/login",
    )
    assert req.post_cpl_auth(data={"username": "u", "password": "p"}).json() == {
        "ok": True
    }


def test_post_cpl_auth_raises_on_error(requests_mock):
    requests_mock.post("https://fake.example.com:55555/api/login", status_code=401)
    req = Request(
        base="https://fake.example.com:55555",
        session=requests.Session(),
        key="api/login",
    )
    with pytest.raises(RequestError):
        req.post_cpl_auth(data={})


def test_failed_request_debug_log_carries_no_credentials(requests_mock, caplog):
    # A failed login is the worst case: the password is in the body and in the
    # Authorization header, and the Control Panel session is in a cookie.
    requests_mock.post(
        "https://fake.example.com/api/login",
        status_code=401,
        headers={"Set-Cookie": "session=placeholder-set-cookie"},
        json={"error": "bad credentials"},
    )
    session = requests.Session()
    session.auth = ("user", "placeholder-password")
    req = Request(
        base="https://fake.example.com/api",
        session=session,
        key="login",
        cookies={"session": "placeholder-cookie"},
    )

    with caplog.at_level("DEBUG", logger="firemon_api"):
        with pytest.raises(RequestError):
            req.post(json={"username": "user", "password": "placeholder-password"})

    sent_authorization = requests_mock.last_request.headers["Authorization"]
    assert sent_authorization not in caplog.text
    assert "placeholder-password" not in caplog.text
    assert "placeholder-cookie" not in caplog.text
    assert "placeholder-set-cookie" not in caplog.text


def test_failed_request_debug_log_still_says_what_was_sent(requests_mock, caplog):
    # Redaction must not make the log useless: the header names, the other
    # header values and the size of the body are what a caller debugs with.
    requests_mock.post("https://fake.example.com/api/device", status_code=400, json={})
    session = requests.Session()
    session.auth = ("user", "placeholder-password")
    req = Request(base="https://fake.example.com/api", session=session, key="device")

    with caplog.at_level("DEBUG", logger="firemon_api"):
        with pytest.raises(RequestError):
            req.post(json={"name": "dev1"})

    assert "'Authorization': '<redacted>'" in caplog.text
    assert "application/json" in caplog.text
    assert f"{len(requests_mock.last_request.body)} bytes" in caplog.text


def test_request_error_keeps_the_request_body_for_the_caller(requests_mock):
    # Only the log drops the body. RequestError.request_body is public and a
    # caller that catches the error may read it.
    requests_mock.post("https://fake.example.com/api/device", status_code=400, json={})
    req = Request(
        base="https://fake.example.com/api", session=requests.Session(), key="device"
    )

    with pytest.raises(RequestError) as caught:
        req.post(json={"name": "dev1"})

    assert b"dev1" in caught.value.request_body


@pytest.fixture
def no_retry_wait(monkeypatch):
    """The retry waits four seconds or more between attempts; skip the waiting."""
    import time

    monkeypatch.setattr(time, "sleep", lambda seconds: None)


@pytest.mark.parametrize("verb", ["post", "put", "delete"])
def test_a_call_that_changes_something_is_sent_once(requests_mock, no_retry_wait, verb):
    # The connection can fail after the server has applied the call. Sending
    # it again would create, change or delete a second time.
    url = "https://fake.example.com/api/device"
    requests_mock.register_uri(
        verb.upper(), url, exc=requests.exceptions.ConnectionError
    )
    req = Request(
        base="https://fake.example.com/api", session=requests.Session(), key="device"
    )

    with pytest.raises(requests.exceptions.ConnectionError):
        getattr(req, verb)()

    assert requests_mock.call_count == 1


def test_a_get_is_tried_again_after_a_connection_failure(requests_mock, no_retry_wait):
    requests_mock.get(
        "https://fake.example.com/api/device/1",
        [
            {"exc": requests.exceptions.ConnectionError},
            {"exc": requests.exceptions.ConnectionError},
            {"json": {"id": 1}},
        ],
    )
    req = Request(
        base="https://fake.example.com/api", session=requests.Session(), key="device/1"
    )

    assert req.get() == {"id": 1}
    assert requests_mock.call_count == 3


def test_a_get_gives_up_after_five_attempts(requests_mock, no_retry_wait):
    requests_mock.get(
        "https://fake.example.com/api/device/1", exc=requests.exceptions.ConnectionError
    )
    req = Request(
        base="https://fake.example.com/api", session=requests.Session(), key="device/1"
    )

    with pytest.raises(requests.exceptions.ConnectionError):
        req.get()

    assert requests_mock.call_count == 5


def test_an_error_reply_is_not_tried_again(requests_mock, no_retry_wait):
    # The server answered. Asking again gets the same answer.
    requests_mock.get("https://fake.example.com/api/device/1", status_code=500)
    req = Request(
        base="https://fake.example.com/api", session=requests.Session(), key="device/1"
    )

    with pytest.raises(RequestError):
        req.get()

    assert requests_mock.call_count == 1


def _session_with_timeout(seconds):
    # FiremonAPI stores its timeout on the session (core/api.py); requests
    # itself never reads it from there.
    session = requests.Session()
    session.timeout = seconds
    return session


@pytest.mark.parametrize("verb", ["get", "post", "put", "delete"])
def test_the_session_timeout_is_applied_to_a_call(requests_mock, verb):
    url = "https://fake.example.com/api/device"
    requests_mock.register_uri(verb.upper(), url, json={})
    req = Request(
        base="https://fake.example.com/api",
        session=_session_with_timeout(7),
        key="device",
    )

    getattr(req, verb)()

    assert requests_mock.last_request.timeout == 7


def test_the_session_timeout_is_applied_to_get_content(requests_mock):
    requests_mock.get("https://fake.example.com/api/export", content=b"zipbytes")
    req = Request(
        base="https://fake.example.com/api",
        session=_session_with_timeout(7),
        key="export",
    )

    req.get_content()

    assert requests_mock.last_request.timeout == 7


def test_the_session_timeout_is_applied_to_the_control_panel_login(requests_mock):
    requests_mock.post("https://fake.example.com:55555/api/login", json={})
    req = Request(
        base="https://fake.example.com:55555",
        session=_session_with_timeout(7),
        key="api/login",
    )

    req.post_cpl_auth(data={})

    assert requests_mock.last_request.timeout == 7


def test_a_session_without_a_timeout_sends_none(requests_mock):
    # A caller may hand over its own requests.Session, which has no timeout
    # attribute. That must keep working, and it means no timeout.
    requests_mock.get("https://fake.example.com/api/device", json={})
    req = Request(
        base="https://fake.example.com/api", session=requests.Session(), key="device"
    )

    req.get()

    assert requests_mock.last_request.timeout is None
