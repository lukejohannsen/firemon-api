from firemon_api.apps.securitymanager.networksegments import (
    NetworkSegment,
    NetworkSegmentNode,
    NetworkSegmentNodes,
    NetworkSegments,
)

NODE_CONFIG = {"nodeId": 5, "name": "node-a"}
SEGMENT_CONFIG = {"id": 3, "name": "segment-a"}


def test_network_segment_nodes_all(fake_api, fake_app, requests_mock):
    nodes = NetworkSegmentNodes(fake_api, fake_app)
    requests_mock.get(
        f"{fake_app.domain_url}/devicegroup/1/networksegmentnode",
        json=[dict(NODE_CONFIG)],
    )
    result = nodes.all()
    assert isinstance(result[0], NetworkSegmentNode)
    assert result[0].nodeId == 5


def test_network_segment_nodes_get_by_id(fake_api, fake_app, requests_mock):
    nodes = NetworkSegmentNodes(fake_api, fake_app)
    requests_mock.get(
        f"{fake_app.domain_url}/devicegroup/1/networksegmentnode",
        json=[dict(NODE_CONFIG)],
    )
    assert nodes.get(5).name == "node-a"


def test_network_segment_nodes_get_device_group(fake_api, fake_app, requests_mock):
    nodes = NetworkSegmentNodes(fake_api, fake_app)
    requests_mock.get(
        f"{fake_app.domain_url}/devicegroup/7/networksegmentnode",
        json=[dict(NODE_CONFIG)],
    )
    result = nodes.get_device_group(7)
    assert result[0].nodeId == 5


def test_network_segment_nodes_get_address(fake_api, fake_app, requests_mock):
    nodes = NetworkSegmentNodes(fake_api, fake_app)
    requests_mock.get(
        f"{fake_app.domain_url}/devicegroup/1/networksegmentnode/address",
        json=[dict(NODE_CONFIG)],
    )
    result = nodes.get_address("10.0.0.1")
    assert result[0].nodeId == 5


def test_network_segments_get_by_id(fake_api, fake_app, requests_mock):
    segments = NetworkSegments(fake_api, fake_app)
    requests_mock.get(f"{segments.url}/3", json=dict(SEGMENT_CONFIG))
    assert segments.get(3).name == "segment-a"


def test_network_segments_filter(fake_api, fake_app, requests_mock):
    segments = NetworkSegments(fake_api, fake_app)
    requests_mock.get(segments.url, json=[dict(SEGMENT_CONFIG)])
    result = segments.filter(name="segment-a")
    assert isinstance(result[0], NetworkSegment)
    assert result[0].name == "segment-a"
