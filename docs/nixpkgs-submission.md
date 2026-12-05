<!-- SPDX-License-Identifier: Apache-2.0 -->
# Nixpkgs Submission Guide

The standalone expression and the fixed VHD test serve as the basis for a
proposal to `pkgs/by-name/li/libvhdi`. In a Nixpkgs checkout, use a registered
maintainer entry and include both files from `tests/` alongside the derivation.
Validate the package and the installed library consumer against current
Nixpkgs before submission.

```bash
nix-build -A libvhdi -A libvhdi.tests.fixed-vhd --no-out-link
nixpkgs-review wip
```

Consult the current contribution guidance for the commit, reviewer, and
disclosure requirements.
[Nixpkgs contributing guide](https://github.com/NixOS/nixpkgs/blob/master/CONTRIBUTING.md)
