---
name: rami-rebut-finding
description: Auto-trigger when the user wants to challenge, rebut, or dispute a Rami code review finding — phrases like "rebut this", "this is a false positive", "Rami is wrong about X", or "tell Rami this is intentional". Routes disagreement through the Rami MCP rebuttal protocol instead of a public slash command.
user-invocable: false
---

# Rami Rebut Finding

Read and follow @${CLAUDE_PLUGIN_ROOT}/workflows/rami-rebut-finding/SKILL.md.

This skill is triggered by natural-language user intent. Follow the referenced workflow and use the Rami MCP `rebut` tool for agent-led disputes. If the person asking is neither the PR author nor someone with write access to the target repository, explain who can rebut. Do not submit it on their behalf through your credentials or another channel. If you can't dispute a finding yourself, reply directly under Rami's comment with your evidence and ask the pull request's author or a maintainer with write access to dispute it. Rami judges their dispute, and they can point to your reply.
