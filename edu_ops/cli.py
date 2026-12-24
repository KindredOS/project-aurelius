"""Typed Typer + Rich CLI (`edu`) for Kindred EDU OS (Edu_AiA)."""
from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import sys
from typing import Any, Callable, List, Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from .client import EduBackendClient, EduClientError
from .config import SUBJECTS, TargetEnv
from .curriculum import DEFAULT_DATA_DIR, validate_curriculum

console = Console()
err_console = Console(stderr=True)

# Overridable in tests so CliRunner can inject an in-process TestClient-backed client.
_client_factory: Optional[Callable[[TargetEnv, Optional[str], Optional[str]], EduBackendClient]] = None


@dataclass
class CliState:
    target: TargetEnv = "local"
    api_url: Optional[str] = None
    frontend_url: Optional[str] = None
    json_mode: bool = False


app = typer.Typer(
    name="edu",
    help="Kindred EDU OS (Edu_AiA) backend smoke test, diagnostics & agent ops CLI.",
    no_args_is_help=True,
)
agent_app = typer.Typer(help="Record, inspect, and clean up agent ops check-ins.")
curriculum_app = typer.Typer(help="Validate and inspect local EDU OS curriculum assets.")
app.add_typer(agent_app, name="agent")
app.add_typer(curriculum_app, name="curriculum")


def _state(ctx: typer.Context) -> CliState:
    return ctx.obj if isinstance(ctx.obj, CliState) else CliState()


def _client(ctx: typer.Context) -> EduBackendClient:
    st = _state(ctx)
    if _client_factory is not None:
        return _client_factory(st.target, st.api_url, st.frontend_url)
    return EduBackendClient(
        target=st.target,
        api_url=st.api_url,
        frontend_url=st.frontend_url,
    )


def _emit_json(data: Any) -> None:
    sys.stdout.write(json.dumps(data, indent=2) + "\n")
    sys.stdout.flush()


def _fail(ctx: typer.Context, message: str) -> None:
    if _state(ctx).json_mode:
        sys.stderr.write(json.dumps({"error": message}) + "\n")
    else:
        err_console.print(f"[red]Error:[/red] {message}")
    raise typer.Exit(code=1)


def _run_client(ctx: typer.Context, fn: Callable[[EduBackendClient], Any]) -> Any:
    try:
        with _client(ctx) as client:
            return fn(client)
    except EduClientError as exc:
        _fail(ctx, exc.detail)


def _require_yes_or_confirm(ctx: typer.Context, yes: bool, prompt_text: str) -> None:
    if yes:
        return
    if _state(ctx).json_mode:
        _fail(ctx, f"Confirmation required in --json mode: pass --yes to {prompt_text}.")
    if not typer.confirm(f"Proceed to {prompt_text}?", default=False):
        raise typer.Abort()


@app.callback()
def main_callback(
    ctx: typer.Context,
    target: str = typer.Option("local", "--target", help="Target backend: local or edge."),
    api_url: Optional[str] = typer.Option(None, "--api-url", help="Override API base URL."),
    frontend_url: Optional[str] = typer.Option(
        None, "--frontend-url", help="Override Vite frontend URL."
    ),
    json_output: bool = typer.Option(False, "--json", help="Emit machine-readable JSON output."),
) -> None:
    normalized = target.strip().lower()
    if normalized not in ("local", "edge"):
        raise typer.BadParameter("target must be 'local' or 'edge'")
    ctx.obj = CliState(
        target=normalized,  # type: ignore[arg-type]
        api_url=api_url,
        frontend_url=frontend_url,
        json_mode=json_output,
    )


