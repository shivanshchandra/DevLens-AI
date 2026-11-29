from __future__ import annotations

from typing import Any


SUPPORTED_INTENTS = {
    "summary",
    "risk",
    "fix_priority",
    "quick_wins",
    "architecture",
    "security",
    "complexity",
    "technical_debt",
    "production_readiness",
    "files",
    "quality",
    "maintainability",
    "testing",
    "general_repo",
}

UNSUPPORTED_PATTERNS = [
    "weather",
    "temperature",
    "news",
    "world",
    "politics",
    "president",
    "prime minister",
    "stock price",
    "crypto",
    "bitcoin",
    "ipl",
    "football",
    "cricket",
    "movie",
    "song",
    "lyrics",
    "recipe",
    "travel",
    "restaurant",
    "joke",
    "who won",
    "today news",
]

INTENT_PATTERNS: list[tuple[str, list[str]]] = [
    (
        "fix_priority",
        [
            "fix first",
            "what should i fix",
            "priority",
            "start with",
            "where should i start",
            "refactor first",
            "what should i do now",
            "what do i do now",
            "what should i do next",
            "what next",
            "next step",
            "where do i begin",
            "where should i begin",
        ],
    ),
    (
        "quick_wins",
        [
            "quick win",
            "quick wins",
            "under 1 hour",
            "under 1 hr",
            "small changes",
            "easy improvements",
            "quickly improve",
            "improve quickly",
            "easy cleanup",
        ],
    ),
    ("risk", ["risky", "risk", "danger", "unsafe", "problematic", "fragile"]),
    ("security", ["security", "vulnerability", "vulnerabilities", "secret", "secrets", "token leak", "insecure"]),
    ("architecture", ["architecture", "coupling", "boundary", "dependency hub", "layering", "structure", "module design"]),
    ("complexity", ["complexity", "complex", "hotspot", "hotspots", "maintainability hotspot"]),
    ("technical_debt", ["technical debt", "debt", "cleanup burden", "maintenance pain"]),
    (
        "production_readiness",
        [
            "production",
            "deploy",
            "deployment",
            "release",
            "launch",
            "ship",
            "go live",
            "ready for prod",
            "can i deploy",
            "can i deploy now",
            "is it safe to deploy",
            "can i launch",
            "can i ship now",
            "ready for production",
        ],
    ),
    ("files", ["which files", "where is", "file", "files", "auth", "login", "jwt", "token", "configuration"]),
    ("quality", ["quality", "code quality", "standards", "cleanliness"]),
    ("maintainability", ["maintainability", "maintainable", "hard to maintain", "maintenance"]),
    ("testing", ["test", "tests", "testing", "coverage"]),
    (
        "summary",
        [
            "summary",
            "summarize",
            "overview",
            "plain language",
            "explain this scan",
            "simple summary",
            "tell me about this repo",
            "what is going on here",
            "how does this repo look",
            "what language",
            "languages",
            "what is in this repo",
            "what is there in this repo",
            "tech stack",
            "stack",
            "technologies",
            "framework",
            "frameworks",
        ],
    ),
]


