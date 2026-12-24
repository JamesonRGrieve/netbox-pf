<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# netbox-pf

A NetBox 4.6 and 4.7 plugin: a **native source of truth for firewall rules and aliases on both
OPNsense and pfSense** (FreeBSD pf).

Both platforms share the pf `<filter><rule>` schema; they diverge only on identifiers
(pfSense `tracker`, OPNsense MVC `uuid`) and a long-tail of advanced options. This plugin
holds the common fields as explicit columns and the divergences in `tracker`/`uuid`/
`advanced` (JSON) — so a rule from **either** platform round-trips with zero loss.

## Why

NetBox's existing firewall plugins force pf rules through a foreign schema and lose
data:

- **netbox-security** models Juniper/SRX **zones → policies → filters**. Flat pf rules
  have no zones, and its fixed key set has no slot for `gateway` (policy-route), `quick`,
  direction, state-type, sched, or mixed aliases — all dropped.
- **netbox-acls** models **Cisco extended ACLs**. Closer, but still drops the same
  pf-specifics; you end up bolting ~17 custom fields onto it.

`netbox-pf` models the **exact pf schema**: every `<filter><rule>` field is a real
column, so an OPNsense config round-trips with **zero loss**, and the `ansible-tofu`
opnsense module's `firewall_rules` contract reads it back 1:1.

## Model

- **Alias** — `name`, `type` (host/network/port/url/urljson/geoip/mac/external),
  `content`, `description`. Rules reference aliases by FK; aliases may nest by name.
- **FirewallRule** — `device` + `sequence` + `action` (pass/block/reject) + every pf
  field: interface(s)/floating/direction/ipprotocol/protocol; polymorphic **source** and
  **destination** (`*_type` + value + optional `*_alias` FK + `*_invert` + `*_port`);
  `gateway`, `quick`, `log`, `statetype`, `sched`, `tcpflags`, `icmptype`, `reply_to`,
  `tag`, `disabled`, `description`. Plus NetBox's own `owner` (who answers for the rule) and
  `review_due` (when they next confirm it's still needed; filter `review_overdue`).
  `origin` says whether a rule was written here or imported from an OT guard approved list. *Import the OT guard
  approved list* (Firewall Rules menu) loads os-ot-guard's export (format `otguard-approved/1`) onto one firewall: one
  pass rule per approved conversation and port, plus the return rule for EtherNet/IP UDP 2222. A re-import adds new
  rules and updates changed descriptions; it never deletes, and lists the imported rules no longer in the file.
- **MSSClamp** — `device` + `interface` (one clamp per `dcim.Interface`, which must belong to
  `device`) + `mss` (576–9000): OPNsense's interface `<mss>`, realized as a pf scrub
  max-mss rule. REST `mss-clamps/`, GraphQL `netbox_pf_mss_clamp(_list)`.
- **ResolverZone** — `device` + `zone` (FK → `netbox_dns.Zone`, unique per device) +
  `description`: a zone the device's Unbound resolver serves; its host overrides derive from
  the zone's A/AAAA records. REST `resolver-zones/`, GraphQL `netbox_pf_resolver_zone(_list)`.
  Replaces the legacy `dns_resolver_zones` device custom field.
- **ManagementACL** — `device` + `source_network` (CIDR, unique per device) + `interfaces` +
  `description`: a source that may always reach the device's management plane, realized as
  anti-lockout rules. REST `management-acls/`.

All inherit `NetBoxModel` (custom fields, tags, change logging, REST API).

## Install

```bash
uv pip install --python /opt/netbox/venv/bin/python netbox-pf   # or: pip install -e .
# requires netbox-plugin-dns (netbox_dns) installed and in PLUGINS: ResolverZone FKs its Zone
# add "netbox_pf" to PLUGINS in configuration.py
python manage.py migrate netbox_pf
python manage.py collectstatic --no-input
systemctl restart netbox netbox-rq
```

## Develop / test

Tests run against a **real NetBox test database** (no mocks) via NetBox's Django test
framework. See `CLAUDE.md`.

```bash
python /opt/netbox/app/netbox/manage.py test netbox_pf --keepdb -v2
```

## License

AGPL-3.0-or-later.
