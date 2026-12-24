# netbox-pf — Agent Operating Guide

Adapted from `../server-framework`'s `AGENTS.md` (same engineering + test discipline),
re-targeted from FastAPI to a **NetBox 4.6 Django plugin**.

`netbox-pf` is an **AGPL-3.0** NetBox plugin: a **native source of truth for firewall
rules + aliases on both OPNsense and pfSense** (FreeBSD pf). It models the *exact* pf
schema — zero impedance, zero data loss — unlike the Junos-modeled `netbox-security` or
the Cisco-extended-ACL `netbox-acls`, both of which force pf rules through a foreign
schema and drop gateway/quick/state/aliases. Both platforms share the rule schema and
diverge only on identifiers (pfSense `tracker`, OPNsense MVC `uuid`) + a long-tail of
advanced options, held in `tracker`/`uuid`/`advanced`. The `ansible-tofu` opnsense
module's `firewall_rules` contract reads it back to reconcile the live boxes.

---

## Key Directives / Rules

### DO, ALWAYS:
- If functionality won't work without a parameter, make it a **required positional**
  parameter — never an optional one with an inline presence check.
- Any time you modify a source file, ensure its accompanying test under
  `netbox_pf/tests/` contains **comprehensive tests for the change WITHOUT MOCKS**,
  so `manage.py test netbox_pf` discovers them, and update any `.md`
  in the same directory that references the changed code.
- Write concise code (avoid obvious comments; use one-liners where possible).
- Critically analyze requirements and ask all necessary clarifying questions before
  implementing or refactoring.
- Phrase documentation for yourself (AI) and for autistic/ADHD humans: a clear
  architectural summary you could reconstruct the code from with 95% accuracy, with
  minimal snippets — **not** usage examples (the browsable REST/GraphQL schema is the
  usage reference).

### DO NOT, EVER, UNDER ANY CIRCUMSTANCE:
- Make assumptions, or answer with "is likely", "probably", or "might be".
- Use frame-local or thread-local state instead of passing data via parameters.
- Skip a failing test instead of fixing the root cause.
- Fix broken functionality while keeping the broken path as a fallback.
- Re-implement existing functionality in a second location to bypass the original.
- Use bandaid fixes instead of fixing the core functionality.
- **Mock the database, the ORM, the NetBox API test client, or any integration path.**
  Tests run against a **real test database** via NetBox's Django test framework — use
  real model instances and real API requests. Only pure utility functions (e.g. a
  pf-expression parser/normalizer) may use mocks for isolation.

### Python / Django Guidelines:
- Import children of `datetime`: `from datetime import date` — **never** `import
  datetime` then `datetime.date`.
- Imports are package-relative inside `netbox_pf` (`from .models import FirewallRule`),
  never `from netbox_pf.models import ...`.
- Models inherit `netbox.models.NetBoxModel` (custom fields, tags, journaling, change
  logging, GraphQL — for free).
- **SPDX header on every source file**: `# SPDX-License-Identifier: AGPL-3.0-or-later`.

### Documentation Guidelines:
- Markdown docs are concise: reconstruct-the-code-with-95%-accuracy architectural
  summaries with minimal snippets, not usage tutorials.

---

## Architecture (NetBox 4.6 plugin)

| File | Responsibility |
|------|----------------|
| `__init__.py` | `PluginConfig` — name `netbox_pf`, `base_url='pf'`, min/max NetBox version |
| `choices.py` | `ChoiceSet`s: action, direction, ipprotocol, endpoint-type, alias-type |
| `models.py` | `Alias`, `FirewallRule`, `MSSClamp`, `ResolverZone`, … — the native pf schema (see §Model) |
| `migrations/` | schema migrations — regenerate with `makemigrations netbox_pf` against the target NetBox; never hand-edit generated state |
| `api/serializers.py`, `api/views.py`, `api/urls.py` | REST API (`NetBoxModelViewSet`) — the contract `ansible-tofu` reads |
| `filtersets.py` | `NetBoxModelFilterSet` per model (drives API + UI filtering) |
| `tables.py`, `forms.py`, `navigation.py`, `views.py`, `urls.py`, `templates/` | UI layer |
| `otguard.py`, `templates/netbox_pf/otguard_import.html` | Import of OT guard's approved list (#742, OPNsense Plugins' os-ot-guard export, format `otguard-approved/1`, reference opnsense-ot-guard 86079f9): `wanted(data)` reads the file (one rule per conversation and port, plus the return rule for EtherNet/IP UDP 2222; repeats collapse, first description wins; a ValidationError names the first bad row); `apply(device, interface, direction, first_sequence, rules)` adds pass quick address-to-address rules on the free numbers from `first_sequence`, updates a changed description, deletes nothing and returns the imported rules no longer in the file (`stale`). Rules are matched by source, destination, transport and port among `origin=otguard` rules only. Page `firewall-rules/import-ot-guard/` (`OTGuardImportView`, menu button), needs add and change; a rule outside the person's object permissions undoes the import |
| `graphql/` | GraphQL types — `MSSClampType`, `ResolverZoneType`, `NATSettingsType` (`schema` list in `graphql/__init__.py`); a type whose `str()` reads FKs must declare them on `display` (`select_related`) or the optimizer leaves them unloaded |

### Model — the pf SoT (lossless by construction)
- **`Alias`**: `name`, `type` (host/network/port/url/urljson/geoip/mac/external),
  `content` (members; may reference other aliases by name), `description`.
