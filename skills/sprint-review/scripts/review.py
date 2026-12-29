#!/usr/bin/env python3
from __future__ import annotations

import argparse
import io
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path
from string import Template

SKILL = Path(__file__).resolve().parent.parent
OURS = (".scrum", ".claude", ".agents", ".superpowers")
NOISE = (*OURS, "__pycache__", ".pytest_cache", "node_modules", "venv", ".venv", "dist", "build", ".DS_Store")
FIRST = "This is the first review, so try all of it."


class Refused(Exception):
    pass


def git(root, *arguments, check=True):
    result = subprocess.run(["git", "-C", str(root), *arguments], capture_output=True)
    if check and result.returncode:
        raise Refused(f"git {arguments[0]} failed: {result.stderr.decode(errors='replace').strip()}")
    return result.stdout if result.returncode == 0 else None


def listed(root, *options):
    return [name for name in git(root, "ls-files", "-z", *options).decode().split("\0") if name]


def copy_of_what_was_delivered(root):
    if git(root, "rev-parse", "--verify", "--quiet", "HEAD", check=False) is None:
        raise Refused("There is no commit yet. Commit the product first: the review looks at what is delivered")
    changed = git(root, "diff", "--name-only", "HEAD", "--", ".").decode().split()
    if changed:
        raise Refused(f"Commit these changes first: {', '.join(changed)}")
    target = Path(tempfile.mkdtemp(prefix="sprint-review-")).resolve() / "product"
    with tarfile.open(fileobj=io.BytesIO(git(root, "archive", "HEAD"))) as archive:
        members = [member for member in archive.getmembers() if member.name.split("/")[0] not in OURS]
        archive.extractall(target, members=members, filter="data")
    return target


def left_behind(root):
    names = {*listed(root, "--others", "--exclude-standard"), *listed(root, "--others", "--ignored", "--exclude-standard")}
    return sorted(name for name in names if not set(Path(name).parts) & set(NOISE))


def prepare(root, request, file, evidence, brief, since=FIRST, more=""):
    product = copy_of_what_was_delivered(root)
    for folder in (file.parent, evidence, brief.parent):
        folder.mkdir(parents=True, exist_ok=True)
    text = Template((SKILL / "assets/brief.md").read_text(encoding="utf-8")).substitute(
        request=request.strip(), more=more, since=since, product=product, evidence=evidence, file=file,
        python=Path(sys.executable).stem, browser=SKILL / "scripts/browse.py")
    brief.write_text(text, encoding="utf-8", newline="\n")
    loose = left_behind(root)
    return (f"Start an agent on a middle-priced model (Claude Code: sonnet) with exactly this:\n  Read {brief} and do what it says."
            + (f"\nThe project folder holds files that are not delivered: {', '.join(loose[:10])}. Look into them before you finish, "
               "and remove data that came from testing." if loose else ""))


def keep_out_of_git(root):
    path = Path(git(root, "rev-parse", "--path-format=absolute", "--git-path", "info/exclude").decode().strip())
    held = path.read_text(encoding="utf-8") if path.is_file() else ""
    if ".scrum/" not in held.splitlines():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(held + ("" if not held or held.endswith("\n") else "\n") + ".scrum/\n", encoding="utf-8")


def main(arguments=None):
    parser = argparse.ArgumentParser(description="Copy the delivered product and write the brief for the agent that will use it. "
                                                 "Give the user's request on standard input, word for word.")
    parser.add_argument("--project", type=Path, default=Path("."))
    root = parser.parse_args(arguments).project.resolve()
    request = sys.stdin.read()
    try:
        if not request.strip():
            raise Refused("Give the user's request on standard input, word for word")
        folder = root / ".scrum/reviews"
        earlier = sorted(folder.glob("REVIEW-??.md"))
        name = f"REVIEW-{len(earlier) + 1:02}"
        since = FIRST if not earlier else (f"An earlier review is in `{earlier[-1]}`. Repeat what it found wrong first, then try what is new, "
                                           "then walk once through the rest.")
        shown = prepare(root, request, folder / f"{name}.md", folder / name, folder / name / "brief.md", since)
        keep_out_of_git(root)
        print(f"{shown}\nNext: when it has returned, read {folder / name}.md")
        return 0
    except Refused as reason:
        print(f"Not done. {reason}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
