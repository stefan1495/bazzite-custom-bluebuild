#!/usr/bin/env python3
"""Require a diagram update or an explicit no-visible-change review in image PRs."""

import json
import os
import re
import subprocess
from pathlib import Path


DIAGRAM = "docs/cleavos-image-architecture.html"
IMAGE_FILES = {"Containerfile", "image-template.env", "cosign.pub", ".github/workflows/build.yml"}
REVIEWED = "- [x] I reviewed the CleavOS diagram; this PR does not change anything it shows."
# These Renovate pins are not displayed in the diagram. A change to anything
# else in the same file still needs review.
VERSION_PINS = {
    "Containerfile": (rb"^ARG SYSTEM_BRIDGE_VERSION=\d+\.\d+\.\d+$",),
    "build_files/helpers/build-system-bridge-source.sh": (rb"^source_pin=\d+\.\d+\.\d+@[0-9a-f]{40}$",),
    "build_files/scripts/30-install-packages.sh": (
        rb'^PROTON_PASS_URL="https://proton\.me/download/pass/linux/proton-pass-'
        rb'\d+\.\d+\.\d+-\d+\.x86_64\.rpm"$',
        rb'^MOONSHINE_VERSION="v\d+\.\d+\.\d+"\nMOONSHINE_SHA256="[0-9a-f]{64}"$',
    ),
}


def git(*args):
    return subprocess.check_output(["git", *args])


def only_pin_updated(base, head, path):
    if path not in VERSION_PINS or git("diff", "--summary", base, head, "--", path):
        return False
    versions = []
    for ref in (base, head):
        content = git("show", f"{ref}:{path}")
        for index, pattern in enumerate(VERSION_PINS[path]):
            content, count = re.subn(pattern, b"<version-pin-%d>" % index, content, flags=re.MULTILINE)
            if count != 1:
                return False
        versions.append(content)
    return versions[0] == versions[1]


def check(base, head, body):
    base = git("merge-base", base, head).decode().strip()
    paths = os.fsdecode(git("diff", "--name-only", "--no-renames", "-z", base, head)).split("\0")
    if DIAGRAM in paths:
        if git("ls-tree", "--name-only", head, "--", DIAGRAM):
            return 0, "The CleavOS diagram was updated."
        return 1, f"Keep the CleavOS diagram at {DIAGRAM}."

    image_changes = [path for path in paths if path in IMAGE_FILES or path.startswith(("build_files/", "system_files/"))]
    if all(only_pin_updated(base, head, path) for path in image_changes):
        return 0, "No image changes outside the known version pins."
    if any(line.strip().casefold() == REVIEWED.casefold() for line in body.splitlines()):
        return 0, "The PR confirms that the CleavOS diagram is still accurate."
    return 1, f"Update {DIAGRAM}, or check the diagram review box in the PR description if nothing shown changed."


if __name__ == "__main__":
    event_path = Path(os.environ["GITHUB_EVENT_PATH"])
    pr = json.loads(event_path.read_text(encoding="utf-8"))["pull_request"]
    status, message = check(pr["base"]["sha"], pr["head"]["sha"], pr.get("body") or "")
    print(message)
    raise SystemExit(status)
