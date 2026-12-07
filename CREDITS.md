# Credits and sources

This pack builds on prior public research, documentation, and tooling. The OMCI bridge binary patches and Airtel/EdgeRouter notes in this repository are additional work on top of that foundation.

## Primary projects

### [Anime4000/RTL960x](https://github.com/Anime4000/RTL960x)

Essential reference for Realtek RTL960x / V-SOL V2801F sticks:

- Stock firmware layout, `unsquashfs` / `mksquashfs` rebuild flow
- `flash get` / `flash set` MIB documentation
- VEIP / `OMCI_VEIP_SLOT_ID` / `OMCI_CUSTOM_ME` notes
- `VS_AUTH_KEY` behaviour, keygen usage, and sample MAC↔key tables
- Factory-reset / fiber_mode recovery tips
- Community firmware packaging conventions (`fwu.sh`, `fwu_ver`, `md5.txt`)

Docs that informed this pack include (non-exhaustive): `Docs/V2801F.md`, `Docs/VEIP.md`, `Docs/VS_AUTH_KEY.md`, `Docs/FLASH_GETSET_INFO.md`, `Docs/Setup_Stick.md`, `Docs/Modify_Firmware.md`, `Docs/DIAG.md`, `Docs/OMCI_CLI.md`.

### [hack-gpon.org](https://hack-gpon.org/)

Community knowledge base for GPON / XGS-PON ONU sticks and ISP bypass setups:

- Stick vs ONT architecture, bridge / VEIP concepts
- OMCI class orientation (VEIP, Mac bridge, GEM, VLAN filters)
- Operational patterns for putting a third-party router behind an SFP ONU
- Cross-links to stick firmware communities and troubleshooting culture

Use the site as background reading for *why* bridge mode and VLAN transparency matter; this repo’s Nokia/Airtel-specific VEIP entity collision fix is local work guided by live OMCI captures.

## Tooling

| Tool | Use in this pack |
|------|------------------|
| [Capstone](https://www.capstone-engine.org/) | MIPS disassembly while authoring / verifying OMCI caves |
| `squashfs-tools` (`unsquashfs` / `mksquashfs`) | Rootfs extract and repack (lzma, 128 KiB blocks) |
| `VsAuthKeyGen.exe` | V2801F `VS_AUTH_KEY` generation (community RTL960x tooling; copy under `tools/`) |
| BusyBox / Realtek `diag` | Switch VLAN table, GEM/T-CONT inspection on the stick |
| Ubiquiti EdgeOS | Lab router configuration documented alongside pfSense |

## Vendor / stock software

| Source | Role |
|--------|------|
| V-SOL / Realtek V2801F image `V1.9.0-201104` | Stock base under `firmware/stock/` |
| Boa web UI / OMCI stack inside that image | Runtime being patched (`omci_app`, `libomci_mib.so`) |

Stock binaries remain subject to vendor terms — see [NOTICE.md](NOTICE.md) and [LICENSE](LICENSE).

## ISP / OLT context (observational)

Live OMCI sequences against a **Nokia**-family OLT used by the lab ISP informed:

- VEIP entity `0x0001` requirement
- MacBriPort UNI vs 802.1p mapper entity collision
- VLAN 100 (internet) + VLAN 660 (voice) dual GEM path
- Why `OMCI_FAKE_OK=1` reboot-loops on this template

No ISP proprietary documents are redistributed here. Addressing and credentials are redacted.

## Individuals / community mentions

The RTL960x project itself credits additional contributors in its own README and issues (for example VEIP slot discussion cited from community comments such as [@rajkosto](https://github.com/Anime4000/RTL960x/issues/107#issuecomment-1352368166) in upstream docs). Please treat those upstream credits as authoritative for their tree.

## How to cite this pack

If you reuse the bridge patch or docs:

1. Link **this repository**
2. Credit **[Anime4000/RTL960x](https://github.com/Anime4000/RTL960x)**
3. Credit **[hack-gpon.org](https://hack-gpon.org/)** for stick/OMCI background
4. Do **not** publish subscriber serials, MACs, public IPs, or SIP passwords

## Disclaimer

Named projects and vendors are **not affiliated** with this pack and do not endorse it. Firmware modification can void warranties and may conflict with local law or ISP terms — use only on hardware you own and are allowed to modify.
