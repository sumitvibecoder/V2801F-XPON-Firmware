# Security / privacy

This repository is meant to be publishable. Do **not** commit live subscriber data.

## Redacted in the published examples

| Item | Example placeholder |
|------|---------------------|
| GPON serial / HW serial | `XXXXXXXXXXXX` |
| LAN / WAN MAC addresses | `000000000000` |
| VS_AUTH_KEY / FON keyword | `REDACTED` (how to generate: [docs/VS_AUTH_KEY.md](docs/VS_AUTH_KEY.md); community sample keys are documented there, not your live key) |
| Web / telnet passwords | `REDACTED` |
| PLOAM password | `REDACTED` |
| Public internet IPv4 | not included |
| Voice/IMS addressing | placeholders only |
| SIP account / password | not included |
| EdgeRouter login | not included |

## Keep private on your machine

- Live `flash all` / `config.xml` dumps from the stick
- EdgeRouter `config.boot` with real WAN IPs
- SIP credentials and telephone numbers
- ISP LOID / PLOAM secrets if your circuit uses them
- Any packet capture that shows your public IP or MAC

## Before you `git push`

```bash
# Fail the push if common secret patterns appear
git grep -nE 'stdONU|Nokia@|GNXS[0-9A-F]{8}|[0-9a-f]{12}|110\.|sumitvibecoder' || true
```

Remove matches (except intentional placeholders like `XXXXXXXXXXXX` / `REDACTED` / `000000000000`).

## Operational notes

- Change the SFP web password after first setup.
- Prefer DHCP classless routes or a host route for stick management (`192.168.101.0/24`) instead of exposing the stick on the WAN.
- DNS: do not hard-depend on a single ISP resolver; keep a public fallback (`1.1.1.1` / `8.8.8.8`).
