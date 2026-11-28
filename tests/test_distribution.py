import json
from importlib.metadata import version
from pathlib import Path

from ringfour import CLIENT_VERSION, PROTOCOL_VERSION
from ringfour.models.protocol import Welcome


def test_package_version_and_protocol():
    assert CLIENT_VERSION == version("ringfour-sdk")
    assert PROTOCOL_VERSION == 1


def test_agent_version_is_optional_for_old_handshakes():
    payload = {
        "protocol": 1,
        "profile": {"name": "robot", "model": "sample", "version": "1", "capabilities": []},
        "capabilities": [],
    }
    assert Welcome.model_validate(payload).agent_version is None
    assert Welcome.model_validate({**payload, "agent_version": "1.0.0"}).agent_version == "1.0.0"


def test_committed_protocol_includes_agent_version():
    protocol = json.loads((Path(__file__).resolve().parents[1] / "protocol.json").read_text())
    assert protocol["models"]["Welcome"] == Welcome.model_json_schema()