KEYWORD_SECTION_MAP = {
    "language": ["file_feature_summary", "architecture.summary", "ai.summary", "ai.simpleSummary"],
    "languages": ["file_feature_summary", "architecture.summary", "ai.summary", "ai.simpleSummary"],
    "stack": ["file_feature_summary", "architecture.summary", "ai.summary", "ai.simpleSummary"],
    "framework": ["architecture.summary", "file_feature_summary", "ai.summary"],
    "frameworks": ["architecture.summary", "file_feature_summary", "ai.summary"],
    "technology": ["file_feature_summary", "architecture.summary", "ai.summary"],
    "technologies": ["file_feature_summary", "architecture.summary", "ai.summary"],
    "risk": ["ai.riskExplanation", "risk_summary", "ml.summary", "top_files_to_fix", "findings"],
    "risky": ["ai.riskExplanation", "risk_summary", "ml.summary", "top_files_to_fix", "findings"],
    "security": ["findings", "fix_suggestions", "risk_summary"],
    "secret": ["findings", "fix_suggestions"],
    "dependency": ["architecture.summary", "architecture.dependencyHubs", "findings"],
    "dependencies": ["architecture.summary", "architecture.dependencyHubs", "findings"],
    "architecture": ["architecture.summary", "architecture.smells", "architecture.recommendations"],
    "coupling": ["architecture.couplingHotspots", "architecture.summary", "architecture.recommendations"],
    "boundary": ["architecture.boundaryWarnings", "architecture.summary", "architecture.recommendations"],
    "refactor": ["top_files_to_fix", "ai.refactorPlan", "fix_suggestions"],
    "fix": ["top_files_to_fix", "fix_suggestions", "ai.refactorPlan", "findings"],
    "files": ["top_files_to_fix", "findings", "fix_suggestions", "architecture.couplingHotspots", "file_feature_summary"],
    "start": ["top_files_to_fix", "fix_suggestions", "ai.refactorPlan"],
    "summary": ["ai.summary", "ai.simpleSummary", "ml.summary", "architecture.summary", "file_feature_summary"],
    "overview": ["ai.summary", "ai.simpleSummary", "ml.summary", "architecture.summary", "file_feature_summary"],
    "debt": ["ml.summary", "ai.riskExplanation", "top_files_to_fix"],
    "quality": ["findings", "top_files_to_fix", "ml.summary"],
    "auth": ["findings", "top_files_to_fix", "fix_suggestions"],
    "login": ["findings", "top_files_to_fix", "fix_suggestions"],
    "token": ["findings", "fix_suggestions"],
    "jwt": ["findings", "fix_suggestions"],
    "complexity": ["metrics.complexityHotspots", "top_files_to_fix", "findings"],
    "production": ["risk_summary", "fix_suggestions", "top_files_to_fix", "architecture.summary"],
    "deploy": ["risk_summary", "fix_suggestions", "top_files_to_fix", "architecture.summary"],
    "launch": ["risk_summary", "fix_suggestions", "top_files_to_fix", "architecture.summary"],
}


def _safe_list(value: Any) -> list:
    return value if isinstance(value, list) else []


def _safe_dict(value: Any) -> dict:
    return value if isinstance(value, dict) else {}


def _safe_str(value: Any, default: str = "") -> str:
    if value is None:
        return default
    return str(value)


def _safe_int(value: Any, default: int = 0) -> int:
    try:
        if value is None:
            return default
        return int(value)
    except (TypeError, ValueError):
        return default


def _safe_float(value: Any, default: float = 0.0) -> float:
    try:
        if value is None:
            return default
        return float(value)
    except (TypeError, ValueError):
        return default


def _tokenize(text: str) -> list[str]:
    return [part.strip(".,:;!?()[]{}\"'").lower() for part in text.split() if part.strip()]


def _contains_any(text: str, patterns: list[str]) -> bool:
    return any(pattern in text for pattern in patterns)


def _classify_question(question: str) -> tuple[str, str]:
    q = question.strip().lower()

    if not q:
        return "unsupported", "Please ask a question about this repository, scan, architecture, risk, fixes, or production readiness."

    if _contains_any(q, UNSUPPORTED_PATTERNS):
        return "unsupported", "This chat is designed for repository and scan questions only."

    for intent, patterns in INTENT_PATTERNS:
        if _contains_any(q, patterns):
            return intent, "supported"

    repo_words = [
        "repo",
        "repository",
        "project",
        "github",
        "scan",
        "codebase",
        "code",
        "app",
        "backend",
        "frontend",
        "module",
        "file",
        "files",
        "risk",
        "security",
        "architecture",
        "refactor",
        "deploy",
        "production",
        "health score",
        "grade",
    ]

    if _contains_any(q, repo_words):
        return "general_repo", "supported"

    vague_repo_like = [
        "what should i do now",
        "what now",
        "what next",
        "next step",
        "where to start",
        "where should i begin",
    ]

    if q in vague_repo_like:
        return "fix_priority", "supported"

    # Default any non-blacklisted question to general_repo so users can ask freely
    # about specific files, logic, dependencies, or how the project works.
    return "general_repo", "supported"