@app.command("status")
def cmd_status(
    ctx: typer.Context,
    target: str = typer.Option("local", "--target", help="Probe local, edge, or both."),
    frontend: bool = typer.Option(False, "--frontend", help="Also probe local Vite frontend."),
) -> None:
    """Check EDU backend and optional frontend reachability."""
    chosen = target.strip().lower()
    if chosen not in ("local", "edge", "both"):
        raise typer.BadParameter("target must be 'local', 'edge', or 'both'")
    data = _run_client(
        ctx,
        lambda c: c.status(target=chosen, check_frontend=frontend),  # type: ignore[arg-type]
    )
    if _state(ctx).json_mode:
        _emit_json(data)
        return

    table = Table(title="Edu_AiA Connectivity Status")
    table.add_column("Target")
    table.add_column("URL")
    table.add_column("State")
    for name, info in data["targets"].items():
        badge = "[green]ONLINE[/green]" if info["online"] else "[red]OFFLINE[/red]"
        table.add_row(name, info["api_url"], badge)
    if "frontend" in data:
        fe = data["frontend"]
        fe_badge = "[green]ONLINE[/green]" if fe["online"] else "[red]OFFLINE[/red]"
        table.add_row("frontend", fe["url"], fe_badge)
    console.print(table)


@app.command("diagnostics")
def cmd_diagnostics(ctx: typer.Context) -> None:
    """Inspect live H1 Edu_AiA storage writability and entity counts."""
    data = _run_client(ctx, lambda c: c.diagnostics())
    if _state(ctx).json_mode:
        _emit_json(data)
        return
    counts = data.get("counts", {})
    users = counts.get("users_by_role", {})
    panel = Panel(
        "\n".join(
            [
                f"Status: [bold green]{data.get('status')}[/bold green]",
                f"Data Dir: {data.get('storage', {}).get('data_dir')} (writable={data.get('storage', {}).get('writable')})",
                f"Modules: {', '.join(data.get('modules', []))}",
                f"Subjects: {', '.join(data.get('subjects', []))}",
                f"Users: student={users.get('student', 0)}, teacher={users.get('teacher', 0)}, admin={users.get('admin', 0)}",
                f"Agent Check-Ins: {counts.get('agent_checkins', 0)}",
            ]
        ),
        title="EDU OS Backend Diagnostics",
        border_style="cyan",
    )
    console.print(panel)


@app.command("topics")
def cmd_topics(
    ctx: typer.Context,
    subject: Optional[str] = typer.Argument(
        None,
        help="Optional subject (science|technology|engineering|arts|math|lifestyle).",
    ),
) -> None:
    """Fetch subject topics from the EDU backend."""
    if subject is not None and subject.strip().lower() not in SUBJECTS:
        raise typer.BadParameter(f"subject must be one of: {', '.join(SUBJECTS)}")
    data = _run_client(ctx, lambda c: c.subject_topics(subject=subject))
    if _state(ctx).json_mode:
        _emit_json(data)
        return

    table = Table(title=f"EDU Subject Topics ({data['target'].upper()})")
    table.add_column("Subject")
    table.add_column("Topic Count")
    table.add_column("Sample Topics")
    if subject is not None:
        topics = data.get("topics", [])
        sample = ", ".join(str(t.get("name") or t.get("id") or t) for t in topics[:5])
        table.add_row(data["subject"], str(len(topics)), sample)
    else:
        for subj, payload in data.get("subjects", {}).items():
            topics = payload.get("topics", []) if isinstance(payload, dict) else []
            sample = ", ".join(str(t.get("name") or t.get("id") or t) for t in topics[:4])
            table.add_row(subj, str(len(topics)), sample)
    console.print(table)


@app.command("smoke")
def cmd_smoke(
    ctx: typer.Context,
    target: Optional[str] = typer.Option(None, "--target", help="Override global target (local|edge)."),
    write_roundtrip: bool = typer.Option(
        False,
        "--write-roundtrip",
        help="Run POST/GET/DELETE verification on synthetic check-ins (LOCAL).",
    ),
    frontend: bool = typer.Option(False, "--frontend", help="Include Vite frontend check."),
    post_checkin: bool = typer.Option(
        False,
        "--post-checkin",
        help="Persist a summary agent check-in record with the smoke result (LOCAL).",
    ),
    agent_id: Optional[str] = typer.Option(None, "--agent-id", help="Agent ID for smoke check-in."),
) -> None:
    """Run automated smoke tests against the EDU backend."""
    chosen: Optional[TargetEnv] = None
    if target is not None:
        norm = target.strip().lower()
        if norm not in ("local", "edge"):
            raise typer.BadParameter("target must be 'local' or 'edge'")
        chosen = norm  # type: ignore[assignment]

    report = _run_client(
        ctx,
        lambda c: c.run_smoke_suite(
            target=chosen,
            include_write_roundtrip=write_roundtrip,
            include_frontend=frontend,
            post_checkin=post_checkin,
            agent_id=agent_id,
        ),
    )

    if _state(ctx).json_mode:
        _emit_json(report)
    else:
        table = Table(
            title=f"EDU Smoke Suite ({report['target'].upper()} — {report['passed_count']}/{report['total_checks']} passed)"
        )
        table.add_column("Check")
        table.add_column("Method")
        table.add_column("Status")
        table.add_column("Latency (ms)")
        table.add_column("Notes")
        for check in report["checks"]:
            badge = (
                f"[green]PASS ({check['status_code']})[/green]"
                if check["ok"]
                else f"[red]FAIL ({check['status_code']})[/red]"
            )
            table.add_row(
                check["name"],
                check["method"],
                badge,
                str(check["latency_ms"]),
                check.get("error") or "",
            )
        console.print(table)

    if not report["passed"]:
        raise typer.Exit(code=1)


