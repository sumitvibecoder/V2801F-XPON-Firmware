# Hardware path (media converter + GPON ONU SFP)

This project was brought up with a **GPON ONU SFP module** seated in a **media converter**, then copper Ethernet into a router. The ISP ONT/router (for example Genexis Titanium) is bypassed; the stick terminates PON and the router owns internet + voice.

## Physical topology used

```
                    ┌──────────────────────┐
  GPON fiber ──────►│ V2801F XPON ONU SFP  │
                    │ (inside media        │
                    │  converter cage)     │
                    └──────────┬───────────┘
                               │ 1000BASE-T (copper)
                               ▼
                    ┌──────────────────────┐
                    │ Media converter      │
                    │ SFP slot → RJ45      │
                    └──────────┬───────────┘
                               │ Ethernet
                               ▼
              ┌────────────────────────────────────┐
              │ Router WAN / eth0                  │
              │  • EdgeRouter X  (primary lab)     │
              │  • or pfSense    (same VLAN idea)  │
              └────────────────────────────────────┘
                               │
                               ▼
                         LAN PCs / phones
```

## Why a media converter

- Many EdgeRouter / pfSense appliances have **no SFP cage**.
- The V2801F presents a normal Ethernet MAC toward the router.
- Untagged frames = stick management (`192.168.101.0/24`).
- Tagged **VLAN 100** / **VLAN 660** pass through when the stick is in transparent bridge mode.

Any decent **1G SFP → RJ45** media converter that powers the SFP correctly works. Use a supply that meets the module’s power draw (XPON sticks are thirstier than simple DAC optics).

## Logical links on the copper side

| Traffic | Tagging | Typical router interface |
|---------|---------|--------------------------|
| Stick web / telnet | Untagged | `eth0` / WAN parent / `opt` |
| Internet | 802.1Q **100** | `eth0.100` / VLAN 100 WAN |
| Voice / IMS | 802.1Q **660** | `eth0.660` / VLAN 660 OPT |
| Home LAN | Untagged on LAN switch | `switch0` / `lan` |

## Notes

- Do **not** put the stick’s management subnet on the public internet.
- The media converter is L1/L2 only; it does not terminate VLANs. VLAN filtering happens on the stick switch + the router.
- After some stick reboots, re-check stick `vlan get vlan-table vid 100|660` (see [FLASH.md](FLASH.md)).

## Router configuration

- EdgeRouter: [EDGE-ROUTER.md](EDGE-ROUTER.md) and `config/examples/edgerouter.example.md`
- pfSense: [PFSENSE.md](PFSENSE.md) and `config/examples/pfsense.example.md`
