# Agent Toolkit

Skills and multi-agent workflows for [Claude Code](https://code.claude.com/docs/en/overview), installed together as one plugin.

This is the starting structure. The first skills and workflows haven't been added yet.

## Skills

A skill is a set of instructions for one task. Claude uses it when its description matches what you ask for, or you can run it by name.

| Command | What it does |
| :- | :- |
| None yet | |

## Workflows

A workflow is a script that splits a job across several Claude agents and combines their results. It runs in the background while you keep working.

| Command | What it does |
| :- | :- |
| None yet | |

## Install

In a Claude Code session, run:

```text
/plugin marketplace add henriquebraga/agent-toolkit
/plugin install toolkit@henriquebraga
```

Every command starts with `/toolkit:`, so these stay separate from your own.

Skills and workflows act with the permissions you give Claude Code, so read one before you run it. Workflows start several agents, which uses up your plan's limits faster than a normal request.

### Other tools

Skills follow the open [Agent Skills](https://agentskills.io) format. To use one in another tool that supports it, copy its folder from `skills/` into that tool's skills folder. Workflows only run in Claude Code.

## Update

The [changelog](CHANGELOG.md) describes each release. To get the latest one, run this in your terminal, then restart Claude Code:

```bash
claude plugin update toolkit@henriquebraga
```

To update automatically instead, run `/plugin` in a session, select this marketplace on the **Marketplaces** tab and turn on auto-update.

## Contribute

See [CONTRIBUTING.md](CONTRIBUTING.md) for how to add a skill or a workflow.

## License

[MIT](LICENSE)
