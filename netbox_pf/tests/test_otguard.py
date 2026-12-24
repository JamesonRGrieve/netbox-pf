# SPDX-License-Identifier: AGPL-3.0-or-later
"""The OT guard approved list imported as firewall rules (#742, ``otguard.py``): reading the export, adding, updating
and listing rules on a real firewall, and the import page with real permissions."""

from __future__ import annotations

import json
from typing import Any

from core.models import ObjectType
from dcim.models import Device
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from users.models import ObjectPermission
from utilities.testing import create_test_device

from ..choices import DirectionChoices, EndpointTypeChoices, FirewallActionChoices, RuleOriginChoices
from ..filtersets import FirewallRuleFilterSet
from ..models import FirewallRule
from ..otguard import DESCRIPTION_MAX, FORMAT, apply, wanted

URL = "plugins:netbox_pf:firewallrule_otguard_import"


def conversation(client: str, server: str, protocol: str, ports: list[Any], description: str = "") -> dict[str, Any]:
    return {"client": client, "server": server, "protocol": protocol, "description": description, "ports": ports}


def export(*conversations: dict[str, Any]) -> dict[str, Any]:
    return {"format": FORMAT, "conversations": list(conversations)}


MODBUS = conversation("10.20.0.5", "10.30.0.9", "modbus", [{"transport": "tcp", "port": 502}], "HMI to PLC 1")
ENIP = conversation(
    "10.20.0.5",
    "10.30.0.10",
    "enip",
    [{"transport": "tcp", "port": 44818}, {"transport": "udp", "port": 2222}],
    "Scanner to drive",
)


class WantedTest(SimpleTestCase):
    def test_one_rule_per_port_and_the_return_for_implicit_io(self) -> None:
        rules = wanted(export(MODBUS, ENIP))
        self.assertEqual(
            [(r.source, r.destination, r.transport, r.port) for r in rules],
            [
                ("10.20.0.5", "10.30.0.9", "tcp", 502),
                ("10.20.0.5", "10.30.0.10", "tcp", 44818),
                ("10.20.0.5", "10.30.0.10", "udp", 2222),
                ("10.30.0.10", "10.20.0.5", "udp", 2222),
            ],
        )
        self.assertEqual(rules[0].description, "OT guard Modbus/TCP: HMI to PLC 1")
        self.assertEqual(rules[3].description, "OT guard EtherNet/IP: Scanner to drive (return)")
        self.assertEqual({r.ipprotocol for r in rules}, {"inet"})

    def test_a_repeated_conversation_keeps_the_first_description(self) -> None:
        again = conversation("10.20.0.5", "10.30.0.9", "modbus", [{"transport": "tcp", "port": 502}], "second")
        rules = wanted(export(MODBUS, again))
        self.assertEqual([r.description for r in rules], ["OT guard Modbus/TCP: HMI to PLC 1"])

    def test_no_description_ipv6_and_a_long_description(self) -> None:
        bare = conversation("fd00::0:5", "fd00::9", "opcua", [{"transport": "tcp", "port": 4840}])
        long = conversation("10.1.1.1", "10.1.1.2", "s7", [{"transport": "tcp", "port": 102}], "x" * 300)
        first, second = wanted(export(bare, long))
        self.assertEqual((first.source, first.description, first.ipprotocol), ("fd00::5", "OT guard OPC UA", "inet6"))
        self.assertEqual(len(second.description), DESCRIPTION_MAX)

    def test_an_empty_list_asks_for_nothing(self) -> None:
        self.assertEqual(wanted(export()), [])

    def test_refuses_what_is_not_an_export(self) -> None:
        cases: dict[str, object] = {
            "not an OT guard export": ["a list"],
            "no list of conversations": {"format": FORMAT, "conversations": "none"},
        }
        cases["the client 'a' is not a single address"] = export({"client": "a"})
        cases["the server '10.0.0.0/24' is not"] = export(conversation("10.0.0.1", "10.0.0.0/24", "modbus", []))
        cases["not the same IP version"] = export(conversation("10.0.0.1", "fd00::1", "modbus", []))
        cases["'http' is not a protocol"] = export(conversation("10.0.0.1", "10.0.0.2", "http", []))
        cases["has no ports"] = export(conversation("10.0.0.1", "10.0.0.2", "modbus", []))
        for bad in ("502", {"transport": "sctp", "port": 502}, {"transport": "tcp", "port": True}, {"transport": "udp"}):
            cases[f"{bad!r} is not a TCP or UDP port"] = export(conversation("10.0.0.1", "10.0.0.2", "modbus", [bad]))
        cases["is not a TCP or UDP port"] = export(
            conversation("10.0.0.1", "10.0.0.2", "modbus", [{"transport": "tcp", "port": 65536}])
        )
        cases["Row 2:"] = export(MODBUS, {"client": "nope"})
        for message, data in cases.items():
            with self.subTest(message=message), self.assertRaisesMessage(ValidationError, message):
                wanted(data)


