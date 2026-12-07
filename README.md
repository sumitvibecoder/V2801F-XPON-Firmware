# V2801F XPON SFP — bridge firmware (VLAN 100 + VLAN 660)

## Summary

Bridge-mode firmware and docs for the **V2801F** GPON SFP: run it in a media converter into EdgeRouter/pfSense so **VLAN 100** (internet) and **VLAN 660** (voice) pass through. Secrets redacted — **use at your own risk.**

## Description

This repository is a public, redacted pack for running a V-SOL **V2801F** (Realtek RTL9601CI) XPON ONU SFP stick as a **transparent bridge** instead of the ISP home gateway (lab CPE reference: Genexis **Titanium 21 Pro** / Titanium-2122A).

**Hardware path:** GPON fiber → V2801F seated in a **media converter** (SFP → RJ45) → copper WAN on **Ubiquiti EdgeRouter** or **pfSense**. Untagged traffic is stick management (`192.168.101.0/24`). Tagged **VLAN 100** carries internet; tagged **VLAN 660** carries voice/IMS. The router terminates both VLANs and owns the static IPs.

**Why a custom bridge image:** On the Nokia/Airtel-style OLT sequence seen in lab captures, OMCI asks for VEIP entity `0x0001` and then a MacBriPort UNI with the **same** entity id (`0x0001`, TPType `0x0b`), before creating the internet 802.1p mapper again as `0x0001` (TPType `0x03`) and voice as `0x0002`. Stock `omci_app` cannot satisfy both creates, so VLAN 100 and 660 never both join the fiber bridge cleanly. This rebuild:

- Advertises VEIP as `0x0001`
- Stores the VEIP UNI create internally as `0x0003` while still answering CreateRsp `0x0001`
- Lets the OLT finish internet + voice mapper / VLAN filter provisioning
- Pulls the ethernet jack into the VEIP bridge when CircuitPack slot 0 is missing
- Keeps **`OMCI_FAKE_OK=0`** (FAKE_OK=1 caused a GAL-related **reboot loop** on this template)
- Keeps OMCI software identity **`V1.32AE`** unless your live capture says otherwise

**What is included**

- Stock recovery image and working bridge image, each as **`.tar`**, **`.zip`**, and an **unpacked** tree (`fwu.sh`, `rootfs`, `uImage`, `fwu_ver`, `md5.txt`)
- Prebuilt OMCI patches (`omci_app.bridge`, `libomci_mib.bridge.so`) plus a rebuild script
- Redacted ONU config examples and EdgeRouter / pfSense VLAN checklists
- Docs for hardware, flash, OMCI bridge rationale, MIB keys, `VS_AUTH_KEY`, and troubleshooting (O5, ONU ID 0, LOID “Initial”, voice ARP, DNS)

**What is not included**

Live GPON serials, MACs, public WAN IPs, PLOAM/LOID secrets, SIP passwords, or `VS_AUTH_KEY` from a real circuit. Fill those from **your** CPE/stick locally. Prefer flashing the bridge **`.tar`** from the stick web UI; use unpacked trees for inspect/rebuild.

**Disclaimer:** Not affiliated with Airtel, Nokia, V-SOL, Genexis, Ubiquiti, or related projects. Flashing modified firmware can brick hardware or conflict with your service agreement. **Use at your own risk** on equipment you own — see [NOTICE.md](NOTICE.md) and [SECURITY.md](SECURITY.md).

## What this solves

Nokia / Airtel OLTs for this line ask for:

- VEIP entity **`0x0001`**
- Mac bridge UNI port entity **`0x0001`** (TPType `0x0b`)
- Then again Mac bridge internet mapper entity **`0x0001`** (TPType `0x03`)

Stock `omci_app` cannot satisfy both creates. Internet VLAN **100** and voice VLAN **660** never both join the fiber bridge cleanly.

This build:

1. Advertises VEIP as **`0x0001`**
2. Stores the VEIP UNI create as internal entity **`0x0003`**, while still answering CreateRsp **`0x0001`**
3. Lets the OLT create the internet mapper as **`0x0001`** and the voice mapper as **`0x0002`**
4. Forces the ethernet jack into the VEIP bridge when CircuitPack slot 0 is missing
5. Leaves **`OMCI_FAKE_OK=0`** (do **not** turn FAKE_OK on for this OLT template — it causes a reboot loop)

After flash, tagged VLAN **100** (internet) and VLAN **660** (voice) pass through the SFP. The router owns the static IPs.

## Hardware used in this project

```
GPON fiber
    → V2801F XPON ONU SFP module
    → Media converter (SFP cage → copper RJ45)
    → Router WAN Ethernet
           ├─ EdgeRouter X (primary lab config)
           └─ pfSense (same VLAN / NAT design)
                ├─ untagged     stick management (192.168.101.0/24)
                ├─ VLAN 100     internet
                └─ VLAN 660     voice / IMS
```

