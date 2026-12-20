# SPDX-License-Identifier: AGPL-3.0-or-later
"""Real-instance factories for the test suite (NO MOCKS)."""

from netbox_dns.models import NameServer, Zone


def make_zone(name: str) -> Zone:
    """A real netbox_dns Zone: it needs an SOA MNAME nameserver and an SOA RNAME; the view, TTL and
    numeric SOA fields default from the plugin config on save."""
    ns, _ = NameServer.objects.get_or_create(name="ns1.example.net")
    return Zone.objects.create(name=name, soa_mname=ns, soa_rname=f"hostmaster.{name}")
