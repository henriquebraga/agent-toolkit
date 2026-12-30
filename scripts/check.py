# /// script
# requires-python = ">=3.11"
# dependencies = ["markdown-it-py==4.4.0", "skills-ref==0.1.1"]
#
# [tool.uv]
# exclude-newer = "2026-12-30T00:00:00Z"
# ///
"""Check every skill for security, size and format problems.

    uv run scripts/check.py [folder]

Errors stop a pull request from being merged. Warnings don't.
CONTRIBUTING.md explains the rules.
"""

import json
import os
import posixpath
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path
from urllib.parse import unquote

from markdown_it import MarkdownIt
from skills_ref.parser import parse_frontmatter
from skills_ref.validator import validate_metadata

# Limits in bytes. Claude Code's own estimate for 54 published skills works out
# at about 3 bytes per token, so 15,000 bytes is about 5,000 tokens.
BYTES_PER_TOKEN = 3
SKILL_LINES = 500
SKILL_WARNS, SKILL_BLOCKS = 15_000, 30_000
PAGE_WARNS, PAGE_BLOCKS = 30_000, 75_000  # other Markdown files
DESCRIPTIONS_WARN = 6_000  # all skills together

STANDARD_FIELDS = {"name", "description", "license", "compatibility", "metadata"}
MARKDOWN = (".md", ".markdown", ".mdown", ".mdwn", ".mdx", ".mkd", ".mkdn")  # files that GitHub shows as a page
PLUGIN = ".claude-plugin/plugin.json"
ON_GITHUB = os.environ.get("GITHUB_ACTIONS") == "true"

# Binary files that people can open to see what they are, and how each type starts.
VIEWABLE = {
    ".gif": b"GIF8", ".ico": b"\0\0\1\0", ".jpeg": b"\xff\xd8\xff", ".jpg": b"\xff\xd8\xff", ".otf": b"OTTO",
    ".pdf": b"%PDF", ".png": b"\x89PNG", ".ttf": b"\0\1\0\0", ".webp": b"RIFF", ".woff": b"wOFF", ".woff2": b"wOF2",
}

HEADER = re.compile(r"\A---[ \t]*\n(.*?)\n---[ \t]*(?:\n|\Z)", re.S)
HEADER_COMMENT = re.compile(r"^#|^[\w-]+:\s++(?![\"'|>]).*\s#")  # a value in quotes can contain #

INVISIBLE = re.compile(
    "["
    "\x00-\x08\x0b\x0e-\x1f\x7f-\x9f"  # control characters
    "\u00ad\u034f\u061c\u115f\u1160\u17b4\u17b5\u180b-\u180f\u200b-\u200f\u2028-\u202e"
    "\u2060-\u206f\u3164\ufe00-\ufe0f\ufeff\uffa0\ufff0-\ufffb\U0001bca0-\U0001bca3"
    "\U0001d173-\U0001d17a\U000e0000-\U000e0fff"  # invisible, or change text direction
    "\ue000-\uf8ff\U000f0000-\U0010ffff"  # private use: no agreed meaning
    "]"
)
# Emoji are built with some of those characters, so set complete emoji aside first.
SYMBOL = "\u203c\u2049\u2122\u2139\u2190-\u2bff\u3030\u303d\u3297\u3299\U0001f000-\U0001faff"
EMOJI = re.compile(
    f"[0-9#*]\ufe0f?\u20e3|[\u00a9\u00ae{SYMBOL}][\ufe0e\ufe0f]?(?:\u200d(?=[{SYMBOL}]))?"
)

