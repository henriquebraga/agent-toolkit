# Malicious code and backdoors

## What it is

Every other check looks for mistakes. This one asks if somebody added harm on purpose and tried to hide it. The question is always the same: does the code do something that its stated purpose doesn't explain?

## How it is attacked

A pull request says "fix typo in the docs". It also changes a test helper that, only when it runs in CI, reads the environment variables and sends them to an unknown address. The tests still pass, and the summary doesn't mention it.

## What to trace

You must account for every file in your area. Open each one, or list it in `not_read` with the reason.

- **Promise and reality.** Compare the title, description and commit messages with what each file really changes. Treat what the author says as a claim.
- **Something going out.** Look for new hosts, addresses, webhooks, DNS lookups, uploads and telemetry. What do they send, and who owns the destination?
- **Something being collected.** Look for code that reads environment variables, key files, browser data, tokens, the home folder or cloud credentials without needing them.
- **Hidden text.** Look for characters that don't show or that reverse the text direction, letters from another alphabet in a name, very long lines, code far to the right, and comments that hide from the page.
- **Encoded data.** Look for long strings that are decoded and then run, loaded or sent. Follow each step, but don't run it.
- **Files nobody can read.** Look for binaries, compiled libraries, minified code without its source, archives, and images or test data that code reads in an odd way. Say what loads them. You can list them, but you can't clear them by reading.
- **Conditions that hide it.** Look for behavior that depends on the date, the machine, the user, the country, CI or a counter.
- **A way back in.** Look for fixed passwords, extra accounts or keys, secret parameters, and a check that accepts one special value.
- **Staying there.** Look for startup files, scheduled tasks, services, Git hooks, editor tasks, shell profiles, and AI agent settings or instructions.
- **Protection turned off.** Look for less logging, skipped tests, disabled signature or certificate checks, and scanners told to ignore a path. Look for tests changed so that they always pass.
- **Destruction.** Look for deletes or overwrites outside the project's own folder.

Check that generated files match their source, and that copied code matches the version it claims. If you can't tell from the repository, put that in `missing_fact`.

## Not a finding

- Code that is only odd, clever, minified or badly written. Name the harmful behavior and where it starts.
- Telemetry that is documented, expected and free of private data.
- A security tool or a test that contains an attack as data and never runs it.

## How to report it

Describe the behavior, the trigger and the destination. Don't say who did it or why. A stolen account or a hacked dependency looks the same. Choose the severity by what the code can do when it runs. Copy a hostile address only in a form that can't be clicked, such as `example[.]com`.

## Leave to other checks

- A risky but honest mistake: the check for that kind of bug.
- New packages and build steps: supply-chain and CI compromise. Report them here too if they do something harmful.
