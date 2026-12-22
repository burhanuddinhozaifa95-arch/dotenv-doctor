"""Safe auto-fixer for formatting issues in .env files."""

from __future__ import annotations

from dataclasses import dataclass

from .models import EnvEntry, EnvFile


@dataclass(frozen=True)
class FixResult:
    """Result of auto-fixing a single .env file."""

    content: str
    changes: list[str]

    @property
    def modified(self) -> bool:
        return len(self.changes) > 0


def _format_entry(entry: EnvEntry) -> tuple[str, bool]:
    """Normalize whitespace around '=' and trailing whitespace on one entry."""
    if entry.kind != "entry" or entry.key is None or entry.raw_value is None:
        return entry.raw_line, False

    if entry.has_unclosed_quote or entry.trailing_after_quote:
        return entry.raw_line, False

    prefix = "export " if entry.has_export_prefix else ""
    if entry.quote is not None:
        val_part = entry.raw_value.lstrip(" \t")
        new_line = f"{prefix}{entry.key}={val_part}"
    else:
        raw_val = entry.raw_value
        if entry.inline_comment is not None and raw_val.endswith(entry.inline_comment):
            comment_idx = len(raw_val) - len(entry.inline_comment)
            value_part = raw_val[:comment_idx].strip(" \t")
            spacing = " " if value_part else ""
            new_line = f"{prefix}{entry.key}={value_part}{spacing}{entry.inline_comment}"
        else:
            value_part = raw_val.strip(" \t")
            new_line = f"{prefix}{entry.key}={value_part}"

    return new_line, new_line != entry.raw_line


def _sort_blocks(entries: list[tuple[EnvEntry, str]]) -> tuple[list[str], bool]:
    """Sort entries alphabetically while keeping preceding comments attached."""
    blocks: list[tuple[str | None, list[str]]] = []
    pending_comments: list[str] = []

    for entry, rendered in entries:
        if entry.kind == "blank":
            if pending_comments:
                blocks.append((None, pending_comments))
                pending_comments = []
            blocks.append((None, [""]))
        elif entry.kind == "comment":
            pending_comments.append(rendered)
        elif entry.kind == "entry" and entry.key is not None:
            blocks.append((entry.key, pending_comments + [rendered]))
            pending_comments = []
        else:
            blocks.append((None, pending_comments + [rendered]))
            pending_comments = []

    if pending_comments:
        blocks.append((None, pending_comments))

    keyed = [block for block in blocks if block[0] is not None]
    original_keys = [key for key, _ in keyed]
    sorted_keys = sorted(original_keys)
    if original_keys == sorted_keys:
        return [rendered for _, rendered in entries], False

    sorted_iter = iter(sorted(keyed, key=lambda item: (item[0] or "", 0)))
    output: list[str] = []
    for key, lines in blocks:
        if key is None:
            output.extend(lines)
        else:
            _, sorted_lines = next(sorted_iter)
            output.extend(sorted_lines)
    return output, True


def fix_env_file(env_file: EnvFile, *, sort_keys: bool = False) -> FixResult:
    """Apply safe formatting fixes to an EnvFile without losing comments."""
    changes: list[str] = []
    rendered_entries: list[tuple[EnvEntry, str]] = []

    for entry in env_file.entries:
        if entry.has_crlf:
            changes.append(f"line {entry.line_number}: normalized CRLF to LF")
        new_line, changed = _format_entry(entry)
        if changed:
            changes.append(f"line {entry.line_number}: normalized spacing for '{entry.key}'")
        rendered_entries.append((entry, new_line))

    if sort_keys:
        output_lines, reordered = _sort_blocks(rendered_entries)
        if reordered:
            changes.append("sorted keys alphabetically")
    else:
        output_lines = [line for _, line in rendered_entries]

    content = "\n".join(output_lines) + "\n" if output_lines else ""
    return FixResult(content=content, changes=changes)
