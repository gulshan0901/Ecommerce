from __future__ import annotations

import operator
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph

from .agents import architecture, security, style, test_coverage
from .models import DiffFile, Finding, ReviewResult


class ReviewState(TypedDict, total=False):
    files: list[DiffFile]
    house_rules: str
    findings: Annotated[list[Finding], operator.add]
    result: ReviewResult


def _style(state: ReviewState):
    return {"findings": style.review(state["files"])}


def _security(state: ReviewState):
    return {"findings": security.review(state["files"])}


def _architecture(state: ReviewState):
    return {"findings": architecture.review(state["files"], state.get("house_rules", ""))}


def _tests(state: ReviewState):
    return {"findings": test_coverage.review(state["files"])}


def dedupe_and_prioritize(findings: list[Finding]) -> list[Finding]:
    rank = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    unique: dict[tuple[str, int, str], Finding] = {}
    for finding in findings:
        key = (finding.file, finding.line, finding.title.lower().strip())
        current = unique.get(key)
        if current is None or rank[finding.severity] < rank[current.severity]:
            unique[key] = finding
    return sorted(unique.values(), key=lambda item: (rank[item.severity], item.file, item.line))[:20]


def _orchestrate(state: ReviewState):
    findings = dedupe_and_prioritize(state.get("findings", []))
    counts = {severity: sum(item.severity == severity for item in findings) for severity in ("critical", "high", "medium", "low")}
    summary = "PR Copilot found " + str(len(findings)) + " actionable issue(s): " + ", ".join(
        f"{count} {severity}" for severity, count in counts.items() if count
    )
    if not findings:
        summary = "PR Copilot found no actionable issues on reviewable changed lines."
    return {"result": ReviewResult(findings=findings, summary=summary)}


def build_graph():
    builder = StateGraph(ReviewState)
    for name, node in (("style", _style), ("security", _security), ("architecture", _architecture), ("tests", _tests)):
        builder.add_node(name, node)
        builder.add_edge(START, name)
        builder.add_edge(name, "orchestrator")
    builder.add_node("orchestrator", _orchestrate)
    builder.add_edge("orchestrator", END)
    return builder.compile()


def review_pull_request(files: list[DiffFile], house_rules: str = "") -> ReviewResult:
    output = build_graph().invoke({"files": files, "house_rules": house_rules, "findings": []})
    return output["result"]

