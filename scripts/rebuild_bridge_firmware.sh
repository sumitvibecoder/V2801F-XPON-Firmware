#!/usr/bin/env bash
# Rebuild V2801F_V1.9.0-201104X-bridge.tar from the stock 201104 image.
# Run under Linux/WSL with squashfs-tools installed.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
STOCK_TAR="${ROOT}/firmware/stock/V2801F_V1.9.0-201104.tar"
WORKDIR="${TMPDIR:-/tmp}/v2801f-bridge-build"
OUT_TAR="${ROOT}/firmware/bridge/V2801F_V1.9.0-201104X-bridge.tar"

if [[ ! -f "$STOCK_TAR" ]]; then
  echo "missing stock tar: $STOCK_TAR" >&2
  exit 1
fi

rm -rf "$WORKDIR"
mkdir -p "$WORKDIR"
tar -xf "$STOCK_TAR" -C "$WORKDIR"
cd "$WORKDIR"

# Stock layout: fwu.sh, rootfs, uImage, fwu_ver, md5.txt
unsquashfs -d squashfs-root rootfs
python3 "${ROOT}/patches/patch_bridge_omci.py" \
  --stock-root "$WORKDIR/squashfs-root" \
  --out-dir "$WORKDIR/patched"

install -m 755 "$WORKDIR/patched/omci_app.bridge" "$WORKDIR/squashfs-root/bin/omci_app"
install -m 755 "$WORKDIR/patched/libomci_mib.bridge.so" "$WORKDIR/squashfs-root/lib/libomci_mib.so"

# Bump version so the web UI will replace rootfs when the string differs.
printf 'V1.9.0-201104X\n' > fwu_ver

rm -f rootfs
mksquashfs squashfs-root rootfs -b 131072 -comp lzma -always-use-fragments -noappend

# Refresh md5.txt entries for rootfs + fwu_ver (keep fwu.sh / uImage hashes).
{
  md5sum fwu.sh
  md5sum rootfs
  md5sum uImage
  md5sum fwu_ver
} > md5.txt

tar -cf "$OUT_TAR" fwu.sh rootfs uImage fwu_ver md5.txt
echo "Wrote $OUT_TAR"
md5sum "$OUT_TAR"
