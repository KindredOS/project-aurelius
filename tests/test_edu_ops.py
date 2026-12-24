"""End-to-end tests for EduBackendClient, Typer CLI (`edu`), and MCP v2 Server (`edu-mcp`)."""
from __future__ import annotations

import asyncio
import json
from pathlib import Path
import sys
from typing import Iterator

from fastapi.testclient import TestClient
import httpx
import pytest
from typer.testing import CliRunner

EDU_ROOT = Path(__file__).resolve().parents[1]
H1_ROOT = EDU_ROOT.parent / "H1"
for path in (str(EDU_ROOT), str(H1_ROOT)):
    if path not in sys.path:
        sys.path.insert(0, path)

from edu_app import create_edu_app  # noqa: E402
from edu_ops import cli as edu_cli  # noqa: E402
from edu_ops.client import EduBackendClient  # noqa: E402
from edu_ops.mcp_server import build_mcp_server  # noqa: E402


@pytest.fixture()
def test_client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setenv("EDU_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("EDU_LOCAL_API_URL", "http://localhost:8000/api")
    app = create_edu_app()
    return TestClient(app, base_url="http://localhost:8000")


@pytest.fixture()
def backend_client(test_client: TestClient) -> Iterator[EduBackendClient]:
    client = EduBackendClient(target="local", http_client=test_client)
    yield client
    client.close()


def test_client_smoke_roundtrip_and_post_checkin(backend_client: EduBackendClient) -> None:
    report = backend_client.run_smoke_suite(
        target="local",
        include_write_roundtrip=True,
        post_checkin=True,
        agent_id="smoke-runner",
    )
    assert report["passed"] is True
    assert report["failed_count"] == 0
    assert report["total_checks"] == 14
    assert report["checkin_recorded"]["agent_id"] == "smoke-runner"

    # Synthetic roundtrip check-in was cleaned up; only the final summary record remains.
    listed = backend_client.list_agent_checkins(agent_id="smoke-runner")
    assert listed["total"] == 1
    assert listed["checkins"][0]["id"] == report["checkin_recorded"]["id"]


def test_cli_commands_and_failure_exit_code(
    test_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    runner = CliRunner()
    monkeypatch.setattr(
        edu_cli,
        "_client_factory",
        lambda target, api_url, frontend_url: EduBackendClient(
            target=target,
            api_url=api_url,
            frontend_url=frontend_url,
            http_client=test_client,
        ),
    )

    status_res = runner.invoke(edu_cli.app, ["--json", "status"])
    assert status_res.exit_code == 0, status_res.output
    assert json.loads(status_res.stdout)["all_online"] is True

    diag_res = runner.invoke(edu_cli.app, ["--json", "diagnostics"])
    assert diag_res.exit_code == 0
    assert json.loads(diag_res.stdout)["storage"]["writable"] is True

    all_topics_res = runner.invoke(edu_cli.app, ["--json", "topics"])
    assert all_topics_res.exit_code == 0
    assert len(json.loads(all_topics_res.stdout)["subjects"]) == 6

    math_topics_res = runner.invoke(edu_cli.app, ["--json", "topics", "math"])
    assert math_topics_res.exit_code == 0
    assert json.loads(math_topics_res.stdout)["subject"] == "math"

    smoke_res = runner.invoke(edu_cli.app, ["--json", "smoke", "--write-roundtrip"])
    assert smoke_res.exit_code == 0
    assert json.loads(smoke_res.stdout)["passed"] is True

    agt_post = runner.invoke(
        edu_cli.app,
        ["--json", "agent", "checkin", "--summary", "CLI check-in", "--agent-id", "cli-bot"],
    )
    assert agt_post.exit_code == 0
    agt_id = json.loads(agt_post.stdout)["id"]

    agt_list = runner.invoke(edu_cli.app, ["--json", "agent", "list", "--agent-id", "cli-bot"])
    assert agt_list.exit_code == 0
    assert json.loads(agt_list.stdout)["total"] == 1

    agt_latest = runner.invoke(edu_cli.app, ["--json", "agent", "latest", "--agent-id", "cli-bot"])
    assert agt_latest.exit_code == 0
    assert json.loads(agt_latest.stdout)["latest"]["id"] == agt_id

    agt_del = runner.invoke(edu_cli.app, ["--json", "agent", "delete", agt_id, "--yes"])
    assert agt_del.exit_code == 0
    assert json.loads(agt_del.stdout)["deleted"] is True

    # Verify non-zero exit when backend returns 500
    failing_transport = httpx.MockTransport(lambda request: httpx.Response(500, json={"error": "down"}))
    failing_httpx = httpx.Client(transport=failing_transport, base_url="http://localhost:8000")
    monkeypatch.setattr(
        edu_cli,
        "_client_factory",
        lambda target, api_url, frontend_url: EduBackendClient(
            target=target,
            api_url=api_url,
            frontend_url=frontend_url,
            http_client=failing_httpx,
        ),
    )
    fail_smoke = runner.invoke(edu_cli.app, ["--json", "smoke"])
    assert fail_smoke.exit_code == 1
    assert json.loads(fail_smoke.stdout)["passed"] is False


def test_mcp_server_tools_resources_and_delete_safety(test_client: TestClient) -> None:
    mcp = build_mcp_server(
        client_factory=lambda: EduBackendClient(target="local", http_client=test_client)
    )

    tools = asyncio.run(mcp.list_tools())
    tool_names = {t.name for t in tools}
    assert {
        "edu_status",
        "edu_diagnostics",
        "edu_smoke_run",
        "edu_subject_topics",
        "edu_agent_checkins_list",
        "edu_agent_checkin_latest",
        "edu_agent_checkin_post",
        "edu_agent_checkin_delete",
    } == tool_names

    resources = asyncio.run(mcp.list_resources())
    assert len(resources) == 3

    def _tool_data(result):
        if hasattr(result, "structured_content") and isinstance(result.structured_content, dict):
            return result.structured_content.get("result", result.structured_content)
        if isinstance(result, tuple) and len(result) == 2:
            return result[1]
        return json.loads(result.content[0].text)

    async def exercise():
        smoke_meta = _tool_data(
            await mcp.call_tool(
                "edu_smoke_run", {"target": "local", "include_write_roundtrip": True}
            )
        )
        assert smoke_meta["passed"] is True

        topics_meta = _tool_data(
            await mcp.call_tool("edu_subject_topics", {"subject": "science"})
        )
        assert topics_meta["subject"] == "science"
        assert len(topics_meta["topics"]) > 0

        post_meta = _tool_data(
            await mcp.call_tool(
                "edu_agent_checkin_post",
                {"summary": "MCP check-in", "agent_id": "mcp-bot"},
            )
        )
        checkin_id = post_meta["id"]

        refused_meta = _tool_data(
            await mcp.call_tool(
                "edu_agent_checkin_delete",
                {"checkin_id": checkin_id, "confirm": False},
            )
        )
        assert refused_meta["refused"] is True

        deleted_meta = _tool_data(
            await mcp.call_tool(
                "edu_agent_checkin_delete",
                {"checkin_id": checkin_id, "confirm": True},
            )
        )
        assert deleted_meta["deleted"] is True

    asyncio.run(exercise())


def test_load_config_defaults_to_kindred_server(monkeypatch: pytest.MonkeyPatch) -> None:
    from edu_ops.config import load_config

    monkeypatch.delenv("EDU_LOCAL_API_URL", raising=False)
    cfg = load_config()
    assert cfg.local_api_url == "http://192.168.12.180/api"

    monkeypatch.setenv("EDU_LOCAL_API_URL", "http://localhost:8000/api/")
    assert load_config().local_api_url == "http://localhost:8000/api"
