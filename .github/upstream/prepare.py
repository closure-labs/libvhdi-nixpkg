#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Validate the official libvhdi release archive before proposing a new pin."""
import argparse
import base64
from datetime import datetime
from pathlib import Path
import re
import subprocess


def pin(source):
    versions = re.findall(r'^  version = "(\d{8})";$', source, re.M)
    hashes = re.findall(r'^    hash = "sha256-([a-zA-Z0-9+/]{43}=)";$', source, re.M)
    if len(versions) != 1 or len(hashes) != 1:
        raise ValueError("Expected exactly one date and one SHA-256")
    datetime.strptime(versions[0], "%Y%m%d")
    if len(base64.b64decode(hashes[0], validate=True)) != 32:
        raise ValueError("Invalid source hash")
    return versions[0], hashes[0]


def validate(old, new):
    version, digest = pin(old)
    candidate, updated = pin(new)
    if candidate <= version or updated == digest:
        raise ValueError("Expected a newer release and a different archive")
    if old.replace(f'version = "{version}"', f'version = "{candidate}"').replace(
        f'sha256-{digest}', f'sha256-{updated}'
    ) != new:
        raise ValueError("Unexpected edits outside the release pin")
    return candidate


def prepare():
    package = Path("default.nix")
    original = package.read_text()
    pin(original)
    try:
        subprocess.run(["nix", "develop", "--no-write-lock-file", "path:.", "-c",
                        "bash", "./update.sh"], check=True)
        updated = package.read_text()
        if updated == original:
            print("No newer libvhdi archive available")
            return
        candidate = validate(original, updated)
        subprocess.run(["nix", "flake", "check", "--no-write-lock-file", "-L", "path:."], check=True)
        if package.read_text() != updated:
            raise ValueError("Package changed during validation")
        print(f"Validated libvhdi {candidate}, FUSE 3, fixed VHD and VHDX chunk boundaries")
    except BaseException:
        package.write_text(original)
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("monitor", choices=["libvhdi-release"])
    parser.parse_args()
    prepare()
