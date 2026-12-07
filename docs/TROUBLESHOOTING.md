# Troubleshooting guide (V2801F + media converter + EdgeRouter / pfSense + Airtel/Nokia OLT)

This guide covers failures seen while bringing up a V-SOL **V2801F** XPON SFP seated in a **media converter**, copper into an **EdgeRouter** or **pfSense**, in bridge mode with dual tagged VLANs (internet **100**, voice **660**).

Physical path: [HARDWARE.md](HARDWARE.md). Router docs: [EDGE-ROUTER.md](EDGE-ROUTER.md), [PFSENSE.md](PFSENSE.md).

---

## 1. FAKE_OK reboot loop

> **Different from `VS_AUTH_KEY` reboot loops.** Wrong MAC/HWVER license also reboot-loops; see [VS_AUTH_KEY.md](VS_AUTH_KEY.md) and §1b below.

### Symptoms

- Stick reaches the OLT, then reboots over and over.
- Happens after setting `OMCI_FAKE_OK=1` (often copied from an older “working” dump that also used software string `V1.7AE`).
- Web/telnet may come back briefly between reboots.

### Cause

With FAKE_OK on, the stick lies about missing OMCI objects. On this Nokia template the OLT **Gets** GAL Ethernet profile entity `0x0000`. The faked Get returns the wrong payload size. The OLT then faults and resets the ONU.

A February-era dump that used FAKE_OK often also used a **different** VEIP entity (for example `0x0a01`). Today’s OLT asks for VEIP **`0x0001`**. Copying FAKE_OK / `V1.7AE` from that old file is unsafe.

### Fix

1. Set **`OMCI_FAKE_OK=0`** and keep it off.
2. Keep live software identity (for example **`V1.32AE`**). Do **not** force `V1.7AE` unless a capture for *your* OLT proves it.
3. Use the bridge firmware / OMCI patch in this repo so VEIP `0x0001` and both MacBriPort creates succeed **without** faking.
4. Reboot once and confirm the stick stays up for several minutes (no second reboot).

### Do not

- Leave FAKE_OK=1 “just to make Sets succeed.”
- Hand-create GAL / VEIP with `omcicli` while diagnosing (see §8).

---

## 1b. VS_AUTH_KEY reboot loop (after MAC / HWVER change)

### Symptoms

- Stick reboots forever after changing `ELAN_MAC_ADDR` and/or `HW_HWVER`.
- May happen even with `OMCI_FAKE_OK=0` and good fiber.

### Cause

V2801F requires `VS_AUTH_KEY` to match MAC + HWVER. Mismatch → permanent reboot loop.

### Fix

1. `echo 3 > /proc/fiber_mode` to pause PON reboot behaviour long enough to edit.
2. Run `tools/VsAuthKeyGen.exe <MAC> <HW_HWVER>` (Windows).
3. `flash set VS_AUTH_KEY <32_HEX>` (and matching MAC/HWVER), then reboot.

Defaults / sample keys / full steps: [VS_AUTH_KEY.md](VS_AUTH_KEY.md).

---

## 2. PON Status: ONU state O5, but ONU ID = 0

### Symptoms

Web **PON Status** / `status_pon.asp` shows something like:

| Field | Value |
|-------|--------|
| ONU State | **O5** (Operation) |
| ONU ID | **0** |
| LOID Status | Initial Status |

`diag` agrees the MAC layer is up:

```
RTK.0> gpon get onu-state
ONU state: Operation State(O5)
```

Internet may already work on VLAN 100.

### What this means

- **O5 = good.** The stick is ranged and operational on the PON.
- **ONU ID 0 on this UI is usually a display / LOID-auth gap**, not “you are offline.”
- Many Nokia / SN-auth deployments never complete a **LOID** login. The Boa page still prints ONU ID `0` and LOID **Initial Status** even while OMCI traffic and GEM ports are live.

### How to verify the line is actually up

Ignore ONU ID alone. Check:

```
gpon get onu-state              # expect O5
gpon show us-flow               # expect internet + voice GEM ports
gpon show ds-flow
```

Then from the EdgeRouter:

```
ping -I eth0.100 <internet-gateway>
```

If O5 + GEM flows + VLAN 100 ping work, the “ONU ID 0” line on the web UI is **not** the outage.

### When ONU ID 0 *is* a problem

- ONU state stuck in O1–O4, or flapping.
- No us-flow / ds-flow GEM entries after several minutes.
- Continuous reboot loop (§1).

