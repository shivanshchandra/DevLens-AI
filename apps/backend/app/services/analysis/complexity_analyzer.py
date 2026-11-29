from __future__ import annotations

import re
from pathlib import Path
from radon.complexity import cc_visit

from app.services.analysis.analysis_constants import DEFAULT_EXCLUDE_DIRS
from app.services.analysis.repo_context import extract_snippet

JS_TS_EXTS = {".js", ".jsx", ".ts", ".tsx"}
JS_BRANCH_RE = re.compile(r"\b(if|else\s+if|for|while|case|catch)\b|&&|\|\||\?")
JS_FUNC_RE = re.compile(
    r"(?:export\s+)?(?:async\s+)?function\s+([A-Za-z_$][\w$]*)\s*\("
    r"|(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?(?:\([^)]*\)|[A-Za-z_$][\w$]*)\s*=>"
)


def _is_excluded(path: Path) -> bool:
    return any(part in DEFAULT_EXCLUDE_DIRS for part in path.parts)


def _analyze_js_ts_complexity(file_path: Path, rel_path: str, fid_start: int) -> tuple[list[dict], list[dict], int]:
    """Lightweight cyclomatic-style complexity estimate for JS/TS functions & files."""
    findings: list[dict] = []
    hotspots: list[dict] = []
    fid = fid_start

    try:
        code = file_path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return findings, hotspots, fid

    lines = code.splitlines()
    if not lines:
        return findings, hotspots, fid

    func_starts: list[tuple[int, str]] = []
    for idx, raw_line in enumerate(lines, start=1):
        match = JS_FUNC_RE.search(raw_line)
        if match:
            name = match.group(1) or match.group(2) or "anonymous"
            func_starts.append((idx, name))

    max_complexity = 1
    if func_starts:
        for i, (start_line, name) in enumerate(func_starts):
            end_line = func_starts[i + 1][0] - 1 if i + 1 < len(func_starts) else len(lines)
            block_text = "\n".join(lines[start_line - 1 : min(end_line, start_line + 120)])
            complexity = 1 + len(JS_BRANCH_RE.findall(block_text))
            if complexity > max_complexity:
                max_complexity = complexity

            if complexity >= 12:
                severity = "high" if complexity >= 22 else "medium"
                findings.append(
                    {
                        "id": f"CC-{fid}",
                        "type": "quality",
                        "severity": severity,
                        "title": "High cyclomatic complexity",
                        "filePath": rel_path,
                        "line": start_line,
                        "snippet": extract_snippet(file_path, start_line, context_lines=3),
                        "message": (
                            f"Function '{name}' has estimated complexity {complexity} "
                            "(many nested conditions/branches) — consider splitting it into smaller helper functions."
                        ),
                        "ruleId": "CYCLO_COMPLEXITY",
                    }
                )
                fid += 1
    else:
        max_complexity = 1 + len(JS_BRANCH_RE.findall(code))

    if max_complexity >= 6:
        hotspots.append(
            {
                "filePath": rel_path,
                "score": min(100, max_complexity * 4),
            }
        )

    return findings, hotspots, fid


def analyze_complexity(root_dir: Path):
    """
    Analyze cyclomatic complexity of Python and JS/TS files.

    Returns:
        findings, hotspots
    """
    root = Path(root_dir).resolve()
    findings: list[dict] = []
    file_max_hotspot: dict[str, int] = {}

    fid = 1

    for file_path in root.rglob("*"):
        if file_path.is_dir() or _is_excluded(file_path):
            continue

        ext = file_path.suffix.lower()
        rel_path = str(file_path.relative_to(root)).replace("\\", "/")

        if ext == ".py":
            try:
                code = file_path.read_text(encoding="utf-8", errors="ignore")
                blocks = cc_visit(code)
            except Exception:
                continue

            for block in blocks:
                complexity = getattr(block, "complexity", 0)
                name = getattr(block, "name", "unknown")
                lineno = getattr(block, "lineno", None)
                block_type = getattr(block, "kind", None) or type(block).__name__

                if complexity >= 20:
                    severity = "high"
                elif complexity >= 10:
                    severity = "medium"
                else:
                    severity = "low"

                if complexity >= 10:
                    findings.append(
                        {
                            "id": f"CC-{fid}",
                            "type": "quality",
                            "severity": severity,
                            "title": "High cyclomatic complexity",
                            "filePath": rel_path,
                            "line": lineno,
                            "snippet": extract_snippet(file_path, lineno, context_lines=3),
                            "message": (
                                f"{block_type} '{name}' has complexity {complexity} "
                                "(many branches/loops) — break it into smaller focused functions to make it easier to test and read."
                            ),
                            "ruleId": "CYCLO_COMPLEXITY",
                        }
                    )
                    fid += 1

                score = min(100, complexity * 5)
                if score > file_max_hotspot.get(rel_path, 0):
                    file_max_hotspot[rel_path] = score

        elif ext in JS_TS_EXTS:
            js_findings, js_hotspots, fid = _analyze_js_ts_complexity(file_path, rel_path, fid)
            findings.extend(js_findings)
            for item in js_hotspots:
                fp = item["filePath"]
                if item["score"] > file_max_hotspot.get(fp, 0):
                    file_max_hotspot[fp] = item["score"]

    hotspots = sorted(
        [{"filePath": fp, "score": score} for fp, score in file_max_hotspot.items()],
        key=lambda x: x["score"],
        reverse=True,
    )[:5]

    return findings, hotspots
