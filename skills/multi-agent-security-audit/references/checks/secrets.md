# Secrets leakage

## What it is

A key, a token, a password or a private certificate ends up where other people can read it. Whoever finds it can use it, often without leaving a trace that looks unusual.

## How it is attacked

A developer adds a cloud key to test something and deletes it in the next commit. The final version looks clean, but the first commit is still in the history. Attackers search for exactly that.

## What to trace

**In the repository**

- Read every commit in the range, not only the final difference. For a whole project, search the whole history for the patterns below.
- Search for the known starts of keys from cloud, payment, code hosting, chat and AI providers. Search for private key headers, connection strings with a password, and names such as `secret`, `token`, `password`, `apikey` and `credential` next to a value.
- Look in places that people forget: example settings, test data, recorded requests, notebooks, database copies, container files, CI files, documentation, and images of screens.
- Look for real settings files that should be ignored, and for ignore rules that were removed.

**While it runs**

- **Logs and errors:** whole requests, headers, settings or environment variables that get printed. Error pages that show them to the visitor.
- **The browser and apps:** keys placed in code that is sent to users. Some build tools do this with every variable that has a certain prefix. Check source maps too.
- **Addresses:** tokens in links end up in histories, logs and other sites' statistics.
- **Commands:** secrets passed as arguments show in the list of processes. Secrets passed while building an image can stay in its layers.
- **CI:** secrets that are printed, saved in artifacts or caches, or given to steps that don't need them.
- **Other companies:** secrets or personal data sent to error trackers, analytics or AI providers.
- **Fallbacks:** a default secret that is used when the real one isn't set. Everyone who reads the code knows it.

## Not a finding

- Placeholders, documented example keys and random values made for a test. Check where the value is used before you decide. If you can't tell, report it, with "whether it is real" as the missing fact.
- Keys that are meant to be public, such as public halves and browser keys with limits. If you can't see the limits, name that as the missing fact.
- The name of a variable that holds a secret, without its value.

## How to report it

Give the kind of secret, the file, the line and the commit. Never copy the value or part of it, and don't test it. The first step of the fix is always to replace the secret where it was created. Deleting it from the code or the history doesn't make it safe again.

## Leave to other checks

- How the project stores its users' passwords and tokens: insecure persistence.
- Code that collects secrets to send them away: malicious code and backdoors.
