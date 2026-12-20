# SPDX-License-Identifier: AGPL-3.0-or-later
"""MSSClamp model + UI view tests against a real DB (no mocks): interface/device consistency,
one clamp per interface, the MSS bounds, cascades, and the generic object views."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, ClassVar

if TYPE_CHECKING:
    from django.db.models import Model

from typing import cast

from dcim.choices import InterfaceTypeChoices
from dcim.models import Device, Interface
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.utils import IntegrityError
from django.test import TestCase
from utilities.testing import ViewTestCases, create_test_device

from netbox_pf.models import MSS_MAX, MSS_MIN, MSSClamp


def make_interface(device: Device, name: str, kind: str = InterfaceTypeChoices.TYPE_1GE_FIXED) -> Interface:
    return Interface.objects.create(device=device, name=name, type=kind)


class MSSClampModelTest(TestCase):
    device: Device
    other: Device
    wan: Interface
    segment: Interface
    foreign: Interface

    @classmethod
    def setUpTestData(cls) -> None:
        cls.device = create_test_device("fw1")
        cls.other = create_test_device("fw2")
        cls.wan = make_interface(cls.device, "bge4")
        cls.segment = make_interface(cls.device, "HOME_HOSTS", InterfaceTypeChoices.TYPE_VIRTUAL)
        cls.foreign = make_interface(cls.other, "vlan003")

    def test_create_str_url(self) -> None:
        c = MSSClamp.objects.create(device=self.device, interface=self.wan, mss=1340)
        self.assertEqual(str(c), f"{self.device}: bge4")
        self.assertIn("/plugins/pf/mss-clamps/", c.get_absolute_url())
        self.assertEqual(cast("Any", self.wan).pf_mss_clamp, c)

    def test_segment_gateway_interface(self) -> None:
        c = MSSClamp(device=self.device, interface=self.segment, mss=1240)
        c.full_clean()
        c.save()
        self.assertEqual(
            list(MSSClamp.objects.filter(device=self.device).values_list("interface__name", "mss")),
            [("HOME_HOSTS", 1240)],
        )

    def test_interface_must_belong_to_device(self) -> None:
        with self.assertRaises(ValidationError) as ctx:
            MSSClamp(device=self.device, interface=self.foreign, mss=1360).full_clean()
        self.assertIn("interface", ctx.exception.message_dict)

    def test_one_clamp_per_interface(self) -> None:
        MSSClamp.objects.create(device=self.device, interface=self.wan, mss=1340)
        with self.assertRaises(IntegrityError), transaction.atomic():
            MSSClamp.objects.create(device=self.device, interface=self.wan, mss=1240)

    def test_mss_bounds(self) -> None:
        for mss in (MSS_MIN, MSS_MAX):
            MSSClamp(device=self.device, interface=self.wan, mss=mss).full_clean()
        for mss in (MSS_MIN - 1, MSS_MAX + 1):
            with self.assertRaises(ValidationError) as ctx:
                MSSClamp(device=self.device, interface=self.wan, mss=mss).full_clean()
            self.assertIn("mss", ctx.exception.message_dict)

    def test_interface_delete_cascades(self) -> None:
        iface = make_interface(self.device, "bge5")
        MSSClamp.objects.create(device=self.device, interface=iface, mss=1400)
        iface.delete()
        self.assertFalse(MSSClamp.objects.filter(interface__name="bge5").exists())

    def test_device_delete_cascades(self) -> None:
        device = create_test_device("fw3")
        MSSClamp.objects.create(device=device, interface=make_interface(device, "igb0"), mss=1400)
        device.delete()
        self.assertFalse(MSSClamp.objects.filter(device__name="fw3").exists())


class MSSClampViewTest(
    ViewTestCases.GetObjectViewTestCase,
    ViewTestCases.GetObjectChangelogViewTestCase,
    ViewTestCases.CreateObjectViewTestCase,
    ViewTestCases.EditObjectViewTestCase,
    ViewTestCases.DeleteObjectViewTestCase,
    ViewTestCases.ListObjectsViewTestCase,
    ViewTestCases.BulkDeleteObjectsViewTestCase,
):
    form_data: ClassVar[dict[str, Any]]
    model: type[Model] = MSSClamp

    def _get_base_url(self):
        return "plugins:netbox_pf:mssclamp_{}"

    @classmethod
    def setUpTestData(cls) -> None:
        device = create_test_device("fw1")
        ifaces = [make_interface(device, name) for name in ("igb0", "igb1", "igb2", "igb3")]
        MSSClamp.objects.bulk_create(
            [
                MSSClamp(device=device, interface=ifaces[0], mss=1240),
                MSSClamp(device=device, interface=ifaces[1], mss=1340),
                MSSClamp(device=device, interface=ifaces[2], mss=1360),
            ]
        )
        cls.form_data = {"device": device.pk, "interface": ifaces[3].pk, "mss": 1400, "description": "new"}
