from __future__ import annotations

from typing import Any


def _safe_dict(value: Any) -> dict:
    return value if isinstance(value, dict) else {}


def _safe_list(value: Any) -> list:
    return value if isinstance(value, list) else []


def _format_finding_line(item: dict[str, Any]) -> str:
    fp = str(item.get("filePath") or "unknown").strip()
    sev = str(item.get("severity") or "info").lower()
    title = str(item.get("title") or "Issue").strip()
    msg = str(item.get("message") or "").strip()
    line = item.get("line")
    loc = f"{fp}:{line}" if line else fp
    text = f"- [{sev}] {loc} — {title}"
    if msg:
        text += f": {msg}"
    snippet = str(item.get("snippet") or "").strip()
    if snippet:
        compact_snippet = " | ".join(part.strip() for part in snippet.splitlines()[:4] if part.strip())
        if compact_snippet:
            text += f"\n  Code: `{compact_snippet[:240]}`"
    return text


def build_chat_prompt(
    *,
    result_json: dict[str, Any],
    retrieval: dict[str, Any],
    history: list[dict[str, str]] | None = None,
) -> str:
    quick = _safe_dict(retrieval.get("quickFacts"))
    citations = _safe_list(retrieval.get("citations"))
    evidence = _safe_list(retrieval.get("evidence"))
    matched_findings = _safe_list(retrieval.get("matchedFindings"))
    top_file_details = _safe_list(retrieval.get("topFileDetails"))
    repo_context = _safe_dict(retrieval.get("repoContext") or result_json.get("repo_context"))

    ai = _safe_dict(result_json.get("ai"))
    dep_findings = _safe_list(result_json.get("dependency_findings"))
    secret_findings = _safe_list(result_json.get("secret_findings"))
    question = str(retrieval.get("question") or "").strip()
    intent = str(retrieval.get("intent") or "general_repo").strip()

    citation_lines: list[str] = []
    for item in citations[:6]:
        label = str(item.get("label") or "Source").strip()
        reason = str(item.get("reason") or "").strip()
        line = f"- {label}"
        if reason:
            line += f": {reason}"
        citation_lines.append(line)

    evidence_lines = [f"- {str(item).strip()}" for item in evidence[:10] if str(item).strip()]
    finding_lines = [_format_finding_line(f) for f in matched_findings[:12]]

    top_file_lines: list[str] = []
    for item in top_file_details[:6]:
        fp = str(item.get("filePath") or "")
        effort = str(item.get("estimatedEffort") or "unknown")
        action = str(item.get("recommendedAction") or "").strip()
        reasons = [str(r) for r in _safe_list(item.get("reasons"))[:3]]
        f_details = []
        for f in _safe_list(item.get("findings"))[:2]:
            ftitle = str(f.get("title") or "Issue")
            fmsg = str(f.get("message") or "")
            fline = f.get("line")
            floc = f"line {fline}" if fline else ""
            f_details.append(f"{ftitle}{' (' + floc + ')' if floc else ''}: {fmsg}".strip(": "))
        line_parts = [f"- {fp} (effort: {effort})"]
        if f_details:
            line_parts.append("  Issues: " + " ; ".join(f_details))
        elif reasons:
            line_parts.append("  Signals: " + ", ".join(reasons))
        if action:
            line_parts.append(f"  Suggested Fix: {action}")
        top_file_lines.append("\n".join(line_parts))

    vuln_lines = [_format_finding_line(f) for f in (secret_findings[:5] + dep_findings[:5])]

    readme_excerpt = str(repo_context.get("readmeExcerpt") or "").strip()
    packages = [str(p) for p in _safe_list(repo_context.get("packages"))[:25]]
    top_entries = [str(e) for e in _safe_list(repo_context.get("topLevelEntries"))[:20]]
    entry_points = [str(e) for e in _safe_list(repo_context.get("entryPoints"))[:10]]
    sample_files = [str(e) for e in _safe_list(repo_context.get("sampleFiles"))[:35]]

    history_lines: list[str] = []
    for turn in (history or [])[-6:]:
        role = str(turn.get("role") or "user").upper()
        content = str(turn.get("content") or "").strip()
        if content:
            history_lines.append(f"{role}: {content[:600]}")

    ai_simple_summary = str(ai.get("simpleSummary") or "").strip()
    risk_explanation = _safe_dict(ai.get("riskExplanation"))

    prompt = f"""
You are DevLens AI — a clear, beginner-friendly senior engineering mentor inside a code analysis tool.

A user scanned a repository and is asking a question about it.
Your job is to give a complete, specific, easy-to-read answer in plain English.

CRITICAL RULES:
- Answer the user's EXACT question directly. Never give vague filler like "review the five flagged files" without explaining WHAT is wrong in each file and HOW to fix it.
- Use ONLY the repository and scan data below. Never invent files, bugs, or metrics that aren't in the data.
- Explain things in simple, everyday words so even a beginner or non-expert understands what is happening and what to do.
- When the user asks about files or what to fix, go through the relevant files one by one: name the file, state the exact line/issue found, and give a clear step-by-step fix.
- If the scan found zero critical/high bugs and only minor complexity or style findings (like long/branchy functions), clearly explain that! Don't pretend there are security emergencies, and DO explain the exact complexity/refactoring improvement for each flagged file.
- Finish every sentence completely.

{("CONVERSATION HISTORY:" + chr(10) + chr(10).join(history_lines) + chr(10)) if history_lines else ""}
USER QUESTION:
{question}

DETECTED TOPIC: {intent}

REPOSITORY SNAPSHOT:
- Languages: {quick.get("languages") or "Not detected"}
- Total files profiled: {quick.get("totalFiles", 0)}
- Health score: {quick.get("healthScore")} / 100 (Grade {quick.get("grade")})
- Findings summary: {quick.get("totalFindings")} total (Critical: {quick.get("criticalCount")}, High: {quick.get("highCount")}, Medium: {quick.get("mediumCount")}, Low: {quick.get("lowCount")})
- Architecture: risk={quick.get("architectureRiskLevel")}, smells={quick.get("architectureSmells")}, couplingHotspots={quick.get("couplingHotspots")}, dependencyHubs={quick.get("dependencyHubs")}, boundaryWarnings={quick.get("boundaryWarnings")}
- Detected packages/libraries: {", ".join(packages) if packages else "Not listed"}
- Top-level folders/files: {", ".join(top_entries) if top_entries else "Not captured"}
- Entry points: {", ".join(entry_points) if entry_points else "Not captured"}
- Sample file paths: {", ".join(sample_files[:20]) if sample_files else "Not captured"}

README EXCERPT:
{readme_excerpt or "No README captured for this scan."}

PRIORITY FILES WITH EXACT ISSUES & FIXES:
{chr(10).join(top_file_lines) if top_file_lines else "- No priority files flagged."}

MATCHED FINDINGS FOR THIS QUESTION (with line numbers & snippets):
{chr(10).join(finding_lines) if finding_lines else "- No specific code findings matched."}

SECURITY / DEPENDENCY FINDINGS:
{chr(10).join(vuln_lines) if vuln_lines else "- No hardcoded secrets or vulnerable dependencies detected."}

SCAN SUMMARY CONTEXT:
{ai_simple_summary or "Not available"}
Risk narrative: {risk_explanation.get("narrative") or "Not available"}

ADDITIONAL EVIDENCE:
{chr(10).join(evidence_lines) if evidence_lines else "- None"}

CITED SOURCES:
{chr(10).join(citation_lines) if citation_lines else "- None"}

Write a clear, helpful, well-structured response in plain English using short paragraphs and bullet points.
""".strip()

    return prompt


