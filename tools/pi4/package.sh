#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Packs a build of tools/pi4/build.sh for a release: tools/pi4/package.sh BUILD_DIR VERSION OUT_DIR
set -eu
src=$(cd "$(dirname "$0")/../.." && pwd)
d=dsperate-pi4-$2-linux-aarch64
rm -rf "$3/$d"; mkdir -p "$3/$d"
cp "$1/src/frontend/sdl/dsperate" "$src/tools/pi4/dsperate-kms.sh" "$src/tools/pi4/dsperate.ini" "$src/LICENSE" "$src/README.md" "$src/README.pt-BR.md" "$3/$d/"
cp "$src/src/core/bios/LICENSE.freebios" "$3/$d/"
aarch64-linux-gnu-strip "$3/$d/dsperate"
tar -C "$3" --owner=0 --group=0 -czf "$3/$d.tar.gz" "$d"
(cd "$3" && sha256sum "$d.tar.gz")
