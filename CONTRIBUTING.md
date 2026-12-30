# Contributing

Fixes and new ideas are welcome. For a large change, open an issue first so we can agree on the approach.

Run the commands below in your terminal, from the root of this repository.

## Add a skill

1. Copy the template into a folder named after the skill:

   ```bash
   mkdir skills/my-skill
   cp templates/skill.md skills/my-skill/SKILL.md
   ```

2. Set `name` to the folder name. Use lowercase letters, numbers and hyphens.
3. Write a `description` that says what the skill does and when to use it, in under 1,024 characters. Claude decides whether to use a skill from this text alone, so include the words people use when they ask for the task.
4. Replace the rest of the template with your instructions. If `SKILL.md` grows past 500 lines, move reference material into separate files in the same folder and link to them.

## Add a workflow

1. Copy the template:

   ```bash
   cp templates/workflow.js workflows/my-workflow.js
   ```

2. Set `name` in the `meta` block to the file name without `.js`. Keep `meta` a plain object, with no variables or function calls. Otherwise the command disappears without an error.
3. Replace the prompts and schemas with your own.

For the full script reference, run `/workflow-authoring` in Claude Code.

## Test it

1. Validate the plugin, and check that your skill or workflow is listed under `Provides`:

   ```bash
   claude plugin validate --strict .
   ```

2. Start Claude Code with your local copy, then run your command, such as `/toolkit:my-skill`:

   ```bash
   claude --plugin-dir .
   ```

Always run a new workflow at least once. Validation doesn't catch errors inside the script.

## Before you open a pull request

- Add the command to the table in the [README](README.md), and describe the change under `Unreleased` in the [changelog](CHANGELOG.md).
- Remove anything private, such as keys, tokens, personal file paths, client names and internal links.
- Include only your own work, or work whose license lets you share it here under the [MIT license](LICENSE).

## Versions

People who installed the toolkit get a change only when `version` in `.claude-plugin/plugin.json` goes up:

| Change | Version |
| :- | :- |
| Rename or remove a command, or change the input it expects | 0.1.0 → 0.2.0, or 1.0.0 → 2.0.0 once the project reaches 1.0 |
| Add a skill or a workflow | 0.1.0 → 0.2.0 |
| Fix or improve an existing one | 0.1.0 → 0.1.1 |

## Release

For maintainers, right after merging a change to a skill or workflow:

1. Raise `version` in `.claude-plugin/plugin.json`.
2. In the changelog, move the entries under `Unreleased` to a new heading with the version and date.
3. Run `claude plugin validate --strict .`, then commit and push.
4. Tag the release:

   ```bash
   claude plugin tag --push
   ```
