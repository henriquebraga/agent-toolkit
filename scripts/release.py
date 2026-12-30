#!/usr/bin/env python3
"""Give every unreleased change on origin/main its own version, tag and release.

Without arguments it only prints what it would release. The release workflow
runs it with --publish. It needs git and an authenticated GitHub CLI.
"""

import argparse
import datetime
import json
import os
import re
import subprocess
import sys

MAIN = "origin/main"
PLUGIN = ".claude-plugin/plugin.json"
CHANGELOG = "CHANGELOG.md"
UNRELEASED = "## [Unreleased]"
# This line stays between new entries and past releases, so that git can merge
# a pull request with a changelog entry after another change was released.
MARKER = "<!-- Add new entries above this line. Releases below are written automatically. -->"
# The only release made before this script, with a different tag format.
FIRST_TAG = "toolkit--v0.1.0"
TAG = re.compile(r"v(\d+)\.(\d+)\.(\d+)")
LEVELS = ["patch", "minor", "major"]
ATTEMPTS = 5


def run(*command, stdin=None):
    result = subprocess.run(command, input=stdin, text=True, capture_output=True)
    if result.returncode:
        raise RuntimeError(f"{' '.join(command)} failed:\n{result.stderr.strip()}")
    return result.stdout


def git(*args):
    return run("git", *args).strip()


def api(path):
    return json.loads(run("gh", "api", path))


def repository():
    return os.environ.get("GITHUB_REPOSITORY") or run(
        "gh", "repo", "view", "--json", "nameWithOwner", "--jq", ".nameWithOwner"
    ).strip()


# Versions


def last_release():
    """Return the newest version tag on main and its version."""
    found = subprocess.run(
        ["git", "describe", "--tags", "--abbrev=0",
         "--match", "v[0-9]*.[0-9]*.[0-9]*", MAIN],
        text=True, capture_output=True,
    )
    tag = found.stdout.strip() if found.returncode == 0 else FIRST_TAG
    match = TAG.fullmatch(tag.replace("toolkit--", ""))
    if not match:
        raise RuntimeError(f"{tag} is not a vX.Y.Z tag")
    return tag, tuple(map(int, match.groups()))


def next_version(version, level):
    major, minor, patch = version
    if level == "major" and major > 0:
        return major + 1, 0, 0
    if level in ("major", "minor"):
        return major, minor + 1, 0
    return major, minor, patch + 1


# Changes


def find_pull(repo, sha, subject):
    """Return the merged pull request that brought this commit to main."""
    pulls = [
        pull for pull in api(f"repos/{repo}/commits/{sha}/pulls")
        if pull["merged_at"] and pull["base"]["ref"] == "main"
    ]
    pulls.sort(key=lambda pull: pull["merge_commit_sha"] != sha)
    if pulls:
        return pulls[0]
    # GitHub can take a moment to link a new commit to its pull request. The
    # commit subject names it, but anyone can type a number, so check it.
    number = re.match(r"Merge pull request #(\d+) ", subject) or re.search(
        r"\(#(\d+)\)$", subject
    )
    if number:
        try:
            pull = api(f"repos/{repo}/pulls/{number[1]}")
        except RuntimeError as error:
            if "HTTP 404" not in str(error):
                raise
            return None
        if pull["merge_commit_sha"] == sha and pull["base"]["ref"] == "main":
            return pull
    return None


def plain(title):
    """Keep a title from adding links or hidden HTML to the changelog."""
    return re.sub(r"([\[\]<>])", r"\\\1", " ".join(title.split()))


def find_changes(repo, since):
    """List changes on main, oldest first: pull requests and direct commits."""
    changes = {}
    for sha in git("rev-list", "--first-parent", "--reverse", f"{since}..{MAIN}").split():
        subject = git("log", "-1", "--format=%s", sha)
        pull = find_pull(repo, sha, subject)
        if pull:
            number = pull["number"]
            labels = {label["name"] for label in pull["labels"]}
            level = max(
                (level for level in LEVELS if f"release:{level}" in labels),
                key=LEVELS.index, default="patch",
            )
            # A rebased pull request has several commits. Keep the last one.
            changes.pop(f"#{number}", None)
            changes[f"#{number}"] = {
                "sha": sha,
                "level": level,
                "group": "Pull requests",
                "line": f"- {plain(pull['title'])} ([#{number}]({pull['html_url']}))"
                        f" by @{pull['user']['login']}",
            }
        else:
            changes[sha] = {
                "sha": sha,
                "level": "patch",
                "group": "Commits",
                "line": f"- {plain(subject)}"
                        f" ([{sha[:7]}](https://github.com/{repo}/commit/{sha}))",
            }
    return list(changes.values())


# Changelog


