# SPDX-License-Identifier: AGPL-3.0-or-later
"""ResolverZone model + UI view tests against a real DB (no mocks): str/url, the reverse accessors,
one assignment per (device, zone), cascades from both FKs, and the generic object views."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, ClassVar

if TYPE_CHECKING:
    from django.db.models import Model
    from netbox_dns.models import Zone

from dcim.models import Device
from django.db import transaction
from django.db.utils import IntegrityError
from django.test import TestCase
from utilities.testing import ViewTestCases, create_test_device

from netbox_pf.models import ResolverZone
from netbox_pf.tests.factories import make_zone


class ResolverZoneModelTest(TestCase):
    mgmt: Zone
    lan: Zone
    device: Device

    @classmethod
    def setUpTestData(cls) -> None:
        cls.device = create_test_device("fw1")
        cls.lan = make_zone("lan.example.com")
        cls.mgmt = make_zone("mgmt.example.com")

    def test_create_str_url(self) -> None:
        rz = ResolverZone.objects.create(device=self.device, zone=self.lan)
        self.assertEqual(str(rz), f"{self.device}: lan.example.com")
        self.assertIn("/plugins/pf/resolver-zones/", rz.get_absolute_url())

    def test_reverse_accessors(self) -> None:
        ResolverZone.objects.create(device=self.device, zone=self.lan)
        ResolverZone.objects.create(device=self.device, zone=self.mgmt)
        self.assertEqual(
            set(ResolverZone.objects.filter(device=self.device).values_list("zone__name", flat=True)),
            {"lan.example.com", "mgmt.example.com"},
        )
        self.assertEqual(list(self.lan.pf_resolver_zones.values_list("device__name", flat=True)), ["fw1"])

    def test_unique_device_zone(self) -> None:
        ResolverZone.objects.create(device=self.device, zone=self.lan)
        with self.assertRaises(IntegrityError), transaction.atomic():
            ResolverZone.objects.create(device=self.device, zone=self.lan)

    def test_same_zone_on_another_device(self) -> None:
        ResolverZone.objects.create(device=self.device, zone=self.lan)
        other = ResolverZone.objects.create(device=create_test_device("fw2"), zone=self.lan)
        self.assertEqual(self.lan.pf_resolver_zones.count(), 2)
        self.assertEqual(other.zone, self.lan)

    def test_zone_delete_cascades(self) -> None:
        zone = make_zone("tmp.example.com")
        ResolverZone.objects.create(device=self.device, zone=zone)
        zone.delete()
        self.assertFalse(ResolverZone.objects.filter(zone__name="tmp.example.com").exists())

    def test_device_delete_cascades(self) -> None:
        device = create_test_device("fw3")
        ResolverZone.objects.create(device=device, zone=self.lan)
        device.delete()
        self.assertFalse(ResolverZone.objects.filter(device__name="fw3").exists())


class ResolverZoneViewTest(
    ViewTestCases.GetObjectViewTestCase,
    ViewTestCases.GetObjectChangelogViewTestCase,
    ViewTestCases.CreateObjectViewTestCase,
    ViewTestCases.EditObjectViewTestCase,
    ViewTestCases.DeleteObjectViewTestCase,
    ViewTestCases.ListObjectsViewTestCase,
    ViewTestCases.BulkDeleteObjectsViewTestCase,
):
    form_data: ClassVar[dict[str, Any]]
    model: type[Model] = ResolverZone

    def _get_base_url(self):
        return "plugins:netbox_pf:resolverzone_{}"

    @classmethod
    def setUpTestData(cls) -> None:
        device = create_test_device("fw1")
        zones = [make_zone(f"z{i}.example.com") for i in range(4)]
        ResolverZone.objects.bulk_create([ResolverZone(device=device, zone=z) for z in zones[:3]])
        cls.form_data = {"device": device.pk, "zone": zones[3].pk, "description": "new"}
