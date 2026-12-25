<!-- SPDX-License-Identifier: Apache-2.0 -->
# Nixpkgs compatibility

Maintain the derivation, source hash and fixed VHD tests in this standalone
repository. Run the [development checks](development.md) here. The
[XO package](https://github.com/closure-labs/xo-nixpkg) pins a reviewed
archive and supplies its own Nixpkgs revision through the shared input.
Validate the package with that revision when updating the XO pin.

## Future submission

Submission to Nixpkgs is deferred. Neither package depends on that submission.
If maintainers revisit it, include both files from `tests/` alongside the
derivation in `pkgs/by-name/li/libvhdi` and use a registered maintainer entry.
Validate the package and the installed library consumer in a Nixpkgs checkout.

```bash
nix-build -A libvhdi -A libvhdi.tests.fixed-vhd --no-out-link
nixpkgs-review wip
```

Consult the current contribution guidance for the commit, reviewer, and
disclosure requirements.
[Nixpkgs contributing guide](https://github.com/NixOS/nixpkgs/blob/master/CONTRIBUTING.md)