def split_changelog(text):
    """Return the text before Unreleased, its entries and the past releases."""
    lines = text.splitlines()
    if UNRELEASED not in lines:
        raise RuntimeError(f"{CHANGELOG} has no '{UNRELEASED}' heading")
    start = lines.index(UNRELEASED)
    end = next(
        (i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")),
        len(lines),
    )
    entries, group, blank = [], "", True
    for line in lines[start + 1:end]:
        if line == MARKER:
            blank = True
        elif line.startswith("### "):
            group, blank = line[4:].strip(), True
        elif not line.strip():
            blank = True
        elif line.startswith(("- ", "* ")) or (blank and not line.startswith(" ")):
            entries.append((group, line))
            blank = False
        elif entries:
            gap = "\n\n" if blank else "\n"
            entries[-1] = (group, entries[-1][1] + gap + line)
            blank = False
        else:
            entries.append((group, line))
            blank = False
    return "\n".join(lines[:start]), entries, "\n".join(lines[end:])


def format_entries(entries):
    groups = {}
    for group, entry in entries:
        groups.setdefault(group, []).append(entry)
    return "\n\n".join(
        (f"### {group}\n\n" if group else "") + "\n".join(items)
        for group, items in sorted(groups.items(), key=lambda item: item[0] != "")
    )


def join_changelog(before, entries, releases):
    parts = [before, UNRELEASED, format_entries(entries), MARKER, releases]
    return "\n\n".join(part.strip("\n") for part in parts if part) + "\n"


def release_notes(text, version):
    """Return the changelog section of a version, without its heading."""
    section = re.search(
        rf"^## \[{re.escape(version)}\][^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S
    )
    return section[1].strip() if section else ""


# Releases


def plan(repo):
    """Work out the releases that are due, with the files for each one."""
    tag, version = last_release()
    changes = find_changes(repo, tag)
    if not changes:
        return []
    # Changes merged before this script existed share the first release.
    batches = [changes] if tag == FIRST_TAG else [[change] for change in changes]

    before, entries, releases = split_changelog(git("show", f"{MAIN}:{CHANGELOG}"))
    plugin = run("git", "show", f"{MAIN}:{PLUGIN}")
    today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    result = []
    for position, batch in enumerate(batches):
        # A written entry belongs to the first change that contains it.
        if position == len(batches) - 1:
            written, entries = entries, []
        else:
            snapshot = git("show", f"{batch[-1]['sha']}:{CHANGELOG}")
            present = split_changelog(snapshot)[1]
            written = [entry for entry in entries if entry in present]
            entries = [entry for entry in entries if entry not in present]
        listed = [(change["group"], change["line"]) for change in batch]
        notes = format_entries(written + listed)

        level = max((change["level"] for change in batch), key=LEVELS.index)
        version = next_version(version, level)
        name = ".".join(map(str, version))
        releases = f"## [{name}] - {today}\n\n{notes}\n\n{releases}"
        plugin, count = re.subn(
            r'("version"\s*:\s*")[^"]*(")', rf"\g<1>{name}\g<2>", plugin, count=1
        )
        if not count:
            raise RuntimeError(f"{PLUGIN} has no version")
        result.append({
            "version": name,
            "notes": notes,
            "files": {
                CHANGELOG: join_changelog(before, entries, releases),
                PLUGIN: plugin,
            },
        })
    return result


def push_versions(repo):
    """Commit and tag each version, and push everything at once."""
    for attempt in range(1, ATTEMPTS + 1):
        git("fetch", "--tags", "origin", "+refs/heads/main:refs/remotes/origin/main")
        due = plan(repo)
        if not due:
            print("Every change already has a version.")
            return
        git("checkout", "--quiet", "--detach", MAIN)
        tags = []
        for release in due:
            tag = f"v{release['version']}"
            for path, text in release["files"].items():
                with open(path, "w", encoding="utf-8") as file:
                    file.write(text)
            git("add", *release["files"])
            git("commit", "--quiet", "-m", f"Release {tag}")
            git("tag", "-a", tag, "-m", tag)
            tags.append(tag)
        try:
            git("push", "--atomic", "origin", "HEAD:refs/heads/main",
                *(f"refs/tags/{tag}" for tag in tags))
            print(f"Pushed {', '.join(tags)}")
            return
        except RuntimeError as error:
            # Usually another change reached main first, so plan again with it.
            git("tag", "-d", *tags)
            if attempt == ATTEMPTS:
                raise
            print(f"Push failed, trying again.\n{error}", file=sys.stderr)


def publish_releases(repo):
    """Create the GitHub release of every version tag that doesn't have one."""
    published = run(
        "gh", "api", "--paginate", f"repos/{repo}/releases", "--jq", ".[].tag_name"
    ).split()
    tags = [tag for tag in git("tag", "--merged", MAIN).split() if TAG.fullmatch(tag)]
    tags.sort(key=lambda tag: tuple(map(int, TAG.fullmatch(tag).groups())))
    for tag in tags:
        if tag in published:
            continue
        notes = release_notes(git("show", f"{tag}:{CHANGELOG}"), tag[1:])
        latest = "true" if tag == tags[-1] else "false"
        run("gh", "release", "create", tag, "--repo", repo, "--verify-tag",
            "--title", tag, f"--latest={latest}", "--notes-file", "-", stdin=notes)
        print(f"Published {tag}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--publish", action="store_true", help="push the versions and publish them"
    )
    publish = parser.parse_args().publish
    os.chdir(git("rev-parse", "--show-toplevel"))
    repo = repository()
    if not publish:
        for release in plan(repo):
            print(f"v{release['version']}\n\n{release['notes']}\n")
        return
    if git("status", "--porcelain"):
        raise RuntimeError("Commit or stash your changes first")
    if os.environ.get("GITHUB_ACTIONS"):
        git("config", "user.name", "github-actions[bot]")
        git("config", "user.email",
            "41898282+github-actions[bot]@users.noreply.github.com")
    push_versions(repo)
    publish_releases(repo)


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as error:
        sys.exit(str(error))
