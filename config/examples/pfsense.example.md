# pfSense example (placeholders) — media converter + V2801F SFP

Copper from the **media converter** lands on one NIC (here named `igb0`; use your device name).

## Interface summary

| Interface | Member | Tag | IPv4 | Gateway |
|-----------|--------|-----|------|---------|
| WAN | `igb0` VLAN 100 | 100 | `X.X.X.X/24` | `X.X.X.1` |
| OPT_SFP | `igb0` parent | untagged | `192.168.101.2/24` | none |
| OPT_VOICE | `igb0` VLAN 660 | 660 | `10.Y.Y.Y/25` | none (static route uses `10.Y.Y.1`) |
| LAN | `igb1` (example) | untagged | `192.168.1.1/24` | LAN clients use this |

## GUI checklist

1. **VLANs** on `igb0`: tags `100`, `660`.
2. **Assignments**: WAN=vlan100, OPT_SFP=igb0, OPT_VOICE=vlan660, LAN=igb1.
3. **WAN**: static `X.X.X.X/24`, gateway `X.X.X.1`, DNS `1.1.1.1` / `8.8.8.8` under System → General.
4. **OPT_SFP**: static `192.168.101.2/24`.
5. **OPT_VOICE**: static `10.Y.Y.Y/25`, MTU 1500; add gateway `VOICESGW` = `10.Y.Y.1` (disable ICMP monitor if ISP blocks ping).
6. **Static route**: `10.Z.Z.0/24` → `VOICESGW` (SIP proxy prefix if required).
7. **DNS Resolver** on LAN; DHCP DNS = `192.168.1.1`.
8. **Outbound NAT** (Hybrid/Manual): LAN net → dest `192.168.101.0/24` out OPT_SFP, translate to OPT_SFP address.
9. **Firewall**
   - LAN → WAN: allow
   - LAN → OPT_SFP: allow (SFP UI/telnet)
   - OPT_VOICE → SIP nets: allow
   - WAN inbound: default deny

## Optional DHCP classless route (stick mgmt)

Under LAN DHCP **Additional Options** (format depends on pfSense version), publish Microsoft/RFC3442 classless static routes so Windows sends `192.168.101.0/24` via `192.168.1.1` even when Wi‑Fi is present. Equivalent EdgeOS option string is in `edgerouter.example.md`.

## Quick verify (Diagnostics → Command Prompt)

```
ping -S X.X.X.X X.X.X.1
ping -S 10.Y.Y.Y 10.Y.Y.1
# ARP is the real voice L2 check:
# Status → ARP Table → look for 10.Y.Y.1 on OPT_VOICE
```

Replace `X.*` / `10.Y.*` / `10.Z.*` before use. Never commit live public IPs or SIP passwords.
