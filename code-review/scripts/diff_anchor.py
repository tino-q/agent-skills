#!/usr/bin/env python3
"""Deep links to a changed line in a GitHub pull request or GitLab merge request.

GitLab anchors ("line codes") are:

    sha1(new_path) + "_" + old_pos + "_" + new_pos

Counters follow GitLab's diff parser: a context line advances both sides, a
removal advances only the old side, an addition advances only the new side and
carries the current old position. Both numbers are required; the new line
number alone does not resolve.

GitHub anchors on the "Files changed" tab are:

    #diff-<sha256(path) as hex>R<new_line>

Only added lines (right side) are supported on both platforms.

Usage:
    diff_anchor.py --platform {github,gitlab} <repo> <base-ref> <head-ref> \
        <pr-url> <path>:<line> [<path>:<line> ...]

The diff comes from local git: `git diff <base>...<head>` (merge-base form),
which is what the platform shows for the pull request. When a target is not an
added line, nearby added lines are printed so the caller can retarget.
"""
import argparse
import hashlib
import re
import subprocess
import sys

HUNK = re.compile(r"^@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@")
NEARBY = 8


def added_lines(diff_text):
    """Map new_line -> (old_pos, new_pos) for every added line in a one-file diff."""
    positions, old, new, in_hunk = {}, 0, 0, False
    for line in diff_text.splitlines():
        if line.startswith("diff --git"):
            in_hunk = False
            continue
        hunk = HUNK.match(line)
        if hunk:
            old, new, in_hunk = int(hunk[1]) - 1, int(hunk[2]) - 1, True
            continue
        if not in_hunk:
            continue
        if line.startswith("+"):
            new += 1
            positions[new] = (old, new)
        elif line.startswith("-"):
            old += 1
        elif line.startswith(" "):
            old += 1
            new += 1
    return positions


def nearby_added(positions, line):
    return [n for n in sorted(positions) if abs(n - line) <= NEARBY]


def gitlab_anchor(path, old_pos, new_pos):
    return f"{hashlib.sha1(path.encode()).hexdigest()}_{old_pos}_{new_pos}"


def github_anchor(path, new_line):
    return f"diff-{hashlib.sha256(path.encode()).hexdigest()}R{new_line}"


def link(platform, pr_url, path, positions, line):
    base = re.split(r"/(?:diffs|files)\b", pr_url.rstrip("/"))[0]
    old_pos, new_pos = positions[line]
    if platform == "gitlab":
        return f"{base}/diffs#{gitlab_anchor(path, old_pos, new_pos)}"
    return f"{base}/files#{github_anchor(path, new_pos)}"


def git_diff(repo, base, head, path):
    return subprocess.run(
        ["git", "-C", repo, "diff", f"{base}...{head}", "--", path],
        capture_output=True, text=True, check=True,
    ).stdout


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--platform", choices=["github", "gitlab"], required=True)
    parser.add_argument("repo")
    parser.add_argument("base_ref")
    parser.add_argument("head_ref")
    parser.add_argument("pr_url")
    parser.add_argument("targets", nargs="+", metavar="path:line")
    args = parser.parse_args(argv)

    for target in args.targets:
        path, _, raw_line = target.rpartition(":")
        line = int(raw_line)
        positions = added_lines(git_diff(args.repo, args.base_ref, args.head_ref, path))
        if line in positions:
            print(f"{target} -> {link(args.platform, args.pr_url, path, positions, line)}")
        else:
            print(f"{target} -> NOT AN ADDED LINE; nearby added lines: {nearby_added(positions, line)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
