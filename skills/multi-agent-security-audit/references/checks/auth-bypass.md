# Authentication and authorization bypass

## What it is

Two questions protect every action: "who are you?" (authentication) and "are you allowed to do this?" (authorization). A bypass is any route to the action where one of them isn't asked, or the answer can be faked.

## How it is attacked

A shop checks that you are logged in before it shows an invoice, but not that the invoice is yours. You open invoice 123, change the address to 124 and read someone else's.

## What to trace

- **Every way in.** List all routes, commands, sockets, webhooks, jobs, admin pages, older API versions and debug pages. For each one, find the line that checks who is calling and the line that checks permission. Look for the one that its neighbors protect and it doesn't.
- **Order and coverage.** Does the check run before the action? Which paths, methods or file types does it leave out? Can a different spelling of the address, a second slash or a header set by the client get around it?
- **The object, not just the page.** When an ID comes from the request, find where the code checks that this caller may use that object. Check reading, changing, deleting, listing and exporting.
- **Failure.** What happens if the check throws an error, times out, or gets an empty or unknown value? It must refuse.
- **Tokens.** Is the signature checked before the content is used? Are the algorithm, the issuer, the audience and the expiry fixed by the server? Can the token choose its own key?
- **Sessions.** Is there a new session after login? Do logout, a password change and a removed account end the old ones?
- **Login by another service.** Check that the reply belongs to the person who started it, that return addresses are fixed, and that accounts aren't joined by an email nobody verified.
- **Resets, invitations and codes.** Can they be guessed, reused, used after they expire, or used for another account? Is the number of attempts limited?
- **Webhooks and services.** Is the signature checked over the raw message, and are old messages refused? Does an internal service believe a header that outsiders can send?
- **Removed code.** Look for deleted checks, wider exceptions and test shortcuts that also work in production.

## Not a finding

- A check missing in one layer when another layer always enforces it. Name that layer.
- A page that is public on purpose, such as login or a health check that reveals nothing.
- Hidden buttons with no check in the browser, if the server checks.

## Leave to other checks

- Data of one customer reaching another through shared storage, caches or search: tenant-data exposure.
- A user with a valid role who gains a stronger one: privilege escalation.
- How passwords and tokens are stored: insecure persistence.