Then fix OMCI / identity / fiber — not the LOID label.

### LOID fields on this stick

Example dump shape (secrets redacted in repo examples):

- `LOID=user`
- `LOID_PASSWD=` empty

Airtel on this path authenticated by **GPON serial / PLOAM**, not LOID password. Filling a random LOID rarely changes ONU ID in the UI and is not required for the bridge pack.

---

## 3. LOID Status stuck on “Initial Status”

### Symptoms

PON Status page:

- **LOID Status:** `Initial Status`
- Never shows `Successful Authentication`

English strings in the image also include `LOID Error` / `Duplicate LOID` — those appear only if LOID auth is attempted and fails.

### Cause

LOID Status is updated by the **LOID authentication state machine**. If the OLT never runs LOID auth (serial-only / PLOAM path), the UI stays at **Initial Status** forever even in O5.

### Fix / expectation

- Treat **Initial Status + O5 + working GEM/VLAN** as **normal** for this ISP template.
- Do not chase LOID Status to “Successful Authentication” unless your ISP explicitly requires LOID.
- If the ISP *does* require LOID, set the ISP-provided LOID/password, reboot, and recheck. Wrong LOID yields `LOID Error` / `Duplicate LOID`, not a healthy O5 data path.

---

## 4. Internet works (VLAN 100), voice does not (VLAN 660)

### Symptoms

- `ping` to internet gateway on `eth0.100` succeeds.
- `ping` to voice gateway on `eth0.660` fails.
- SIP phones cannot register.

### Checks (in order)

**A. OMCI accepted both VLANs**

In the OMCI log you want Create/Set Result `0x0` for:

- MacBriPort voice mapper (PortNum `0x82`, TPType `0x03`)
- VlanTagFilter VID **660** (`0x0294`)
- ExtVlan rules that mention VLAN 660
- GEM / T-CONT for the voice alloc-id

If the internet mapper CreateRsp was `0x7` (exists), you are on **stock** OMCI or an incomplete patch — flash/use the bridge build (§1 / [OMCI-BRIDGE.md](OMCI-BRIDGE.md)).

**B. Switch VLAN table on the stick**

VID 100/660 entries do **not** always survive reboot:

```
diag
vlan get vlan-table vid 100
vlan get vlan-table vid 660
```

If missing:

```
vlan create vlan-table vid 100
vlan set vlan-table vid 100 member 0,2-3
vlan set vlan-table vid 100 tag-member 0,2
vlan create vlan-table vid 660
vlan set vlan-table vid 660 member 0,2-3
vlan set vlan-table vid 660 tag-member 0,2
```

Ports: `0` = SFP ethernet (router), `2` = PON, `3` = CPU.

**C. Classifier / GEM mapping**

```
classf get entry valid
gpon show us-flow
```

Expect upstream rules that assign VLAN **100** and **660** to different stream IDs, matching the two ETH GEM ports.

**D. EdgeRouter addressing / routes**

- `eth0.660` has the ISP voice address / mask.
- SIP proxy prefixes (if outside the voice subnet) have a static route via the voice gateway.
- NAT masquerade for general LAN traffic must **not** steal voice sourced from `eth0.660` incorrectly.

**E. ICMP vs real voice**

Many voice gateways **disable ping**. Failure modes:

| Test | Healthy voice path |
|------|--------------------|
| `ping` voice GW | May fail even when OK |
| `ip neigh` voice GW | Becomes **REACHABLE** (MAC learned) |
| SIP OPTIONS / REGISTER to outbound proxy | `200` / `401` (any SIP reply) |

If ARP stays **INCOMPLETE/FAILED**, L2 toward the voice GW is broken (SFP VLAN/classifier/OMCI) — not “ping disabled.”

**F. Capture on the router WAN**

```
sudo tcpdump -ni eth0 -e vlan 660
```

You should see tagged VLAN 660 ARP/UDP leaving toward the stick. No tags ⇒ router/SFP switch path. Tags out, no reply ⇒ OLT/ISP or GEM mapping.

---

## 5. Laptop cannot open `192.168.101.1` (SFP UI)

### Symptoms

- EdgeRouter can ping `192.168.101.1`.
- Laptop on LAN cannot, or traceroute goes out Wi‑Fi.

### Causes

1. Missing NAT masquerade: LAN `192.168.1.0/24` → dest `192.168.101.0/24` out `eth0`.
2. Windows dual-homed: Wi‑Fi metric wins; `192.168.101.0/24` is not on Wi‑Fi.
3. Ethernet default route stuck in **Probe** while Wi‑Fi is **Alive**.

