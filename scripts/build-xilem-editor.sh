#!/usr/bin/env sh
# Build a committed snapshot so ongoing desktop edits cannot enter the release.
set -eu
app_checkout=${1:?Usage: scripts/build-xilem-editor.sh /path/to/runebender /path/to/virtua-grotesk}
virtua_checkout=${2:?Usage: scripts/build-xilem-editor.sh /path/to/runebender /path/to/virtua-grotesk}
app_checkout=$(cd "$app_checkout" && pwd)
site_root=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
source_commit=$(git -C "$app_checkout" rev-parse HEAD)
source_snapshot=$(mktemp -d "${TMPDIR:-/tmp}/runebender-browser-release.XXXXXX")
trap 'rm -rf "$source_snapshot"' EXIT HUP INT TERM
printf 'Building committed Runebender revision %s\n' "$source_commit"
git -C "$app_checkout" archive "$source_commit" | tar -x -C "$source_snapshot"
mkdir -p "$app_checkout/web/target" "$app_checkout/web/qa-worker/target"
ln -s "$app_checkout/web/target" "$source_snapshot/web/target"
ln -s "$app_checkout/web/qa-worker/target" "$source_snapshot/web/qa-worker/target"
virtua_commit=$(git -C "$virtua_checkout" rev-parse HEAD)
demo="$source_snapshot/assets/font-sources/variable-fonts/VirtuaGrotesk"
staging="$source_snapshot/virtua"
mkdir "$staging"
git -C "$virtua_checkout" archive "$virtua_commit" sources | tar -x -C "$staging"
demo_new="$demo-new"
mkdir "$demo_new"
cp -R "$staging/sources/"*.ufo "$staging/sources/"*.designspace "$demo/OFL.txt" "$demo_new/"
mv "$demo" "$staging/previous"
mv "$demo_new" "$demo"
printf 'Virtua Grotesk source revision %s\n' "$virtua_commit" > "$demo/README.md"
"$source_snapshot/web/build.sh"
python3 "$site_root/scripts/package-xilem-editor.py" "$source_snapshot" "$site_root" "$source_commit"
