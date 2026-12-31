# Tenant-data exposure

## What it is

Many customers, called tenants, share one system. Each must see only its own data. This check looks for places where the wall between them has a gap. The gap often isn't in the main query but in something shared, such as a cache.

If the project has no tenants, check the same wall between users. Say in `examined` which one you used.

## How it is attacked

A report takes long to build, so the server caches it under the name "monthly report". The first customer of the day fills the cache. The second one asks for the same report and gets the first one's numbers. Nobody had to attack anything.

## What to trace

First find how the project separates tenants: a filter on each query, a rule in the database, or a database for each tenant. Find where the tenant's identity comes from. It must come from the session, not from a value that the client can change.

Then follow the data through each place that is shared:

- **Queries:** reads, writes, deletes, joins, counts and raw queries. Look for the ones that go around the usual filter, and for database users that ignore the database's rules.
- **Caches:** the key must contain the tenant, and the user if the content depends on them. Include web caches and values kept in memory between requests.
- **Search and AI:** search indexes, embeddings, conversation memory and fine-tuning data. Is the tenant filter applied during the search, or only to the results?
- **Files:** folder and object names, signed links, how long the links live, and temporary files.
- **Background work:** does the job know its tenant, and does it check it again? Look for a tenant left over from the previous job or request.
- **Exports, backups and reports:** also support tools and analytics.
- **Live updates:** channels and rooms that others can join by guessing the name.
- **Side effects:** logs, error messages, counts, automatic suggestions, "already exists" replies and IDs that reveal another tenant's data.
- **Moves:** what happens when a user belongs to two tenants, changes tenant or is removed.

## Not a finding

- A query without a tenant filter, if the database enforces the separation for the user that runs it. Check that the rule covers this table and that this user can't ignore it.
- Data that is meant to be shared, such as a public catalog.
- Staff access that is intended, limited and recorded.

## Leave to other checks

- A missing login or permission check inside one tenant: authentication and authorization bypass.
- Data that is stored without protection: insecure persistence.
