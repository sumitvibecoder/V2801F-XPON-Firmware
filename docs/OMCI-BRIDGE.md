# OMCI bridge patch (why it exists)

## OLT sequence (Nokia / Airtel style observed here)

With FAKE_OK off and model HGU:

1. OLT Gets GAL Ethernet profile `0x0000` → unknown → Creates with `MaxGemPayloadSize=0x0030` (48)
2. OLT Sets VEIP **`0x0001`** — must succeed
3. OLT Creates MacBriServProf `0x0001`
4. OLT Creates MacBriPort **`0x0001`**, PortNum `0x01`, TPType **`0x0b`** (VEIP UNI), TPPointer `0x0001`
5. OLT Creates MacBriPort **`0x0001` again**, PortNum `0x81`, TPType **`0x03`** (802.1p mapper) for internet
6. VLAN tag filter `0x0001` VID **100**
7. MacBriPort `0x0002` PortNum `0x82` mapper for voice + VLAN filter VID **660**
8. GEM CTP/IwTp for internet and voice alloc-ids

## Collision

Step 4 and step 5 both want MacBriPort entity id **`0x0001`**. Stock firmware answers the second Create with “instance exists” (`0x7`). The OLT then never attaches the ethernet UNI the way the internet mapper expects, and tagged traffic fails.

## Patch strategy

### `omci_app`

1. Hardcoded VEIP slot constant `6` → `0` so the entity becomes `0x0001` (file offset `0x14148`).
2. OnCreateMsg hook: if class=47, entity=1, TPType=`0x0b`, rewrite entity to **`3`** before insert; jump back into the normal create path.
3. Response hook: if class=47, entity=3, TPType=`0x0b`, rewrite entity back to **`1`** on the wire so the OLT still sees CreateRsp(0x0001).

Branch encoding on this Realtek MIPS toolchain:

```
target = (branch_pc + 4) + (imm << 2)
```

(`omci_app` is `ET_EXEC` at VA `0x400000`, so absolute `j` is fine there.)

### `libomci_mib.so`

`omci_get_eth_uni_port_mask_behind_veip` can return success with a **zero** mask when CircuitPack `0x0100` is absent. A small PIC cave forces bit0 (switch port 0) when the mask word is 0. Shared library must use PC-relative `b`, not `j`.

## What not to do

- `OMCI_FAKE_OK=1` for this template: OLT reaches the stick, then reboots it when the faked GAL Get size is wrong.
- Local `omcicli mib create` of VEIP / bridge ports: wiped on MIB reset; can also wedge SysV queue key `2048`.
- Claiming Huawei identity unless you know exactly what your OLT requires (not used in this pack).

## Background reading

VEIP / MIB flash semantics and stick packaging: [Anime4000/RTL960x](https://github.com/Anime4000/RTL960x).  
GPON stick and OMCI orientation: [hack-gpon.org](https://hack-gpon.org/).  
Full attribution: [CREDITS.md](../CREDITS.md).

## Resulting data path

```
Router (EdgeRouter or pfSense)
   ethX.100 / WAN VLAN 100  --802.1Q 100-->  media converter  -->  SFP switch  --GEM internet-->  OLT
   ethX.660 / OPT VOICE     --802.1Q 660-->  media converter  -->  SFP switch  --GEM voice----->  OLT
   ethX untagged / OPT SFP  --untagged---->  media converter  -->  SFP mgmt br0 (192.168.101.1)
```
