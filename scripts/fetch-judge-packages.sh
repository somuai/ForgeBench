#!/bin/sh
# Download the published Track 1 packages, without extracting or executing them.
set -eu
root=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
manifest="$root/docs/competition/click-track1-SHA256SUMS"
base=https://github.com/somuai/ForgeBench/releases/download/click-track1-2026-12-05-v2
out=${1:-judge-packages}
if ! command -v curl >/dev/null 2>&1; then
  printf '%s\n' 'Install curl before downloading the release.' >&2
  exit 1
fi
if command -v sha256sum >/dev/null 2>&1; then
  verify() { sha256sum -c SHA256SUMS; }
elif command -v shasum >/dev/null 2>&1; then
  verify() { shasum -a 256 -c SHA256SUMS; }
else
  printf '%s\n' 'Install sha256sum or shasum before verifying downloads.' >&2
  exit 1
fi
mkdir -- "$out"
cd -- "$out"
cp "$manifest" SHA256SUMS
while read -r hash filename; do
  case "$filename" in
    AUDIT.json|click__F-*.tar.gz) ;;
    *) printf 'Unexpected release entry: %s\n' "$filename" >&2; exit 1 ;;
  esac
  curl -qfsSL --connect-timeout 10 --max-time 45 --retry 3 "$base/$filename" -o "$filename.part"
  mv -- "$filename.part" "$filename"
done < SHA256SUMS
verify
printf 'Verified release files in %s\n' "$PWD"
