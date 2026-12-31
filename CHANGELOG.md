# Changelog

This file lists the changes in each release. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and version numbers follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Changed

- `multi-agent-security-audit` now uses one agent for small changes that you wrote or say you trust, which costs much less. Releases, unknown contributors, whole projects and unclear cases still get one specialist for each kind of problem. All 11 checks run either way, and you can ask for either.

<!-- Add new entries above this line. Releases below are written automatically. -->

## [0.2.2] - 2026-12-31

### Added

- `multi-agent-security-audit`, the first workflow. It audits a pull request, a commit range or a whole project with one agent for each of 11 kinds of security problem. Other agents then try to disprove every finding. It only reads the code, and its files explain each check in plain words.

### Pull requests

- Add a multi-agent security audit workflow ([#6](https://github.com/henriquebraga/agent-toolkit/pull/6)) by @henriquebraga

## [0.2.1] - 2026-12-31

### Pull requests

- Add instructions for coding agents ([#5](https://github.com/henriquebraga/agent-toolkit/pull/5)) by @henriquebraga

## [0.2.0] - 2026-12-30

### Added

- Pull request template with Problem, Solution and Rationale sections, which contributors must always fill in.
- Automatic releases. Every change that reaches `main` gets its own version, tag and GitHub release, and the changelog lists every pull request.
- Automatic checks for the security, size and format of every skill. They run before each push and on every pull request.

### Changed

- The toolkit is no longer only for Claude Code. Skills and workflows now target any tool that supports the Agent Skills format, and the Claude Code plugin is one way to install them.
- Workflows are now skills in `skills/`, written as instructions instead of a script that only Claude Code can run.
- Contribution guide with rules for keeping skills portable, a format check and testing in more than one tool.
- Releases are now GitHub releases with tags like `v0.2.0`. The first one was tagged `toolkit--v0.1.0`.

### Removed

- The `workflows/` folder and the `workflow.js` template. Use `templates/workflow.md` instead.

### Pull requests

- Make skills and workflows work with any agent tool ([#1](https://github.com/henriquebraga/agent-toolkit/pull/1)) by @henriquebraga
- Add pull request template ([#2](https://github.com/henriquebraga/agent-toolkit/pull/2)) by @henriquebraga
- Release a new version for every change on main ([#3](https://github.com/henriquebraga/agent-toolkit/pull/3)) by @henriquebraga
- Check the security, size and format of every skill ([#4](https://github.com/henriquebraga/agent-toolkit/pull/4)) by @henriquebraga

## [0.1.0] - 2026-12-30

### Added

- Plugin and marketplace files, so the toolkit can be installed in Claude Code.
- Templates for a new skill and a new workflow.
- Contribution guide with testing and release steps.