### Fix

- Add EdgeOS NAT rule 5011 (see [EDGE-ROUTER.md](EDGE-ROUTER.md) / examples).
- DHCP classless static route for `192.168.101.0/24 via 192.168.1.1`, or a persistent Windows route on Ethernet.
- Prefer Ethernet for this work; or disable Wi‑Fi while configuring the stick.
- UI URL is HTTP: `http://192.168.101.1/admin/login.asp`.

---

## 6. Browser DNS error, but `ping 1.1.1.1` works

### Symptoms

- IP connectivity OK.
- Websites fail with DNS errors.
- `nslookup example.com 192.168.1.1` times out.
- `nslookup example.com 1.1.1.1` works.

### Cause

EdgeRouter DNS forwarding pointed only at a **dead ISP resolver**. DHCP still hands out `192.168.1.1` to PCs.

### Fix

```
set system name-server 1.1.1.1
set system name-server 8.8.8.8
set service dns forwarding name-server 1.1.1.1
set service dns forwarding name-server 8.8.8.8
commit; save
```

On the PC: `ipconfig /flushdns`, then retest.

---

## 7. Telnet dies (empty banner) while ping/HTTP still work

### Symptoms

- `ping 192.168.101.1` OK, web UI OK.
- TCP 23 accepts then closes with empty banner / “All network ports in use.”

### Causes

- Session closed while still at **`RTK.0>`** (`diag`) without a clean leave.
- Tight connect-loops against port 23.

### Fix

1. Authenticated HTTP reboot (`/boaform/admin/formReboot` after login) — unauthenticated reboot POST only returns the login page.
2. Wait until HTTP is back, pause a few seconds, then **one** telnet login in the early window.
3. Do not port-scan 23 in a loop.
4. Avoid `exit` at `RTK.0>` if you still need the shell; finish diag work, then close carefully or reboot when done.

---

## 8. OMCI / `omcicli` queue wedge (SysV key 2048)

### Symptoms

- `omcicli` commands hang or print nothing.
- `/proc/sysvipc/msg` shows queue key **2048** with `qnum > 0` and frozen `rtime`.

### Cause

`omci_app` stopped consuming the CLI queue. Local `mib create` / bad sequences during experiments can trigger this. **MIB Reset from the OLT also wipes local creates**, so creates are not a permanent fix anyway.

### Fix

- Real reboot of the stick (only reliable clear).
- Do not `ipcrm` casually; do not start a second `omci_app` without killing the first by PID (`killall` is missing on BusyBox 1.12 here).
- Prefer the **patched firmware** over runtime `omcicli` creates.

---

## 9. Bridge works this boot, dies after power cycle

### Cause

Bind-mount of `omci_app` / `libomci_mib.so` over `/bin` and `/lib` does not survive reboot (rootfs is squashfs).

### Fix

Flash `firmware/bridge/V2801F_V1.9.0-201104X-bridge.tar` (version string must differ from stock so the UI replaces rootfs). See [FLASH.md](FLASH.md) and [BUILD.md](BUILD.md).

---

## 10. Quick decision tree

```
Stick rebooting in a loop?
  ├─ Changed MAC/HWVER recently → fix VS_AUTH_KEY (§1b / VS_AUTH_KEY.md)
  └─ FAKE_OK=1 or wrong GAL fake → set FAKE_OK=0, use bridge firmware (§1)

Web shows O5, ONU ID 0, LOID Initial?
  ├─ us-flow/ds-flow + VLAN 100 OK → cosmetic / LOID unused (§2–3)
  └─ no GEM / not O5 → OMCI/fiber/identity problem

VLAN 100 OK, VLAN 660 dead?
  └─ OMCI voice port + switch VLAN + ARP/SIP tests (§4)

Cannot open 192.168.101.1 from PC?
  └─ NAT 5011 + Windows route/Wi‑Fi (§5)

Ping IP works, browser DNS fails?
  └─ Router forwarders (§6)
```

---

## Related docs

- [OMCI-BRIDGE.md](OMCI-BRIDGE.md) — why the binary patch exists  
- [CONFIG.md](CONFIG.md) — safe MIB keys  
- [FLASH.md](FLASH.md) — flash and VLAN table  
- [EDGE-ROUTER.md](EDGE-ROUTER.md) — router side  
- [SECURITY.md](../SECURITY.md) — what not to publish  
