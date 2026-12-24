"""Configuration resolution for `edu` CLI and `edu-mcp` server."""
from __future__ import annotations

from dataclasses import dataclass
import os
from typing import Literal, Tuple

TargetEnv = Literal["local", "edge"]

DEFAULT_LOCAL_API_URL = "http://192.168.12.180/api"

SUBJECTS: Tuple[str, ...] = (
    "science",
    "technology",
    "engineering",
    "arts",
    "math",
    "lifestyle",
)


def _clean_url(url: str) -> str:
    return url.strip().rstrip("/")


@dataclass(frozen=True)
class EduConfig:
    mode: TargetEnv = "local"
    local_api_url: str = DEFAULT_LOCAL_API_URL
    edge_api_url: str = "https://eduos-worker.shepherdn.workers.dev/api"
    frontend_url: str = "http://localhost:3001"
    timeout_seconds: float = 10.0
    agent_id: str = "antigravity"

    def resolve_api_url(self, target: TargetEnv | None = None, override: str | None = None) -> str:
        if override:
            return _clean_url(override)
        selected = (target or self.mode).lower()
        if selected == "edge":
            return _clean_url(self.edge_api_url)
        return _clean_url(self.local_api_url)

    def resolve_root_url(self, target: TargetEnv | None = None, override: str | None = None) -> str:
        base = self.resolve_api_url(target=target, override=override)
        if base.endswith("/api"):
            return base[:-4]
        return base


def load_config() -> EduConfig:
    """Load configuration from environment variables with Kindred EDU OS defaults."""
    raw_mode = os.environ.get("EDU_MODE", "LOCAL").strip().lower()
    mode: TargetEnv = "edge" if raw_mode == "edge" else "local"

    raw_timeout = os.environ.get("EDU_TIMEOUT_SECONDS", "10.0").strip()
    try:
        timeout_seconds = max(1.0, float(raw_timeout))
    except ValueError:
        timeout_seconds = 10.0

    return EduConfig(
        mode=mode,
        local_api_url=_clean_url(os.environ.get("EDU_LOCAL_API_URL", DEFAULT_LOCAL_API_URL)),
        edge_api_url=_clean_url(
            os.environ.get("EDU_EDGE_API_URL", "https://eduos-worker.shepherdn.workers.dev/api")
        ),
        frontend_url=_clean_url(os.environ.get("EDU_FRONTEND_URL", "http://localhost:3001")),
        timeout_seconds=timeout_seconds,
        agent_id=os.environ.get("EDU_AGENT_ID", "antigravity").strip() or "antigravity",
    )
