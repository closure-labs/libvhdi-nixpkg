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

## Build and test settings

The release archive contains the libyal support libraries. The upstream
`--with-lib…=no` options select these copies and skip checks for system
installations. When updating, compare the library list with `configure --help`
and check that the configure summary still reports `local` for each library,
`libfuse3` for FUSE, and enabled threading and wide-character support.

Autotest runs up to four tests at a time, within the Nix core allocation.
After a successful flake check, repeat the build with a single worker to
check that parallel execution produces the same output.

```bash
nix build --no-write-lock-file --no-link --rebuild --cores 1 -L 'path:.#libvhdi'
```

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

## Fixed VHDX regression and release proposals

[libyal/libvhdi#24](https://github.com/libyal/libvhdi/issues/24) reports
incorrect fixed VHDX reads at a sector bitmap boundary.
[PR #25](https://github.com/libyal/libvhdi/pull/25) proposes a fix.
Reproduce it independently of any pull request state with

```bash
nix build --no-link --no-write-lock-file -L 'path:.#packages.x86_64-linux.libvhdi.tests.vhdx-boundary'
```

The fixture creates sparse fixed and dynamic VHDX disks with 512-byte and
4096-byte logical sectors. The installed C library must identify each disk
and read distinct markers immediately before the 4 or 32 GiB boundary, at
the boundary and in the next payload block. On 20260901 both fixed cases
return zero at the boundary. Only this known-bad pin omits the check from
`nix flake check`. Every new release must pass all four cases.

The Closure Labs upstream workflow runs the same updater on every release
candidate and checks the resulting flake. To run it locally from a clean
checkout with Nix and Python 3 installed, use

```bash
python3 tests/test_upstream.py
python3 .github/upstream/prepare.py libvhdi-release
git diff -- default.nix
```

The worker restores the pin on failure. It leaves only a verified version
and archive hash for the organization workflow to propose in a draft.
Keep the existing scheduled update check during the comparison period.
Review and merge remain separate from publication. XO can consume the
new archive after the release pin lands on this repository's main branch.
