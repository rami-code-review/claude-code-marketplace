#!/usr/bin/env python3
"""Check the three plugin packages before a release.

Every manifest must have the same version. The one at the top of the repository
counts too, because installed copies read the latest version from it.

plugins/claude-directory holds plain instructions and the hosted MCP server.
This reports shell commands, setup steps, variables and settings file names in
its text, and files that no longer match plugins/claude-code.
"""

import json
import re
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
CLAUDE_CODE = ROOT / "plugins" / "claude-code"
PACKAGE = ROOT / "plugins" / "claude-directory"
MANIFESTS = (
    ROOT / ".claude-plugin" / "plugin.json",
    CLAUDE_CODE / ".claude-plugin" / "plugin.json",
    ROOT / "plugins" / "codex" / ".codex-plugin" / "plugin.json",
    PACKAGE / ".claude-plugin" / "plugin.json",
)
SAME_FILES = (
    (ROOT / "LICENSE", CLAUDE_CODE / "LICENSE"),
    (ROOT / "LICENSE", PACKAGE / "LICENSE"),
    (CLAUDE_CODE / ".mcp.json", PACKAGE / ".mcp.json"),
    (CLAUDE_CODE / ".claude-plugin" / "icon.png", PACKAGE / ".claude-plugin" / "icon.png"),
)
ALLOWED_FRONTMATTER = {"name", "description", "model"}
TEXT_RULES = {
    "install or download step": r"\b(un)?install\w*|\bdownload\w*|(?<![\w/.-])/plugin\b",
    "shell command": r"\bgit (?!hub)[a-z-]+|\bgh\b|\b(curl|wget|bash|zsh|sudo|chmod)\b|```",
    "package manager": r"\b(npm|npx|pnpm|yarn|bun|bunx|pip|pipx|uv|uvx|brew|cargo|deno)\b",
    "variable": r"\$\w|\$\{",
    "settings or agent file": r"\.mcp\.json|plugin\.json|settings\.json|config\.toml|\b(CLAUDE|AGENTS)(\.local)?\.md\b|\.env\b",
    "hook name": r"\bhooks?\b|\b(SessionStart|PreToolUse|PostToolUse|UserPromptSubmit|Stop hook)\b",
    "option": r"(?<![\w-])--[a-zA-Z]",
    "starts another agent": r"\b(sub-?agents?|agents?|Task tool)\b",
    "character code": r"&#?\w+;",
    "code that looks like an address": r"`[^`\s]*[a-z]\.[a-z][^`\s]*\(?[^`]*`",
}
# Web addresses belong in the README only.
ADDRESS = r"https?://|\bwww\."


def read(path: Path, parse: Callable[[bytes], Any], problems: list[str]) -> Any:
    """Return the parsed file, or None after noting why it can't be used."""
    try:
        return parse(path.read_bytes())
    except (OSError, ValueError, KeyError, TypeError) as error:
        problems.append(f"{path.relative_to(ROOT).as_posix()}: can't be used: {error!r}")
        return None


def main() -> int:
    problems: list[str] = []
    versions = {
        path.relative_to(ROOT).as_posix(): read(path, lambda data: json.loads(data)["version"], problems)
        for path in MANIFESTS
    }
    if len(set(versions.values()) - {None}) > 1:
        problems.append(f"versions differ: {versions}")
    for pair in SAME_FILES:
        original, copy = (read(path, bytes, problems) for path in pair)
        if None not in (original, copy) and original != copy:
            names = [path.relative_to(ROOT).as_posix() for path in pair]
            problems.append(f"{names[1]} differs from {names[0]}")

    for path in sorted(PACKAGE.rglob("*.md")):
        name = path.relative_to(PACKAGE).as_posix()
        text = read(path, bytes.decode, problems)
        if text is None:
            continue
        lines = text.splitlines()
        if name != "README.md":
            if lines[:1] != ["---"] or "---" not in lines[1:]:
                problems.append(f"{name}: frontmatter is missing or not closed")
            else:
                keys = {line.split(":", 1)[0] for line in lines[1 : lines.index("---", 1)]}
                if extra := keys - ALLOWED_FRONTMATTER:
                    problems.append(f"{name}: frontmatter {sorted(extra)}")
        for number, line in enumerate(lines, 1):
            checked = line.replace("`https://rami.reviews/mcp`", "") if name == "README.md" else line
            for label, pattern in TEXT_RULES.items():
                if match := re.search(pattern, checked, re.IGNORECASE if label != "hook name" else 0):
                    problems.append(f"{name}:{number}: {label}: {match.group(0)!r}")
            if name != "README.md" and (match := re.search(ADDRESS, checked)):
                problems.append(f"{name}:{number}: web address: {match.group(0)!r}")

    print("\n".join(problems) or "plugins: no known problems", file=sys.stderr if problems else sys.stdout)
    return int(bool(problems))


if __name__ == "__main__":
    raise SystemExit(main())
