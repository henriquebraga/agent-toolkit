# Contributing

Fixes and new ideas are welcome. For a large change, open an issue first so we can agree on the approach.

Run the commands below in your terminal, from the root of this repository.

## Add a skill or a workflow

Both are folders in `skills/` with a `SKILL.md` file, in the open [Agent Skills](https://agentskills.io/specification) format. A workflow is a skill that splits a job into phases and hands parts of it to subagents.

1. Copy a template into a folder named after your skill:

   ```bash
   mkdir skills/my-skill
   cp templates/skill.md skills/my-skill/SKILL.md
   ```

   For a workflow, copy `templates/workflow.md` instead.

2. Set `name` to the folder name. Use lowercase letters, numbers and single hyphens.
3. Write a `description` that says what the skill does and when to use it, in under 1,024 characters. Agents decide whether to use a skill from this text alone, so include the words people use when they ask for the task.
4. Replace the rest of the template with your instructions. Keep `SKILL.md` short, because the agent loads all of it at once. Move reference material into separate files in the same folder and link to them.

## Keep it portable

The same files have to work in different tools and with different models:

- **Use only the standard fields** at the top of `SKILL.md`: `name`, `description`, `license`, `compatibility` and `metadata`. The format also has `allowed-tools`, but the checks don't accept it, because it lets a skill act without asking the user.
- **Describe the action, not the tool.** Write "search the code" or "ask the user". Leave out tool names, slash commands, model names and variables that only one product has, such as `$ARGUMENTS`.
- **Don't depend on subagents.** Say how to do the same work without them.
- **Link to files in the skill's folder** with relative paths, such as `references/checklist.md`.
- **Choose a specific name.** Most tools don't add a prefix, so a name like `review` can clash with someone else's.
- **Spell out the steps and the output format.** Smaller models follow short, explicit instructions better.

## Test it

1. Run the checks. They need [uv](https://docs.astral.sh/uv/), and each message says which line to fix and how:

   ```bash
   uv run scripts/check.py
   ```

2. Let Git run them before every push from now on. You do this once in each clone:

   ```bash
   git config core.hooksPath .githooks
   ```

   To push unfinished work anyway, use `git push --no-verify`.

3. Run the skill in at least two tools that use models from different providers. To try your local copy, copy its folder into `.agents/skills/` in a test project. For Claude Code, run `claude --plugin-dir .` here instead.
4. For a workflow, also run it once after asking the agent not to use subagents.

The checks don't catch unclear instructions, so don't skip the last two steps. Say in your pull request which tools and models you used.

## What the checks look for

GitHub runs the same checks on every pull request. It can only be merged once they pass, but warnings don't stop it.

**Security.** All of these stop a pull request:

| Found in a skill | Why |
| :- | :- |
| Invisible characters, or ones that change the direction of the text | They can hide instructions |
| Text that GitHub leaves out of the page, such as an HTML comment | The agent reads it, but people don't see it |
| A download that goes straight into a shell, such as `curl … \| sh` | Nobody has read what it runs |
| `allowed-tools`, or commands that run while the skill loads | They can skip the user's approval |
| Hooks, MCP servers or anything else besides skills in the plugin | They can run without being asked for |
| Symbolic links, and binary files other than images, fonts and PDFs | Nobody can review them in a pull request |

**Size.** A long skill leaves the agent less room for the user's work:

| What | Warns from | Stops from |
| :- | :- | :- |
| `SKILL.md` | 15 KB, about 5,000 tokens | 30 KB, or more than 500 lines |
| Any other Markdown file | 30 KB | 75 KB |
| All names and descriptions together, which load in every session | 6 KB | Never |

**Format.** The checks also stop a pull request for:

- a header that breaks the Agent Skills format or isn't portable
- a link to a file that isn't in the skill's folder
- text left over from the template
- variables that aren't part of the format, such as `$ARGUMENTS`

They only warn when a description doesn't say when to use the skill.

## Before you open a pull request

- Always fill in every section of the [pull request template](.github/pull_request_template.md): Problem, Solution and Rationale.
- Give it a clear title that says what changes. The title goes in the changelog and the release notes.
- Add the skill to the table in the [README](README.md).
- If users will notice the change, describe it in the [changelog](CHANGELOG.md), under `Unreleased` and above the comment line. Pull requests are listed there automatically, so smaller changes don't need an entry.
- Leave the version number alone. It goes up by itself after the merge.
- If you ran a skill in a tool that the README lists as not tested, update that table.
- Remove anything private, such as keys, tokens, personal file paths, client names and internal links.
- Include only your own work, or work whose license lets you share it here under the [MIT license](LICENSE).

## Review a pull request

For maintainers. The checks can't tell whether clearly written instructions are harmful, so passing them isn't enough:

- Read every changed skill and script. The summary of the **Check** run lists each skill's size and the files to read.
- If it changes `scripts/`, `.githooks/` or `.github/`, read those changes before you run anything from it. They can weaken the checks.
- If a check is wrong, fix the rule in `scripts/check.py` and add the case to `scripts/test_check.py`.

## Versions

The version number covers the whole toolkit. Every change that reaches `main` gets its own version, including changes to the docs. A label on the pull request decides which number goes up:

| Change | Label | Version |
| :- | :- | :- |
| Rename or remove a skill, or change the input it expects | `release:major` | 0.1.0 → 0.2.0, or 1.0.0 → 2.0.0 once the project reaches 1.0 |
| Add a skill or a workflow | `release:minor` | 0.1.0 → 0.2.0 |
| Anything else, such as a fix or a change to the docs | `release:patch` or none | 0.1.0 → 0.1.1 |

Only maintainers can add labels, so say in your pull request if it needs one of the first two. A commit pushed to `main` without a pull request counts as a fix.

## Release

Releases are automatic. For maintainers, set the label **before** merging, because the version is chosen right after.

The [release workflow](.github/workflows/release.yml) then updates `.claude-plugin/plugin.json` and the changelog, tags the version and publishes a GitHub release. Users of the Claude Code plugin and `gh skill` get the change from there.

To see what would be released from `main` now, without changing anything:

```bash
git fetch --tags origin
python3 scripts/release.py
```

If a run fails, fix the cause and run the workflow again from the **Actions** tab. It picks up everything that wasn't released.