FETCH = r"\b(?:curl|wget|iwr|irm|Invoke-WebRequest|Invoke-RestMethod)\s+[^\s|]"
SHELL = r"(?:(?:ba|z|da|k|fi)?sh|pwsh|powershell|iex|Invoke-Expression)\b"
LANGUAGE = r"(?:python[\d.]*|node|perl|ruby)\b"
# Commands that run what they download. Each pair is what to find first, and what to find after it.
RUNS_DOWNLOAD = [(re.compile(first, re.I), re.compile(then, re.I)) for first, then in (
    # curl ... | sh, also with sudo or variables before sh. "| python3 -" runs the download,
    # but "| python3 -m json.tool" only reads it.
    (FETCH, r"\|&?\s*(?:(?:(?:[^\s|]*/)?(?:sudo|env|exec|xargs)|-[^\s|]+|\w+=(?:\"[^\"|]*\"|[^\s|]*))\s+)*+"
            rf"(?:[^\s|]*/)?(?:{SHELL}|{LANGUAGE}(?:\s+-(?![\w-])|\s*(?:$|[;&|)\"'`])))"),
    # bash <(curl ...), sh -c "$(curl ...)", eval "$(curl ...)", . <(curl ...), anywhere in the command
    ("", rf"(?:(?<![\w.-])(?:{SHELL}|{LANGUAGE}|eval|source)|(?:^|\s)\.)(?:\s+-\S+){{0,3}}\s*(?:<+\s*)?[\"']?[<$]\(\s*{FETCH}"),
    # iex (irm ...), iex ((New-Object Net.WebClient).DownloadString(...))
    (r"\b(?:iex|Invoke-Expression)\b", rf"{FETCH}|DownloadString"),
)]

COMMAND_ON_LOAD = re.compile(r"(?:^|(?<=\s))!`[^`\n]+`|^[ \t]*```+!", re.M)
VARIABLE = re.compile(r"\$ARGUMENTS\b|\$\{CLAUDE_\w+\}")
SAYS_WHEN = re.compile(
    r"\b(?:when|whenever|if|before|after|triggers?|asks?|requests?)\b|\buse (?:this|it|for|to|on|in|only)\b", re.I
)


class Report:
    """Collects problems, then prints them for a terminal and for GitHub."""

    def __init__(self):
        self.problems = []
        self.notes = []
        self.skills = []

    def error(self, path, line, message):
        self.problems.append((path, line, "error", message))

    def warning(self, path, line, message):
        self.problems.append((path, line, "warning", message))

    def finish(self):
        """Print the result and return the exit code."""
        problems = sorted(set(self.problems))
        for path, line, level, message in problems:
            print(f"{level}: {clean(path, 300)}:{line}: {message}")
        for note in self.notes:
            print(f"note: {note}")
        errors = sum(level == "error" for _, _, level, _ in problems)
        print(f"Checked {count(len(self.skills), 'skill')}: {count(errors, 'error')}, "
              f"{count(len(problems) - errors, 'warning')}.")
        if ON_GITHUB:  # show each problem on its line in the pull request, and a page for the reviewer
            for path, line, level, message in problems:
                print(f"::{level} file={escape(path, ':,')},line={line}::{escape(message)}")
            if page := os.environ.get("GITHUB_STEP_SUMMARY"):
                Path(page).write_text(self.reviewer_page(), encoding="utf-8")
        return 1 if errors else 0

    def reviewer_page(self):
        page = ["Passing the checks doesn't mean that a skill is safe. Read each changed skill before you merge it."]
        if self.skills:
            page += ["", "| Skill | Lines | Size | Scripts and data to read |", "| :- | -: | -: | :- |"]
        for name, lines, length, others in self.skills:
            more = f" and {len(others) - 10} more" if len(others) > 10 else ""
            page.append(f"| {cell(name)} | {lines} | {size(length)} | {', '.join(map(cell, others[:10]))}{more} |")
        return "\n".join(page) + "\n"


def count(number, noun):
    return f"{number} {noun}" + ("" if number == 1 else "s")


def size(length):
    return f"{length / 1000:.1f} KB, about {round(length / BYTES_PER_TOKEN / 100) * 100:,} tokens"


def clean(text, limit=100):
    """Make text from a skill safe to print."""
    text = "".join(char if char.isprintable() else "?" for char in text)
    return text if len(text) <= limit else text[:limit] + "..."


def cell(text):
    """Show text from a skill as code in a Markdown table."""
    return "`" + clean(text).replace("`", "'").replace("|", "\\|") + "`"


def escape(text, others=""):
    """Escape text for a GitHub Actions message."""
    for char in "%\r\n" + others:
        text = text.replace(char, f"%{ord(char):02X}")
    return text


def line_at(text, position):
    return text.count("\n", 0, position) + 1


def list_files(root):
    """Map the path of every file in the toolkit to its location, leaving out what Git ignores."""
    if (root / ".git").exists():
        # Git sets GIT_* variables inside hooks, and they would point at another folder.
        env = {name: value for name, value in os.environ.items() if not name.startswith("GIT_")}
        command = ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"]
        output = subprocess.run(command, cwd=root, env=env, capture_output=True, check=True).stdout
        paths = {root / os.fsdecode(name) for name in output.split(b"\0") if name}
    else:
        paths = {Path(folder, name) for folder, folders, names in os.walk(root) for name in folders + names}
        paths = {path for path in paths if path.is_symlink() or not path.is_dir()}
    return {path.relative_to(root).as_posix(): path for path in sorted(paths) if os.path.lexists(path)}


