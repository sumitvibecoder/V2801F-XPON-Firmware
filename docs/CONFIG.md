# ONU configuration (bridge + transparent VLAN)

Use your **own** serial, MAC, and passwords. The example XML under `config/examples/` is redacted.

## Keys that matter for this pack

| Key | Value | Notes |
|-----|-------|-------|
| `DEVICE_TYPE` | `0` | Bridge |
| `DIRECT_BRIDGE_MODE` | `1` | Direct bridge |
| `VLAN_CFG_TYPE` | `1` | Transparent |
| `VLAN_MANU_MODE` | `0` | |
| `VLAN_MANU_TAG_VID` | `65535` | Untagged/transparent marker |
| `OMCI_FAKE_OK` | `0` | Keep off |
| `OMCI_OLT_MODE` | `3` | |
| `OMCI_TM_OPT` | `2` | |
| `OMCI_CUSTOM_BDP` | `136` | |
| `OMCI_CUSTOM_ME` | `262144` | Not `262400` for this build |
| `OMCI_VEIP_SLOT_ID` | `255` | Binary forces entity `0x0001` anyway |
| `OMCI_SW_VER*` / `CUSTOM_OMCI_SW_VER*` | `V1.32AE` | Match live image; do not force `V1.7AE` blindly |
| `GPON_ONU_MODEL` | `HGU` | Working model for this OLT |
| `HW_CWMP_PRODUCTCLASS` | `HGU` | |
| `PON_VENDOR_ID` | `GNXS` | Keep vendor family if that is your stick |
| `GPON_SN` | **yours** | Never publish |
| `ELAN_MAC_ADDR` | **yours** | Never publish |
| `HW_HWVER` | e.g. `C40-210` | Changing this requires a new `VS_AUTH_KEY` |
| `VS_AUTH_KEY` | **yours** / generated | See [VS_AUTH_KEY.md](VS_AUTH_KEY.md); mismatch = reboot loop |

## ISP service VLANs (example ISP)

These are **service** tags, not secrets, but addressing is private:

| Service | VLAN | Typical use |
|---------|------|-------------|
| Internet | `100` | Static IP on router `eth0.100` |
| Voice | `660` | Static IP on router `eth0.660`, SIP via IMS |

Replace with the VLANs your ISP documents.

## Management LAN on the stick

Default stick bridge address is commonly `192.168.101.1/24`. Change the password after setup.

## Example files

- `config/examples/gpon-onu-config.example.xml` — full flash dump shape with secrets removed
- `config/examples/airtel-vlans.example.md` — VLAN / SIP **structure** with placeholders
- `config/examples/edgerouter.example.md` — EdgeOS snippets (media converter → `eth0`)
- `config/examples/pfsense.example.md` — pfSense assignments / NAT / firewall checklist
- `config/examples/omci-keys.example.txt` — minimal MIB keys only

Hardware path (SFP in media converter): [HARDWARE.md](HARDWARE.md).
