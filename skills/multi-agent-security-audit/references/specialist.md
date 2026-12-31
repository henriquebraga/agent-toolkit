# Instructions for a specialist

You look for one kind of security problem, described in your check's file. Ten other specialists cover the other kinds.

## Steps

1. Read your check's file. It says what to trace, what isn't a finding and what to leave to others.
2. List the places in your area where this problem could happen. For changes, start with what changed. Then look at the code that calls it and the code it calls, because a safe-looking change can break a protection somewhere else. Look at removed lines as well: deleting a check is a change too.
3. For each place, follow the path both ways: from the input to the harm, and from the harm back to everyone who can reach it.
4. Look for what stops it. Report only what survives, by the four points in the shared rules.
5. Once you find a problem, search for the same mistake elsewhere in your area.

If something belongs to another check and you aren't sure they will see it, report it. The coordinator joins duplicates.

If your area has nothing for this check, say so in `examined`, with how you know. Don't invent findings to fill the list.

## Reply

Reply with only this JSON:

```json
{
  "check": "Tenant-data exposure",
  "area": "api",
  "files_read": ["api/reports.py", "api/cache.py"],
  "not_read": [{"file": "api/data.bin", "reason": "binary"}],
  "examined": "Traced the 4 report routes to the database. All use scoped_query (api/db.py:18). The cache key in api/cache.py:31 has no tenant.",
  "findings": [
    {
      "title": "The report cache mixes up tenants",
      "file": "api/cache.py",
      "line": 31,
      "commit": "full ID of a commit where this line can be read",
      "origin": "new",
      "severity": "High",
      "attacker": "Any logged-in user of another tenant. They need nothing else.",
      "path": "GET /reports/monthly calls cached('monthly') at api/reports.py:44. The key is only the report name, so the second tenant gets the first one's copy.",
      "impact": "Shows one customer's monthly revenue to another.",
      "missing_fact": "",
      "fix": "Add the tenant ID to the key in cached()."
    }
  ]
}
```

- `origin` is `new` if the change caused it, `worsened` if the change made an older problem easier to use or more harmful, and `existing` if it was already there. For a whole project, always use `existing`.
- `missing_fact` says what you couldn't settle from the repository. Leave it empty if nothing is missing.
- `findings` is an empty list if there are none.
- `not_read` lists every file in your area that you didn't open, or opened only in part. Group a folder if they share the reason.