See [docs/HARDWARE.md](docs/HARDWARE.md).

## Repo layout

```
firmware/stock/     Stock .tar + .zip + unpacked V2801F_V1.9.0-201104/
firmware/bridge/    Bridge .tar + .zip + unpacked V2801F_V1.9.0-201104X-bridge/
patches/            Prebuilt omci_app / libomci_mib.so + patch script
config/examples/    Redacted ONU + EdgeRouter + pfSense examples
docs/               Build, flash, OMCI, hardware, router, VS_AUTH_KEY, troubleshooting
tools/              VsAuthKeyGen.exe (V2801F MAC/HWVER → VS_AUTH_KEY)
scripts/            Rebuild helper (Linux/WSL)
CHECKSUMS.md        MD5 sums for published binaries (.tar / .zip / patches / tools)
```

## Quick start

1. Read [SECURITY.md](SECURITY.md) before flashing anything from your own backups.
2. Seat the SFP in a **media converter**, copper to the router ([docs/HARDWARE.md](docs/HARDWARE.md)).
3. Flash `firmware/bridge/V2801F_V1.9.0-201104X-bridge.tar` from the SFP web UI (Upgrade). Matching `.zip` and an unpacked tree live beside it for inspection/rebuild; prefer `.tar` for flashing.
4. Apply the OMCI / VLAN keys from [docs/CONFIG.md](docs/CONFIG.md) (keep **your** SN / MAC / passwords).
5. Configure the router:
   - EdgeRouter → [docs/EDGE-ROUTER.md](docs/EDGE-ROUTER.md) + `config/examples/edgerouter.example.md`
   - pfSense → [docs/PFSENSE.md](docs/PFSENSE.md) + `config/examples/pfsense.example.md`
6. Verify checksums in [CHECKSUMS.md](CHECKSUMS.md).

## Important warnings

- Keep software identity **`V1.32AE`** (or your live image version). Do **not** rewrite OMCI software strings to `V1.7AE` unless that matches a known-good capture for your OLT.
- Keep **`OMCI_FAKE_OK=0`** — FAKE_OK=1 caused a **reboot loop** on this Nokia/Airtel template (wrong faked GAL Get size).
- **O5 + ONU ID 0 + LOID “Initial Status”** on the web UI is often normal when the ISP uses serial/PLOAM auth, not LOID. Confirm with `gpon show us-flow` and VLAN pings — see [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md).
- Do **not** invent Huawei identity fields.
- Switch VLAN table entries for 100/660 may need to be recreated after some reboots (see [docs/FLASH.md](docs/FLASH.md)).
- Voice gateway ICMP is often filtered; test ARP / SIP, not only `ping`.

## Credits

This work stands on community documentation and tooling, especially:

- [Anime4000/RTL960x](https://github.com/Anime4000/RTL960x) — V2801F / RTL960x flash, firmware rebuild, VEIP, `VS_AUTH_KEY`
- [hack-gpon.org](https://hack-gpon.org/) — GPON stick architecture and OMCI background

Full list (tools, vendors, how to cite): **[CREDITS.md](CREDITS.md)**.

## License / provenance

- Stock firmware is V-SOL / Realtek based (`V2801F_V1.9.0-201104`). Redistribute only if your license allows.
- OMCI binary patches in this repo are provided as-is for interoperability research on **your own** ONU.
- Scope, disclaimer, and **use at your own risk**: [NOTICE.md](NOTICE.md).
- See also [LICENSE](LICENSE) and [SECURITY.md](SECURITY.md).

## Docs

| Doc | Topic |
|-----|--------|
| [docs/HARDWARE.md](docs/HARDWARE.md) | Media converter + SFP physical path |
| [docs/BUILD.md](docs/BUILD.md) | Rebuild the bridge image from stock |
| [docs/FLASH.md](docs/FLASH.md) | Flash + first boot checks |
| [docs/OMCI-BRIDGE.md](docs/OMCI-BRIDGE.md) | Why the patch exists |
| [docs/CONFIG.md](docs/CONFIG.md) | ONU MIB keys (redacted example) |
| [docs/EDGE-ROUTER.md](docs/EDGE-ROUTER.md) | EdgeRouter VLAN / NAT / DNS |
| [docs/PFSENSE.md](docs/PFSENSE.md) | pfSense VLAN / NAT / DNS / firewall |
| [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) | O5 / ONU ID 0 / LOID Initial / FAKE_OK loop / VLAN 660 / DNS / telnet |
| [docs/VS_AUTH_KEY.md](docs/VS_AUTH_KEY.md) | Generate `VS_AUTH_KEY`, defaults / sample keys, reboot-loop recovery |
| [SECURITY.md](SECURITY.md) | What was redacted and what you must keep private |
| [CREDITS.md](CREDITS.md) | Anime4000/RTL960x, hack-gpon.org, tools, and other sources |
