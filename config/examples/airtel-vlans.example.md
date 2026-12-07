# Example ISP dual-VLAN layout (placeholders only)

> Lab handoff: **fiber → V2801F SFP → media converter → EdgeRouter or pfSense**.
> Replace every `REDACTED` / `x.x.x.x` value with your circuit data.
> Do **not** commit real public IPs, phone numbers, or SIP passwords.

## Internet (VLAN 100)

| Field | Example placeholder |
|-------|---------------------|
| VLAN | `100` |
| 802.1p | `0` |
| Router address | `x.x.x.x/24` |
| Gateway | `x.x.x.x` |
| DNS | prefer public resolvers on the router (`1.1.1.1`, `8.8.8.8`) |
| Mode | Static IP on EdgeRouter `eth0.100` (not PPPoE in this pack) |

## Voice / IMS (VLAN 660)

| Field | Example placeholder |
|-------|---------------------|
| VLAN | `660` |
| 802.1p | `0` |
| MTU | `1500` |
| Router address | `10.x.x.x/25` |
| Gateway | `10.x.x.1` |
| Protocol | SIP |
| Register server | `bh.ims.example.isp` |
| Register port | `5060` |
| Outbound proxy | `10.x.x.x:5060` |
| Secondary proxy | `10.x.x.y:5060` |
| Account | `+REDACTED@bh.ims.example.isp` |
| Password | `REDACTED` |
| Telephone | `+REDACTED` |
| Bearer | Voice |
| Link mode | Connect via IP |

## Stick management

| Field | Typical |
|-------|---------|
| Stick UI | `192.168.101.1` |
| Router side | `192.168.101.2/24` on untagged `eth0` |

## Notes

- Voice gateways often **block ICMP**. Use ARP + SIP tests.
- Both VLANs must be bridged transparently through the SFP; the router terminates them.