# === AGENT SUBCOMMANDS ===


@agent_app.command("checkin")
def agent_checkin(
    ctx: typer.Context,
    summary: str = typer.Option(..., "--summary", help="Check-in summary message."),
    agent_id: Optional[str] = typer.Option(None, "--agent-id", help="Agent identifier."),
    status: str = typer.Option("ok", "--status", help="ok | degraded | blocked | in_progress"),
    environment: str = typer.Option("LOCAL", "--environment", help="LOCAL or EDGE."),
    repo: str = typer.Option("Edu_AiA", "--repo", help="Repository name."),
    branch: Optional[str] = typer.Option(None, "--branch", help="Git branch name."),
    commit: Optional[str] = typer.Option(None, "--commit", help="Git commit hash."),
    blocker: List[str] = typer.Option([], "--blocker", help="Blocker (repeatable)."),
    next_step: List[str] = typer.Option([], "--next-step", help="Next step (repeatable)."),
) -> None:
    """Post an engineering/agent check-in to H1."""
    if status not in ("ok", "degraded", "blocked", "in_progress"):
        raise typer.BadParameter("status must be ok, degraded, blocked, or in_progress")
    data = _run_client(
        ctx,
        lambda c: c.post_agent_checkin(
            summary=summary,
            agent_id=agent_id,
            status=status,  # type: ignore[arg-type]
            environment=environment,
            repo=repo,
            branch=branch,
            commit=commit,
            blockers=blocker,
            next_steps=next_step,
        ),
    )
    if _state(ctx).json_mode:
        _emit_json(data)
    else:
        console.print(f"[green]Recorded agent check-in[/green] {data['id']} ({data['status']})")


@agent_app.command("list")
def agent_list(
    ctx: typer.Context,
    agent_id: Optional[str] = typer.Option(None, "--agent-id"),
    status: Optional[str] = typer.Option(None, "--status"),
    environment: Optional[str] = typer.Option(None, "--environment"),
    limit: int = typer.Option(20, "--limit", min=1, max=200),
) -> None:
    """List recent agent check-ins."""
    data = _run_client(
        ctx,
        lambda c: c.list_agent_checkins(
            agent_id=agent_id,
            status=status,
            environment=environment,
            limit=limit,
        ),
    )
    if _state(ctx).json_mode:
        _emit_json(data)
        return
    table = Table(title=f"Agent Check-Ins ({data['returned']}/{data['total']})")
    table.add_column("ID")
    table.add_column("Agent")
    table.add_column("Status")
    table.add_column("Created At")
    table.add_column("Summary")
    for item in data["checkins"]:
        table.add_row(
            item["id"],
            item["agent_id"],
            item["status"],
            item["created_at"],
            item["summary"],
        )
    console.print(table)


@agent_app.command("latest")
def agent_latest(
    ctx: typer.Context,
    agent_id: Optional[str] = typer.Option(None, "--agent-id"),
) -> None:
    """Show the latest agent check-in."""
    data = _run_client(ctx, lambda c: c.latest_agent_checkin(agent_id=agent_id))
    if _state(ctx).json_mode:
        _emit_json(data)
        return
    latest = data.get("latest")
    if not latest:
        console.print("[dim]No agent check-ins recorded.[/dim]")
        return
    console.print(
        Panel(
            f"ID: {latest['id']}\nAgent: {latest['agent_id']} ({latest['status']})\n"
            f"At: {latest['created_at']}\nSummary: {latest['summary']}",
            title="Latest Agent Check-In",
        )
    )


