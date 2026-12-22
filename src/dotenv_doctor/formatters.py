"""Output formatters for text, JSON, and GitHub Actions workflow annotations."""

from __future__ import annotations

import json

from .models import Finding, Severity


def format_text(findings: list[Finding], *, show_suggestions: bool = True) -> str:
    """Format findings as readable plain text."""
    if not findings:
        return "No issues found."

    lines: list[str] = []
    for item in findings:
        sev = item.severity.value.upper().ljust(7)
        lines.append(f"{item.path}:{item.line} [{sev}] {item.rule_id}: {item.message}")
        if show_suggestions and item.suggestion:
            lines.append(f"    suggestion: {item.suggestion}")

    errors = sum(1 for f in findings if f.severity == Severity.ERROR)
    warnings = sum(1 for f in findings if f.severity == Severity.WARNING)
    infos = sum(1 for f in findings if f.severity == Severity.INFO)
    lines.append("")
    lines.append(
        f"Found {len(findings)} issue(s): "
        f"{errors} error(s), {warnings} warning(s), {infos} info."
    )
    return "\n".join(lines)


def format_json(findings: list[Finding]) -> str:
    """Format findings as pretty-printed JSON."""
    payload = {
        "summary": {
            "total": len(findings),
            "errors": sum(1 for f in findings if f.severity == Severity.ERROR),
            "warnings": sum(1 for f in findings if f.severity == Severity.WARNING),
            "info": sum(1 for f in findings if f.severity == Severity.INFO),
        },
        "findings": [item.to_dict() for item in findings],
    }
    return json.dumps(payload, indent=2)


def _escape_github_property(value: str) -> str:
    return (
        value.replace("%", "%25")
        .replace("\r", "%0D")
        .replace("\n", "%0A")
        .replace(":", "%3A")
        .replace(",", "%2C")
    )


def _escape_github_message(value: str) -> str:
    return value.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")


def format_github(findings: list[Finding]) -> str:
    """Format findings as GitHub Actions workflow annotation commands."""
    if not findings:
        return ""
    lines: list[str] = []
    for item in findings:
        level = {
            Severity.ERROR: "error",
            Severity.WARNING: "warning",
            Severity.INFO: "notice",
        }[item.severity]
        props = (
            f"file={_escape_github_property(item.path)},"
            f"line={item.line},"
            f"title={_escape_github_property(item.rule_id)}"
        )
        msg = _escape_github_message(item.message)
        lines.append(f"::{level} {props}::{msg}")
    return "\n".join(lines)


def format_findings(findings: list[Finding], output_format: str) -> str:
    """Dispatch findings to the requested formatter."""
    if output_format == "json":
        return format_json(findings)
    if output_format == "github":
        return format_github(findings)
    return format_text(findings)
