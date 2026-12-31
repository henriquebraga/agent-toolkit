# Agent Toolkit

Skills and multi-agent workflows in the open Agent Skills format, for any coding agent. The repository is also a Claude Code plugin. Its product is Markdown instructions; the Python in `scripts/` only checks and releases them.

[CONTRIBUTING.md](CONTRIBUTING.md) is the full guide. Read it before you add or change a skill, or prepare a pull request.

## Layout

- `skills/<name>/SKILL.md`: one folder per skill. A workflow is a skill that splits a job across subagents, and lives here too.
- `templates/`: starting points for a skill (`skill.md`) and a workflow (`workflow.md`).
- `scripts/check.py`: security, size and format checks. `scripts/test_check.py` tests them.
- `scripts/release.py`: versions, tags and publishes. Only the release workflow runs it with `--publish`.
- `.claude-plugin/`: plugin and marketplace manifests.

## Commands

Run from the repository root. The checks need `uv`.

- Check everything: `uv run scripts/check.py`
- Test the checks, after changing `scripts/check.py`: `uv run scripts/test_check.py`

Run the check before you say a change is done. Fix errors, and report any warnings you leave.

## Writing skills

- Start from a template, and make `name` match the folder name.
- Say in `description` what the skill does and when to use it. Agents choose a skill from this text alone.
- Use only these header fields: `name`, `description`, `license`, `compatibility`, `metadata`.
- Describe actions, not tools: "search the code", "ask the user". No product-specific tool names, slash commands, model names or variables such as `$ARGUMENTS`.
- Make every workflow work without subagents too.
- Keep `SKILL.md` under 15 KB. Move reference material to other files in the skill's folder, with relative links.
- Don't put HTML comments or other hidden text in a skill. The checks reject it.
- Add each new skill to the table in `README.md`.

## Don't

- Don't create a `SKILL.md` outside `skills/<name>/`. Installers would offer it as a real skill. Tests create theirs in a temporary folder.
- Don't add hooks, MCP servers, commands or agents to the plugin. It ships only skills.
- Don't add a `CLAUDE.md` to the root. The plugin check rejects it, so it lives in `.claude/`.
- Don't change `version` in `plugin.json`, edit past releases in `CHANGELOG.md`, or create tags. Releases are automatic.
- Don't run `scripts/release.py --publish`.
- Don't weaken a check to make a skill pass. If a rule is wrong, fix it and add the case to `scripts/test_check.py`.
- Don't claim that a skill was tested in a tool or model unless you ran it there.
- Don't include secrets, personal file paths, client names or internal links.

## Pull requests

- Fill in every section of `.github/pull_request_template.md`.
- Write the title for users: it goes in the changelog and the release notes.
- Add a `CHANGELOG.md` entry only if users will notice the change. Put it under `Unreleased`, above the comment line.
- Say in the description if the change needs `release:minor` (a new skill) or `release:major` (a renamed or removed skill, or changed input). Maintainers add the label.
