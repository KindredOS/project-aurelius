"""Kindred EDU OS (Edu_AiA) Official MCP v2 Server (`edu-mcp`).

IMPORTANT: Never write to stdout during stdio transport; all logs go strictly to stderr.
"""
from __future__ import annotations

import argparse
import json
import logging
import sys
from typing import Any, Callable, Dict, List, Literal, Optional

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ResourceError, ToolError

from .client import EduBackendClient, EduClientError
from .config import TargetEnv

logger = logging.getLogger("edu_ops.mcp")


def _configure_stderr_logging(level: int = logging.INFO) -> None:
    root = logging.getLogger("edu_ops.mcp")
    if not root.handlers:
        handler = logging.StreamHandler(sys.stderr)
        handler.setFormatter(logging.Formatter("[edu-mcp] %(levelname)s: %(message)s"))
        root.addHandler(handler)
    root.setLevel(level)


def _require_confirm(confirm: bool, action_desc: str) -> Optional[Dict[str, Any]]:
    if not confirm:
        return {
            "refused": True,
            "reason": f"Safety check: pass confirm=True to {action_desc}.",
        }
    return None


def build_mcp_server(
    target: TargetEnv = "local",
    api_url: Optional[str] = None,
    frontend_url: Optional[str] = None,
    client_factory: Optional[Callable[[], EduBackendClient]] = None,
) -> MCPServer:
    """Create and configure the `edu` MCPServer instance."""

    def make_client() -> EduBackendClient:
        if client_factory is not None:
            return client_factory()
        return EduBackendClient(
            target=target,
            api_url=api_url,
            frontend_url=frontend_url,
        )

    def call_client(fn: Callable[[EduBackendClient], Any]) -> Any:
        try:
            with make_client() as client:
                return fn(client)
        except EduClientError as exc:
            raise ToolError(exc.detail) from exc

    def read_client_json(fn: Callable[[EduBackendClient], Any]) -> str:
        try:
            with make_client() as client:
                return json.dumps(fn(client), indent=2)
        except EduClientError as exc:
            raise ResourceError(exc.detail) from exc

    mcp = MCPServer(
        "edu",
        instructions=(
            "Kindred EDU OS (Edu_AiA) Backend Operations, Automated Smoke Tests, "
            "and Agent Ops Check-In Server. "
            "Use `edu_status`, `edu_diagnostics`, and `edu_smoke_run` to verify local H1 or edge worker health. "
            "Always pass `confirm=True` when deleting records (`edu_agent_checkin_delete`)."
        ),
    )

    # ------------------------------------------------------------------ resources (3)
    @mcp.resource("edu://status", mime_type="application/json")
    def resource_status() -> str:
        """Live reachability for local H1 and edge eduos-worker backends."""
        return read_client_json(lambda c: c.status(target="both", check_frontend=False))

    @mcp.resource("edu://diagnostics", mime_type="application/json")
    def resource_diagnostics() -> str:
        """Live H1 Edu_AiA storage writability and entity counts."""
        return read_client_json(lambda c: c.diagnostics())

    @mcp.resource("edu://agent/latest", mime_type="application/json")
    def resource_agent_latest() -> str:
        """Most recent engineering/agent ops check-in record."""
        return read_client_json(lambda c: c.latest_agent_checkin())

    # ------------------------------------------------------------------ read-only & smoke tools (6)
    @mcp.tool()
    def edu_status(
        target: Literal["local", "edge", "both"] = "local",
        check_frontend: bool = False,
    ) -> Dict[str, Any]:
        """Probe connectivity to H1 local API, edge eduos-worker, and optional Vite frontend."""
        return call_client(lambda c: c.status(target=target, check_frontend=check_frontend))

    @mcp.tool()
    def edu_diagnostics() -> Dict[str, Any]:
        """Inspect live H1 Edu_AiA data directory writability, user counts, and check-in totals."""
        return call_client(lambda c: c.diagnostics())

    @mcp.tool()
    def edu_smoke_run(
        target: Literal["local", "edge"] = "local",
        include_write_roundtrip: bool = False,
        include_frontend: bool = False,
        post_checkin: bool = False,
        agent_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Run automated backend smoke probes (optionally testing synthetic POST/GET/DELETE roundtrip and recording an agent check-in)."""
        return call_client(
            lambda c: c.run_smoke_suite(
                target=target,
                include_write_roundtrip=include_write_roundtrip,
                include_frontend=include_frontend,
                post_checkin=post_checkin,
                agent_id=agent_id,
            )
        )

    @mcp.tool()
    def edu_subject_topics(
        subject: Optional[
            Literal["science", "technology", "engineering", "arts", "math", "lifestyle"]
        ] = None,
        target: Literal["local", "edge"] = "local",
    ) -> Dict[str, Any]:
        """Fetch topic lists for one EDU subject or all 6 subjects."""
        return call_client(lambda c: c.subject_topics(subject=subject, target=target))

    @mcp.tool()
    def edu_agent_checkins_list(
        agent_id: Optional[str] = None,
        status: Optional[Literal["ok", "degraded", "blocked", "in_progress"]] = None,
        environment: Optional[str] = None,
        limit: int = 20,
    ) -> Dict[str, Any]:
        """List recent agent ops check-ins sorted newest-first."""
        return call_client(
            lambda c: c.list_agent_checkins(
                agent_id=agent_id,
                status=status,
                environment=environment,
                limit=limit,
            )
        )

    @mcp.tool()
    def edu_agent_checkin_latest(agent_id: Optional[str] = None) -> Dict[str, Any]:
        """Get the latest agent ops check-in (optionally filtered by agent_id)."""
        return call_client(lambda c: c.latest_agent_checkin(agent_id=agent_id))

    # ------------------------------------------------------------------ write tools (1)
    @mcp.tool()
    def edu_agent_checkin_post(
        summary: str,
        agent_id: Optional[str] = None,
        status: Literal["ok", "degraded", "blocked", "in_progress"] = "ok",
        environment: str = "LOCAL",
        repo: str = "Edu_AiA",
        branch: Optional[str] = None,
        commit: Optional[str] = None,
        smoke_passed: Optional[bool] = None,
        blockers: Optional[List[str]] = None,
        next_steps: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Record an engineering/agent ops check-in in H1."""
        return call_client(
            lambda c: c.post_agent_checkin(
                summary=summary,
                agent_id=agent_id,
                status=status,
                environment=environment,
                repo=repo,
                branch=branch,
                commit=commit,
                smoke_passed=smoke_passed,
                blockers=blockers,
                next_steps=next_steps,
            )
        )

    # ------------------------------------------------------------------ gated delete tools (1)
    @mcp.tool()
    def edu_agent_checkin_delete(checkin_id: str, confirm: bool = False) -> Dict[str, Any]:
        """Delete a stored agent check-in record. Requires `confirm=True`."""
        refused = _require_confirm(confirm, f"delete agent check-in '{checkin_id}'")
        if refused:
            return refused
        return call_client(lambda c: c.delete_agent_checkin(checkin_id))

    return mcp


def main(argv: Optional[List[str]] = None) -> None:
    _configure_stderr_logging()
    parser = argparse.ArgumentParser(
        prog="edu-mcp",
        description="Kindred EDU OS (Edu_AiA) Official MCP v2 Server.",
    )
    parser.add_argument(
        "--transport",
        choices=["stdio", "streamable-http"],
        default="stdio",
        help="MCP transport mode (default: stdio).",
    )
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Bind host when using streamable-http transport.",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8011,
        help="Bind port when using streamable-http transport.",
    )
    parser.add_argument(
        "--target",
        choices=["local", "edge"],
        default="local",
        help="Default backend target.",
    )
    parser.add_argument("--api-url", default=None, help="Override API base URL.")
    parser.add_argument("--frontend-url", default=None, help="Override Vite frontend URL.")
    args = parser.parse_args(argv)

    server = build_mcp_server(
        target=args.target,
        api_url=args.api_url,
        frontend_url=args.frontend_url,
    )
    if args.transport == "stdio":
        logger.info("Starting EDU MCP server on stdio")
        server.run(transport="stdio")
    else:
        import uvicorn

        logger.info("Starting EDU MCP server on http://%s:%d/mcp", args.host, args.port)
        http_app = server.streamable_http_app(host=args.host)
        uvicorn.run(http_app, host=args.host, port=args.port, log_level="warning")


if __name__ == "__main__":
    main()
