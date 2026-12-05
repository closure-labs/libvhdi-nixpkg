#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0

set -euo pipefail
export LC_ALL=C
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

current_version=$(nix eval --raw --no-write-lock-file 'path:.#libvhdi.version')
[[ $current_version =~ ^[0-9]{8}$ ]] || {
  echo 'The packaged libvhdi version must be a YYYYMMDD release tag.' >&2
  exit 1
}

releases=$(curl --fail --silent --show-error --location --retry 3 --max-time 60 \
  'https://api.github.com/repos/libyal/libvhdi/releases?per_page=100')
latest_version=$(jq -er '
  [ .[] | select(.draft == false) | .tag_name as $tag
    | select($tag | test("^[0-9]{8}$"))
    | select(any(.assets[]; .name == "libvhdi-alpha-\($tag).tar.gz"))
    | $tag
  ] | max // error("No libvhdi release with the expected source archive")
' <<<"$releases")

printf 'Current libvhdi version: %s\nLatest libvhdi version: %s\n' "$current_version" "$latest_version"
if [[ $latest_version == "$current_version" ]]; then
  echo 'default.nix is already up to date.'
  exit 0
fi
if [[ $latest_version < $current_version ]]; then
  echo 'Refusing to downgrade the libvhdi source pin.' >&2
  exit 1
fi

tarball="https://github.com/libyal/libvhdi/releases/download/$latest_version/libvhdi-alpha-$latest_version.tar.gz"
prefetch=$(nix store prefetch-file --json --hash-type sha256 "$tarball")
new_hash=$(jq -er '.hash | select(test("^sha256-[A-Za-z0-9+/]{43}=$"))' <<<"$prefetch")

temporary=$(mktemp .default.nix.XXXXXX)
trap 'rm -f -- "$temporary"' EXIT
sed -E \
  -e "s/(^[[:space:]]*version = \")[0-9]{8}(\";)/\1$latest_version\2/" \
  -e "s|(^[[:space:]]*hash = \")sha256-[^\"]*(\";)|\1$new_hash\2|" \
  default.nix >"$temporary"
grep -Fq "version = \"$latest_version\";" "$temporary"
grep -Fq "hash = \"$new_hash\";" "$temporary"
chmod --reference=default.nix "$temporary"
mv -- "$temporary" default.nix
printf 'Updated libvhdi to %s (%s).\n' "$latest_version" "$new_hash"
