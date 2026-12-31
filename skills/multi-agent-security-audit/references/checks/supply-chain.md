# Supply-chain and CI compromise

## What it is

The attack doesn't come through the project's own code. It comes through what the project trusts: a dependency, a build tool, or the pipeline that tests and publishes it. One weak step can reach everyone who installs the result.

## How it is attacked

A workflow tests pull requests from strangers. To post a comment, it runs with the repository's own permissions. It also downloads and tests the stranger's code. The attacker sends a pull request with a changed test script, and the script runs with the repository's secrets.

## What to trace

**Dependencies**

- For each new or changed one: is it needed, and is the name right? Look for a misspelled name, an internal name that also exists in the public registry, and a changed owner or source.
- Compare the lockfile with the manifest. Look for entries with another registry, a direct address, a missing checksum, or changes that the manifest doesn't explain.
- Look for versions that can change on their own: wide ranges, branches, movable tags and `latest`.
- Look for code that runs by itself: install scripts, build scripts, compiler plugins and code that runs on import. Don't stop at install scripts.
- Look at copied code, submodules, base images and downloaded tools. Where do they come from, and is a fixed version or checksum used?

**Pipeline**

- **Who starts it?** Find workflows that outsiders can trigger with a pull request, a comment, an issue or a branch. Do they have secrets, a token that can write, or a private machine? Do they fetch and run the outsider's code? On GitHub, look at `pull_request_target` and `workflow_run`.
- **What goes into scripts?** Titles, branch names, comments and file names can contain commands. Look for them placed directly in a script instead of in a variable.
- **How much can it do?** Look for tokens with more rights than the job needs, and for secrets given to every step.
- **What does it use?** Actions and images from others must be fixed to a full commit ID or digest, because a tag can be moved.
- **What passes between jobs?** Caches and artifacts written by an untrusted job must not be trusted by a job that publishes.
- **AI agents in CI:** an agent that reads text from strangers while it holds secrets or can write.
- **Publishing:** who can start a release? Is what gets published exactly what was tested? Can one person change the release rules and use them in the same change?
- **Updates:** does the installer or updater check a signature before it trusts the file?

For changes, treat edits to workflows, manifests, lockfiles, registry settings and build scripts as important, even when they are one line long.

## Not a finding

- An old version by itself. This audit can't see advisories, so list that under what wasn't checked. If you know of a problem in that exact version and the project uses the affected part, report it, with the advisory as the missing fact.
- An unfixed tag in a workflow with no secrets and no right to write, where nothing gets published.
- A workflow that outsiders can start, if it has only the right to read and uses no secrets.

## Leave to other checks

- Harmful behavior in the project's own code: malicious code and backdoors.
- A secret written in a workflow file: secrets leakage.
