from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from app.services.analysis.analysis_constants import DEFAULT_EXCLUDE_DIRS, TEXT_EXT_ALLOWLIST

ENTRYPOINT_FILENAMES = {
    "main.py",
    "app.py",
    "server.py",
    "manage.py",
    "wsgi.py",
    "asgi.py",
    "index.ts",
    "index.tsx",
    "index.js",
    "index.jsx",
    "server.ts",
    "server.js",
    "app.ts",
    "app.tsx",
    "page.tsx",
    "layout.tsx",
}

README_CANDIDATES = ["PROJECT_OVERVIEW.md", "README.md", "readme.md", "README.MD", "README.txt", "README.rst", "README"]


def extract_snippet(file_path: Path, line_no: int | None, context_lines: int = 2, max_chars: int = 500) -> str | None:
    """Read a short snippet around a 1-based line number."""
    if not line_no or line_no < 1:
        return None
    try:
        lines = file_path.read_text(encoding="utf-8", errors="ignore").splitlines()
    except Exception:
        return None
    if not lines:
        return None
    start = max(0, line_no - 1 - context_lines)
    end = min(len(lines), line_no + context_lines)
    snippet = "\n".join(f"{idx + 1}: {lines[idx]}" for idx in range(start, end))
    if len(snippet) > max_chars:
        snippet = snippet[:max_chars] + "..."
    return snippet


def redact_secret_snippet(snippet: str | None) -> str | None:
    """Mask quoted secret values in snippets so raw credentials aren't stored in reports."""
    if not snippet:
        return snippet
    return re.sub(
        r"""(["'])([^"'\n]{6,})(["'])""",
        lambda m: f"{m.group(1)}{m.group(2)[:3]}***REDACTED***{m.group(3)}",
        snippet,
    )


def _read_readme_excerpt(root: Path, max_chars: int = 2500) -> str | None:
    for name in README_CANDIDATES:
        candidate = root / name
        if candidate.is_file():
            try:
                text = candidate.read_text(encoding="utf-8", errors="ignore").strip()
                if text:
                    return text[:max_chars] + ("..." if len(text) > max_chars else "")
            except Exception:
                continue
    return None


def _collect_packages(root: Path, exclude_dirs: set[str]) -> list[str]:
    js_packages: list[str] = []
    py_packages: list[str] = []
    seen: set[str] = set()

    for pkg_json in root.rglob("package.json"):
        if any(part in exclude_dirs for part in pkg_json.parts):
            continue
        try:
            data = json.loads(pkg_json.read_text(encoding="utf-8", errors="ignore"))
            for key in ("dependencies", "devDependencies"):
                deps = data.get(key)
                if isinstance(deps, dict):
                    for dep_name in deps.keys():
                        if dep_name not in seen and len(js_packages) < 25:
                            seen.add(dep_name)
                            js_packages.append(dep_name)
        except Exception:
            continue
        if len(js_packages) >= 25:
            break

    for req_file in root.rglob("requirements*.txt"):
        if any(part in exclude_dirs for part in req_file.parts):
            continue
        try:
            for raw_line in req_file.read_text(encoding="utf-8", errors="ignore").splitlines():
                line = raw_line.strip()
                if not line or line.startswith("#") or line.startswith("-"):
                    continue
                name = re.split(r"[=<>!~;\[\s]", line, maxsplit=1)[0].strip()
                if name and name not in seen and len(py_packages) < 25:
                    seen.add(name)
                    py_packages.append(name)
        except Exception:
            continue
        if len(py_packages) >= 25:
            break

    return (py_packages + js_packages)[:50]


def build_repo_context(
    root_dir: str | Path,
    exclude_dirs: set[str] | None = None,
    max_files: int = 80,
) -> dict[str, Any]:
    """
    Capture a compact, high-signal snapshot of what the repository actually contains
    so AI summaries and Q&A can accurately explain the project and its files.
    """
    root = Path(root_dir).resolve()
    exclude = exclude_dirs or set(DEFAULT_EXCLUDE_DIRS)

    readme_excerpt = _read_readme_excerpt(root)

    top_level: list[str] = []
    try:
        for child in sorted(root.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower())):
            if child.name in exclude or child.name.startswith(".git"):
                continue
            label = f"{child.name}/" if child.is_dir() else child.name
            top_level.append(label)
            if len(top_level) >= 30:
                break
    except Exception:
        pass

    sample_files: list[str] = []
    entry_points: list[str] = []

    try:
        for p in root.rglob("*"):
            if p.is_dir():
                continue
            if any(part in exclude for part in p.parts):
                continue
            ext = p.suffix.lower()
            if ext and ext not in TEXT_EXT_ALLOWLIST:
                continue
            rel = str(p.relative_to(root)).replace("\\", "/")
            if len(sample_files) < max_files:
                sample_files.append(rel)
            if p.name.lower() in ENTRYPOINT_FILENAMES and len(entry_points) < 15:
                entry_points.append(rel)
            if len(sample_files) >= max_files and len(entry_points) >= 15:
                break
    except Exception:
        pass

    packages = _collect_packages(root, exclude)

    return {
        "readmeExcerpt": readme_excerpt,
        "topLevelEntries": top_level,
        "entryPoints": entry_points,
        "packages": packages,
        "sampleFiles": sample_files,
    }