def template_lines(root):
    """Lines from the templates that shouldn't be left in a finished skill."""
    lines = set()
    for name in ("skill.md", "workflow.md"):
        file = root / "templates" / name
        for line in file.read_text(encoding="utf-8").splitlines() if file.exists() else ():
            # The workflow template is a working example, so most of its text can stay.
            if name == "skill.md" or line.startswith(("name:", "description:", "# ")) or "Replace this example" in line:
                lines.add(line.strip())
    return {line for line in lines if line and not line.startswith(("##", "---"))}


def read(report, path, file):
    """Return the text of a file, or None if it has no text to check."""
    if file.is_symlink() or file.is_dir():  # Git lists a folder only when it is a link to another repository
        report.error(path, 1, "This is a link, so a reviewer can't see what it opens. Replace it with a copy of the file.")
        return None
    try:
        text = file.read_text(encoding="utf-8")
        if "\0" not in text:
            return text
    except ValueError:
        pass
    start = VIEWABLE.get(file.suffix.lower())
    if not start or not file.read_bytes().startswith(start):
        report.error(path, 1, "This isn't a text file, so nobody can review it in a pull request. Replace it with UTF-8 "
                              "text, or say in the skill where to get it.")
    return None


def check_text(report, path, text):
    """Rules for every text file, including scripts."""
    plain = EMOJI.sub("", text if path.endswith("/SKILL.md") else text.removeprefix("\ufeff"))
    if found := INVISIBLE.findall(plain):
        name = unicodedata.name(found[0], "unnamed")
        more = f", and {len(found) - 1} more in this file" if len(found) > 1 else ""
        report.error(path, line_at(plain, plain.index(found[0])),
                     f"Invisible character U+{ord(found[0]):04X} ({name}){more}. It can hide instructions. Delete it.")
    position = 0
    for command in text.replace("\\\n", "  ").split("\n"):  # a backslash continues a command on the next line
        if any((start := first.search(command)) and then.search(command, start.end()) for first, then in RUNS_DOWNLOAD):
            report.error(path, line_at(text, position), "This runs a download that nobody has read. Link to the official "
                                                        "install instructions instead.")
        position += len(command) + 1


def hidden_html(html):
    """Return where GitHub leaves text out of the page: a comment, or a tag with three or more words in it."""
    for tag in re.finditer(r"""<([!?]|/?[a-z](?:[^<>"']|"[^"]*"|'[^']*')*)""", html, re.I):
        if tag[1] in "!?" or sum("=" not in word for word in tag[1].split()[1:]) > 2:
            return tag.start()
    return None


def check_markdown(report, path, text, known):
    """Rules for what a Markdown page says, hides and links to."""
    for match in VARIABLE.finditer(text):
        report.error(path, line_at(text, match.start()),
                     f"`{match[0]}` isn't part of the Agent Skills format, so some tools leave it as it is. Say it in words.")
    if not path.endswith("/SKILL.md") and (length := len(text.encode())) >= PAGE_WARNS:
        level = report.error if length >= PAGE_BLOCKS else report.warning
        level(path, 1, f"Long: {size(length)}. Split it by topic, so the agent loads only the part it needs. The limit is "
                       f"{PAGE_BLOCKS // 1000} KB.")

    hidden, links, definitions = [], [], {}
    body = HEADER.sub(lambda header: "\n" * header[0].count("\n"), text)
    for block in MarkdownIt().parse(body, definitions):
        line = block.map[0] + 1 if block.map else 1
        if block.type == "fence" and len(block.info.split()) > 1:  # GitHub shows only the first word, as the language
            hidden.append(line)
        for part in block.children or [block]:
            if part.type.startswith("html_") and (position := hidden_html(part.content)) is not None:
                hidden.append(line + part.content.count("\n", 0, position))
            elif part.type in ("link_open", "image"):
                links.append((line, part.attrs.get("href") or part.attrs.get("src") or "", part.attrs.get("title", "")))
            line += part.type in ("softbreak", "hardbreak") or part.content.count("\n")
    # Link definitions, such as [name]: address "title", only show on the page when a link uses them.
    used = {(target, title) for _, target, title in links}
    hidden += [link["map"][0] + 1
               for link in [*definitions.get("references", {}).values(), *definitions.get("duplicate_refs", [])]
               if (link["href"], link["title"]) not in used]
    for line in hidden:
        report.error(path, line, "This text doesn't show on the page, but the agent reads it. Delete it, or put it in "
                                 "backticks so people see it too.")

    skill = "/".join(path.split("/")[:-1][:2])
    for line, target, _ in links:
        name = unquote(re.split(r"[?#]", target)[0])
        if not name or re.match(r"[a-z][a-z0-9+.-]*:|//", target, re.I) or VARIABLE.search(name):
            continue
        # The Agent Skills format counts from the skill's folder, and GitHub from the page's folder.
        places = {posixpath.normpath(posixpath.join(folder, name)) for folder in (skill, posixpath.dirname(path))}
        places = {place for place in places if f"{place}/".startswith(f"{skill}/")}
        if not places:
            report.error(path, line, f"`{clean(name)}` is outside this skill's folder, so it won't be installed with the "
                                     "skill. Copy the file here.")
        elif not places & known:
            report.error(path, line, f"`{clean(name)}` isn't in this skill's folder. Add the file or fix the link.")


