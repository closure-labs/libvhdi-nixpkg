<!-- SPDX-License-Identifier: Apache-2.0 -->
# Development Guide

Run from the checkout root.

```bash
nix develop --no-write-lock-file path:.
nix build 'path:.#libvhdi' --no-write-lock-file
nix flake check --no-write-lock-file -L path:.
```

`nix flake check` builds the FUSE 3 package and runs a fixed VHD test. The package
build also runs upstream tests and verifies `vhdimount` links to FUSE 3.

## Upstream updates

```bash
nix develop --no-write-lock-file path:. -c ./update.sh
nix flake check --no-write-lock-file -L path:.
git diff -- default.nix
```

The updater selects the newest published date-tagged release with the expected
source archive, calculates the flat SHA-256 with Nix, and updates the local
package expression. GitHub Actions performs the same check and validates a
candidate in its own checkout. Package publication is a separate maintainer
action.
