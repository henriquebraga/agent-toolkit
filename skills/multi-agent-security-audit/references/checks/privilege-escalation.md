# Privilege escalation

## What it is

Someone who is allowed in ends up with more power than they were given. It can happen in the app, from member to admin, or on the machine, from a limited process to full control.

## How it is attacked

The profile page saves every field that the browser sends. The form shows only a name and a photo, but an attacker adds `role: admin` to the request. The server saves that too.

## What to trace

- **Fields that grant power.** Find where roles, plans, owners, limits and permissions are stored. Then find every write to them, including code that copies a whole request into a record.
- **Changing roles.** Who may invite, promote or edit others? Can someone give a role above their own, change themselves, or edit the group that gives them access?
- **Acting for someone else.** Look for a service that uses its own strong permissions for a request from a weaker user. Does it check what that user may do?
- **Tokens and keys.** Are they limited to what they need? Can a limited token create a stronger one? Do they lose access when the user does?
- **Support features.** Look at "log in as this user", debug switches and maintenance endpoints.
- **AI agents and tools.** Does the tool run with the user's permission or with a shared, stronger one? Look for tools that can read, write or run more than their job needs, and for settings that approve actions automatically.
- **Cloud and containers.** Look for wildcards in permissions, roles that can change roles, containers with full rights, access to the host's files or its container socket, and pods with a powerful service account.
- **Operating system.** Look for programs that run as root and use files, folders or settings that a normal user can change. Look at `sudo` rules, installers and services.
- **Setup and defaults.** Who becomes the first admin? Can that step run again?

For changes, compare permissions before and after. A wider permission needs a reason that you can find in the code.

## Not a finding

- An admin who does what admins are meant to do.
- A wide permission that nobody weaker can reach or use. If there is a path to it, describe the path.
- A role in the request that the server ignores or replaces.

## Leave to other checks

- Getting in without an account, or using another user's objects at the same level: authentication and authorization bypass.
- Running commands through input: unsafe execution.
- Permissions of the build pipeline: supply-chain and CI compromise.
