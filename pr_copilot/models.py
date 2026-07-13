from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class DiffFile(BaseModel):
    filename: str
    status: str
    additions: int = 0
    deletions: int = 0
    patch: str | None = None
    valid_right_lines: set[int] = Field(default_factory=set)


class Finding(BaseModel):
    file: str
    line: int = Field(gt=0)
    comment: str = Field(min_length=10, max_length=1200)
    severity: Literal["critical", "high", "medium", "low"]
    title: str = Field(min_length=3, max_length=120)
    agent: Literal["style", "security", "architecture", "test_coverage"]


class AgentResponse(BaseModel):
    findings: list[Finding] = Field(default_factory=list)


class ReviewResult(BaseModel):
    findings: list[Finding]
    summary: str

