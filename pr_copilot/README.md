# PR Copilot

PR Copilot reviews pull-request diffs with four LangGraph specialist nodes: Style, Security, Architecture, and Test Coverage. An orchestrator deduplicates and prioritizes findings before valid changed-line comments are posted through GitHub's REST API.

## Local test

Use a pull request in a repository you control. A fine-grained token needs read access to contents and read/write access to pull requests.

```powershell
$env:GITHUB_TOKEN="github_pat_..."
$env:OPENAI_API_KEY="sk-..."
$env:GITHUB_REPOSITORY="owner/repository"
$env:PR_NUMBER="123"
$env:PR_COPILOT_DRY_RUN="true"
python -m pr_copilot.main
```

Dry-run is the default: it fetches the real diff and runs the real agents but only prints the structured review. Set `PR_COPILOT_DRY_RUN=false` to post inline comments.

## GitHub Action activation

1. Add `OPENAI_API_KEY` under **Settings → Secrets and variables → Actions → Secrets**.
2. Open an internal branch pull request. Fork pull requests are intentionally skipped so secrets are not exposed.
3. Confirm the Action and dry-run output.
4. Add the repository variable `PR_COPILOT_DRY_RUN` with value `false` to enable posting.

The bot stores a stable marker in each inline comment and skips that finding on later runs. Edit `.github/pr-copilot-rules.md` to tune architecture review for the repository.

## Limitations

- GitHub omits `patch` for some binary or very large files; those files are skipped.
- The workflow reviews at most the model-visible diff supplied by GitHub's files endpoint.
- Findings are advisory and should not replace human approval or security tooling.
