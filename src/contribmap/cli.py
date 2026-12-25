from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from .audit import audit_repository


def render_markdown(report: dict) -> str:
    lines = [
        f"# ContribMap report: {report['repository']}",
        "",
        f"**Passed:** {report['summary']['passed']}  ",
        f"**Needs attention:** {report['summary']['needs_attention']}  ",
        f"**Missing:** {report['summary']['missing']}",
        "",
        "> " + report["notice"],
        "",
        "| Status | Priority | Area | Finding |",
        "|---|---|---|---|",
    ]
    for item in report["findings"]:
        message = item["message"].replace("|", "\\|").replace("\n", " ")
        lines.append(f"| {item['status']} | {item['priority']} | {item['area']} | {message} |")
        if item.get("evidence"):
            lines.append(f"  - Evidence: `{item['evidence']}`")
    lines += ["", "Generated locally by ContribMap. No repository contents were uploaded."]
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="contribmap",
        description="Audit contributor onboarding basics in a local open-source repository.",
    )
    parser.add_argument("path", nargs="?", default=".", help="Repository directory (default: current directory)")
    parser.add_argument("--format", choices=("text", "markdown", "json"), default="text")
    parser.add_argument("--output", help="Write report to a file instead of standard output")
    parser.add_argument("--fail-on", choices=("high", "medium", "low"),
                        help="Exit with status 1 if a finding at this priority or higher needs attention")
    args = parser.parse_args()

    try:
        report = audit_repository(args.path)
    except (ValueError, OSError) as exc:
        print(f"contribmap: {exc}", file=sys.stderr)
        raise SystemExit(2)

    if args.format == "json":
        output = json.dumps(report, indent=2)
    elif args.format == "markdown":
        output = render_markdown(report)
    else:
        output = (
            f"ContribMap — {report['repository']}\n"
            f"Passed: {report['summary']['passed']} | "
            f"Needs attention: {report['summary']['needs_attention']} | "
            f"Missing: {report['summary']['missing']}\n\n"
        )
        for item in report["findings"]:
            output += f"[{item['status'].upper()}] {item['priority']} / {item['area']}: {item['message']}\n"
            if item.get("evidence"):
                output += f"  Evidence: {item['evidence']}\n"

    if args.output:
        Path(args.output).write_text(output + ("" if output.endswith("\n") else "\n"), encoding="utf-8")
    else:
        print(output)

    priority_order = {"high": 0, "medium": 1, "low": 2}
    if args.fail_on:
        threshold = priority_order[args.fail_on]
        failed = any(
            item["status"] in {"missing", "needs_attention"}
            and priority_order[item["priority"]] <= threshold
            for item in report["findings"]
        )
        if failed:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