def _pick_top_paths(items: list[dict[str, Any]], limit: int = 5) -> list[str]:
    paths: list[str] = []
    seen: set[str] = set()

    for item in items:
        file_path = item.get("filePath") or item.get("file_path")
        if isinstance(file_path, str) and file_path.strip() and file_path not in seen:
            seen.add(file_path)
            paths.append(file_path)
        if len(paths) >= limit:
            break

    return paths


def _get_findings(result_json: dict[str, Any]) -> list[dict[str, Any]]:
    return _safe_list(result_json.get("findings"))


def _get_fix_suggestions(result_json: dict[str, Any]) -> list[dict[str, Any]]:
    raw = result_json.get("fix_suggestions")
    if isinstance(raw, list):
        return raw

    recommendations = _safe_dict(result_json.get("recommendations"))
    nested = recommendations.get("fixSuggestions")
    return _safe_list(nested)


def _get_top_files_to_fix(result_json: dict[str, Any]) -> list[dict[str, Any]]:
    raw = result_json.get("top_files_to_fix")
    if isinstance(raw, list):
        return raw

    recommendations = _safe_dict(result_json.get("recommendations"))
    nested = recommendations.get("topFilesToFix")
    return _safe_list(nested)


def _get_complexity_hotspots(result_json: dict[str, Any]) -> list[dict[str, Any]]:
    metrics = _safe_dict(result_json.get("metrics"))
    return _safe_list(metrics.get("complexityHotspots"))


def _get_risk_summary(result_json: dict[str, Any]) -> dict[str, Any]:
    return _safe_dict(result_json.get("risk_summary"))


def _get_ai(result_json: dict[str, Any]) -> dict[str, Any]:
    return _safe_dict(result_json.get("ai"))


def _get_ml(result_json: dict[str, Any]) -> dict[str, Any]:
    return _safe_dict(result_json.get("ml"))


def _get_architecture(result_json: dict[str, Any]) -> dict[str, Any]:
    return _safe_dict(result_json.get("architecture"))


def _repo_overview(result_json: dict[str, Any]) -> dict[str, Any]:
    ai = _get_ai(result_json)
    ml = _get_ml(result_json)
    architecture = _get_architecture(result_json)
    risk_summary = _get_risk_summary(result_json)
    findings = _get_findings(result_json)
    top_files = _get_top_files_to_fix(result_json)

    by_severity = _safe_dict(risk_summary.get("bySeverity"))
    ml_summary = _safe_dict(ml.get("summary"))
    architecture_summary = _safe_dict(architecture.get("summary"))

    health_score = _safe_float(result_json.get("healthScore"), 0.0)
    grade = _safe_str(result_json.get("grade"), "N/A")

    file_feature_summary = _safe_dict(result_json.get("file_feature_summary"))
    files_by_lang = _safe_list(file_feature_summary.get("filesByLanguage"))
    languages_str = ", ".join([f"{item.get('name')} ({item.get('count')} files)" for item in files_by_lang[:5]]) if files_by_lang else "Not detected"

    return {
        "healthScore": health_score,
        "grade": grade,
        "totalFindings": len(findings),
        "totalFiles": _safe_int(file_feature_summary.get("totalFilesProfiled"), 0),
        "languages": languages_str,
        "criticalCount": _safe_int(by_severity.get("critical"), 0),
        "highCount": _safe_int(by_severity.get("high"), 0),
        "mediumCount": _safe_int(by_severity.get("medium"), 0),
        "lowCount": _safe_int(by_severity.get("low"), 0),
        "architectureRiskLevel": _safe_str(architecture_summary.get("architectureRiskLevel"), "unknown"),
        "architectureSmells": _safe_int(architecture_summary.get("architectureSmells"), 0),
        "couplingHotspots": _safe_int(architecture_summary.get("couplingHotspots"), 0),
        "dependencyHubs": _safe_int(architecture_summary.get("dependencyHubs"), 0),
        "boundaryWarnings": _safe_int(architecture_summary.get("boundaryWarnings"), 0),
        "predictedRiskLevel": _safe_str(ml_summary.get("predictedRiskLevel"), "unknown"),
        "predictedDebtLevel": _safe_str(ml_summary.get("predictedDebtLevel"), "unknown"),
        "topRefactorTargets": _pick_top_paths(top_files, limit=5),
        "summary": _safe_str(ai.get("summary")),
        "simpleSummary": _safe_str(ai.get("simpleSummary")),
    }


