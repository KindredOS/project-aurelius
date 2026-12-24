"""Unit tests for the offline EDU OS curriculum validator and CLI command."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from typer.testing import CliRunner

from edu_ops.cli import app
from edu_ops.curriculum import validate_curriculum

runner = CliRunner()


def _valid_lesson(title: str = "Core Concept") -> str:
    sections = []
    for i in range(1, 7):
        sections.append(
            f"## {title} Section {i}\n\n"
            "[Prompt Wrap Start]\n"
            f"Explore how idea {i} shows up in everyday systems. Prompt: How does part {i} work?\n"
            "[Prompt Wrap End]\n\n"
            "This paragraph explains the underlying principle clearly from first principles "
            "and connects concrete observations to broader reasoning without artificial limits. "
            "Understanding why a relationship holds enables applying it to unfamiliar situations.\n\n"
            "[interactive element]\n\n---"
        )
    return "\n\n".join(sections) + "\n"


def _valid_questions() -> List[Dict[str, Any]]:
    questions: List[Dict[str, Any]] = []
    for i in range(1, 26):
        diff = "easy" if i <= 8 else ("medium" if i <= 19 else "hard")
        if i <= 13:
            questions.append(
                {
                    "id": i,
                    "type": "multiple-choice",
                    "difficulty": diff,
                    "question": f"Unique MC question {i} about core principle {i}?",
                    "options": ["Option A", "Option B", "Option C", "Option D"],
                    "correctAnswer": i % 4,
                    "explanation": f"Explanation for MC question {i}.",
                }
            )
        elif i <= 19:
            questions.append(
                {
                    "id": i,
                    "type": "true-false",
                    "difficulty": diff,
                    "question": f"Unique T/F statement {i} about mechanism {i}.",
                    "correctAnswer": i % 2 == 0,
                    "explanation": f"Explanation for T/F question {i}.",
                }
            )
        elif i <= 23:
            ans = f"Accurate concept summary {i} connecting cause and effect."
            questions.append(
                {
                    "id": i,
                    "type": "short-answer",
                    "difficulty": diff,
                    "question": f"Unique short-answer prompt {i}?",
                    "correctAnswer": ans,
                    "sampleAnswer": ans,
                    "explanation": f"Explanation for short-answer question {i}.",
                }
            )
        else:
            pairs = [
                {"left": f"Term {i}A", "right": f"Definition {i}A"},
                {"left": f"Term {i}B", "right": f"Definition {i}B"},
            ]
            questions.append(
                {
                    "id": i,
                    "type": "matching",
                    "difficulty": diff,
                    "question": f"Match terms to definitions for set {i}.",
                    "pairs": pairs,
                    "correctAnswer": {p["left"]: p["right"] for p in pairs},
                    "explanation": f"Explanation for matching question {i}.",
                }
            )
    return questions


def _setup_subject(base: Path, subject: str = "science", module_id: str = "module1") -> Path:
    topics_dir = base / subject / "topics"
    md_dir = base / subject / "markdown" / "module 1"
    quiz_dir = base / subject / "quiz"
    topics_dir.mkdir(parents=True, exist_ok=True)
    md_dir.mkdir(parents=True, exist_ok=True)
    quiz_dir.mkdir(parents=True, exist_ok=True)

    (md_dir / "lesson_one.md").write_text(_valid_lesson("Idea"), encoding="utf-8", newline="\n")
    topic = {
        "id": module_id,
        "name": "Module One",
        "concepts": [{"title": "Lesson One", "markdown": "module%201/lesson_one.md"}],
    }
    (topics_dir / f"{module_id}_topics.json").write_text(json.dumps(topic, indent=2), encoding="utf-8")
    quiz = {
        "id": module_id,
        "title": "Module One Quiz",
        "questions": _valid_questions(),
    }
    (quiz_dir / f"{module_id}.json").write_text(json.dumps(quiz, indent=2), encoding="utf-8")
    return base


def test_valid_curriculum_passes_strict(tmp_path: Path) -> None:
    _setup_subject(tmp_path)
    report = validate_curriculum(tmp_path, subjects=["science"], modules=["module1"], strict=True)
    assert report["ok"] is True
    assert report["summary"]["lessons_valid"] == 1
    assert report["summary"]["quizzes_valid"] == 1
    assert report["summary"]["error_count"] == 0
    assert report["summary"]["warning_count"] == 0


def test_catches_lesson_defects(tmp_path: Path) -> None:
    _setup_subject(tmp_path)
    md = tmp_path / "science" / "markdown" / "module 1" / "lesson_one.md"

    # Stub + missing elements + external URL + mojibake
    md.write_text(
        "# Stub\n_Content coming soon._ https://example.com Itâ€™s broken\n[Prompt Wrap Start] open\n",
        encoding="utf-8",
    )
    report = validate_curriculum(tmp_path, subjects=["science"], modules=["module1"])
    codes = {e["code"] for e in report["errors"]}
    assert not report["ok"]
    assert {
        "stub_too_short",
        "stub_marker",
        "too_few_sections",
        "prompt_wrap_invalid",
        "missing_interactive_marker",
        "external_url",
        "mojibake",
    }.issubset(codes)

    # Broken link
    md.unlink()
    report_missing = validate_curriculum(tmp_path, subjects=["science"], modules=["module1"])
    assert any(e["code"] == "missing_lesson" for e in report_missing["errors"])


def test_catches_quiz_defects_and_strict_warnings(tmp_path: Path) -> None:
    _setup_subject(tmp_path)
    qpath = tmp_path / "science" / "quiz" / "module1.json"

    # Bare array quiz
    qpath.write_text(json.dumps([{"id": "q1"}]), encoding="utf-8")
    r_arr = validate_curriculum(tmp_path, subjects=["science"], modules=["module1"])
    assert any(e["code"] == "quiz_not_object" for e in r_arr["errors"])

    # Duplicates, placeholder short-answer, bool MC answer, out-of-range MC, missing difficulty/sampleAnswer
    qs = _valid_questions()
    qs[0]["correctAnswer"] = True  # bool is subclass of int!
    qs[1]["correctAnswer"] = 99
    qs[2]["question"] = qs[3]["question"]  # duplicate
    qs[20]["correctAnswer"] = "sample answer"
    qs[21].pop("sampleAnswer")
    qs[22].pop("difficulty")
    qpath.write_text(json.dumps({"id": "module1", "title": "T", "questions": qs}), encoding="utf-8")

    r_bad = validate_curriculum(tmp_path, subjects=["science"], modules=["module1"], strict=True)
    err_codes = {e["code"] for e in r_bad["errors"]}
    warn_codes = {w["code"] for w in r_bad["warnings"]}
    assert "mc_invalid_answer" in err_codes
    assert "duplicate_question_text" in err_codes
    assert "sa_placeholder_answer" in err_codes
    assert "sa_missing_sample_answer" in warn_codes
    assert "question_missing_difficulty" in warn_codes
    assert r_bad["ok"] is False


def test_orphan_stub_detection_and_cli_json(tmp_path: Path) -> None:
    _setup_subject(tmp_path)
    # Full subject check expects all 9 modules, so add orphan stub check directly
    orphan = tmp_path / "science" / "markdown" / "module 1" / "orphan_stub.md"
    orphan.write_text("# Orphan\n\nThis is a placeholder for future content.\n", encoding="utf-8")

    report = validate_curriculum(tmp_path, subjects=["science"], strict=False)
    assert any("orphan_stub.md" in o for o in report["orphans"])
    assert any(w["code"] == "orphan_stub" for w in report["warnings"])

    result = runner.invoke(
        app,
        ["--json", "curriculum", "check", "--subject", "science", "--module", "module1", "--strict", "--data-dir", str(tmp_path)],
    )
    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    assert payload["ok"] is True
    assert payload["summary"]["quizzes_valid"] == 1