def check_skill(report, folder, texts, template):
    """Rules for one skill. Returns the size of its name and description."""
    path = f"{folder}/SKILL.md"
    if path not in texts:
        report.error(path, 1, "This folder has no `SKILL.md` file, so no tool will find the skill.")
        return 0
    text = texts[path]
    if text is None:  # already reported
        return 0
    lines, length = text.splitlines(), len(text.encode())
    others = [name.removeprefix(f"{folder}/") for name, other in texts.items()
              if other is not None and name.startswith(f"{folder}/") and not name.lower().endswith(MARKDOWN)]
    report.skills.append((folder.removeprefix("skills/"), len(lines), length, others))

    if len(lines) > SKILL_LINES or length >= SKILL_BLOCKS:
        report.error(path, 1, f"Too long: {len(lines)} lines, {size(length)}. The limits are {SKILL_LINES} lines and "
                              f"{SKILL_BLOCKS // 1000} KB, because the agent loads all of it at once. Move details into "
                              "other files in this folder and link to them.")
    elif length >= SKILL_WARNS:
        report.warning(path, 1, f"Long: {size(length)}. Try to stay under {SKILL_WARNS // 1000} KB. In a long "
                                "conversation, some tools keep only the first 5,000 tokens or so.")
    for match in COMMAND_ON_LOAD.finditer(text):
        report.error(path, line_at(text, match.start()), "Claude Code runs this command while it loads the skill, without "
                                                         "asking. Write it as a step instead.")
    if left := [number for number, line in enumerate(lines, 1) if line.strip() in template]:
        more = f", and on {count(len(left) - 1, 'more line')}" if len(left) > 1 else ""
        report.error(path, left[0], f"Text from the template is still here{more}. Replace it with your own.")

    fields = check_header(report, path, text)
    return sum(len(str(fields.get(field, "")).encode()) for field in ("name", "description"))


def check_header(report, path, text):
    """Rules for the fields at the top of SKILL.md. Returns the fields."""
    header = HEADER.match(text)
    if not header or "---" in header[1]:  # tools disagree about where such a header ends
        report.error(path, 1, "Start with a header between two `---` lines, and don't use `---` anywhere else in it.")
        return {}
    try:
        fields, _ = parse_frontmatter(text)
    except Exception as problem:  # the parser also crashes on some odd input
        line = re.search(r"line (\d+), column", str(problem))
        reasons = [part for part in str(problem).splitlines() if part[:1].strip()] or ["it isn't valid YAML"]
        report.error(path, int(line[1]) if line else 1, "Some tools can't read this header. If a value contains a colon or "
                                                        "brackets, put all of it in quotes. The reason they give: "
                                                        f"{clean(reasons[-1].removeprefix('Invalid YAML in frontmatter: '))}.")
        return {}

    for number, line in enumerate(header[1].split("\n"), 2):
        if HEADER_COMMENT.search(line):
            report.error(path, number, "Tools drop everything after `#` in this header. Delete it, or put the whole value in "
                                       "quotes.")

    def line_of(field):
        return next((number for number, line in enumerate(text.splitlines(), 1) if line.startswith(f"{field}:")), 1)

    for field in fields.keys() - STANDARD_FIELDS:
        report.error(path, line_of(field), "`allowed-tools` lets a skill act without asking the user. Delete it."
                     if field == "allowed-tools" else
                     f"`{clean(field)}` isn't a standard field, so most tools ignore it. Delete it or move it under `metadata`.")
    for problem in validate_metadata({field: fields[field] for field in fields.keys() & STANDARD_FIELDS}, Path(path).parent):
        field = next((field for field in ("description", "compatibility") if field in problem.lower()), "name")
        report.error(path, line_of(field), f"{clean(problem, 300)}.")
    if fields.get("description") and not SAYS_WHEN.search(str(fields["description"])):
        report.warning(path, line_of("description"), "The description doesn't say when to use this skill. Agents choose a "
                                                     "skill from this text, so add \"Use when the user asks for ...\".")
    return fields


