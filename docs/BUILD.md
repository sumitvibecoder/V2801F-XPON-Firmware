# Building the bridge firmware

## Prerequisites

- Linux or WSL
- `squashfs-tools` (`unsquashfs`, `mksquashfs`)
- Python 3 + Capstone: `pip install capstone`
- Stock image: `firmware/stock/V2801F_V1.9.0-201104.tar` (also published as `.zip` and unpacked `firmware/stock/V2801F_V1.9.0-201104/`)

## One-shot rebuild

```bash
chmod +x scripts/rebuild_bridge_firmware.sh
./scripts/rebuild_bridge_firmware.sh
```

Output:

- `firmware/bridge/V2801F_V1.9.0-201104X-bridge.tar` (flash this)
- Matching published copies: `.zip` + unpacked `firmware/bridge/V2801F_V1.9.0-201104X-bridge/`
- version string inside the image: `V1.9.0-201104X` (must differ from stock so the web UI replaces rootfs)

## Manual steps

```bash
mkdir -p /tmp/fw && tar -xf firmware/stock/V2801F_V1.9.0-201104.tar -C /tmp/fw
cd /tmp/fw
unsquashfs -d squashfs-root rootfs
python3 /path/to/repo/patches/patch_bridge_omci.py \
  --stock-root /tmp/fw/squashfs-root \
  --out-dir /tmp/fw/patched
install -m 755 /tmp/fw/patched/omci_app.bridge squashfs-root/bin/omci_app
install -m 755 /tmp/fw/patched/libomci_mib.bridge.so squashfs-root/lib/libomci_mib.so
printf 'V1.9.0-201104X\n' > fwu_ver
rm -f rootfs
mksquashfs squashfs-root rootfs -b 131072 -comp lzma -always-use-fragments -noappend
md5sum fwu.sh rootfs uImage fwu_ver > md5.txt
tar -cf V2801F_V1.9.0-201104X-bridge.tar fwu.sh rootfs uImage fwu_ver md5.txt
```

## Expected binary MD5 (this release)

See [CHECKSUMS.md](../CHECKSUMS.md).

| File | MD5 |
|------|-----|
| `omci_app.bridge` | `6f493849e6ee182354081c7d707a7111` |
| `libomci_mib.bridge.so` | `a5f2af4819fc08d654e4c04398c05428` |

## What the patcher changes

Documented in [OMCI-BRIDGE.md](OMCI-BRIDGE.md).

Firmware extract/repack conventions follow [Anime4000/RTL960x](https://github.com/Anime4000/RTL960x) (`Modify_Firmware` / V2801F docs). See [CREDITS.md](../CREDITS.md).
