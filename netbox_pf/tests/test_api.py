# SPDX-License-Identifier: AGPL-3.0-or-later
"""REST API CRUD tests against a real DB + real API client (no mocks).

Composes the explicit CRUD mixins (not the GraphQL-inclusive APIViewTestCase) for the models
that ship no GraphQL type; MSSClamp and ResolverZone ship one and run the full APIViewTestCase.
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, Any, ClassVar

if TYPE_CHECKING:
    from django.db.models import Model

from dcim.choices import InterfaceTypeChoices
from dcim.models import Interface
from django.conf import settings
from users.models import Owner
from utilities.testing import APIViewTestCases, create_test_device

from netbox_pf.models import Alias, FirewallRule, MSSClamp, NATRule, ResolverZone
from netbox_pf.tests.factories import make_zone

# NetBox 4.7's API tests compare a DateField as the ISO text the API returns; 4.6 compared the date itself.
_DATES_AS_TEXT = tuple(int(p) for p in str(settings.RELEASE.version).split(".")[:2]) >= (4, 7)


def _api_date(value: date) -> date | str:
    return value.isoformat() if _DATES_AS_TEXT else value


class _PluginAPI:
    """Plugin API views live under the `plugins-api:` namespace. A plain mixin, not a TestCase,
    so the runner never collects it as a model-less test class."""

    view_namespace: ClassVar[str] = "plugins-api:netbox_pf"


class AliasAPITest(
    _PluginAPI,
    APIViewTestCases.GetObjectViewTestCase,
    APIViewTestCases.ListObjectsViewTestCase,
    APIViewTestCases.CreateObjectViewTestCase,
    APIViewTestCases.UpdateObjectViewTestCase,
    APIViewTestCases.DeleteObjectViewTestCase,
):
    model: type[Model] = Alias
    brief_fields: ClassVar[Any] = ["display", "id", "name", "type", "url"]
    create_data: ClassVar[Any] = [
        {"name": "WebServers", "type": "host", "content": "192.0.2.10\n192.0.2.11"},
        {"name": "MgmtNets", "type": "network", "content": "10.0.0.0/8"},
        {"name": "HTTPPorts", "type": "port", "content": "80,443"},
    ]
    bulk_update_data: ClassVar[Any] = {"description": "bulk-updated"}

    @classmethod
    def setUpTestData(cls) -> None:
        Alias.objects.bulk_create(
            [
                Alias(name="A1", type="host", content="1.1.1.1"),
                Alias(name="A2", type="network", content="10.0.0.0/8"),
                Alias(name="A3", type="port", content="22"),
            ]
        )


class FirewallRuleAPITest(
    _PluginAPI,
    APIViewTestCases.GetObjectViewTestCase,
    APIViewTestCases.ListObjectsViewTestCase,
    APIViewTestCases.CreateObjectViewTestCase,
    APIViewTestCases.UpdateObjectViewTestCase,
    APIViewTestCases.DeleteObjectViewTestCase,
):
    create_data: ClassVar[list[dict[str, Any]]]
    model: type[Model] = FirewallRule
    brief_fields: ClassVar[Any] = ["action", "device", "display", "id", "sequence", "url"]
    bulk_update_data: ClassVar[Any] = {"log": True}

    @classmethod
    def setUpTestData(cls) -> None:
        device = create_test_device("fw1")
        FirewallRule.objects.bulk_create(
            [
                FirewallRule(device=device, sequence=0, action="pass", destination_type="self"),
                FirewallRule(device=device, sequence=1, action="block"),
                FirewallRule(device=device, sequence=2, action="pass", source_type="network", source="10.0.0.0/8"),
            ]
        )
        cls.create_data = [
            {"device": device.pk, "sequence": 10, "action": "pass", "source_type": "any", "destination_type": "any"},
            {
                "device": device.pk,
                "sequence": 11,
                "action": "block",
                "source_type": "network",
                "source": "192.0.2.0/24",
                "destination_type": "self",
            },
            {
                "device": device.pk,
                "sequence": 12,
                "action": "reject",
                "source_type": "any",
                "destination_type": "any",
                "gateway": "WAN_GW",
                "quick": True,
                "log": True,
                "owner": Owner.objects.create(name="Firewall owners").pk,
                "review_due": _api_date(date(2027, 6, 30)),
            },
        ]


class NATRuleAPITest(
    _PluginAPI,
    APIViewTestCases.GetObjectViewTestCase,
    APIViewTestCases.ListObjectsViewTestCase,
    APIViewTestCases.CreateObjectViewTestCase,
    APIViewTestCases.UpdateObjectViewTestCase,
    APIViewTestCases.DeleteObjectViewTestCase,
):
    create_data: ClassVar[list[dict[str, Any]]]
    model: type[Model] = NATRule
    brief_fields: ClassVar[Any] = ["device", "display", "id", "nat_type", "sequence", "url"]
    bulk_update_data: ClassVar[Any] = {"disabled": True}

    @classmethod
    def setUpTestData(cls) -> None:
        device = create_test_device("nat1")
        NATRule.objects.bulk_create(
            [
                NATRule(
                    device=device,
                    nat_type="port_forward",
                    sequence=0,
                    interface="wan",
                    destination="wan:ip",
                    destination_port="443",
                    target="192.0.2.10",
                    local_port="443",
                ),
                NATRule(
                    device=device,
                    nat_type="outbound",
                    sequence=0,
                    interface="wan",
                    source="10.0.0.0/8",
                    target="wan:ip",
                ),
                NATRule(
                    device=device,
                    nat_type="one_to_one",
                    sequence=0,
                    interface="wan",
                    external="203.0.113.10",
                    destination="192.0.2.10",
                ),
            ]
        )
        cls.create_data = [
            {
                "device": device.pk,
                "nat_type": "port_forward",
                "sequence": 10,
                "interface": "wan",
                "destination": "wan:ip",
                "destination_port": "8443",
                "target": "192.0.2.20",
                "local_port": "8443",
            },
            {
                "device": device.pk,
                "nat_type": "outbound",
                "sequence": 10,
                "interface": "wan",
                "source": "192.168.0.0/16",
                "target": "wan:ip",
                "static_nat_port": True,
            },
            {
                "device": device.pk,
                "nat_type": "one_to_one",
                "sequence": 10,
                "interface": "wan",
                "external": "203.0.113.20",
                "destination": "192.0.2.21",
            },
        ]


class MSSClampAPITest(_PluginAPI, APIViewTestCases.APIViewTestCase):
    create_data: ClassVar[list[dict[str, Any]]]
    model: type[Model] = MSSClamp
    graphql_base_name = "netbox_pf_mss_clamp"
    brief_fields: ClassVar[list[str]] = ["device", "display", "id", "interface", "mss", "url"]
    bulk_update_data: ClassVar[dict[str, str]] = {"description": "bulk-updated"}

    @classmethod
    def setUpTestData(cls) -> None:
        device = create_test_device("fw1")
        ifaces = [
            Interface.objects.create(device=device, name=name, type=InterfaceTypeChoices.TYPE_VIRTUAL)
            for name in ("bge4", "HOME_HOSTS", "PRINT", "OOB_NET", "igb0", "igb1")
        ]
        MSSClamp.objects.bulk_create(
            [
                MSSClamp(device=device, interface=ifaces[0], mss=1340),
                MSSClamp(device=device, interface=ifaces[1], mss=1240),
                MSSClamp(device=device, interface=ifaces[2], mss=1240),
            ]
        )
        cls.create_data = [
            {"device": device.pk, "interface": ifaces[3].pk, "mss": 1240},
            {"device": device.pk, "interface": ifaces[4].pk, "mss": 1360, "description": "wan"},
            {"device": device.pk, "interface": ifaces[5].pk, "mss": 1400},
        ]

    def test_pipeline_contract(self) -> None:
        """net/routers keys clamps by device name -> interface name -> mss; all three must be in the list."""
        self.add_permissions("netbox_pf.view_mssclamp")
        response = self.client.get(f"{self._get_list_url()}?limit=1000", **self.header)
        rows = {(r["device"]["name"], r["interface"]["name"], r["mss"]) for r in response.json()["results"]}
        self.assertEqual(rows, {("fw1", "bge4", 1340), ("fw1", "HOME_HOSTS", 1240), ("fw1", "PRINT", 1240)})

    def test_rejects_interface_of_another_device(self) -> None:
        other = create_test_device("fw2")
        foreign = Interface.objects.create(device=other, name="vlan003", type=InterfaceTypeChoices.TYPE_VIRTUAL)
        self.add_permissions("netbox_pf.add_mssclamp")
        clamp = MSSClamp.objects.first()
        assert clamp is not None
        data = {"device": clamp.device_id, "interface": foreign.pk, "mss": 1360}
        response = self.client.post(self._get_list_url(), data, format="json", **self.header)
        self.assertHttpStatus(response, 400)
        self.assertIn("interface", response.json())


class ResolverZoneAPITest(_PluginAPI, APIViewTestCases.APIViewTestCase):
    create_data: ClassVar[list[dict[str, Any]]]
    model: type[Model] = ResolverZone
    graphql_base_name = "netbox_pf_resolver_zone"
    brief_fields: ClassVar[list[str]] = ["device", "display", "id", "url", "zone"]
    bulk_update_data: ClassVar[dict[str, str]] = {"description": "bulk-updated"}

    @classmethod
    def setUpTestData(cls) -> None:
        device = create_test_device("fw1")
        zones = [make_zone(f"z{i}.example.com") for i in range(6)]
        ResolverZone.objects.bulk_create([ResolverZone(device=device, zone=z) for z in zones[:3]])
        cls.create_data = [
            {"device": device.pk, "zone": zones[3].pk},
            {"device": device.pk, "zone": zones[4].pk, "description": "lan"},
            {"device": device.pk, "zone": zones[5].pk},
        ]

    def test_pipeline_contract(self) -> None:
        """The Unbound host-override derivation reads device name -> zone names from this list."""
        self.add_permissions("netbox_pf.view_resolverzone")
        response = self.client.get(f"{self._get_list_url()}?device=fw1&limit=1000", **self.header)
        rows = {(r["device"]["name"], r["zone"]["name"]) for r in response.json()["results"]}
        self.assertEqual(rows, {("fw1", f"z{i}.example.com") for i in range(3)})

    def test_rejects_duplicate_device_zone(self) -> None:
        existing = ResolverZone.objects.first()
        assert existing is not None
        self.add_permissions("netbox_pf.add_resolverzone")
        data = {"device": existing.device_id, "zone": existing.zone_id}
        response = self.client.post(self._get_list_url(), data, format="json", **self.header)
        self.assertHttpStatus(response, 400)
        self.assertEqual(ResolverZone.objects.filter(device=existing.device, zone=existing.zone).count(), 1)
