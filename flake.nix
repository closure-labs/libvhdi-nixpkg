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

      checks = forAllSystems (system: {
        inherit (self.packages.${system}) libvhdi-fuse3;
        fixed-vhd = self.packages.${system}.libvhdi.tests.fixed-vhd;
      });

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