def _score_sections(question: str) -> list[str]:
    tokens = set(_tokenize(question))
    section_scores: dict[str, int] = {}

    for token in tokens:
        for section in KEYWORD_SECTION_MAP.get(token, []):
            section_scores[section] = section_scores.get(section, 0) + 3

    q = question.lower()
    if "what should i fix" in q or "fix first" in q or "what should i do now" in q or "what to fix" in q:
        for section in ["top_files_to_fix", "fix_suggestions", "risk_summary", "findings", "ai.refactorPlan"]:
            section_scores[section] = section_scores.get(section, 0) + 4

    if "quick win" in q or "under 1 hour" in q:
        for section in ["fix_suggestions", "top_files_to_fix", "findings"]:
            section_scores[section] = section_scores.get(section, 0) + 4

    if "production" in q or "deploy" in q or "launch" in q or "ship" in q:
        for section in ["risk_summary", "fix_suggestions", "top_files_to_fix", "architecture.summary"]:
            section_scores[section] = section_scores.get(section, 0) + 4

    if not section_scores:
        section_scores = {
            "ai.summary": 1,
            "ai.simpleSummary": 1,
            "ai.riskExplanation": 1,
            "top_files_to_fix": 1,
            "fix_suggestions": 1,
        }

    return sorted(section_scores.keys(), key=lambda name: (-section_scores[name], name))[:6]


def _append_citation(
    citations: list[dict[str, Any]],
    *,
    citation_type: str,
    label: str,
    file_path: str | None = None,
    section: str | None = None,
    reason: str | None = None,
) -> None:
    citations.append(
        {
            "type": citation_type,
            "label": label,
            "filePath": file_path,
            "section": section,
            "reason": reason,
        }
    )