- **`FirewallRule`**: `device` FK + `sequence` + `action` (pass/block/reject) + **every
  pf field**: `interface`(s)/`floating`/`direction`/`ipprotocol`/`protocol`; polymorphic
  **source** & **destination** (`*_type` + value + optional `*_alias` FK + `*_invert` +
  `*_port`); `gateway` (policy-route), `quick`, `log`, `statetype`, `sched`, `tcpflags`,
  `icmptype`, `reply_to`, `tag`, `disabled`, `description`. Every pf field is a real
  column → an OPNsense `<filter><rule>` round-trips with **zero loss**. Ownership is not a pf
  field: `owner` (NetBox's `OwnerMixin` → `users.Owner`, PROTECT) and `review_due` (date; filter
  `review_overdue`), batch 3 on card 593.
  `origin` (`RuleOriginChoices`: blank = written here, `otguard` = imported; not editable, filter `origin`) marks the
  rules an import may update.
- **`MSSClamp`**: `device` FK + `interface` (OneToOne → `dcim.Interface`, so one clamp per
  interface; `clean()` rejects an interface of another device) + `mss` (`MSS_MIN`–`MSS_MAX`,
  576–9000) + `description`. It is OPNsense's interface `<mss>` (a pf scrub max-mss rule).
  The interface may be an overlay segment's gateway interface (e.g. `HOME_HOSTS`): the
  pipeline realizes that clamp on the box's segment bridge, never as an assignment of a
  non-device. Replaces the legacy `mss_clamp` custom field on `dcim.Interface`.
- **`ResolverZone`**: `device` FK (`related_name="resolver_zones"`) + `zone` FK →
  `netbox_dns.Zone` (`pf_resolver_zones`) + `description`; `UniqueConstraint(device, zone)`.
  A zone the device's Unbound resolver serves: the pipeline derives the box's host overrides
  from that zone's A/AAAA records. Replaces the legacy `dns_resolver_zones` device custom field.
  Makes **netbox-plugin-dns a hard dependency**: migrations depend on `netbox_dns` `0031` (the
  latest migration of prod's pinned 1.5.8); tests build zones via `tests/factories.make_zone`.
- **`NATSettings`**: `device` OneToOne (`related_name="pf_nat_settings"`) + `outbound_mode`
  (`OutboundNATModeChoices`: automatic/hybrid/advanced/disabled; blank = leave the box's mode unmanaged)
  + `description`. OPNsense `config.xml` `nat/outbound/mode`. Replaces the legacy `pf_outbound_nat_mode`
  device custom field (N1, card 593). The device resolver (zones, blocklists, DNSBL) belongs to
  netbox-system-services (N5); pf's `ResolverZone` stays only until its readers move there.

---

## Testing (NO MOCKS — real DB, NetBox test framework)

- Tests live in `netbox_pf/tests/` (inside the package, so `manage.py test netbox_pf`
  discovers them and they ship with the plugin), one module per source module
  (`test_models.py`, `test_api.py`, `test_filtersets.py`, `test_roundtrip.py`, …).
- Use NetBox's base classes from `utilities.testing`: `ModelViewTestCase` /
  `ViewTestCases`, `APIViewTestCases.APIViewTestCase`, `ChangeLoggedFilterSetTests`.
  They exercise models, API, and filters against a **real test database** — no mocks.
- **Test isolation**: Django wraps each test in a transaction against a per-run test
  database with automatic teardown.
- **Never skip a failing test** — fix the root cause; repair deficiencies starting with
  the lowest-hanging fruit.
- **Run**: `python /opt/netbox/app/netbox/manage.py test netbox_pf --keepdb -v2`
  (or `pytest` with `pytest-django` + `DJANGO_SETTINGS_MODULE=netbox.settings`).
- **API tests** compose the `APIViewTestCases` mixins with the plain `_PluginAPI` mixin
  (`view_namespace = "plugins-api:netbox_pf"`); `_CRUD` is a tuple, never a TestCase
  subclass, or the runner collects it as a model-less class. A model with a GraphQL type
  runs the full `APIViewTestCase` with `graphql_base_name = "netbox_pf_<name>"`.
- **Coverage bar**: every model, serializer, filterset, and view has tests; the pf
  round-trip (`<filter><rule>` → `FirewallRule` → `firewall_rules` contract) has an
  end-to-end test that asserts **zero field loss**.

---

## Licensing
- **AGPL-3.0-or-later**, SPDX header in every file (SOP → *Code Quality and Testing*).

## Gate and ratchets

Never run lint, type checks or tests on the desktop. The gate runs on a build runner under a Chief of Staff GO, on an
ephemeral NetBox at prod's release with every SI 186 plugin loaded (SOP *Testing a NetBox Plugin on a Build Runner*),
in two tiers; the slow tier runs only once the fast tier is green at that SHA.

- **Fast:** `tools/test_ratchet.py`, `ruff format --check` (zero diff, hard), then the measured metrics: `ruff check`,
  `basedpyright --strict` (app and tests counted apart), `--verifytypes` (needs `netbox_pf/py.typed`), `vulture
  --min-confidence 80` and `tools/ratchet.py scan`; then `tools/ratchet.py check fast`.
- **Slow:** `makemigrations netbox_pf --check --dry-run`, the suite under coverage (`[tool.coverage]` in
  `pyproject.toml`), then `tools/ratchet.py check slow` and `final`.

`.ratchet-baseline.json` holds every metric; a metric may improve and never regress. The gate never writes the
baseline: a seed or an improvement fails the run with the whole baseline printed between `RATCHET_BASELINE_BEGIN` and
`RATCHET_BASELINE_END`, and that block is committed as the new baseline. `tools/ratchet.py` and `tools/test_ratchet.py`
are byte-identical copies of netbox-host's reference (checked by md5); change them there first.
