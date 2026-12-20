# SPDX-License-Identifier: AGPL-3.0-or-later
"""NATSettings model, REST/GraphQL API and filterset tests against a real DB (no mocks)."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, ClassVar

if TYPE_CHECKING:
    from django.db.models import Model

from dcim.models import Device
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.utils import IntegrityError
from django.test import TestCase
from utilities.testing import APIViewTestCases, ViewTestCases, create_test_device

from netbox_pf.choices import OutboundNATModeChoices
from netbox_pf.filtersets import NATSettingsFilterSet
from netbox_pf.models import NATSettings


class NATSettingsModelTest(TestCase):
    device: Device

    @classmethod
    def setUpTestData(cls) -> None:
        cls.device = create_test_device("nat-fw")

    def test_blank_mode_is_unmanaged(self) -> None:
        s = NATSettings.objects.create(device=self.device)
        s.full_clean()
        self.assertEqual(s.outbound_mode, "")
        self.assertEqual(str(s), "nat-fw: NAT settings")

    def test_rejects_unknown_mode(self) -> None:
        with self.assertRaises(ValidationError):
            NATSettings(device=self.device, outbound_mode="sideways").full_clean()

    def test_one_per_device(self) -> None:
        NATSettings.objects.create(device=self.device, outbound_mode=OutboundNATModeChoices.HYBRID)
        with self.assertRaises(IntegrityError), transaction.atomic():
            NATSettings.objects.create(device=self.device)

    def test_cascades_with_device(self) -> None:
        NATSettings.objects.create(device=self.device, outbound_mode=OutboundNATModeChoices.AUTOMATIC)
        self.device.delete()
        self.assertFalse(NATSettings.objects.exists())


class _PluginAPI:
    view_namespace: str = "plugins-api:netbox_pf"


class NATSettingsAPITest(_PluginAPI, APIViewTestCases.APIViewTestCase):
    create_data: ClassVar[list[dict[str, Any]]]
    model: type[Model] = NATSettings
    graphql_base_name = "netbox_pf_nat_settings"
    brief_fields: ClassVar[list[str]] = ["device", "display", "id", "outbound_mode", "url"]
    bulk_update_data: ClassVar[dict[str, str]] = {"description": "bulk-updated"}

    @classmethod
    def setUpTestData(cls) -> None:
        NATSettings.objects.bulk_create([NATSettings(device=create_test_device(f"nat-{i}")) for i in range(3)])
        new = [create_test_device(f"nat-new-{i}") for i in range(3)]
        cls.create_data = [
            {"device": new[0].pk, "outbound_mode": "hybrid"},
            {"device": new[1].pk, "outbound_mode": "automatic", "description": "lan"},
            {"device": new[2].pk},
        ]

    def test_pipeline_contract(self) -> None:
        """The router module reads device name -> outbound_mode ("" = unmanaged) from this list."""
        self.add_permissions("netbox_pf.view_natsettings")
        NATSettings.objects.filter(device__name="nat-0").update(outbound_mode="hybrid")
        response = self.client.get(f"{self._get_list_url()}?limit=1000", **self.header)
        rows = {r["device"]["name"]: r["outbound_mode"] for r in response.json()["results"]}
        self.assertEqual(rows, {"nat-0": "hybrid", "nat-1": "", "nat-2": ""})


class NATSettingsViewTest(
    ViewTestCases.GetObjectViewTestCase,
    ViewTestCases.GetObjectChangelogViewTestCase,
    ViewTestCases.CreateObjectViewTestCase,
    ViewTestCases.EditObjectViewTestCase,
    ViewTestCases.DeleteObjectViewTestCase,
    ViewTestCases.ListObjectsViewTestCase,
    ViewTestCases.BulkDeleteObjectsViewTestCase,
):
    form_data: ClassVar[dict[str, Any]]
    model: type[Model] = NATSettings

    def _get_base_url(self):
        return "plugins:netbox_pf:natsettings_{}"

    @classmethod
    def setUpTestData(cls) -> None:
        NATSettings.objects.bulk_create([NATSettings(device=create_test_device(f"natv-{i}")) for i in range(3)])
        cls.form_data = {"device": create_test_device("natv-new").pk, "outbound_mode": "advanced", "description": "new"}


class NATSettingsFilterSetTest(TestCase):
    a: Device
    b: Device

    @classmethod
    def setUpTestData(cls) -> None:
        cls.a, cls.b = create_test_device("natf-a"), create_test_device("natf-b")
        NATSettings.objects.create(device=cls.a, outbound_mode="hybrid")
        NATSettings.objects.create(device=cls.b)

    def test_filters(self) -> None:
        qs = NATSettings.objects.all()
        self.assertEqual(NATSettingsFilterSet({"outbound_mode": ["hybrid"]}, qs).qs.get().device, self.a)
        self.assertEqual(NATSettingsFilterSet({"device": ["natf-b"]}, qs).qs.get().device, self.b)
        self.assertEqual(NATSettingsFilterSet({"device_id": [self.a.pk]}, qs).qs.get().device, self.a)
        self.assertEqual(NATSettingsFilterSet({"q": "natf-b"}, qs).qs.get().device, self.b)
