"""Offline curriculum validator for Kindred EDU OS (Edu_AiA).

Checks topic JSON integrity, lesson markdown quality and zero-egress compliance,
quiz schema/uniqueness/difficulty parity, and unreferenced orphan stubs.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple
from urllib.parse import unquote

from .config import SUBJECTS

DEFAULT_DATA_DIR = Path(__file__).resolve().parent.parent / "public" / "data"

EXPECTED_TOPIC_IDS: Tuple[str, ...] = (
    "overview",
    "module1",
    "module2",
    "module3",
    "module4",
    "module5",
    "module6",
    "module7",
    "module8",
)

VALID_QUESTION_TYPES = {"multiple-choice", "true-false", "short-answer", "matching"}
VALID_DIFFICULTIES = {"easy", "medium", "hard"}
REQUIRED_QUIZ_LENGTH = 25
MIN_LESSON_BYTES = 500
MIN_SECTION_HEADINGS = 5

URL_RE = re.compile(r"https?://", re.IGNORECASE)
MOJIBAKE_RE = re.compile(r"Ã.|â€|Â[^\w]")
SECTION_HEADING_RE = re.compile(r"^#{2,3}\s+\S", re.MULTILINE)
STUB_MARKERS = ("_Content coming soon._", "This is a placeholder for")


def _issue(
    severity: str,
    code: str,
    message: str,
    *,
    subject: str,
    module: Optional[str] = None,
    path: Optional[str] = None,
) -> Dict[str, Any]:
    return {
        "severity": severity,
        "code": code,
        "subject": subject,
        "module": module,
        "path": path,
        "message": message,
    }


def _rel_display(path: Path, data_dir: Path) -> str:
    try:
        return path.resolve().relative_to(data_dir.resolve()).as_posix()
    except ValueError:
        return path.as_posix()


def _validate_markdown_lesson(
    md_path: Path,
    *,
    data_dir: Path,
    subject: str,
    module_id: str,
    errors: List[Dict[str, Any]],
) -> bool:
    rel = _rel_display(md_path, data_dir)
    if not md_path.exists():
        errors.append(
            _issue(
                "error",
                "missing_lesson",
                f"Referenced lesson file does not exist: {rel}",
                subject=subject,
                module=module_id,
                path=rel,
            )
        )
        return False

    raw_bytes = md_path.read_bytes()
    try:
        text = raw_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        errors.append(
            _issue(
                "error",
                "invalid_utf8",
                f"Lesson file is not valid UTF-8: {exc}",
                subject=subject,
                module=module_id,
                path=rel,
            )
        )
        return False

    ok = True
    if MOJIBAKE_RE.search(text):
        errors.append(
            _issue(
                "error",
                "mojibake",
                "Detected UTF-8 mojibake sequence (e.g., Ã/â€/Â).",
                subject=subject,
                module=module_id,
                path=rel,
            )
        )
        ok = False

    if len(raw_bytes) < MIN_LESSON_BYTES:
        errors.append(
            _issue(
                "error",
                "stub_too_short",
                f"Lesson is only {len(raw_bytes)} bytes (minimum {MIN_LESSON_BYTES}).",
                subject=subject,
                module=module_id,
                path=rel,
            )
        )
        ok = False

    for marker in STUB_MARKERS:
        if marker in text:
            errors.append(
                _issue(
                    "error",
                    "stub_marker",
                    f"Lesson contains placeholder marker: {marker!r}",
                    subject=subject,
                    module=module_id,
                    path=rel,
                )
            )
            ok = False

    section_count = len(SECTION_HEADING_RE.findall(text))
    if section_count < MIN_SECTION_HEADINGS:
        errors.append(
            _issue(
                "error",
                "too_few_sections",
                f"Lesson has {section_count} '##'/'###' headings (minimum {MIN_SECTION_HEADINGS}).",
                subject=subject,
                module=module_id,
                path=rel,
            )
        )
        ok = False

    wrap_starts = text.count("[Prompt Wrap Start]")
    wrap_ends = text.count("[Prompt Wrap End]")
    if wrap_starts != wrap_ends or wrap_starts < 1:
        errors.append(
            _issue(
                "error",
                "prompt_wrap_invalid",
                f"Expected >= 1 balanced [Prompt Wrap Start]/[Prompt Wrap End] (found {wrap_starts}/{wrap_ends}).",
                subject=subject,
                module=module_id,
                path=rel,
            )
        )
        ok = False

    interactive_count = text.count("[interactive element]")
    if interactive_count < 1:
        errors.append(
            _issue(
                "error",
                "missing_interactive_marker",
                "Lesson must contain at least 1 [interactive element] marker.",
                subject=subject,
                module=module_id,
                path=rel,
            )
        )
        ok = False

    if URL_RE.search(text):
        errors.append(
            _issue(
                "error",
                "external_url",
                "Lesson contains an external http(s):// URL (violates zero-egress policy).",
                subject=subject,
                module=module_id,
                path=rel,
            )
        )
        ok = False

    return ok


def _validate_quiz(
    quiz_path: Path,
    *,
    data_dir: Path,
    subject: str,
    module_id: str,
    errors: List[Dict[str, Any]],
    warnings: List[Dict[str, Any]],
) -> bool:
    rel = _rel_display(quiz_path, data_dir)
    if not quiz_path.exists():
        errors.append(
            _issue(
                "error",
                "missing_quiz",
                f"Missing quiz file: {rel}",
                subject=subject,
                module=module_id,
                path=rel,
            )
        )
        return False

    try:
        raw_text = quiz_path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        errors.append(
            _issue(
                "error",
                "invalid_utf8",
                f"Quiz file is not valid UTF-8: {exc}",
                subject=subject,
                module=module_id,
                path=rel,
            )
        )
        return False

    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        errors.append(
            _issue(
                "error",
                "invalid_json",
                f"Invalid JSON in quiz file: {exc}",
                subject=subject,
                module=module_id,
                path=rel,
            )
        )
        return False

    if not isinstance(data, dict):
        errors.append(
            _issue(
                "error",
                "quiz_not_object",
                f"Quiz JSON must be an object, got {type(data).__name__}.",
                subject=subject,
                module=module_id,
                path=rel,
            )
        )
        return False

    ok = True
    if URL_RE.search(raw_text):
        errors.append(
            _issue(
                "error",
                "external_url",
                "Quiz contains an external http(s):// URL (violates zero-egress policy).",
                subject=subject,
                module=module_id,
                path=rel,
            )
        )
        ok = False

    if MOJIBAKE_RE.search(raw_text):
        errors.append(
            _issue(
                "error",
                "mojibake",
                "Detected UTF-8 mojibake sequence in quiz JSON.",
                subject=subject,
                module=module_id,
                path=rel,
            )
        )
        ok = False

    if not isinstance(data.get("id"), str) or not data["id"].strip():
        errors.append(
            _issue(
                "error",
                "quiz_missing_id",
                "Quiz must have a non-empty string 'id'.",
                subject=subject,
                module=module_id,
                path=rel,
            )
        )
        ok = False

    if not isinstance(data.get("title"), str) or not data["title"].strip():
        errors.append(
            _issue(
                "error",
                "quiz_missing_title",
                "Quiz must have a non-empty string 'title'.",
                subject=subject,
                module=module_id,
                path=rel,
            )
        )
        ok = False

    questions = data.get("questions")
    if not isinstance(questions, list):
        errors.append(
            _issue(
                "error",
                "quiz_missing_questions",
                "Quiz must have a 'questions' list.",
                subject=subject,
                module=module_id,
                path=rel,
            )
        )
        return False

    if len(questions) != REQUIRED_QUIZ_LENGTH:
        errors.append(
            _issue(
                "error",
                "quiz_wrong_length",
                f"Quiz has {len(questions)} questions (expected {REQUIRED_QUIZ_LENGTH}).",
                subject=subject,
                module=module_id,
                path=rel,
            )
        )
        ok = False

    seen_ids: Set[str] = set()
    seen_prompts: Set[str] = set()
    duplicate_prompts = 0

    for idx, q in enumerate(questions, start=1):
        if not isinstance(q, dict):
            errors.append(
                _issue(
                    "error",
                    "question_not_object",
                    f"Question #{idx} is not an object.",
                    subject=subject,
                    module=module_id,
                    path=rel,
                )
            )
            ok = False
            continue

        qid = q.get("id")
        if qid is None or str(qid).strip() == "":
            errors.append(
                _issue(
                    "error",
                    "question_missing_id",
                    f"Question #{idx} is missing 'id'.",
                    subject=subject,
                    module=module_id,
                    path=rel,
                )
            )
            ok = False
        else:
            qid_key = str(qid).strip()
            if qid_key in seen_ids:
                errors.append(
                    _issue(
                        "error",
                        "duplicate_question_id",
                        f"Duplicate question id {qid_key!r}.",
                        subject=subject,
                        module=module_id,
                        path=rel,
                    )
                )
                ok = False
            seen_ids.add(qid_key)

        prompt = q.get("question")
        if not isinstance(prompt, str) or not prompt.strip():
            errors.append(
                _issue(
                    "error",
                    "question_missing_text",
                    f"Question #{idx} (id={qid}) is missing 'question' text.",
                    subject=subject,
                    module=module_id,
                    path=rel,
                )
            )
            ok = False
        else:
            norm_prompt = prompt.strip().lower()
            if norm_prompt in seen_prompts:
                duplicate_prompts += 1
            else:
                seen_prompts.add(norm_prompt)

        explanation = q.get("explanation")
        if not isinstance(explanation, str) or not explanation.strip():
            errors.append(
                _issue(
                    "error",
                    "question_missing_explanation",
                    f"Question #{idx} (id={qid}) is missing 'explanation'.",
                    subject=subject,
                    module=module_id,
                    path=rel,
                )
            )
            ok = False

        difficulty = q.get("difficulty")
        if difficulty not in VALID_DIFFICULTIES:
            warnings.append(
                _issue(
                    "warning",
                    "question_missing_difficulty",
                    f"Question #{idx} (id={qid}) has invalid/missing difficulty {difficulty!r}.",
                    subject=subject,
                    module=module_id,
                    path=rel,
                )
            )

        qtype = q.get("type")
        if qtype not in VALID_QUESTION_TYPES:
            errors.append(
                _issue(
                    "error",
                    "question_invalid_type",
                    f"Question #{idx} (id={qid}) has invalid type {qtype!r}.",
                    subject=subject,
                    module=module_id,
                    path=rel,
                )
            )
            ok = False
            continue

        ans = q.get("correctAnswer")
        if qtype == "multiple-choice":
            options = q.get("options")
            if (
                not isinstance(options, list)
                or len(options) < 4
                or not all(isinstance(opt, str) and opt.strip() for opt in options)
            ):
                errors.append(
                    _issue(
                        "error",
                        "mc_invalid_options",
                        f"Question #{idx} (id={qid}) multiple-choice needs >= 4 non-empty string options.",
                        subject=subject,
                        module=module_id,
                        path=rel,
                    )
                )
                ok = False
            elif not (isinstance(ans, int) and not isinstance(ans, bool) and 0 <= ans < len(options)):
                errors.append(
                    _issue(
                        "error",
                        "mc_invalid_answer",
                        f"Question #{idx} (id={qid}) correctAnswer must be int index in [0, {len(options) - 1}], got {ans!r}.",
                        subject=subject,
                        module=module_id,
                        path=rel,
                    )
                )
                ok = False
        elif qtype == "true-false":
            if not isinstance(ans, bool):
                errors.append(
                    _issue(
                        "error",
                        "tf_invalid_answer",
                        f"Question #{idx} (id={qid}) true-false correctAnswer must be bool, got {ans!r}.",
                        subject=subject,
                        module=module_id,
                        path=rel,
                    )
                )
                ok = False
        elif qtype == "short-answer":
            if not isinstance(ans, str) or not ans.strip():
                errors.append(
                    _issue(
                        "error",
                        "sa_missing_correct_answer",
                        f"Question #{idx} (id={qid}) short-answer must have non-empty string correctAnswer.",
                        subject=subject,
                        module=module_id,
                        path=rel,
                    )
                )
                ok = False
            elif ans.strip().lower() == "sample answer":
                errors.append(
                    _issue(
                        "error",
                        "sa_placeholder_answer",
                        f"Question #{idx} (id={qid}) short-answer has placeholder correctAnswer 'sample answer'.",
                        subject=subject,
                        module=module_id,
                        path=rel,
                    )
                )
                ok = False
            sample = q.get("sampleAnswer")
            if not isinstance(sample, str) or not sample.strip():
                warnings.append(
                    _issue(
                        "warning",
                        "sa_missing_sample_answer",
                        f"Question #{idx} (id={qid}) short-answer is missing sampleAnswer.",
                        subject=subject,
                        module=module_id,
                        path=rel,
                    )
                )
        elif qtype == "matching":
            pairs = q.get("pairs")
            if (
                not isinstance(pairs, list)
                or len(pairs) == 0
                or not all(
                    isinstance(p, dict)
                    and isinstance(p.get("left"), str)
                    and p["left"].strip()
                    and isinstance(p.get("right"), str)
                    and p["right"].strip()
                    for p in pairs
                )
            ):
                errors.append(
                    _issue(
                        "error",
                        "matching_invalid_pairs",
                        f"Question #{idx} (id={qid}) matching needs non-empty pairs of {{left, right}} strings.",
                        subject=subject,
                        module=module_id,
                        path=rel,
                    )
                )
                ok = False
            elif not isinstance(ans, dict):
                errors.append(
                    _issue(
                        "error",
                        "matching_invalid_answer",
                        f"Question #{idx} (id={qid}) matching correctAnswer must be an object mapping left->right.",
                        subject=subject,
                        module=module_id,
                        path=rel,
                    )
                )
                ok = False
            else:
                for p in pairs:
                    left, right = p["left"], p["right"]
                    if ans.get(left) != right:
                        errors.append(
                            _issue(
                                "error",
                                "matching_answer_mismatch",
                                f"Question #{idx} (id={qid}) matching correctAnswer mismatch for {left!r}.",
                                subject=subject,
                                module=module_id,
                                path=rel,
                            )
                        )
                        ok = False

    if duplicate_prompts > 0:
        errors.append(
            _issue(
                "error",
                "duplicate_question_text",
                f"Quiz contains {duplicate_prompts} duplicate question prompt(s) ({len(seen_prompts)} unique / {len(questions)} total).",
                subject=subject,
                module=module_id,
                path=rel,
            )
        )
        ok = False

    return ok


def validate_curriculum(
    data_dir: Path = DEFAULT_DATA_DIR,
    subjects: Optional[Sequence[str]] = None,
    modules: Optional[Sequence[str]] = None,
    strict: bool = False,
) -> Dict[str, Any]:
    """Validate curriculum files under `data_dir` and return a structured report."""
    root = Path(data_dir)
    selected_subjects = [s.strip().lower() for s in subjects] if subjects else list(SUBJECTS)
    selected_modules = [m.strip().lower() for m in modules] if modules else None

    errors: List[Dict[str, Any]] = []
    warnings: List[Dict[str, Any]] = []
    orphans: List[str] = []
    per_subject: Dict[str, Dict[str, int]] = {}

    total_modules = 0
    total_lessons = 0
    total_lessons_valid = 0
    total_quizzes = 0
    total_quizzes_valid = 0

    for subject in selected_subjects:
        subj_dir = root / subject
        topics_dir = subj_dir / "topics"
        md_dir = subj_dir / "markdown"
        quiz_dir = subj_dir / "quiz"

        subj_stats = {
            "modules_checked": 0,
            "lessons_checked": 0,
            "lessons_valid": 0,
            "quizzes_checked": 0,
            "quizzes_valid": 0,
            "errors": 0,
            "warnings": 0,
            "orphans": 0,
        }
        err_before = len(errors)
        warn_before = len(warnings)

        if not topics_dir.is_dir():
            errors.append(
                _issue(
                    "error",
                    "missing_topics_dir",
                    f"Missing topics directory: {_rel_display(topics_dir, root)}",
                    subject=subject,
                )
            )
            subj_stats["errors"] = len(errors) - err_before
            per_subject[subject] = subj_stats
            continue

        referenced_md: Set[Path] = set()
        expected_ids = list(selected_modules) if selected_modules else list(EXPECTED_TOPIC_IDS)

        for mod_id in expected_ids:
            topic_file = topics_dir / f"{mod_id}_topics.json"
            if not topic_file.exists():
                errors.append(
                    _issue(
                        "error",
                        "missing_topic_file",
                        f"Missing topic file: {_rel_display(topic_file, root)}",
                        subject=subject,
                        module=mod_id,
                        path=_rel_display(topic_file, root),
                    )
                )
                continue

            subj_stats["modules_checked"] += 1
            total_modules += 1

            try:
                topic_data = json.loads(topic_file.read_text(encoding="utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                errors.append(
                    _issue(
                        "error",
                        "invalid_topic_json",
                        f"Invalid topic JSON: {exc}",
                        subject=subject,
                        module=mod_id,
                        path=_rel_display(topic_file, root),
                    )
                )
                continue

            if not isinstance(topic_data, dict):
                errors.append(
                    _issue(
                        "error",
                        "topic_not_object",
                        "Topic JSON must be an object.",
                        subject=subject,
                        module=mod_id,
                        path=_rel_display(topic_file, root),
                    )
                )
                continue

            concepts = topic_data.get("concepts")
            if not isinstance(concepts, list) or len(concepts) == 0:
                errors.append(
                    _issue(
                        "error",
                        "topic_empty_concepts",
                        "Topic JSON must have a non-empty 'concepts' list.",
                        subject=subject,
                        module=mod_id,
                        path=_rel_display(topic_file, root),
                    )
                )
            else:
                for concept in concepts:
                    if not isinstance(concept, dict) or not concept.get("markdown"):
                        errors.append(
                            _issue(
                                "error",
                                "concept_missing_markdown",
                                "Concept entry is missing 'markdown' path.",
                                subject=subject,
                                module=mod_id,
                                path=_rel_display(topic_file, root),
                            )
                        )
                        continue
                    rel_md = unquote(str(concept["markdown"])).replace("\\", "/")
                    md_path = (md_dir / rel_md).resolve()
                    referenced_md.add(md_path)
                    subj_stats["lessons_checked"] += 1
                    total_lessons += 1
                    if _validate_markdown_lesson(
                        md_path,
                        data_dir=root,
                        subject=subject,
                        module_id=mod_id,
                        errors=errors,
                    ):
                        subj_stats["lessons_valid"] += 1
                        total_lessons_valid += 1

            quiz_id = str(topic_data.get("id") or mod_id).strip()
            quiz_path = quiz_dir / f"{quiz_id}.json"
            subj_stats["quizzes_checked"] += 1
            total_quizzes += 1
            if _validate_quiz(
                quiz_path,
                data_dir=root,
                subject=subject,
                module_id=mod_id,
                errors=errors,
                warnings=warnings,
            ):
                subj_stats["quizzes_valid"] += 1
                total_quizzes_valid += 1

        # Scan orphan .md files only when validating full subject (all modules)
        if selected_modules is None and md_dir.is_dir():
            for md_file in sorted(md_dir.rglob("*.md")):
                resolved = md_file.resolve()
                if resolved not in referenced_md:
                    rel_orphan = _rel_display(md_file, root)
                    orphans.append(rel_orphan)
                    subj_stats["orphans"] += 1
                    raw = md_file.read_bytes()
                    text = raw.decode("utf-8", errors="replace")
                    if len(raw) < MIN_LESSON_BYTES or any(m in text for m in STUB_MARKERS):
                        warnings.append(
                            _issue(
                                "warning",
                                "orphan_stub",
                                f"Unreferenced placeholder/stub markdown file ({len(raw)} bytes): {rel_orphan}",
                                subject=subject,
                                path=rel_orphan,
                            )
                        )

        subj_stats["errors"] = len(errors) - err_before
        subj_stats["warnings"] = len(warnings) - warn_before
        per_subject[subject] = subj_stats

    ok = len(errors) == 0 and (not strict or len(warnings) == 0)

    return {
        "ok": ok,
        "strict": strict,
        "data_dir": str(root),
        "summary": {
            "subjects_checked": len(selected_subjects),
            "modules_checked": total_modules,
            "lessons_checked": total_lessons,
            "lessons_valid": total_lessons_valid,
            "quizzes_checked": total_quizzes,
            "quizzes_valid": total_quizzes_valid,
            "error_count": len(errors),
            "warning_count": len(warnings),
            "orphan_files": len(orphans),
        },
        "per_subject": per_subject,
        "errors": errors,
        "warnings": warnings,
        "orphans": orphans,
    }
