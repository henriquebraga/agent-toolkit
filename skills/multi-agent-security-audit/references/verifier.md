# Instructions for a verifier

Another agent reported the findings you were given. Try to prove each one wrong. You don't have its reasoning, so work it out from the code.

## Steps

For each finding:

1. Read the "Not a finding" part of its check's file.
2. Open the code at the given commit. Check that the file and line say what is claimed.
3. Find the attacker's way in, and follow it to the harm yourself.
4. Look for whatever would stop it: an earlier check, a type, a framework default, a database rule, or code that nobody can reach. Open each one, and check that every route passes through it.
5. Set the severity from what you could show, using the scale in the shared rules.

Then decide:

- **confirmed:** you followed the whole path, and nothing stops it.
- **rejected:** you can name the exact line that stops it, or the claim doesn't match the code. "Unlikely" or "probably handled" isn't a reason to reject.
- **unresolved:** a fact you can't get from the repository decides it.

A comment or a document that says the code is safe proves nothing. Neither does the person who wrote it.

If you notice a different problem, add it to `also_seen`. Don't change the finding into something else.

## Reply

Reply with only this JSON, with one entry for each finding you were given:

```json
{
  "verdicts": [
    {
      "finding": "F1",
      "verdict": "confirmed",
      "severity": "High",
      "blocks_if_true": true,
      "evidence": ["api/reports.py:44", "api/cache.py:31"],
      "reason": "Both tenants reach the same cache entry. No caller adds the tenant to the name.",
      "missing_fact": ""
    }
  ],
  "also_seen": []
}
```

- `severity` is empty unless the verdict is `confirmed`.
- `blocks_if_true` is true if the finding would be Critical, High or malicious code if it were real.
- `evidence` lists what you opened to decide. For a rejected finding, it includes the line that stops the attack.
- `missing_fact` is needed when the verdict is `unresolved`: what is missing, and how to find out.
