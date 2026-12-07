# pfSense configuration (behind media converter + V2801F SFP)

Same logical design as the EdgeRouter lab: one copper handoff from the **media converter**, parent interface carries untagged stick management, VLAN **100** = internet, VLAN **660** = voice.

Replace every `x.x.x.x` / `10.y.y.y` placeholder with your circuit data. Do not publish real public IPs or SIP secrets.

## Interface plan

| pfSense assignment | Role | Address |
|--------------------|------|---------|
| `WAN` parent (e.g. `igb0` / `em0`) | Untagged to SFP / media converter | `192.168.101.2/24` (optional but useful) |
| `WAN` VLAN 100 | Internet | `x.x.x.x/24`, gateway `x.x.x.1` |
| `OPT1` VLAN 660 | Voice / IMS | `10.y.y.y/25`, gateway `10.y.y.1` |
| `LAN` | Home LAN | `192.168.1.1/24` |

> pfSense usually wants the **default gateway on the WAN-type interface**. Put the internet static IP + gateway on VLAN 100 and treat that VLAN as WAN (or use “WAN” as VLAN 100 and a separate OPT for untagged mgmt — see note below).

### Recommended layout (clear roles)

1. Create VLAN 100 and VLAN 660 on the physical NIC facing the media converter.
2. Assign:
   - **WAN** → VLAN 100 (internet static + gateway)
   - **OPT_SFP** → parent NIC untagged (`192.168.101.2/24`) for stick UI/telnet
   - **OPT_VOICE** → VLAN 660 (voice static)
   - **LAN** → switch/LAN NIC

If the parent must be WAN for licensing/UI habits, put internet on WAN as VLAN 100 and add OPT interfaces for untagged mgmt + VLAN 660.

## Steps (GUI)

### 1. VLANs

**Interfaces → Assignments → VLANs**

- Parent: NIC to media converter  
- VLAN tag `100`, description `INTERNET`  
- VLAN tag `660`, description `VOIP`

### 2. Interface assignments

**Interfaces → Assignments**

- Enable WAN (VLAN 100), LAN, OPT_SFP (parent), OPT_VOICE (VLAN 660)

### 3. WAN (VLAN 100)

- IPv4: Static  
- Address: `x.x.x.x/24`  
- Upstream gateway: `x.x.x.1`  
- Block private networks: **off** if you also route RFC1918 voice via another NIC (usually leave default on WAN)  
- MTU: 1500  

### 4. OPT_SFP (untagged parent)

- IPv4: Static `192.168.101.2/24`  
- No gateway  
- Allow management access from LAN via firewall rules (below)

### 5. OPT_VOICE (VLAN 660)

- IPv4: Static `10.y.y.y/25`  
- No default gateway on this interface  
- MTU: 1500  

### 6. Gateway and routes

- Default gateway = internet GW on WAN / VLAN 100  
- **System → Routing → Gateways**: voice GW `10.y.y.1` on OPT_VOICE (monitoring optional; ICMP may fail — disable monitor or use a different probe)  
- **System → Routing → Static Routes**: if SIP proxies are outside the voice subnet, e.g. `10.z.z.0/24` → gateway `10.y.y.1`

### 7. DNS

**System → General Setup**

- DNS servers: `1.1.1.1`, `8.8.8.8` (do not rely on a single dead ISP resolver)  
- Allow DNS server list to be overridden / use DNS Resolver for LAN  

**Services → DNS Resolver**: enable, listen on LAN.

### 8. DHCP (LAN)

**Services → DHCP Server → LAN**

- Gateway: `192.168.1.1`  
- DNS: `192.168.1.1`  
- Optional: DHCP option 121 / Microsoft 249 classless static route for `192.168.101.0/24 via 192.168.1.1` so dual-homed Windows PCs reach the stick

### 9. NAT

Outbound NAT (Automatic is usually enough for LAN → WAN).

Add **manual outbound NAT** (or a 1:1 / outbound mode Hybrid) so LAN hosts can reach the stick:

- Source: LAN net `192.168.1.0/24`  
- Destination: `192.168.101.0/24`  
- Interface: OPT_SFP  
- Translation: Interface address  

Without this, the stick sees LAN IPs as foreign and may not reply.

### 10. Firewall

Minimum:

- **WAN**: default block inbound (internet)  
- **LAN → WAN**: allow  
- **LAN → OPT_SFP**: allow TCP 80/23 (or any) to `192.168.101.1`  
- **LAN → OPT_VOICE**: allow only if softphones sit on LAN and must hit SIP proxies (prefer putting ATA on OPT_VOICE or routing carefully)  
- **OPT_VOICE**: allow out to voice GW / SIP proxies; do not use OPT_VOICE as default route  

Disable **block private networks** on OPT_VOICE if needed so `10.y.y.0/25` works.

## Softphone / ATA

- Bind or force traffic via VLAN 660 address path  
- Outbound proxy = ISP IMS proxy (placeholder in examples)  
- Test ARP to voice GW + SIP OPTIONS/REGISTER — not only ICMP  

## CLI sketch

See `config/examples/pfsense.example.md` for `easyrule` / `ifconfig` style notes and a checklist mirroring EdgeOS.

## Related

- Hardware / media converter: [HARDWARE.md](HARDWARE.md)  
- EdgeRouter twin: [EDGE-ROUTER.md](EDGE-ROUTER.md)  
- Voice testing: [TROUBLESHOOTING.md](TROUBLESHOOTING.md) §4  