class ApplyTest(TestCase):
    device: Device

    @classmethod
    def setUpTestData(cls) -> None:
        cls.device = create_test_device("ot-fw")
        for sequence in (100, 101):
            FirewallRule.objects.create(
                device=cls.device,
                sequence=sequence,
                action=FirewallActionChoices.BLOCK,
                description=f"written here {sequence}",
            )

    def _import(self, data: dict[str, Any]) -> Any:
        return apply(self.device, "opt2", DirectionChoices.IN, 100, wanted(data))

    def test_adds_rules_on_the_free_numbers(self) -> None:
        result = self._import(export(MODBUS, ENIP))
        self.assertEqual([r.sequence for r in result.created], [102, 103, 104, 105])
        rule = FirewallRule.objects.get(sequence=102)
        self.assertEqual(
            (
                rule.action,
                rule.quick,
                rule.interface,
                rule.direction,
                rule.protocol,
                rule.source_type,
                rule.source,
                rule.destination_type,
                rule.destination,
                rule.destination_port,
                rule.origin,
            ),
            (
                FirewallActionChoices.PASS,
                True,
                "opt2",
                DirectionChoices.IN,
                "tcp",
                EndpointTypeChoices.ADDRESS,
                "10.20.0.5",
                EndpointTypeChoices.ADDRESS,
                "10.30.0.9",
                "502",
                RuleOriginChoices.OTGUARD,
            ),
        )
        self.assertEqual((result.updated, result.unchanged, result.stale), ([], [], []))

    def test_a_reimport_updates_keeps_and_lists_but_never_deletes(self) -> None:
        self._import(export(MODBUS, ENIP))
        renamed = dict(MODBUS, description="HMI to PLC 1, line 2")
        result = self._import(export(renamed))
        self.assertEqual(result.created, [])
        self.assertEqual([r.description for r in result.updated], ["OT guard Modbus/TCP: HMI to PLC 1, line 2"])
        self.assertEqual([r.sequence for r in result.stale], [103, 104, 105])
        self.assertEqual(FirewallRule.objects.filter(device=self.device).count(), 6)
        again = self._import(export(renamed))
        self.assertEqual(([r.sequence for r in again.unchanged], again.updated), ([102], []))

    def test_a_rule_written_here_is_not_taken_for_an_imported_one(self) -> None:
        FirewallRule.objects.create(
            device=self.device,
            sequence=5,
            action=FirewallActionChoices.PASS,
            protocol="tcp",
            source_type=EndpointTypeChoices.ADDRESS,
            source="10.20.0.5",
            destination_type=EndpointTypeChoices.ADDRESS,
            destination="10.30.0.9",
            destination_port="502",
        )
        self.assertEqual(len(self._import(export(MODBUS)).created), 1)

    def test_origin_filter(self) -> None:
        self._import(export(MODBUS))
        rules = FirewallRuleFilterSet({"origin": [RuleOriginChoices.OTGUARD]}, FirewallRule.objects.all()).qs
        self.assertEqual([r.sequence for r in rules], [102])


class ImportPageTest(TestCase):
    device: Device
    other: Device

    @classmethod
    def setUpTestData(cls) -> None:
        cls.device = create_test_device("ot-fw")
        cls.other = create_test_device("office-fw")

    def _user(self, constraints: dict[str, str] | None = None) -> Any:
        user = get_user_model().objects.create_user(username="ot")
        for model, actions, limits in (
            (FirewallRule, ["view", "add", "change"], constraints),
            (Device, ["view"], None),
        ):
            perm = ObjectPermission.objects.create(name=f"ot {model.__name__}", actions=actions, constraints=limits)
            perm.object_types.add(ObjectType.objects.get_for_model(model))
            perm.users.add(user)
        self.client.force_login(user)
        return user

    def _post(self, device: Device, body: bytes) -> Any:
        upload = SimpleUploadedFile("otguard.json", body, content_type="application/json")
        data = {"device": device.pk, "interface": "opt2", "direction": "in", "first_sequence": 10, "export": upload}
        return self.client.post(reverse(URL), data)

    def test_needs_add_and_change(self) -> None:
        self.client.force_login(get_user_model().objects.create_user(username="viewer"))
        self.assertEqual(self.client.get(reverse(URL)).status_code, 403)

    def test_shows_the_form(self) -> None:
        self._user()
        response = self.client.get(reverse(URL))
        self.assertContains(response, "OT guard export")
        self.assertContains(response, 'enctype="multipart/form-data"')

    def test_imports_and_reports(self) -> None:
        self._user()
        response = self._post(self.device, json.dumps(export(MODBUS)).encode())
        self.assertContains(response, "Added")
        self.assertContains(response, "OT guard Modbus/TCP: HMI to PLC 1")
        self.assertEqual(FirewallRule.objects.get(device=self.device).sequence, 10)

    def test_refuses_a_file_that_is_not_json_or_not_an_export(self) -> None:
        self._user()
        self.assertContains(self._post(self.device, b"\xff not json"), "The file is not JSON.")
        self.assertContains(self._post(self.device, b'{"format": "other"}'), "This is not an OT guard export")
        self.assertFalse(FirewallRule.objects.exists())

    def test_rules_outside_the_permission_undo_the_import(self) -> None:
        self._user({"device__name": "office-fw"})
        response = self._post(self.device, json.dumps(export(MODBUS)).encode())
        self.assertContains(response, "nothing was imported")
        self.assertFalse(FirewallRule.objects.exists())
        self.assertContains(self._post(self.other, json.dumps(export(MODBUS)).encode()), "Added")
