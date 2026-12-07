# Flashing and first checks

Hardware for this pack: **GPON ONU SFP in a media converter**, copper to EdgeRouter or pfSense — see [HARDWARE.md](HARDWARE.md).

## Flash the bridge image

1. Seat the V2801F in the media converter; connect copper to the router (or temporarily to a PC).
2. Join the stick management network (`192.168.101.0/24` by default).
3. Open the web UI (`http://192.168.101.1/admin/login.asp` on stock Boa).
4. Upgrade with `firmware/bridge/V2801F_V1.9.0-201104X-bridge.tar` (preferred). The same files are also published as `.zip` and as an unpacked folder for inspection/rebuild — only use `.zip` for Upgrade if your UI accepts it.
5. Wait for reboot. Confirm version string shows `V1.9.0-201104X` (or your bumped tag).

Stock recovery image is in `firmware/stock/` as `.tar`, `.zip`, and unpacked `V2801F_V1.9.0-201104/`. Bridge equivalents are under `firmware/bridge/`. Verify MD5s in [CHECKSUMS.md](../CHECKSUMS.md).

## After flash: OMCI keys

Apply / verify the keys in [CONFIG.md](CONFIG.md). Critical:

- `DEVICE_TYPE=0` (bridge)
- `DIRECT_BRIDGE_MODE=1`
- `VLAN_CFG_TYPE=1` (transparent)
- `OMCI_FAKE_OK=0`
- `OMCI_CUSTOM_ME=262144`
- `GPON_ONU_MODEL=HGU` (if that is what your OLT expects)
- Keep **your** `GPON_SN`, MAC, and auth material

Do **not** set FAKE_OK=1 on the Nokia template that asks for VEIP `0x0001` and GAL profile Creates — wrong GAL payload size triggers an OLT reboot loop.

## Switch VLAN membership (may be needed)

Some boots leave VID 100/660 missing from the Realtek VLAN table. From stick telnet after `diag`:

```
vlan create vlan-table vid 100
vlan set vlan-table vid 100 member 0,2-3
vlan set vlan-table vid 100 tag-member 0,2
vlan create vlan-table vid 660
vlan set vlan-table vid 660 member 0,2-3
vlan set vlan-table vid 660 tag-member 0,2
```

Port map on this stick: `0` = SFP ethernet (router), `2` = PON, `3` = CPU.

Do not type `exit` at the `RTK.0>` prompt if you still need the session; closing while in `diag` can wedge telnet until a proper reboot.

## Sanity checks

```
gpon get onu-state          # expect O5
gpon show us-flow           # expect internet + voice GEM ports
gpon show ds-flow
```

On the EdgeRouter:

```
ping -I eth0.100 <internet-gateway>
ip neigh show dev eth0.660  # voice GW should become REACHABLE (ICMP may still fail)
```

## Recovery

If the stick will not boot the bridge image, flash `firmware/stock/V2801F_V1.9.0-201104.tar` from recovery / web UI if still reachable, or use your vendor recovery procedure.
