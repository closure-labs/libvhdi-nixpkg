<!-- SPDX-License-Identifier: Apache-2.0 -->
# libvhdi-nixpkg

Standalone Nix packaging for libvhdi, the library and tools for reading VHD and
VHDX disk images. The package supplies `vhdiinfo` for image inspection and
`vhdimount` for read-only access through FUSE 3. This checkout continues the
archived [original repository](https://github.com/declarative-dale/libvhdi-nixpkg).

This repository maintains and tests libvhdi independently. The
[XO package](https://github.com/closure-labs/xo-nixpkg) consumes a pinned
archive of this repository. Submission to Nixpkgs is deferred.

**Fixed VHDX warning for libvhdi 20260901.** Reads at and beyond a sector
bitmap boundary can silently return incorrect data. See the
[regression test and release gate](docs/development.md#fixed-vhdx-regression-and-release-proposals)
before relying on fixed VHDX restores.

## Build and use

```bash
nix build 'path:.#libvhdi'
./result/bin/vhdiinfo my-disk.vhd
```

Use `path:` with this checkout so Nix can evaluate its files directly. The
Closure Labs repository uses SHA-256 Git, which some Nix Git fetchers cannot read.

To build from GitHub or use this repository as a flake input, use `tarball+`
with an archive URL pinned to the full commit ID.

```bash
nix build 'tarball+https://github.com/closure-labs/libvhdi-nixpkg/archive/6f5f89b610309139ce1a2cfec5ce83cbbe2d5045e3ca8f351e712be4dab417cd.tar.gz#libvhdi'
```

The flake provides `libvhdi` and `default` on `x86_64-linux`. The
`libvhdi-fuse3` and `libvhdi-test` aliases select the same package. The
standalone package uses FUSE 3 and omits the optional Python bindings.

## Develop

```bash
nix flake check --no-write-lock-file -L path:.
nix develop --no-write-lock-file path:. -c ./update.sh
```

The checks include the upstream suite, a FUSE 3 linkage check, and a test that
reads a generated VHD image through the command-line tool and the installed C
library. Updates verify the official release archive and write its pinned hash
to `default.nix` for review.

- [Development guide](docs/development.md)
- [Nixpkgs compatibility and future submission](docs/nixpkgs-submission.md)

The packaging is licensed under [Apache 2.0](LICENSE). The upstream library is
LGPL-3.0-or-later.
