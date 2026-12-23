"""Kindred EDU OS (Edu_AiA) operations CLI, HTTP client, and MCP v2 server."""

from .client import EduBackendClient, EduClientError
from .config import EduConfig, SUBJECTS, TargetEnv, load_config

__all__ = [
    "EduBackendClient",
    "EduClientError",
    "EduConfig",
    "SUBJECTS",
    "TargetEnv",
    "load_config",
]
