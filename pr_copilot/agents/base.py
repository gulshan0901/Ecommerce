from __future__ import annotations

import os

from openai import OpenAI

from ..models import AgentResponse, DiffFile, Finding


def review_with_agent(
    agent: str,
    focus: str,
    files: list[DiffFile],
    house_rules: str = "",
) -> list[Finding]:
    reviewable = [item for item in files if item.patch and item.valid_right_lines]
    if not reviewable:
        return []
    diff = "\n\n".join(
        f"FILE: {item.filename}\nVALID RIGHT-SIDE LINES: {sorted(item.valid_right_lines)}\n{item.patch}"
        for item in reviewable
    )
    prompt = f"""You are the {agent} specialist in PR Copilot.
Focus only on: {focus}
House rules (when relevant):
{house_rules or 'No additional house rules supplied.'}

Review the unified diff below. Report only concrete, actionable defects introduced by this PR.
Every finding must reference an exact FILE and one of its VALID RIGHT-SIDE LINES.
Do not report pre-existing code, praise, summaries, formatting preferences, or speculative concerns.
Return at most 5 findings. If there are no meaningful issues, return an empty findings list.

{diff}
"""
    client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
    completion = client.beta.chat.completions.parse(
        model=os.getenv("PR_COPILOT_MODEL", "gpt-4o-mini"),
        temperature=0,
        messages=[{"role": "user", "content": prompt}],
        response_format=AgentResponse,
    )
    parsed = completion.choices[0].message.parsed
    if not parsed:
        return []
    allowed = {item.filename: item.valid_right_lines for item in reviewable}
    return [
        finding
        for finding in parsed.findings
        if finding.agent == agent and finding.file in allowed and finding.line in allowed[finding.file]
    ]

