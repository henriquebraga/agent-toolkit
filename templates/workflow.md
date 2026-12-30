---
name: my-workflow
description: Reviews several files or folders for one kind of problem, then double-checks every finding. May start several agents, so use it only when the user asks for this review across more than one path.
---

# My workflow

Find errors that are caught and then ignored in each path, and report only the ones that survive a second check. Replace this example with your own job.

## Input

Use the paths the user gave. If there are none, ask which files or folders to review, and stop until they answer.

## How to run it

You coordinate the work. Keep a list of the paths and the state of each one.

- **If you can start subagents:** use one per path in each phase, and run them in parallel if you can. A subagent can't see this conversation, so send it the whole prompt with the blanks filled in. A path can move to phase 2 while others are still in phase 1.
- **If you can't, or the user doesn't want subagents:** do the same steps yourself, one path at a time. Write down the result of each phase before you start the next.

Don't change any files.

## Phase 1: Review

Prompt for each path:

> Read the code in `<path>` and look for errors that are caught and then ignored. Report only problems you can point to in the code. Don't change any files.
>
> Reply with only a JSON list. Give each problem a `file`, a `line` number and a one-sentence `problem`. Reply with `[]` if there are none.

Check that each reply is a list with all three fields. If it is missing or incomplete, try once more. If it fails again, mark the path as **not reviewed**. A failed review is not the same as finding no problems.

Paths with an empty list are finished. Send the others to phase 2.

## Phase 2: Verify

Use a different agent from the one that reviewed the path. Number the findings from 0. Prompt for each path:

> Another reviewer reported the problems below in `<path>`. Open the code and try to prove each one wrong. Don't change any files.
>
> `<numbered findings>`
>
> Reply with only a JSON list. For each problem, give its `index`, `real` (true or false) and a one-sentence `reason`.

If you are working without subagents, open the code again and judge each finding from what it says, not from your notes.

Try once more if a reply is missing or skips a finding. Then sort the findings:

- `real` is true: **confirmed**
- `real` is false: drop it, and count it
- Still no verdict: **unverified**

## Output

Report these groups in this order, and write "none" for an empty one:

1. **Confirmed:** file, line and problem for each finding.
2. **Unverified:** the same details, for findings that nobody could check.
3. **Not reviewed:** each path whose review failed.

End with how many findings were dropped in phase 2, and whether you used subagents.
