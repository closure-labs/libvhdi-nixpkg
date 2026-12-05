<!-- SPDX-License-Identifier: Apache-2.0 -->
# libvhdi-nixpkg

Standalone Nix packaging for libvhdi, the library and tools for reading VHD and
VHDX disk images. The package supplies `vhdiinfo` for image inspection and
`vhdimount` for read-only access through FUSE 3. This checkout continues the
archived [original repository](https://github.com/declarative-dale/libvhdi-nixpkg).

## Build and use

```bash
nix build .#libvhdi
./result/bin/vhdiinfo my-disk.vhd
```

The flake provides `libvhdi` and `default` on `x86_64-linux`. The
`libvhdi-fuse3` and `libvhdi-test` aliases select the same package. The
standalone package uses FUSE 3 and omits the optional Python bindings.

## Develop

```bash
nix flake check --no-write-lock-file -L
nix develop --no-write-lock-file -c ./update.sh
```

The checks include the upstream suite, a FUSE 3 linkage check, and a test that
reads a generated VHD image through the command-line tool and the installed C
library. Updates verify the official release archive and write its pinned hash
to `default.nix` for review.

- [Development guide](docs/development.md)
- [Nixpkgs submission guide](docs/nixpkgs-submission.md)

The packaging is licensed under [Apache 2.0](LICENSE). The upstream library is
LGPL-3.0-or-later.
