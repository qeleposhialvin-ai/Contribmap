from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
import re
from typing import Iterable


@dataclass
class Finding:
    key: str
    area: str
    priority: str
    status: str
    message: str
    evidence: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


def _has_any(text: str, patterns: Iterable[str]) -> bool:
    return any(re.search(pattern, text, re.IGNORECASE | re.MULTILINE) for pattern in patterns)


def _first_existing(root: Path, candidates: Iterable[str]) -> Path | None:
    for candidate in candidates:
        path = root / candidate
        if path.is_file():
            return path
    return None


def _markdown_files(root: Path) -> list[Path]:
    found = []
    for path in root.rglob("*.md"):
        if any(part in {".git", ".venv", "venv", "node_modules", "__pycache__"} for part in path.parts):
            continue
        if path.is_symlink():
            continue
        found.append(path)
    return found


def _check_relative_links(root: Path, markdown_files: list[Path]) -> list[Finding]:
    findings = []
    link_pattern = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
    checked = 0
    broken = []

    for md_file in markdown_files:
        try:
            content = md_file.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue

        for raw_target in link_pattern.findall(content):
            target = raw_target.strip().strip("<>")
            if not target or target.startswith(("http://", "https://", "mailto:", "#", "data:")):
                continue
            target = target.split("#", 1)[0].split("?", 1)[0]
            if not target:
                continue
            checked += 1
            candidate = (md_file.parent / target).resolve()
            try:
                candidate.relative_to(root.resolve())
            except ValueError:
                broken.append(f"{md_file.relative_to(root)} -> {target} (outside repository)")
                continue
            if not candidate.exists():
                broken.append(f"{md_file.relative_to(root)} -> {target}")

    if broken:
        findings.append(Finding(
            "markdown_links", "Documentation", "medium", "needs_attention",
            f"Found {len(broken)} potentially broken relative Markdown link(s).",
            "; ".join(broken[:10]),
        ))
    else:
        findings.append(Finding(
            "markdown_links", "Documentation", "medium", "passed",
            f"No broken relative Markdown links found among {checked} checked link(s).",
        ))
    return findings


def audit_repository(repo_path: str | Path) -> dict:
    root = Path(repo_path).expanduser().resolve()
    if not root.exists() or not root.is_dir():
        raise ValueError(f"Repository path is not a directory: {root}")

    findings: list[Finding] = []
    readme = _first_existing(root, ["README.md", "README.rst", "README.txt", "README"])
    readme_text = ""
    if readme:
        try:
            readme_text = readme.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            readme_text = ""

        has_heading = _has_any(readme_text, [r"^\s*#\s+\S+", r"^\s*[A-Z][^\n]{3,}\n[=-]{3,}"])
        has_description = len(re.sub(r"[#`*_>\-\s]", "", readme_text)) >= 80
        findings.append(Finding(
            "readme_intro", "Project introduction", "high",
            "passed" if has_heading and has_description else "needs_attention",
            "README contains a heading and a basic amount of descriptive text."
            if has_heading and has_description else
            "README exists, but may need a clear project heading and a fuller introduction.",
            readme.name,
        ))
        setup = _has_any(readme_text, [r"\b(install|installation|setup|getting started|quickstart)\b"])
        findings.append(Finding(
            "getting_started", "Getting started", "medium",
            "passed" if setup else "needs_attention",
            "README appears to include setup or installation guidance."
            if setup else "Add a short installation or getting-started section.",
            readme.name,
        ))
        usage = _has_any(readme_text, [r"\b(usage|how to use|example|examples|quick start)\b"])
        findings.append(Finding(
            "usage", "Getting started", "medium",
            "passed" if usage else "needs_attention",
            "README appears to include usage guidance."
            if usage else "Add a minimal example showing how the project is used.",
            readme.name,
        ))
    else:
        findings.append(Finding(
            "readme_intro", "Project introduction", "high", "missing",
            "No README file found. Add a README explaining what the project does and how to start.",
        ))
        findings.append(Finding(
            "getting_started", "Getting started", "medium", "missing",
            "A README is needed to provide setup instructions.",
        ))
        findings.append(Finding(
            "usage", "Getting started", "medium", "missing",
            "A README is needed to provide usage examples.",
        ))

    checks = [
        ("contributing", "Community", "high",
         ["CONTRIBUTING.md", ".github/CONTRIBUTING.md"],
         "Add contribution instructions covering setup, tests and pull requests."),
        ("code_of_conduct", "Community", "medium",
         ["CODE_OF_CONDUCT.md", ".github/CODE_OF_CONDUCT.md"],
         "Consider publishing a Code of Conduct and explaining how to report concerns."),
        ("security_policy", "Security", "medium",
         ["SECURITY.md", ".github/SECURITY.md"],
         "Add a security policy explaining how to report vulnerabilities privately."),
        ("license", "Licensing", "high",
         ["LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING"],
         "Add an appropriate open-source license. Check that it fits your project and dependencies."),
    ]
    for key, area, priority, candidates, advice in checks:
        found = _first_existing(root, candidates)
        findings.append(Finding(
            key, area, priority, "passed" if found else "missing",
            f"Found {found.relative_to(root)}." if found else advice,
            str(found.relative_to(root)) if found else "",
        ))

    workflows = root / ".github" / "workflows"
    workflow_files = list(workflows.glob("*.yml")) + list(workflows.glob("*.yaml")) if workflows.is_dir() else []
    findings.append(Finding(
        "ci_workflow", "Automation", "low",
        "passed" if workflow_files else "missing",
        f"Found {len(workflow_files)} GitHub Actions workflow file(s)." if workflow_files
        else "No GitHub Actions workflow found. Consider adding automated tests or checks.",
    ))

    issue_templates = root / ".github" / "ISSUE_TEMPLATE"
    issue_config = root / ".github" / "ISSUE_TEMPLATE.md"
    has_templates = (issue_templates.is_dir() and any(issue_templates.iterdir())) or issue_config.is_file()
    findings.append(Finding(
        "issue_templates", "Community", "low",
        "passed" if has_templates else "missing",
        "Issue templates or an issue template guide were found." if has_templates
        else "Consider adding issue templates to help people submit useful bug reports and feature requests.",
    ))

    markdown_files = _markdown_files(root)
    findings.extend(_check_relative_links(root, markdown_files))

    counts = {
        status: sum(1 for item in findings if item.status == status)
        for status in ("passed", "needs_attention", "missing")
    }
    return {
        "tool": "ContribMap",
        "version": "0.1.0",
        "repository": root.name,
        "path": str(root),
        "summary": counts,
        "findings": [item.to_dict() for item in findings],
        "notice": "Heuristic checks only. This report is guidance, not a certification or legal assessment.",
    }