def _findings_by_file(findings: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for item in findings:
        fp = _safe_str(item.get("filePath") or item.get("file_path")).strip()
        if fp:
            grouped.setdefault(fp, []).append(item)
    return grouped


def _suggestions_by_file(suggestions: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for item in suggestions:
        fp = _safe_str(item.get("filePath") or item.get("file_path")).strip()
        if fp:
            grouped.setdefault(fp, []).append(item)
    return grouped


def _format_file_reason(
    file_path: str,
    item: dict[str, Any],
    findings_map: dict[str, list[dict[str, Any]]],
    suggestions_map: dict[str, list[dict[str, Any]]],
) -> str:
    parts: list[str] = []
    file_findings = findings_map.get(file_path, [])
    for f in file_findings[:2]:
        title = _safe_str(f.get("title"), "Issue")
        msg = _safe_str(f.get("message"))
        line = f.get("line")
        loc = f" (line {line})" if line else ""
        detail = f"{title}{loc}: {msg}" if msg else f"{title}{loc}"
        parts.append(detail)

    if not parts:
        reasons = _safe_list(item.get("reasons"))
        if reasons:
            parts.extend(str(r) for r in reasons[:2])

    action = _safe_str(item.get("recommendedAction"))
    if not action and suggestions_map.get(file_path):
        action = _safe_str(suggestions_map[file_path][0].get("recommendedAction"))

    if action:
        parts.append(f"How to fix: {action}")

    return " | ".join(parts) if parts else "Flagged by complexity/severity checks"


def _match_question_findings(result_json: dict[str, Any], question: str, limit: int = 12) -> list[dict[str, Any]]:
    findings = _get_findings(result_json)
    if not findings:
        return []

    tokens = [t for t in _tokenize(question) if len(t) >= 3]
    q_lower = question.lower()
    scored: list[tuple[int, dict[str, Any]]] = []
    sev_weight = {"critical": 4, "high": 3, "medium": 2, "low": 1}

    for item in findings:
        haystack = " ".join(
            [
                _safe_str(item.get("filePath")),
                _safe_str(item.get("title")),
                _safe_str(item.get("message")),
                _safe_str(item.get("ruleId")),
                _safe_str(item.get("type")),
                _safe_str(item.get("severity")),
            ]
        ).lower()
        score = 0
        fp = _safe_str(item.get("filePath")).lower()
        if fp and fp in q_lower:
            score += 20
        for tok in tokens:
            if tok in fp:
                score += 6
            elif tok in haystack:
                score += 3
        score += sev_weight.get(_safe_str(item.get("severity")).lower(), 0)
        scored.append((score, item))

    scored.sort(key=lambda pair: (-pair[0], _safe_str(pair[1].get("filePath"))))
    return [item for _, item in scored[:limit]]


def _collect_evidence(result_json: dict[str, Any], matched_sections: list[str], question: str = "") -> tuple[list[str], list[dict[str, Any]]]:
    evidence: list[str] = []
    citations: list[dict[str, Any]] = []

    ai = _get_ai(result_json)
    ml = _get_ml(result_json)
    architecture = _get_architecture(result_json)
    risk_summary = _get_risk_summary(result_json)
    findings = _get_findings(result_json)
    fix_suggestions = _get_fix_suggestions(result_json)
    top_files = _get_top_files_to_fix(result_json)
    complexity_hotspots = _get_complexity_hotspots(result_json)
    findings_map = _findings_by_file(findings)
    suggestions_map = _suggestions_by_file(fix_suggestions)
    matched_findings = _match_question_findings(result_json, question, limit=8) if question else findings[:8]

    if "ai.summary" in matched_sections and ai.get("summary"):
        evidence.append(_safe_str(ai.get("summary")))
        _append_citation(
            citations,
            citation_type="section",
            label="AI Summary",
            section="ai.summary",
            reason="matched scan summary",
        )

    if "ai.simpleSummary" in matched_sections and ai.get("simpleSummary"):
        evidence.append(_safe_str(ai.get("simpleSummary")))
        _append_citation(
            citations,
            citation_type="section",
            label="AI Simple Summary",
            section="ai.simpleSummary",
            reason="matched beginner-friendly summary",
        )

    if "ai.riskExplanation" in matched_sections:
        risk_explanation = _safe_dict(ai.get("riskExplanation"))
        narrative = _safe_str(risk_explanation.get("narrative"))
        bullets = _safe_list(risk_explanation.get("bullets"))

        if narrative:
            evidence.append(narrative)
        for bullet in bullets[:3]:
            evidence.append(_safe_str(bullet))

        if narrative or bullets:
            _append_citation(
                citations,
                citation_type="section",
                label="AI Risk Explanation",
                section="ai.riskExplanation",
                reason="matched risk explanation",
            )

    if "file_feature_summary" in matched_sections:
        file_feature_summary = _safe_dict(result_json.get("file_feature_summary"))
        files_by_lang = _safe_list(file_feature_summary.get("filesByLanguage"))
        total_files = file_feature_summary.get("totalFilesProfiled", 0)
        langs = [f"{item.get('name')}: {item.get('count')} files" for item in files_by_lang if item.get("name")]
        if langs:
            evidence.append(f"Repository languages and file distribution: {', '.join(langs)}. Total files profiled: {total_files}.")
            _append_citation(
                citations,
                citation_type="section",
                label="Languages and File Profile",
                section="file_feature_summary",
                reason="matched repository languages and tech stack",
            )

    if "ml.summary" in matched_sections:
        ml_summary = _safe_dict(ml.get("summary"))
        if ml_summary:
            evidence.append(
                f"ML signals predict risk {ml_summary.get('predictedRiskLevel', 'unknown')} and technical debt {ml_summary.get('predictedDebtLevel', 'unknown')}."
            )
            _append_citation(
                citations,
                citation_type="section",
                label="ML Summary",
                section="ml.summary",
                reason="matched ML signals",
            )

    if "risk_summary" in matched_sections:
        by_severity = _safe_dict(risk_summary.get("bySeverity"))
        evidence.append(
            "Severity counts: "
            f"critical={by_severity.get('critical', 0)}, "
            f"high={by_severity.get('high', 0)}, "
            f"medium={by_severity.get('medium', 0)}, "
            f"low={by_severity.get('low', 0)}."
        )
        _append_citation(
            citations,
            citation_type="section",
            label="Risk Summary",
            section="risk_summary",
            reason="matched severity summary",
        )

    if "architecture.summary" in matched_sections:
        summary = _safe_dict(architecture.get("summary"))
        if summary:
            evidence.append(
                "Architecture summary: "
                f"risk={summary.get('architectureRiskLevel', 'unknown')}, "
                f"smells={summary.get('architectureSmells', 0)}, "
                f"couplingHotspots={summary.get('couplingHotspots', 0)}, "
                f"dependencyHubs={summary.get('dependencyHubs', 0)}, "
                f"boundaryWarnings={summary.get('boundaryWarnings', 0)}."
            )
            _append_citation(
                citations,
                citation_type="section",
                label="Architecture Summary",
                section="architecture.summary",
                reason="matched architecture overview",
            )

    if "architecture.smells" in matched_sections:
        smells = _safe_list(architecture.get("smells"))
        for smell in smells[:3]:
            title = _safe_str(smell.get("title"), "Architecture smell")
            message = _safe_str(smell.get("message"))
            recommendation = _safe_str(smell.get("recommendation"))
            evidence.append(f"{title}: {message} {recommendation}".strip())
        if smells:
            _append_citation(
                citations,
                citation_type="section",
                label="Architecture Smells",
                section="architecture.smells",
                reason="matched structural issues",
            )

    if "architecture.recommendations" in matched_sections:
        recommendations = _safe_list(architecture.get("recommendations"))
        for item in recommendations[:3]:
            evidence.append(_safe_str(item))
        if recommendations:
            _append_citation(
                citations,
                citation_type="section",
                label="Architecture Recommendations",
                section="architecture.recommendations",
                reason="matched architecture guidance",
            )

    if "architecture.couplingHotspots" in matched_sections:
        coupling_hotspots = _safe_list(architecture.get("couplingHotspots"))
        for item in coupling_hotspots[:3]:
            file_path = _safe_str(item.get("filePath"))
            reasons = _safe_list(item.get("reasons"))
            if file_path:
                evidence.append(
                    f"Coupling hotspot: {file_path}" + (f" ({_safe_str(reasons[0])})" if reasons else "")
                )
                _append_citation(
                    citations,
                    citation_type="file",
                    label=file_path,
                    file_path=file_path,
                    reason="coupling hotspot",
                )

    if "architecture.dependencyHubs" in matched_sections:
        dependency_hubs = _safe_list(architecture.get("dependencyHubs"))
        for item in dependency_hubs[:3]:
            file_path = _safe_str(item.get("filePath"))
            reasons = _safe_list(item.get("reasons"))
            if file_path:
                evidence.append(
                    f"Dependency hub: {file_path}" + (f" ({_safe_str(reasons[0])})" if reasons else "")
                )
                _append_citation(
                    citations,
                    citation_type="file",
                    label=file_path,
                    file_path=file_path,
                    reason="dependency hub",
                )

    if "architecture.boundaryWarnings" in matched_sections:
        boundary_warnings = _safe_list(architecture.get("boundaryWarnings"))
        for item in boundary_warnings[:3]:
            source = _safe_str(item.get("sourceDirectory"))
            target = _safe_str(item.get("targetDirectory"))
            message = _safe_str(item.get("message"))
            evidence.append(f"Boundary warning: {source} -> {target}. {message}".strip())
        if boundary_warnings:
            _append_citation(
                citations,
                citation_type="section",
                label="Boundary Warnings",
                section="architecture.boundaryWarnings",
                reason="matched boundary issues",
            )

    if "metrics.complexityHotspots" in matched_sections:
        for item in complexity_hotspots[:3]:
            file_path = _safe_str(item.get("filePath"))
            score = item.get("score")
            if file_path:
                evidence.append(f"Complexity hotspot: {file_path} (score={score})")
                _append_citation(
                    citations,
                    citation_type="file",
                    label=file_path,
                    file_path=file_path,
                    reason="complexity hotspot",
                )

    if "top_files_to_fix" in matched_sections:
        for item in top_files[:5]:
            file_path = _safe_str(item.get("filePath"))
            if file_path:
                detail = _format_file_reason(file_path, item, findings_map, suggestions_map)
                evidence.append(f"Priority file {file_path}: {detail}")
                _append_citation(
                    citations,
                    citation_type="file",
                    label=file_path,
                    file_path=file_path,
                    reason=detail,
                )

    if "fix_suggestions" in matched_sections:
        for item in fix_suggestions[:5]:
            title = _safe_str(item.get("title"), "Suggested remediation")
            file_path = _safe_str(item.get("filePath"))
            recommended_action = _safe_str(item.get("recommendedAction") or item.get("action"))
            why = _safe_str(item.get("why"))
            priority = _safe_str(item.get("priority") or item.get("severity"))
            detail_text = recommended_action or why
            evidence.append(
                f"{title}"
                + (f" in {file_path}" if file_path else "")
                + (f": {detail_text}" if detail_text else "")
                + (f" [{priority}]" if priority else "")
            )
            _append_citation(
                citations,
                citation_type="file" if file_path else "section",
                label=file_path or title,
                file_path=file_path or None,
                section=None if file_path else "fix_suggestions",
                reason=f"{title}: {detail_text}" if detail_text else title,
            )

    if "findings" in matched_sections or matched_findings:
        for item in matched_findings[:6]:
            file_path = _safe_str(item.get("filePath"))
            title = _safe_str(item.get("title"), "Finding")
            severity = _safe_str(item.get("severity"), "unknown")
            message = _safe_str(item.get("message"))
            line = item.get("line")
            loc = f":{line}" if line else ""
            evidence.append(
                f"[{severity}] {file_path or 'repo'}{loc} — {title}"
                + (f": {message}" if message else "")
            )
            _append_citation(
                citations,
                citation_type="file" if file_path else "section",
                label=file_path or title,
                file_path=file_path or None,
                section=None if file_path else "findings",
                reason=f"[{severity}] {title}{f' (line {line})' if line else ''}: {message}" if message else f"[{severity}] {title}",
            )

    deduped_citations: list[dict[str, Any]] = []
    seen: set[tuple[Any, ...]] = set()

    for item in citations:
        key = (item.get("type"), item.get("label"), item.get("filePath"), item.get("section"))
        if key in seen:
            continue
        seen.add(key)
        deduped_citations.append(item)

    return evidence[:14], deduped_citations[:10]


def _suggested_questions(intent: str) -> list[str]:
    base = [
        "What should I fix first?",
        "What are the quickest improvements I can make?",
        "Why is this repo risky?",
        "What are the biggest architecture problems?",
        "Is this project ready for production?",
    ]

    by_intent = {
        "security": [
            "What is the biggest security concern?",
            "Which security issues should I handle before deployment?",
        ],
        "architecture": [
            "Which modules look structurally weak?",
            "Where is coupling highest in this repo?",
        ],
        "fix_priority": [
            "Which files should I fix first?",
            "What should a junior developer start with?",
        ],
        "quick_wins": [
            "What can I improve in under 1 hour?",
            "What are the easiest high-impact cleanups?",
        ],
        "production_readiness": [
            "What should I clean before launching?",
            "What blocks this repo from being production-ready?",
        ],
    }

    extra = by_intent.get(intent, [])
    merged: list[str] = []
    seen: set[str] = set()

    for item in extra + base:
        if item not in seen:
            seen.add(item)
            merged.append(item)

    return merged[:6]


def retrieve_chat_context(result_json: dict, question: str) -> dict:
    intent, scope_state = _classify_question(question)
    matched_sections = _score_sections(question) if intent in SUPPORTED_INTENTS else []

    overview = _repo_overview(result_json)

    if intent in SUPPORTED_INTENTS:
        evidence, citations = _collect_evidence(result_json, matched_sections, question=question)
    else:
        evidence, citations = [], []

    matched_findings = _match_question_findings(result_json, question, limit=12)
    findings_map = _findings_by_file(_get_findings(result_json))
    suggestions_map = _suggestions_by_file(_get_fix_suggestions(result_json))
    top_file_details: list[dict[str, Any]] = []
    for item in _get_top_files_to_fix(result_json)[:6]:
        fp = _safe_str(item.get("filePath"))
        if not fp:
            continue
        top_file_details.append(
            {
                "filePath": fp,
                "priorityScore": item.get("priorityScore"),
                "estimatedEffort": item.get("estimatedEffort"),
                "recommendedAction": item.get("recommendedAction"),
                "reasons": _safe_list(item.get("reasons")),
                "findings": findings_map.get(fp, [])[:3],
                "fixSuggestions": suggestions_map.get(fp, [])[:2],
            }
        )

    top_files = overview.get("topRefactorTargets") or []

    quick_wins: list[str] = []
    for item in _get_fix_suggestions(result_json)[:5]:
        title = _safe_str(item.get("title"))
        action = _safe_str(item.get("recommendedAction") or item.get("action"))
        if title or action:
            quick_wins.append(f"{title}: {action}".strip(": "))

    confidence = "medium"
    if intent == "unsupported":
        confidence = "low"
    elif len(citations) >= 6 and len(evidence) >= 6:
        confidence = "high"
    elif len(citations) <= 2 or len(evidence) <= 2:
        confidence = "low"

    scope_note = (
        "This chat is designed for questions about the scanned repository, codebase, app, architecture, findings, fixes, and production readiness."
        if intent == "unsupported"
        else "Answers are grounded in the current scan result, including findings, ML signals, architecture analysis, and fix suggestions."
    )

    return {
        "question": question,
        "intent": intent,
        "status": scope_state,
        "is_supported": intent in SUPPORTED_INTENTS,
        "scopeNote": scope_note,
        "matchedSections": matched_sections,
        "overview": overview,
        "quickFacts": overview,
        "evidence": evidence,
        "citations": citations,
        "matchedFindings": matched_findings,
        "topFileDetails": top_file_details,
        "repoContext": _safe_dict(result_json.get("repo_context")),
        "confidence": confidence,
        "topFiles": top_files[:5],
        "quickWins": quick_wins[:5],
        "suggestedQuestions": _suggested_questions(intent),
    }