"""Strict yet forgiving line-based parser for .env files."""

from __future__ import annotations

from pathlib import Path

from .models import EnvEntry, EnvFile

_EXAMPLE_MARKERS = (".example", ".sample", ".template", ".dist")
_DOUBLE_QUOTE_ESCAPES = {
    "n": "\n",
    "r": "\r",
    "t": "\t",
    '"': '"',
    "\\": "\\",
}


def is_example_filename(path: str | Path) -> bool:
    """Return True if the filename looks like a committed template/example file."""
    name = Path(path).name.lower()
    return any(marker in name for marker in _EXAMPLE_MARKERS)


def _split_inline_comment_unquoted(raw: str) -> tuple[str, str | None]:
    """Split an unquoted value from an inline comment started by whitespace + '#'."""
    for idx, ch in enumerate(raw):
        if ch == "#" and idx > 0 and raw[idx - 1].isspace():
            return raw[:idx], raw[idx:]
    return raw, None


def _parse_quoted_value(
    after_equals_stripped: str,
) -> tuple[str, str, bool, bool, str | None]:
    """Parse a value starting with a single or double quote.

    Returns (value, quote, has_unclosed_quote, trailing_after_quote, inline_comment).
    """
    quote = after_equals_stripped[0]
    chars: list[str] = []
    idx = 1
    length = len(after_equals_stripped)
    closed = False

    while idx < length:
        ch = after_equals_stripped[idx]
        if quote == '"' and ch == "\\" and idx + 1 < length:
            nxt = after_equals_stripped[idx + 1]
            chars.append(_DOUBLE_QUOTE_ESCAPES.get(nxt, "\\" + nxt))
            idx += 2
            continue
        if ch == quote:
            closed = True
            idx += 1
            break
        chars.append(ch)
        idx += 1

    if not closed:
        return "".join(chars), quote, True, False, None

    remainder = after_equals_stripped[idx:]
    if remainder == "" or remainder.strip() == "":
        return "".join(chars), quote, False, False, None

    rem_stripped = remainder.lstrip()
    if rem_stripped.startswith("#"):
        return "".join(chars), quote, False, False, rem_stripped

    return "".join(chars), quote, False, True, None


def parse_line(line_number: int, raw_line: str, *, has_crlf: bool = False) -> EnvEntry:
    """Parse a single line (without trailing newline) into an EnvEntry."""
    stripped = raw_line.strip()
    if stripped == "":
        return EnvEntry(
            line_number=line_number,
            raw_line=raw_line,
            kind="blank",
            has_crlf=has_crlf,
        )

    if stripped.startswith("#"):
        return EnvEntry(
            line_number=line_number,
            raw_line=raw_line,
            kind="comment",
            has_crlf=has_crlf,
        )

    working = raw_line
    has_export_prefix = False
    l_stripped = raw_line.lstrip()
    if l_stripped.startswith("export ") or l_stripped.startswith("export\t"):
        has_export_prefix = True
        leading_ws_len = len(raw_line) - len(l_stripped)
        after_export = l_stripped[len("export") :].lstrip(" \t")
        working = raw_line[:leading_ws_len] + after_export

    if "=" not in working:
        return EnvEntry(
            line_number=line_number,
            raw_line=raw_line,
            kind="invalid",
            has_export_prefix=has_export_prefix,
            has_crlf=has_crlf,
        )

    raw_key, raw_value = working.split("=", 1)
    key = raw_key.strip()
    if key == "":
        return EnvEntry(
            line_number=line_number,
            raw_line=raw_line,
            kind="invalid",
            raw_key=raw_key,
            raw_value=raw_value,
            has_export_prefix=has_export_prefix,
            has_crlf=has_crlf,
        )

    space_before_eq = raw_key.rstrip(" \t") != raw_key
    space_after_eq = raw_value.lstrip(" \t") != raw_value
    space_around_equals = space_before_eq or (
        space_after_eq and raw_value.strip() != ""
    )

    val_l_stripped = raw_value.lstrip(" \t")
    if val_l_stripped.startswith(('"', "'")):
        value, quote, unclosed, trailing_junk, inline_comment = _parse_quoted_value(
            val_l_stripped
        )
        trailing_ws = False
    else:
        body, inline_comment = _split_inline_comment_unquoted(raw_value)
        if inline_comment is not None:
            value_region = body.rstrip(" \t")
            trailing_ws = False
        else:
            trailing_ws = body.rstrip(" \t") != body and body.strip() != ""
            value_region = body.rstrip(" \t")
        if body.strip() == "":
            value = ""
            trailing_ws = body != ""
        else:
            value = value_region.lstrip(" \t")
        quote = None
        unclosed = False
        trailing_junk = False

    return EnvEntry(
        line_number=line_number,
        raw_line=raw_line,
        kind="entry",
        key=key,
        raw_key=raw_key,
        raw_value=raw_value,
        value=value,
        quote=quote,
        has_unclosed_quote=unclosed,
        trailing_after_quote=trailing_junk,
        has_export_prefix=has_export_prefix,
        space_around_equals=space_around_equals,
        trailing_whitespace=trailing_ws,
        inline_comment=inline_comment,
        has_crlf=has_crlf,
    )


def parse_text(text: str, path: str = "<memory>") -> EnvFile:
    """Parse raw .env text into an EnvFile."""
    entries: list[EnvEntry] = []
    for idx, line in enumerate(text.removeprefix("\ufeff").splitlines(keepends=True), start=1):
        has_crlf = line.endswith("\r\n")
        if has_crlf:
            clean_line = line[:-2]
        elif line.endswith(("\n", "\r")):
            clean_line = line[:-1]
        else:
            clean_line = line
        entries.append(parse_line(idx, clean_line, has_crlf=has_crlf))
    return EnvFile(path=path, entries=entries, is_example=is_example_filename(path))


def parse_file(path: str | Path) -> EnvFile:
    """Read and parse a .env file using UTF-8 encoding."""
    file_path = Path(path)
    with file_path.open("r", encoding="utf-8-sig", newline="") as handle:
        content = handle.read()
    return parse_text(content, path=str(path))
