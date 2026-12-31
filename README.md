# Agent Toolkit

Skills and multi-agent workflows for coding agents. They use the open [Agent Skills](https://agentskills.io) format, so they aren't tied to one tool or model.

## What's inside

- A **skill** is a set of instructions for one task.
- A **workflow** is a skill for a bigger job. It splits the work across several subagents and combines their results. In a tool without subagents, one agent does the same steps in order.

| Name | Type | What it does |
| :- | :- | :- |
| [multi-agent-security-audit](skills/multi-agent-security-audit/SKILL.md) | Workflow | Audits a pull request, a commit range or a whole project for 11 kinds of security problems, then tries to disprove each finding. Uses one agent for small changes from people you trust, and 11 or more for the rest. Only reads the code. |

Your agent uses a skill when its description matches what you ask for. You can also ask for one by name.

## Install

Skills and workflows act with the permissions you give your agent, so read one before you run it. Every pull request is [checked](CONTRIBUTING.md#what-the-checks-look-for) for hidden text, risky commands and size, but that doesn't prove a skill is safe. Workflows can start several agents, which uses up your plan or API budget faster than a normal request.

### Any tool

Use either installer. Both ask which skills to install and for which tools:

```bash
npx skills add henriquebraga/agent-toolkit         # needs Node.js
gh skill install henriquebraga/agent-toolkit       # needs GitHub CLI; this command is in preview
```

### Claude Code plugin

This installs everything together, and every command starts with `/toolkit:`. In a session, run:

```text
/plugin marketplace add henriquebraga/agent-toolkit
/plugin install toolkit@henriquebraga
```

### By hand

Copy a folder from `skills/` into `.agents/skills/` in your project. For Claude Code, use `.claude/skills/`.

## Compatibility

Tools marked "Not yet" should work, because they read the same format, but nobody has run the toolkit in them.

| Tool | Project folder | Tested |
| :- | :- | :- |
| Claude Code | `.claude/skills/` | Yes, with the workflow template on 2.1.358 |
| Codex | `.agents/skills/` | Not yet |
| Antigravity CLI, which replaced Gemini CLI | `.agents/skills/` | Not yet |
| Cursor | `.agents/skills/` | Not yet |
| GitHub Copilot | `.agents/skills/` | Not yet |
| OpenCode, including local models | `.agents/skills/` | Not yet |

Other tools that support Agent Skills should work too. Results depend on the model, and smaller ones may skip steps in a long workflow.

## Update

The [changelog](CHANGELOG.md) describes each release. Update the same way you installed:

| Installed with | Run in your terminal |
| :- | :- |
| `npx skills` | `npx skills update` |
| `gh skill` | `gh skill update` |
| Claude Code plugin | `claude plugin update toolkit@henriquebraga`, then restart Claude Code |
| By hand | Copy the folder again |

To update the Claude Code plugin automatically, run `/plugin` in a session, select this marketplace on the **Marketplaces** tab and turn on auto-update.

## Contribute

See [CONTRIBUTING.md](CONTRIBUTING.md) for how to add a skill or a workflow.

## License

[MIT](LICENSE)
