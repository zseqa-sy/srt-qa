# Repository workflow for coding agents

- Never commit directly to `main`.
- Before making changes, create a focused branch using one of these prefixes:
  - `codex/<short-task-name>` for Codex work
  - `feature/<short-task-name>` for new features
  - `fix/<short-task-name>` for bug fixes
  - `chore/<short-task-name>` for maintenance
- Keep changes scoped to the requested task.
- Run the project tests before committing:
  `python -m unittest discover -s tests -v`
- Use a clear Conventional Commit message (for example, `fix: handle malformed subtitle timestamps`).
- Push the branch to GitHub after committing. A GitHub Actions workflow will open a pull request automatically.
- Do not merge pull requests automatically. Wait for human review and passing CI.
- In the final report, summarize the changes, tests run, and the pushed branch.
