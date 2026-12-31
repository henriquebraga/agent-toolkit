# Insecure persistence

## What it is

Problems with data at rest: it is saved in a way that others can read, change or recover, or it is kept after it should be gone. The usual question is "what happens if someone gets a copy of the database, a backup or the laptop?"

This check is about storage. An attacker's way of staying on a system belongs to the malicious code check.

## How it is attacked

An app saves password reset tokens as plain text. An old backup leaks. The attacker takes the tokens that still work and opens the accounts, although the passwords themselves were well protected.

## What to trace

First list the sensitive data that the project stores and every place it lands, including copies.

- **Passwords:** they need a slow hash made for passwords, with a salt for each one. Look for fast hashes, reversible encryption and very low settings.
- **Tokens and codes:** session, reset, invitation and API tokens should be stored as a hash, or encrypted if the program needs to read them again. They need an end date.
- **Encryption:** where is the key? A key next to the data protects little. Is there a way to change it?
- **Files:** look for files or folders that every user of the machine can read or write, and for predictable temporary names that someone else can create first.
- **Cloud storage:** look for buckets, snapshots, databases and queues that are open to the public or to other accounts.
- **Devices:** look for tokens or personal data in browser storage, app settings, or a local database that other apps or scripts can read.
- **Copies:** look at logs, caches, search indexes, exports, backups and test databases filled with real data. They need the same care as the original.
- **Deletion:** when a user deletes data or an account, does it go from the copies too? Is there a limit on how long data is kept?
- **Database changes:** look for migrations that remove encryption, access rules, limits or history, or that fill a new column with an unsafe default.
- **Integrity:** look for writes that can stop halfway, or happen at the same time and leave a wrong permission, balance or owner. Can users change the records that prove who did what?
- **Restoring:** does an import or restore check what it loads and whose it is?

## Not a finding

- Data without encryption that isn't sensitive.
- Data that the storage service encrypts, if nobody in the described attack gets past that. A leaked database password usually does.
- A local file that only its owner can read, on the owner's own machine.
- A fast hash used to find duplicates or changes.

## Leave to other checks

- One customer reaching another's stored data through the app: tenant-data exposure.
- Secrets written in the code or in logs: secrets leakage.
- Startup files, scheduled tasks and hidden accounts: malicious code and backdoors.
