# Checksums (MD5)

Verify after clone / download:

```
6e6bcb30a1c0645f239c34ef62a182cd  firmware/stock/V2801F_V1.9.0-201104.tar
7dcec2754c987324d9937a4d5edf94e2  firmware/stock/V2801F_V1.9.0-201104.zip
caa7b796e72a3b4235d60fabcf0d384c  firmware/bridge/V2801F_V1.9.0-201104X-bridge.tar
4b6be39148b1b218c9ef15fae04f456b  firmware/bridge/V2801F_V1.9.0-201104X-bridge.zip
6f493849e6ee182354081c7d707a7111  patches/omci_app.bridge
a5f2af4819fc08d654e4c04398c05428  patches/libomci_mib.bridge.so
fd136b941d884aeaa418bce2575665f6  tools/VsAuthKeyGen.exe
```

On Linux:

```bash
md5sum -c <<'EOF'
6e6bcb30a1c0645f239c34ef62a182cd  firmware/stock/V2801F_V1.9.0-201104.tar
7dcec2754c987324d9937a4d5edf94e2  firmware/stock/V2801F_V1.9.0-201104.zip
caa7b796e72a3b4235d60fabcf0d384c  firmware/bridge/V2801F_V1.9.0-201104X-bridge.tar
4b6be39148b1b218c9ef15fae04f456b  firmware/bridge/V2801F_V1.9.0-201104X-bridge.zip
6f493849e6ee182354081c7d707a7111  patches/omci_app.bridge
a5f2af4819fc08d654e4c04398c05428  patches/libomci_mib.bridge.so
fd136b941d884aeaa418bce2575665f6  tools/VsAuthKeyGen.exe
EOF
```

## Firmware formats

| Path | Purpose |
|------|---------|
| `*.tar` | Preferred flash package for the stick web UI Upgrade page |
| `*.zip` | Same payload (`fwu.sh`, `rootfs`, `uImage`, `fwu_ver`, `md5.txt`) as zip |
| `V2801F_V1.9.0-201104/` | Unpacked stock tree (inspect / rebuild) |
| `V2801F_V1.9.0-201104X-bridge/` | Unpacked bridge tree (inspect / rebuild) |

Unpacked directories are identical in content to the matching archive; flash with `.tar` unless your UI explicitly accepts `.zip`.
