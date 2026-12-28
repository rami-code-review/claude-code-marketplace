#!/usr/bin/env python3
"""Build the generated files of plugins/claude-directory from workflows/.

The Claude plugin directory accepts hooks, scripts and most frontmatter keys
only from Verified organizations. plugins/claude-directory is the package that
is submitted there: instructions and the hosted MCP server, nothing that runs.
Workflow text is inlined, so the package has no includes to resolve.
"""

import argparse
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS = ROOT / "workflows"
PACKAGE = ROOT / "plugins" / "claude-directory"
NAME = json.loads((PACKAGE / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["name"]

AGENT_INTRO = """You run the Rami review loop on your own and return one report.

The caller gives you `pr_url` and may give you `user_decision`. Keep review payloads, fix prompts and triage inside this run. Return only the final Phase 3 report, including **Files changed** and any **Needs user decision** section.

"""

# target: (workflow, frontmatter, text before the workflow body)
GENERATED = {
    "agents/rami-review-loop.md": (
        "rami-code-review",
        {
            "name": "rami-review-loop",
            "description": f"Runs the Rami review loop for /{NAME}:review. Use only when that command passes a detected pull request address or a follow-up user_decision.",
        },
        AGENT_INTRO,
    ),
    "commands/review-status.md": (
        "rami-review-status",
        {"description": "Check the Rami review status without starting a new review", "model": "haiku"},
        "",
    ),
    "commands/usage.md": (
        "rami-usage",
        {"description": "Check the remaining Rami reviews and credit balance", "model": "haiku"},
        "",
    ),
    "skills/rami-rebut-finding/SKILL.md": ("rami-rebut-finding", None, ""),
    "skills/rami-record-decision/SKILL.md": ("rami-record-decision", None, ""),
}
COPIED = {"LICENSE": "LICENSE", ".mcp.json": ".mcp.json", ".claude-plugin/icon.png": ".claude-plugin/icon.png"}


def split(source: Path) -> tuple[dict[str, str], str]:
    text = source.read_text(encoding="utf-8")
    _, front, body = text.split("---\n", 2)
    fields = dict(line.split(": ", 1) for line in front.splitlines() if line)
    return fields, body.lstrip("\n")


def render(workflow: str, front: dict[str, str] | None, intro: str) -> bytes:
    fields, body = split(WORKFLOWS / workflow / "SKILL.md")
    if front is None:
        front = {key: fields[key] for key in ("name", "description")}
    head = "".join(f"{key}: {value}\n" for key, value in front.items())
    body = body.replace("/rami:", f"/{NAME}:").replace("plugin:rami:rami", f"plugin:{NAME}:rami")
    body = body.replace(" and Codex skill dispatch delegate here", " delegate here")
    return f"---\n{head}---\n\n{intro}{body}".encode()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    expected = {target: render(*spec) for target, spec in GENERATED.items()}
    expected |= {target: (ROOT / source).read_bytes() for target, source in COPIED.items()}
    stale = [t for t, data in expected.items() if not (PACKAGE / t).exists() or (PACKAGE / t).read_bytes() != data]

    root_version = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
    version = json.loads((PACKAGE / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
    failed = False
    if version != root_version:
        print(f"plugins/claude-directory is {version}, the root plugin is {root_version}", file=sys.stderr)
        failed = True

    for target in stale:
        if args.check:
            print(f"stale: plugins/claude-directory/{target}", file=sys.stderr)
            failed = True
        else:
            path = PACKAGE / target
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(expected[target])
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