@agent_app.command("delete")
def agent_delete(
    ctx: typer.Context,
    checkin_id: str = typer.Argument(...),
    yes: bool = typer.Option(False, "--yes", "-y", help="Confirm deletion."),
) -> None:
    """Delete an agent check-in record."""
    _require_yes_or_confirm(ctx, yes, f"delete agent check-in {checkin_id}")
    data = _run_client(ctx, lambda c: c.delete_agent_checkin(checkin_id))
    if _state(ctx).json_mode:
        _emit_json(data)
    else:
        console.print(f"[green]Deleted[/green] {data['id']}")


@curriculum_app.command("check")
def curriculum_check(
    ctx: typer.Context,
    subject: Optional[List[str]] = typer.Option(
        None, "--subject", help="Subject(s) to check (repeatable). Defaults to all 6."
    ),
    module: Optional[List[str]] = typer.Option(
        None, "--module", help="Module ID(s) to check (repeatable, e.g., module2)."
    ),
    strict: bool = typer.Option(
        False, "--strict", help="Treat warnings (missing difficulty/sampleAnswer, orphan stubs) as failures."
    ),
    data_dir: Optional[Path] = typer.Option(
        None, "--data-dir", help="Override curriculum data directory (defaults to public/data)."
    ),
) -> None:
    """Validate topic links, markdown structure, zero-egress compliance, and quiz schemas."""
    report = validate_curriculum(
        data_dir=data_dir or DEFAULT_DATA_DIR,
        subjects=subject,
        modules=module,
        strict=strict,
    )
    if _state(ctx).json_mode:
        _emit_json(report)
        if not report["ok"]:
            raise typer.Exit(code=1)
        return

    summary = report["summary"]
    table = Table(title="EDU OS Curriculum Validation")
    table.add_column("Subject")
    table.add_column("Modules", justify="right")
    table.add_column("Lessons", justify="right")
    table.add_column("Quizzes", justify="right")
    table.add_column("Errors", justify="right")
    table.add_column("Warnings", justify="right")
    table.add_column("Orphans", justify="right")
    for subj, stats in report["per_subject"].items():
        err_style = "red" if stats["errors"] else "green"
        warn_style = "yellow" if stats["warnings"] else "dim"
        table.add_row(
            subj,
            str(stats["modules_checked"]),
            f"{stats['lessons_valid']}/{stats['lessons_checked']}",
            f"{stats['quizzes_valid']}/{stats['quizzes_checked']}",
            f"[{err_style}]{stats['errors']}[/{err_style}]",
            f"[{warn_style}]{stats['warnings']}[/{warn_style}]",
            str(stats["orphans"]),
        )
    console.print(table)
    console.print(
        f"Total: {summary['lessons_valid']}/{summary['lessons_checked']} lessons valid, "
        f"{summary['quizzes_valid']}/{summary['quizzes_checked']} quizzes valid, "
        f"{summary['error_count']} error(s), {summary['warning_count']} warning(s), "
        f"{summary['orphan_files']} orphan file(s)."
    )

    shown = 0
    for item in report["errors"][:40]:
        loc = item["path"] or item["subject"]
        console.print(f"[red]ERROR[/red] [{item['code']}] {loc}: {item['message']}")
        shown += 1
    if len(report["errors"]) > 40:
        console.print(f"[dim]... and {len(report['errors']) - 40} more error(s).[/dim]")
    remaining = max(0, 40 - shown)
    if remaining:
        for item in report["warnings"][:remaining]:
            loc = item["path"] or item["subject"]
            console.print(f"[yellow]WARN[/yellow]  [{item['code']}] {loc}: {item['message']}")
        if len(report["warnings"]) > remaining:
            console.print(f"[dim]... and {len(report['warnings']) - remaining} more warning(s).[/dim]")

    if not report["ok"]:
        raise typer.Exit(code=1)


def main() -> None:
    app()


if __name__ == "__main__":
    main()