def build_scan_rewrite_prompt(
    *,
    result_json: dict[str, Any],
    deterministic_insights: dict[str, Any],
) -> str:
    findings = _safe_list(result_json.get("findings"))
    risk_summary = _safe_dict(result_json.get("risk_summary"))
    by_severity = _safe_dict(risk_summary.get("bySeverity"))
    architecture = _safe_dict(result_json.get("architecture"))
    architecture_summary = _safe_dict(architecture.get("summary"))
    ml = _safe_dict(result_json.get("ml"))
    ml_summary = _safe_dict(ml.get("summary"))
    top_files = _safe_list(result_json.get("top_files_to_fix"))
    fix_suggestions = _safe_list(result_json.get("fix_suggestions"))
    repo_context = _safe_dict(result_json.get("repo_context"))

    top_file_details: list[str] = []
    for item in top_files[:5]:
        fp = item.get("filePath") or item.get("file_path")
        if not fp:
            continue
        reasons = ", ".join(str(r) for r in _safe_list(item.get("reasons"))[:2])
        action = str(item.get("recommendedAction") or "").strip()
        top_file_details.append(f"{fp} ({reasons}) -> {action}".strip())

    sample_findings = [_format_finding_line(f) for f in findings[:8]]

    arch_smells = int(architecture_summary.get("architectureSmells") or 0)
    coupling = int(architecture_summary.get("couplingHotspots") or 0)
    dep_hubs = int(architecture_summary.get("dependencyHubs") or 0)
    boundary = int(architecture_summary.get("boundaryWarnings") or 0)
    critical = int(by_severity.get("critical") or 0)
    high = int(by_severity.get("high") or 0)
    medium = int(by_severity.get("medium") or 0)
    health_score = result_json.get("healthScore") or 0
    grade = result_json.get("grade") or "N/A"
    arch_risk = architecture_summary.get("architectureRiskLevel") or "unknown"
    predicted_risk = ml_summary.get("predictedRiskLevel") or "unknown"
    predicted_debt = ml_summary.get("predictedDebtLevel") or "unknown"
    packages = [str(p) for p in _safe_list(repo_context.get("packages"))[:15]]
    readme_excerpt = str(repo_context.get("readmeExcerpt") or "")[:600]

    det_summary = deterministic_insights.get("summary") or ""
    det_risk_narrative = (_safe_dict(deterministic_insights.get("riskExplanation"))).get("narrative") or ""
    det_refactor_steps = ", ".join(
        _safe_list((_safe_dict(deterministic_insights.get("refactorPlan"))).get("steps"))[:5]
    ) or "None"

    prompt = f"""
You are writing a plain-English, beginner-friendly scan report summary for DevLens AI.
Your reader may be a student, beginner developer, or non-technical reviewer. Avoid confusing jargon and NEVER give vague advice like "review the 5 files for minor improvements" — always explain what the actual findings are and what to change.

STRICT RULES:
- Use ONLY the scan data provided below. Do not invent files, metrics, or issues.
- Explain technical terms simply if you mention them.
- summary: 3-5 clear sentences explaining what this repo appears to be, what the health score ({health_score}/100, Grade {grade}) means, and the exact main findings.
- risk_narrative: 2-3 clear sentences explaining why the risk is low/medium/high based on the actual findings below.
- risk_bullets: 3-4 concise, plain-English bullet sentences referencing real findings/metrics.
- refactor_steps: 3-5 concrete action steps naming the actual files AND what to change in them.

SCAN DATA:
- Health score: {health_score}/100 (Grade {grade})
- Total findings: {len(findings)} (Critical: {critical}, High: {high}, Medium: {medium})
- Architecture risk: {arch_risk} (smells={arch_smells}, couplingHotspots={coupling}, dependencyHubs={dep_hubs}, boundaryWarnings={boundary})
- Predicted risk / debt: {predicted_risk} / {predicted_debt}
- Detected packages: {", ".join(packages) if packages else "None"}
- README snippet: {readme_excerpt or "Not available"}
- Top files to improve:
{chr(10).join("- " + d for d in top_file_details) if top_file_details else "- None"}
- Actual findings detected:
{chr(10).join(sample_findings) if sample_findings else "- No issues detected."}
- Fix suggestions count: {len(fix_suggestions)}

BASELINE:
- {det_summary}
- {det_risk_narrative}
- {det_refactor_steps}

Return ONLY valid JSON (no markdown fences):
{{
  "summary": "...",
  "risk_narrative": "...",
  "risk_bullets": ["...", "...", "..."],
  "refactor_steps": ["...", "...", "..."]
}}
""".strip()

    return prompt
