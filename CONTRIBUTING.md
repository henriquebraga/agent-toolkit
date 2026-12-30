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
4. Replace the rest of the template with your instructions. If `SKILL.md` grows past 500 lines, move reference material into separate files in the same folder and link to them.

## Keep it portable

The same files have to work in different tools and with different models:

- **Use only the standard fields** at the top of `SKILL.md`: `name`, `description`, `license`, `compatibility` and `metadata`. The format also has `allowed-tools`, but support for it varies.
- **Describe the action, not the tool.** Write "search the code" or "ask the user". Leave out tool names, slash commands, model names and variables that only one product has, such as `$ARGUMENTS`.
- **Don't depend on subagents.** Say how to do the same work without them.
- **Link to files in the skill's folder** with relative paths, such as `references/checklist.md`.
- **Choose a specific name.** Most tools don't add a prefix, so a name like `review` can clash with someone else's.
- **Spell out the steps and the output format.** Smaller models follow short, explicit instructions better.

## Test it

1. Check the format. This needs [uv](https://docs.astral.sh/uv/):

   ```bash
   uvx --from skills-ref agentskills validate skills/my-skill
   ```

2. If you have Claude Code, check the plugin too:

   ```bash
   claude plugin validate --strict .
   ```

3. Run the skill in at least two tools that use models from different providers. To try your local copy, copy its folder into `.agents/skills/` in a test project. For Claude Code, run `claude --plugin-dir .` here instead.
4. For a workflow, also run it once after asking the agent not to use subagents.

The format checks don't catch unclear instructions, so don't skip the last two steps. Say in your pull request which tools and models you used.

## Before you open a pull request

- Always fill in every section of the [pull request template](.github/pull_request_template.md): Problem, Solution and Rationale.
- Add the skill to the table in the [README](README.md), and describe the change under `Unreleased` in the [changelog](CHANGELOG.md).
- If you ran a skill in a tool that the README lists as not tested, update that table.
- Remove anything private, such as keys, tokens, personal file paths, client names and internal links.
- Include only your own work, or work whose license lets you share it here under the [MIT license](LICENSE).

## Versions

The version number is in `.claude-plugin/plugin.json`, and it covers the whole toolkit. People who installed the Claude Code plugin get a change only when it goes up:

| Change | Version |
| :- | :- |
| Rename or remove a skill, or change the input it expects | 0.1.0 → 0.2.0, or 1.0.0 → 2.0.0 once the project reaches 1.0 |
| Add a skill or a workflow | 0.1.0 → 0.2.0 |
| Fix or improve an existing one | 0.1.0 → 0.1.1 |

## Release

For maintainers, right after merging a change to a skill or workflow:

1. Raise `version` in `.claude-plugin/plugin.json`.
2. In the changelog, move the entries under `Unreleased` to a new heading with the version and date.
3. Run the checks in [Test it](#test-it), then commit and push.
4. Create the release, with the new version in place of `0.2.0`:

   ```bash
   gh release create v0.2.0 --target main --title v0.2.0 --notes "See CHANGELOG.md"
   ```

Don't skip the last step. `gh skill install` uses the latest release, so changes on `main` don't reach those users until there is a new one.
