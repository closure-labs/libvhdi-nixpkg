# SPDX-License-Identifier: Apache-2.0
{
  description = "libvhdi library and tools for VHD and VHDX disk images";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs =
    { self, nixpkgs }:
    let
      forAllSystems = nixpkgs.lib.genAttrs [ "x86_64-linux" ];
    in
    {
      packages = forAllSystems (
        system:
        let
          libvhdi = nixpkgs.legacyPackages.${system}.callPackage ./default.nix { };
        in
        {
          inherit libvhdi;
          default = libvhdi;
          libvhdi-fuse3 = libvhdi;
          libvhdi-test = libvhdi;
        }
      );

      checks = forAllSystems (
        system:
        let
          inherit (self.packages.${system}) libvhdi;
        in
        {
          inherit (self.packages.${system}) libvhdi-fuse3;
          inherit (libvhdi.tests) fixed-vhd;
        }
        # libyal/libvhdi#24 is reproduced on the original pin. Require the
        # regression test for each subsequent release, even for manual updates.
        // nixpkgs.lib.optionalAttrs (libvhdi.version != "20260901") {
          inherit (libvhdi.tests) vhdx-boundary;
        }
      );

      devShells = forAllSystems (system: {
        default = nixpkgs.legacyPackages.${system}.mkShell {
          packages = with nixpkgs.legacyPackages.${system}; [
            curl
            jq
            nixfmt
            shellcheck
          ];
        };
      });
    };
}
