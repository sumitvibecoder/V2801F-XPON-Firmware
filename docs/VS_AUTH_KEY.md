# `VS_AUTH_KEY` (V2801F only)

On V-SOL **V2801F** sticks, `VS_AUTH_KEY` is a **32-hex-digit** license derived from:

1. `ELAN_MAC_ADDR` (12 hex digits, no separators)
2. Optional `HW_HWVER` string (hardware version)

If the key does **not** match the current MAC / HWVER, the stick **reboot-loops**. This is separate from the OMCI `FAKE_OK` reboot loop.

> For the Airtel bridge pack in this repo: prefer keeping your stick’s **original** `ELAN_MAC_ADDR`, `HW_HWVER`, and `VS_AUTH_KEY`. Only regenerate if you intentionally change MAC and/or HWVER.

## Read current values

```sh
flash get ELAN_MAC_ADDR
flash get HW_HWVER
flash get VS_AUTH_KEY
```

XML dumps store the key as comma-separated bytes, for example:

```xml
<Value Name="VS_AUTH_KEY" Value="a7,3b,f7,34,...,2a,00,00,..."/>
```

Telnet `flash set` uses a compact hex string (no commas). Both forms are the same 16-byte value; trailing `00` padding in XML is normal.

## Generate a new key

### Tool

| File | Purpose |
|------|---------|
| [`tools/VsAuthKeyGen.exe`](../tools/VsAuthKeyGen.exe) | Official-style Windows keygen used by the RTL960x community |

Upstream discussion / mirrors also appear in the [Anime4000/RTL960x](https://github.com/Anime4000/RTL960x) docs (`Docs/VS_AUTH_KEY.md`).

### Syntax

```bat
VsAuthKeyGen.exe <ELAN_MAC_ADDR> [HW_HWVER]
```

- MAC: **12 hex characters**, no `:` or `-` (example `000000ABCDEF`)
- HWVER: optional; use your stick’s `flash get HW_HWVER` (this pack often shows `C40-210`). If omitted, many generators assume a default such as `RTL960x`.

### Examples

```bat
cd tools

:: Community sample (MAC + RTL960x)
VsAuthKeyGen.exe 000000ABCDEF RTL960x
:: → A73BF734A3348731274ACCADCF9E1E2A

:: Nokia-style sample HWVER
VsAuthKeyGen.exe 781735D35DA0 3FE48153CBAA
:: → 4DFD2ADED74CFC990DFE675EF527D815

:: Typical V2801F Genexis-like HWVER used with this image family
VsAuthKeyGen.exe 001122334455 C40-210
```

### Apply on the stick

```sh
flash set ELAN_MAC_ADDR 001122334455
flash set HW_HWVER C40-210
flash set VS_AUTH_KEY <32_HEX_DIGITS_FROM_KEYGEN>
reboot
```

Or edit `config.xml` / flash dump: set `ELAN_MAC_ADDR`, `HW_HWVER`, and `VS_AUTH_KEY` together, then restore and reboot.

**Order matters:** change MAC/HWVER and key in one maintenance window. A mismatched pair will reboot-loop.

## Stop a VS_AUTH reboot loop long enough to fix

If the stick keeps rebooting after a bad key, force ethernet mode so you can telnet/web:

```sh
echo 3 > /proc/fiber_mode
```

Then correct `VS_AUTH_KEY` (and MAC/HWVER if needed) and reboot into normal PON mode (`FIBER_MODE` / fiber_mode `0` as appropriate).

See also [TROUBLESHOOTING.md](TROUBLESHOOTING.md) (FAKE_OK loop is different — leave `OMCI_FAKE_OK=0` for this Airtel Nokia template).

## Default / factory-style keys

### Empty / factory XML shape

Some factory dumps show an all-zero key blob (not a valid license for a real MAC):

```
00,00,00,00,00,00,00,00,00,00,00,00,00,00,00,00,00,00,00,00,00,00,00,00,00,00,00,00,00,00,00,00
```

Do **not** use all zeros with a non-zero MAC — expect reboot loops.

### Common community pre-generated pairs

Useful for lab clones when you set MAC+HWVER to match. Source: RTL960x community tables.

| Label | `ELAN_MAC_ADDR` | `HW_HWVER` | `VS_AUTH_KEY` |
|-------|-----------------|------------|---------------|
| Xerox-style lab | `000000ABCDEF` | `RTL960x` | `A73BF734A3348731274ACCADCF9E1E2A` |
| Intel-style lab | `00C2C6012345` | `RTL960x` | `B905D1A8C43571BA70A66C1B59BE2A86` |
| Twowing example | `6CEFC6000000` | `RTL960x` | `00CF646955CCBDB88AB3B68922DB810F` |
| Twowing `00FF` | `6CEFC60000FF` | `RTL960x` | `00CF646955CCBDB88AB3B68922DB810F` |
| Twowing `AA00` | `6CEFC600AA00` | `RTL960x` | `2A28776EBDA2AE4533E6E9CC4F8307E9` |
| Twowing `FF00` | `6CEFC600FF00` | `RTL960x` | `8628A251BA45CF84935891E57DF4CE87` |
| Twowing `DEAD00` | `6CEFC6DEAD00` | `RTL960x` | `E325EED11E4EC6505AE483DEF8C4A432` |
| Nokia G-240G-E sample | `781735D35DA0` | `3FE48153CBAA` | `4DFD2ADED74CFC990DFE675EF527D815` |
| Huawei HG8240H sample | `043389FE8F59` | `BF9.A` | `4FF78A9422FCBC797A0A3061186F20B7` |
| Huawei HG8240H5 sample | `D0C65BE047E8` | `168D.A` | `F2A45DE3ADFD73916F09D9FAB84CEAE0` |

### Flash-command default bundle (community doc)

Example “defaults” block often published with RTL960x notes (lab only — **not** the Airtel production identity used in this pack):

```
flash set ELAN_MAC_ADDR 6cefc6ffffff
flash set HW_HWVER RTL960x
flash set VS_AUTH_KEY 1CAFC40AC99B014BB013849A92942FEB
```

Always regenerate with `VsAuthKeyGen.exe` if either MAC or HWVER differs from the row you copied.

## Format cheat sheet

| Place | Form |
|-------|------|
| `flash set VS_AUTH_KEY` | `A73BF734A3348731274ACCADCF9E1E2A` |
| XML `Value=` | `a7,3b,f7,34,a3,34,87,31,27,4a,cc,ad,cf,9e,1e,2a` (+ optional `,00,...` pad) |
| Length | 16 bytes / 32 hex digits of key material |

## Relation to this Airtel pack

| Item | Recommendation |
|------|----------------|
| `OMCI_FAKE_OK` | Keep `0` |
| `GPON_SN` / `ELAN_MAC_ADDR` / `VS_AUTH_KEY` | Keep the stick’s originals unless you know you must clone |
| Bridge firmware | Does **not** replace `VS_AUTH_KEY`; wrong key still reboot-loops |

## Credits

Keygen usage and sample tables follow the RTL960x / V2801F community documentation ([Anime4000/RTL960x](https://github.com/Anime4000/RTL960x)). Broader sources for firmware rebuild and stick OMCI background: [CREDITS.md](../CREDITS.md) (includes [hack-gpon.org](https://hack-gpon.org/)).
