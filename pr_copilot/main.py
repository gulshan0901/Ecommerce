from __future__ import annotations

import json
import os
from pathlib import Path

from .github_client import GitHubClient, finding_fingerprint
from .graph import review_pull_request


def _bool_env(name: str, default: bool) -> bool:
    return os.getenv(name, str(default)).lower() in {"1", "true", "yes", "on"}


def event_context() -> tuple[str, str, int]:
    repository = os.environ["GITHUB_REPOSITORY"]
    owner, repo = repository.split("/", 1)
    if os.getenv("PR_NUMBER"):
        return owner, repo, int(os.environ["PR_NUMBER"])
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
    return owner, repo, int(event["pull_request"]["number"])


def main() -> int:
    owner, repo, pr_number = event_context()
    client = GitHubClient()
    files = client.fetch_pr_diff(owner, repo, pr_number)
    house_rules_path = Path(os.getenv("PR_COPILOT_HOUSE_RULES", ".github/pr-copilot-rules.md"))
    house_rules = house_rules_path.read_text(encoding="utf-8") if house_rules_path.exists() else ""
    result = review_pull_request(files, house_rules)
    existing = client.existing_fingerprints(owner, repo, pr_number)
    new_findings = [item for item in result.findings if finding_fingerprint(item) not in existing]

    print(result.model_dump_json(indent=2))
    if _bool_env("PR_COPILOT_DRY_RUN", True):
        print("PR_COPILOT_DRY_RUN=true: no GitHub review was posted.")
        return 0
    if not new_findings:
        print("No new inline findings to post.")
        return 0
    client.post_review(owner, repo, pr_number, new_findings, result.summary)
    print(f"Posted {len(new_findings)} new inline finding(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

