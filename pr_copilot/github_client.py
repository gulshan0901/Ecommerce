from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from typing import Any

from .models import DiffFile, Finding

API_ROOT = "https://api.github.com"
MARKER = "<!-- pr-copilot:{fingerprint} -->"


class GitHubClient:
    def __init__(self, token: str | None = None) -> None:
        self.token = token or os.getenv("GITHUB_TOKEN")
        if not self.token:
            raise ValueError("GITHUB_TOKEN is required")

    def _request(self, method: str, path: str, payload: Any = None) -> Any:
        data = json.dumps(payload).encode() if payload is not None else None
        request = urllib.request.Request(
            f"{API_ROOT}{path}",
            data=data,
            method=method,
            headers={
                "Authorization": f"Bearer {self.token}",
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
                "User-Agent": "pr-copilot-action",
                "Content-Type": "application/json",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.loads(response.read() or b"null")
        except urllib.error.HTTPError as error:
            detail = error.read().decode(errors="replace")
            raise RuntimeError(f"GitHub API {method} {path} failed ({error.code}): {detail}") from error

    def fetch_pr_diff(self, owner: str, repo: str, pr_number: int) -> list[DiffFile]:
        files: list[DiffFile] = []
        page = 1
        while True:
            batch = self._request("GET", f"/repos/{owner}/{repo}/pulls/{pr_number}/files?per_page=100&page={page}")
            for item in batch:
                patch = item.get("patch")
                files.append(
                    DiffFile(
                        filename=item["filename"],
                        status=item["status"],
                        additions=item.get("additions", 0),
                        deletions=item.get("deletions", 0),
                        patch=patch,
                        valid_right_lines=parse_valid_right_lines(patch or ""),
                    )
                )
            if len(batch) < 100:
                return files
            page += 1

    def existing_fingerprints(self, owner: str, repo: str, pr_number: int) -> set[str]:
        comments = self._request("GET", f"/repos/{owner}/{repo}/pulls/{pr_number}/comments?per_page=100")
        return {
            match.group(1)
            for item in comments
            if (match := re.search(r"<!-- pr-copilot:([a-f0-9]{16}) -->", item.get("body", "")))
        }

    def post_review(
        self,
        owner: str,
        repo: str,
        pr_number: int,
        comments: list[Finding],
        body: str,
    ) -> Any:
        payload_comments = []
        for finding in comments:
            fingerprint = finding_fingerprint(finding)
            payload_comments.append(
                {
                    "path": finding.file,
                    "line": finding.line,
                    "side": "RIGHT",
                    "body": (
                        f"**{finding.severity.upper()} · {finding.agent.replace('_', ' ').title()}** — "
                        f"{finding.title}\n\n{finding.comment}\n\n{MARKER.format(fingerprint=fingerprint)}"
                    ),
                }
            )
        return self._request(
            "POST",
            f"/repos/{owner}/{repo}/pulls/{pr_number}/reviews",
            {"event": "COMMENT", "body": body, "comments": payload_comments},
        )


def parse_valid_right_lines(patch: str) -> set[int]:
    """Return RIGHT-side line numbers GitHub accepts for inline review comments."""
    valid: set[int] = set()
    right_line: int | None = None
    for line in patch.splitlines():
        if line.startswith("@@"):
            match = re.search(r"\+(\d+)(?:,(\d+))?", line)
            right_line = int(match.group(1)) if match else None
            continue
        if right_line is None or line.startswith("\\ No newline"):
            continue
        if line.startswith("-"):
            continue
        valid.add(right_line)
        right_line += 1
    return valid


def finding_fingerprint(finding: Finding) -> str:
    import hashlib

    value = f"{finding.agent}|{finding.file}|{finding.line}|{finding.title.lower()}"
    return hashlib.sha256(value.encode()).hexdigest()[:16]


def fetch_pr_diff(owner: str, repo: str, pr_number: int) -> list[DiffFile]:
    return GitHubClient().fetch_pr_diff(owner, repo, pr_number)


def post_review(owner: str, repo: str, pr_number: int, comments: list[Finding], body: str) -> Any:
    return GitHubClient().post_review(owner, repo, pr_number, comments, body)