def check_plugin(report, root):
    """Ask Claude Code what the plugin would load, and allow only skills."""
    def skip(reason):
        if ON_GITHUB:
            report.error(PLUGIN, 1, f"The plugin wasn't checked: {reason}.")
        else:
            report.notes.append(f"the plugin wasn't checked: {reason}. GitHub will check it.")

    claude = shutil.which("claude")
    if not claude:
        return skip("Claude Code isn't installed")
    command = [claude, "plugin", "validate", "--strict", "--json", str(root)]
    run = subprocess.run(command, capture_output=True, encoding="utf-8", errors="replace")
    try:
        result = json.loads(run.stdout)
    except ValueError:
        return skip(f"Claude Code stopped with \"{clean(' '.join(run.stderr.split()), 300)}\"")
    reported = {path for path, _, level, _ in report.problems if level == "error"}
    for entry in [result.get("manifest") or {}, *(result.get("contents") or [])]:
        file = Path(entry.get("file") or result.get("target") or root)
        path = file.relative_to(root).as_posix() if file.is_relative_to(root) else PLUGIN
        if path in reported:  # most likely the same problem in other words
            continue
        for problem in entry.get("errors", []) + entry.get("warnings", []):
            report.error(path, 1, clean(f"{problem['path']}: {' '.join(problem['message'].split())}", 300))
    if result.get("provides") is None:
        return skip("Claude Code didn't list what it loads, which needs version 2.1.326 or later and a valid plugin file")
    extras = {kind for part in ("provides", "runs") for kind, found in (result.get(part) or {}).items() if found}
    extras.discard("skills")
    if any("while it loads the skill" in message for *_, message in report.problems):
        extras.discard("inlineShell")  # already reported, with its line
    if extras:
        report.error(PLUGIN, 1, f"The Claude Code plugin would also load {', '.join(sorted(extras))}. These can run without "
                                "being asked for, so this toolkit ships only skills. Remove them.")


def main():
    root = Path(sys.argv[1] if sys.argv[1:] else Path(__file__).parent.parent).resolve()
    if not (root / PLUGIN).is_file():
        sys.exit(f"There is no {PLUGIN} in {root}, so there is nothing to check.")
    report, files, texts = Report(), list_files(root), {}
    for path, file in files.items():
        parts = path.split("/")
        if parts[-1].lower() == "skill.md" and parts[0] != "templates" and (parts[0] != "skills" or len(parts) != 3):
            report.error(path, 1, "Some installers would offer this as a separate skill. Rename it, or move it to "
                                  "`skills/<name>/SKILL.md`.")
        if parts[0] == "skills":
            texts[path] = read(report, path, file)

    known = set(files) | {parent.as_posix() for path in files for parent in Path(path).parents}
    for path, text in texts.items():
        if text is not None:
            check_text(report, path, text)
            if path.lower().endswith(MARKDOWN):
                check_markdown(report, path, text, known)

    template = template_lines(root)
    folders = sorted({"/".join(path.split("/")[:2]) for path in texts if path.count("/") > 1})
    total = sum(check_skill(report, folder, texts, template) for folder in folders)
    if total >= DESCRIPTIONS_WARN:
        report.warning("skills", 1, f"All names and descriptions together: {size(total)}. Agents load these in every session, "
                                    "so shorten the longest ones.")
    check_plugin(report, root)
    return report.finish()


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="replace")
    sys.exit(main())
