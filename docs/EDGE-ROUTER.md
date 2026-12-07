# EdgeRouter configuration (behind media converter + V2801F SFP)

Lab primary router: **Ubiquiti EdgeRouter X** (EdgeOS). The GPON ONU SFP sits in a **media converter**; copper Ethernet from the converter plugs into `eth0`.

Same design applies to other EdgeOS models — rename interfaces as needed.

## Hardware reminder

```
GPON fiber → V2801F SFP → media converter (SFP→RJ45) → EdgeRouter eth0
```

Details: [HARDWARE.md](HARDWARE.md).  
pfSense twin: [PFSENSE.md](PFSENSE.md).

## Interfaces

| Interface | Role | Example address |
|-----------|------|-----------------|
| `eth0` | Untagged to media converter / SFP mgmt | `192.168.101.2/24` |
| `eth0 vif 100` | Internet | `X.X.X.X/24`, GW `X.X.X.1` |
| `eth0 vif 660` | Voice / IMS | `10.Y.Y.Y/25` |
| `switch0` | LAN | `192.168.1.1/24` |

Full copy-paste snippets (placeholders): `config/examples/edgerouter.example.md`.

## NAT

| Rule | Purpose |
|------|---------|
| Masquerade out `eth0.100` | LAN / router internet |
| Masquerade out `eth0`, dest `192.168.101.0/24`, source LAN | Laptop access to SFP UI/telnet |

Attach WAN firewall (if any) to **`eth0.100`**, not to untagged `eth0`, so stick management is not treated as WAN.

## DNS

- DHCP hands out `192.168.1.1`
- `service dns forwarding` + `system name-server` → `1.1.1.1` and `8.8.8.8`
- A single dead ISP resolver causes **browser DNS errors** while `ping 1.1.1.1` still works ([TROUBLESHOOTING.md](TROUBLESHOOTING.md) §6)

## Voice routing

If SIP proxies sit outside the voice subnet:

```
set protocols static route 10.Z.Z.0/24 next-hop 10.Y.Y.1 distance 1
```

## Testing voice

1. `ip neigh` for the voice gateway → **REACHABLE** (ICMP may be filtered).
2. SIP OPTIONS / REGISTER to the outbound proxy from the voice address.
3. Do not treat `ping` to the SIP proxy as proof of failure by itself.

## LAN access to the stick

Windows PCs with Wi‑Fi + Ethernet may send `192.168.101.1` out Wi‑Fi. Fix with:

- DHCP option 121/249 for `192.168.101.0/24 via 192.168.1.1`, or
- A persistent host route on the PC Ethernet adapter

## Commit helper (vyatta)

Use a `vbash` script as `sg vyattacfg` / `source /opt/vyatta/etc/functions/script-template` — bare `vyatta-cfg-cmd-wrapper` without a session often fails to commit.
