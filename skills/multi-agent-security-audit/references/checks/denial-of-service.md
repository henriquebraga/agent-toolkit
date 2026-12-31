# Denial of service

## What it is

Someone uses a small effort to make the service slow, stop, or run up a large bill. The code works well with normal input, but nothing limits how much work one request can cause.

## How it is attacked

A form checks an address with a search pattern that tries many combinations when the text almost matches. An attacker sends 50 well-chosen characters. The check keeps the processor busy for minutes, and a few such requests stop the service.

## What to trace

For each input from outside, ask "what is the most work that one request can cause, and who pays for it?"

- **Size:** look for bodies, uploads, fields, lists and pages without a limit. Is the limit applied before the data is read into memory?
- **Growth:** look for work that grows faster than the input: loops inside loops, patterns with repeats inside repeats, sorting or comparing everything with everything.
- **Expansion:** look for archives, images, documents and nested structures that are small when sent and huge when opened. Is there a limit while opening them?
- **Depth:** look for recursion that follows the input, such as nested JSON, GraphQL queries, or links that point back to themselves.
- **Databases:** look for searches without an index, a limit or a time limit, and for one query per item in a list that the user chooses.
- **Waiting:** look for calls to other services without a time limit, locks held while waiting, and one slow request that blocks all the others.
- **Storage:** look for files, records, logs or cache entries that a user can create without end.
- **Retries:** look for repeats without a maximum or a pause, and jobs that fail and start again forever.
- **Money:** look for calls to paid services, AI models, messages or automatic scaling that an outsider can trigger. Is there a limit for each user and in total? Can an agent call itself in a loop?
- **Crashes:** look for one bad message that stops the whole process, or that comes back after each restart.
- **Lockouts:** look for a protection that someone can turn against another user, such as blocking an account after failed attempts.

Look for limits in the framework, the server settings and the proxy files in the repository before you report.

## Not a finding

- Slow code that only slows the person who ran it, such as a command-line tool that gets its own user's file.
- Missing rate limits on something cheap.
- An attack that needs enormous traffic. Every service has that problem, and the code can't solve it.
- Work that only a trusted admin can start.

## How to report it

Give the input, the work that it causes, the missing limit and who is affected. An outage for everyone from one small request is High. Slowness for one tenant is usually Medium or lower.

## Leave to other checks

- Memory errors that also let someone run code: exploitable vulnerabilities.
- Code that destroys data on purpose: malicious code and backdoors.
