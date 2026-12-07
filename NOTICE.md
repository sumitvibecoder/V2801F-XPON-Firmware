# NOTICE

## Repository scope and use at your own risk

This repository shares **general** interoperability notes, example layouts, and lab-oriented firmware for GPON ONU SFP sticks used with a media converter and a third-party router. It is educational documentation and tooling — not a turnkey “bypass my ISP” product, and not permission to violate contracts or clone another subscriber’s identity.

Published files deliberately **omit** live serial numbers, MACs, PLOAM/LOID secrets, passwords, public WAN addresses, and voice/IMS credentials. Examples use placeholders only.

**You accept all risk.** Flashing modified firmware can brick hardware, interrupt service, or conflict with ISP terms and local law. There is **no warranty** of fitness, safety, or ongoing OLT compatibility. Authors and contributors are not liable for outages, data loss, account action, or equipment damage. Proceed only on gear you own and are allowed to modify; keep real circuit data off public forks.

If you prefer a stick with less DIY, some local resellers lawfully sell pre-provisioned modules (sometimes with S/N / PLOAM programmed before ship). That is outside this project; we do not endorse specific vendors or guarantee plug-and-play results.

## Vendor firmware

`firmware/stock/V2801F_V1.9.0-201104.tar` (also `.zip` and unpacked `firmware/stock/V2801F_V1.9.0-201104/`) is the upstream V-SOL V2801F image used as the rebuild base. Ownership and redistribution rights remain with the original vendors. If you cannot redistribute it, delete `firmware/stock/` before publishing and document where readers can obtain a lawful copy.

## Patched firmware

`firmware/bridge/V2801F_V1.9.0-201104X-bridge.tar` (also `.zip` and unpacked `firmware/bridge/V2801F_V1.9.0-201104X-bridge/`) and the files under `patches/` contain binary modifications for OMCI bridge interoperability. They are provided without warranty. Flashing third-party firmware can brick hardware or violate your ISP terms of service — proceed only on equipment you own and are allowed to modify.

## No affiliation

This project is not affiliated with Airtel, Nokia, V-SOL, Realtek, Genexis, Ubiquiti, or the maintainers of [Anime4000/RTL960x](https://github.com/Anime4000/RTL960x) or [hack-gpon.org](https://hack-gpon.org/).

Community and tooling credits: [CREDITS.md](CREDITS.md).
