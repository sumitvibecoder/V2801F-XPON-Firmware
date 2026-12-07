# Contributing

## Scope

Improvements that help V2801F / RTL9601CI sticks run in **true bridge mode** with dual tagged VLANs (internet + voice) behind a third-party router.

## Do not contribute

- Live ISP credentials, serial numbers, MACs, public IPs, SIP passwords
- Exploits aimed at third-party networks
- Huawei identity spoof packs unless they are clearly labeled research-only and contain no stolen certs

## Patching rules

1. Base patches on the stock `V2801F_V1.9.0-201104` `omci_app` / `libomci_mib.so` unless you document a new baseline MD5.
2. Prefer PIC-safe branches in shared libraries (`b` / `bne`), not absolute `j`, unless the binary is `ET_EXEC` with a fixed load address.
3. Verify Capstone disassembly of every cave before shipping.
4. Update `CHECKSUMS.md` when binaries change.
5. Keep `OMCI_FAKE_OK=0` as the default recommendation for the Nokia template described in `docs/OMCI-BRIDGE.md`.

## Test checklist

- [ ] Stick reaches O5 without reboot loop
- [ ] VEIP Set `0x0001` Result `0x0`
- [ ] MacBriPort UNI CreateRsp `0x0` and mapper CreateRsp `0x0`
- [ ] VLAN filter 100 and 660 CreateRsp `0x0`
- [ ] Internet gateway ARP/ping on VLAN 100
- [ ] Voice path: ARP to voice GW and/or SIP OPTIONS (ICMP alone is not enough)
