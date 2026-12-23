"""Typed HTTP client, automated smoke runner, and check-in API wrapper for EDU OS (Edu_AiA)."""
from __future__ import annotations

from datetime import datetime, timezone
import time
from typing import Any, Literal, Optional

import httpx

from .config import EduConfig, SUBJECTS, TargetEnv, load_config


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


class EduClientError(RuntimeError):
    """Error raised when the EDU backend returns an unexpected response or is unreachable."""

    def __init__(self, detail: str, status_code: Optional[int] = None) -> None:
        super().__init__(detail)
        self.detail = detail
        self.status_code = status_code


class EduBackendClient:
    """Synchronous HTTP client for H1 local FastAPI backend and edge eduos-worker."""

    def __init__(
        self,
        target: TargetEnv = "local",
        api_url: Optional[str] = None,
        frontend_url: Optional[str] = None,
        timeout: Optional[float] = None,
        config: Optional[EduConfig] = None,
        http_client: Optional[httpx.Client] = None,
    ) -> None:
        self.config = config or load_config()
        self.target: TargetEnv = "edge" if target == "edge" else "local"
        self.api_url_override = api_url.strip().rstrip("/") if api_url else None
        self.frontend_url = (frontend_url or self.config.frontend_url).strip().rstrip("/")
        self.timeout = timeout if timeout is not None else self.config.timeout_seconds
        self._owns_client = http_client is None
        self._client = http_client or httpx.Client(timeout=self.timeout, follow_redirects=True)

    def __enter__(self) -> "EduBackendClient":
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        self.close()

    def close(self) -> None:
        if self._owns_client:
            self._client.close()

    def _base_url(self, target: Optional[TargetEnv] = None) -> str:
        chosen = target or self.target
        if self.api_url_override and (target is None or target == self.target):
            return self.api_url_override
        return self.config.resolve_api_url(chosen)

    def _root_url(self, target: Optional[TargetEnv] = None) -> str:
        base = self._base_url(target)
        return base[:-4] if base.endswith("/api") else base

    def _request_json(
        self,
        method: str,
        url: str,
        *,
        params: Optional[dict[str, Any]] = None,
        json_body: Optional[dict[str, Any]] = None,
    ) -> Any:
        try:
            response = self._client.request(
                method,
                url,
                params={k: v for k, v in (params or {}).items() if v is not None},
                json=json_body,
            )
        except httpx.HTTPError as exc:
            raise EduClientError(f"Request failed for {method} {url}: {exc}") from exc

        payload: Any = None
        try:
            payload = response.json()
        except ValueError:
            payload = response.text

        if response.status_code >= 400:
            detail = (
                payload.get("detail") or payload.get("error") or payload.get("message")
                if isinstance(payload, dict)
                else str(payload)
            )
            raise EduClientError(
                f"{method} {url} failed ({response.status_code}): {detail}",
                status_code=response.status_code,
            )
        return payload

    def _probe(
        self,
        name: str,
        method: str,
        url: str,
        *,
        expected_status: int = 200,
        json_body: Optional[dict[str, Any]] = None,
        expect_text: Optional[str] = None,
    ) -> tuple[dict[str, Any], Any]:
        started = time.perf_counter()
        try:
            response = self._client.request(method, url, json=json_body)
            latency_ms = round((time.perf_counter() - started) * 1000.0, 2)
            body: Any
            try:
                body = response.json()
            except ValueError:
                body = response.text

            ok = response.status_code == expected_status
            error: Optional[str] = None
            if not ok:
                error = f"Expected HTTP {expected_status}, got {response.status_code}"
            elif expect_text and expect_text.lower() not in response.text.lower():
                ok = False
                error = f"Expected text '{expect_text}' not found in response body"

            return (
                {
                    "name": name,
                    "method": method,
                    "url": url,
                    "ok": ok,
                    "status_code": response.status_code,
                    "latency_ms": latency_ms,
                    "error": error,
                },
                body,
            )
        except httpx.HTTPError as exc:
            latency_ms = round((time.perf_counter() - started) * 1000.0, 2)
            return (
                {
                    "name": name,
                    "method": method,
                    "url": url,
                    "ok": False,
                    "status_code": None,
                    "latency_ms": latency_ms,
                    "error": str(exc),
                },
                None,
            )

    def status(
        self,
        target: Literal["local", "edge", "both"] = "local",
        check_frontend: bool = False,
    ) -> dict[str, Any]:
        """Probe configured backend targets (local H1, edge worker, and optional Vite frontend)."""
        targets_to_check: list[TargetEnv] = (
            ["local", "edge"] if target == "both" else [target]
        )
        results: dict[str, Any] = {
            "timestamp": _now_iso(),
            "targets": {},
        }

        for item in targets_to_check:
            base = self._base_url(item)
            root_url = self._root_url(item)
            if item == "local":
                root_check, root_body = self._probe("root_health", "GET", f"{root_url}/health")
                edu_check, edu_body = self._probe("edu_health", "GET", f"{base}/edu/health")
                agent_check, _ = self._probe("agent_ping", "GET", f"{base}/edu/agent/ping")
                results["targets"]["local"] = {
                    "api_url": base,
                    "online": bool(root_check["ok"] and edu_check["ok"] and agent_check["ok"]),
                    "root_health": root_check,
                    "edu_health": edu_check,
                    "agent_ping": agent_check,
                    "root_payload": root_body if root_check["ok"] else None,
                    "edu_payload": edu_body if edu_check["ok"] else None,
                }
            else:
                ping_check, ping_body = self._probe("edge_ping", "GET", f"{root_url}/ping")
                cors_check, _ = self._probe("edge_debug_cors", "GET", f"{root_url}/debug-cors")
                edu_ping_check, _ = self._probe("edge_edu_ping", "GET", f"{base}/edu/ping")
                results["targets"]["edge"] = {
                    "api_url": base,
                    "online": bool(ping_check["ok"] and cors_check["ok"] and edu_ping_check["ok"]),
                    "edge_ping": ping_check,
                    "edge_debug_cors": cors_check,
                    "edge_edu_ping": edu_ping_check,
                    "payload": ping_body if ping_check["ok"] else None,
                }

        if check_frontend:
            fe_check, _ = self._probe(
                "vite_frontend",
                "GET",
                self.frontend_url,
                expect_text="EDU OS",
            )
            results["frontend"] = {
                "url": self.frontend_url,
                "online": fe_check["ok"],
                "check": fe_check,
            }

        results["all_online"] = all(t["online"] for t in results["targets"].values()) and (
            results["frontend"]["online"] if check_frontend else True
        )
        return results

    def diagnostics(self) -> dict[str, Any]:
        """Fetch live Edu_AiA backend storage & entity diagnostics from H1."""
        base = self._base_url("local")
        return self._request_json("GET", f"{base}/edu/agent/diagnostics")

    def subject_topics(
        self,
        subject: Optional[str] = None,
        *,
        target: Optional[TargetEnv] = None,
    ) -> dict[str, Any]:
        """Fetch topic lists for a specific subject or all 6 EDU subjects."""
        chosen_target = target or self.target
        base = self._base_url(chosen_target)

        if subject is not None:
            normalized = subject.strip().lower()
            if normalized not in SUBJECTS:
                raise EduClientError(
                    f"Unknown subject '{subject}'. Must be one of: {', '.join(SUBJECTS)}."
                )
            payload = self._request_json("GET", f"{base}/edu/{normalized}/topics")
            return {
                "target": chosen_target,
                "subject": normalized,
                "topics": payload.get("topics", []) if isinstance(payload, dict) else [],
                "payload": payload,
            }

        subjects_data: dict[str, Any] = {}
        for subj in SUBJECTS:
            subjects_data[subj] = self._request_json("GET", f"{base}/edu/{subj}/topics")
        return {
            "target": chosen_target,
            "subjects": subjects_data,
        }

    def run_smoke_suite(
        self,
        target: Optional[TargetEnv] = None,
        include_write_roundtrip: bool = False,
        include_frontend: bool = False,
        post_checkin: bool = False,
        agent_id: Optional[str] = None,
    ) -> dict[str, Any]:
        """Run automated read/write smoke probes against local H1 or edge worker."""
        chosen_target = target or self.target
        started = time.perf_counter()
        checks: list[dict[str, Any]] = []
        base = self._base_url(chosen_target)
        root_url = self._root_url(chosen_target)

        if chosen_target == "local":
            probe_specs = [
                ("root_health", f"{root_url}/health"),
                ("edu_ping", f"{base}/edu/ping"),
                ("edu_health", f"{base}/edu/health"),
                ("agent_ping", f"{base}/edu/agent/ping"),
                ("agent_diagnostics", f"{base}/edu/agent/diagnostics"),
                *[(f"{subj}_topics", f"{base}/edu/{subj}/topics") for subj in SUBJECTS],
            ]
        else:
            probe_specs = [
                ("edge_ping", f"{root_url}/ping"),
                ("edge_debug_cors", f"{root_url}/debug-cors"),
                ("edge_edu_ping", f"{base}/edu/ping"),
                ("edge_math_topics", f"{base}/edu/math/topics"),
            ]

        for name, url in probe_specs:
            result, _ = self._probe(name, "GET", url)
            checks.append(result)

        if include_frontend:
            fe_result, _ = self._probe(
                "vite_frontend",
                "GET",
                self.frontend_url,
                expect_text="EDU OS",
            )
            checks.append(fe_result)

        if include_write_roundtrip and chosen_target == "local":
            created_agent_id: Optional[str] = None
            try:
                agt_res, agt_body = self._probe(
                    "roundtrip_agent_create",
                    "POST",
                    f"{base}/edu/agent/checkins",
                    expected_status=201,
                    json_body={
                        "agent_id": agent_id or self.config.agent_id,
                        "status": "in_progress",
                        "environment": "LOCAL",
                        "repo": "Edu_AiA",
                        "summary": "Synthetic automated smoke check",
                        "smoke_passed": True,
                    },
                )
                checks.append(agt_res)
                if isinstance(agt_body, dict):
                    created_agent_id = agt_body.get("id")

                latest_res, _ = self._probe(
                    "roundtrip_agent_latest",
                    "GET",
                    f"{base}/edu/agent/checkins/latest",
                )
                checks.append(latest_res)
            finally:
                if created_agent_id:
                    del_agt, _ = self._probe(
                        "roundtrip_agent_cleanup",
                        "DELETE",
                        f"{base}/edu/agent/checkins/{created_agent_id}",
                    )
                    checks.append(del_agt)

        passed_count = sum(1 for item in checks if item["ok"])
        failed_count = len(checks) - passed_count
        report: dict[str, Any] = {
            "target": chosen_target,
            "api_url": base,
            "passed": failed_count == 0,
            "passed_count": passed_count,
            "failed_count": failed_count,
            "total_checks": len(checks),
            "duration_ms": round((time.perf_counter() - started) * 1000.0, 2),
            "timestamp": _now_iso(),
            "checks": checks,
        }

        if post_checkin and chosen_target == "local":
            summary_text = (
                f"Smoke suite passed ({passed_count}/{len(checks)} checks)"
                if report["passed"]
                else f"Smoke suite failed ({failed_count}/{len(checks)} failed)"
            )
            recorded = self.post_agent_checkin(
                summary=summary_text,
                agent_id=agent_id or self.config.agent_id,
                status="ok" if report["passed"] else "degraded",
                environment="LOCAL",
                repo="Edu_AiA",
                smoke_passed=report["passed"],
                smoke_summary={
                    "passed_count": passed_count,
                    "failed_count": failed_count,
                    "total_checks": len(checks),
                    "duration_ms": report["duration_ms"],
                },
            )
            report["checkin_recorded"] = recorded

        return report

    # === AGENT OPS CHECK-INS ===

    def post_agent_checkin(
        self,
        *,
        summary: str,
        agent_id: Optional[str] = None,
        status: Literal["ok", "degraded", "blocked", "in_progress"] = "ok",
        environment: str = "LOCAL",
        repo: str = "Edu_AiA",
        branch: Optional[str] = None,
        commit: Optional[str] = None,
        smoke_passed: Optional[bool] = None,
        smoke_summary: Optional[dict[str, Any]] = None,
        blockers: Optional[list[str]] = None,
        next_steps: Optional[list[str]] = None,
        metadata: Optional[dict[str, Any]] = None,
    ) -> dict[str, Any]:
        base = self._base_url("local")
        return self._request_json(
            "POST",
            f"{base}/edu/agent/checkins",
            json_body={
                "agent_id": agent_id or self.config.agent_id,
                "status": status,
                "environment": environment,
                "repo": repo,
                "branch": branch,
                "commit": commit,
                "summary": summary,
                "smoke_passed": smoke_passed,
                "smoke_summary": smoke_summary,
                "blockers": blockers or [],
                "next_steps": next_steps or [],
                "metadata": metadata or {},
            },
        )

    def list_agent_checkins(
        self,
        *,
        agent_id: Optional[str] = None,
        status: Optional[str] = None,
        environment: Optional[str] = None,
        limit: int = 20,
    ) -> dict[str, Any]:
        base = self._base_url("local")
        return self._request_json(
            "GET",
            f"{base}/edu/agent/checkins",
            params={
                "agent_id": agent_id,
                "status": status,
                "environment": environment,
                "limit": limit,
            },
        )

    def latest_agent_checkin(self, *, agent_id: Optional[str] = None) -> dict[str, Any]:
        base = self._base_url("local")
        return self._request_json(
            "GET",
            f"{base}/edu/agent/checkins/latest",
            params={"agent_id": agent_id},
        )

    def delete_agent_checkin(self, checkin_id: str) -> dict[str, Any]:
        base = self._base_url("local")
        return self._request_json("DELETE", f"{base}/edu/agent/checkins/{checkin_id}")
