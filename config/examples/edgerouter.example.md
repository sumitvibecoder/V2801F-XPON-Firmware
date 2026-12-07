# EdgeOS example snippets (placeholders)

Lab path: **GPON fiber → V2801F SFP → media converter → EdgeRouter `eth0`**.

See also: `docs/HARDWARE.md`, `docs/EDGE-ROUTER.md`, and the pfSense twin `pfsense.example.md`.

```bash
configure

# Untagged management to the SFP (via media converter copper)
set interfaces ethernet eth0 address 192.168.101.2/24
set interfaces ethernet eth0 description "SFP-via-media-converter"

# Internet VLAN
set interfaces ethernet eth0 vif 100 address X.X.X.X/24
set interfaces ethernet eth0 vif 100 description INTERNET
set protocols static route 0.0.0.0/0 next-hop X.X.X.1 distance 1

# Voice VLAN
set interfaces ethernet eth0 vif 660 address 10.Y.Y.Y/25
set interfaces ethernet eth0 vif 660 description VOIP
set interfaces ethernet eth0 vif 660 mtu 1500
# Optional: SIP proxy prefix via voice gateway
set protocols static route 10.Z.Z.0/24 next-hop 10.Y.Y.1 distance 1

# LAN
set interfaces switch switch0 address 192.168.1.1/24

# NAT
set service nat rule 5010 description masquerade-WAN
set service nat rule 5010 outbound-interface eth0.100
set service nat rule 5010 type masquerade

set service nat rule 5011 description SFP-mgmt
set service nat rule 5011 destination address 192.168.101.0/24
set service nat rule 5011 outbound-interface eth0
set service nat rule 5011 source address 192.168.1.0/24
set service nat rule 5011 type masquerade

# DNS forwarding (do not rely on a single dead ISP resolver)
set system name-server 1.1.1.1
set system name-server 8.8.8.8
set service dns forwarding listen-on switch0
set service dns forwarding name-server 1.1.1.1
set service dns forwarding name-server 8.8.8.8
set service dhcp-server shared-network-name LAN subnet 192.168.1.0/24 dns-server 192.168.1.1
set service dhcp-server shared-network-name LAN subnet 192.168.1.0/24 default-router 192.168.1.1

# Optional: push a classless route so Windows prefers Ethernet for the stick
set service dhcp-server global-parameters "option rfc3442-classless-static-routes code 121 = array of integer 8; option ms-classless-static-routes code 249 = array of integer 8;"
set service dhcp-server shared-network-name LAN subnet 192.168.1.0/24 subnet-parameters "option rfc3442-classless-static-routes 24,192,168,101,192,168,1,1,0,192,168,1,1; option ms-classless-static-routes 24,192,168,101,192,168,1,1,0,192,168,1,1;"

commit
save
exit
```

Replace `X.X.X.X`, `10.Y.Y.Y`, and `10.Z.Z.0/24` with your circuit values before use.
