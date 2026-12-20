# SPDX-License-Identifier: AGPL-3.0-or-later
"""ManagementACL pages (list, detail, add, edit, delete) against a real DB (no mocks)."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, ClassVar

from django.test import TestCase
from utilities.testing import ViewTestCases, create_test_device

from netbox_pf.forms import ManagementACLForm
from netbox_pf.models import ManagementACL

if TYPE_CHECKING:
    from django.db.models import Model


class ManagementACLViewTest(
    ViewTestCases.GetObjectViewTestCase,
    ViewTestCases.GetObjectChangelogViewTestCase,
    ViewTestCases.CreateObjectViewTestCase,
    ViewTestCases.EditObjectViewTestCase,
    ViewTestCases.DeleteObjectViewTestCase,
    ViewTestCases.ListObjectsViewTestCase,
    ViewTestCases.BulkDeleteObjectsViewTestCase,
):
    form_data: ClassVar[dict[str, Any]]
    model: type[Model] = ManagementACL
    # NetBox's helper compares a JSON column with the raw form text; ManagementACLFormTest checks the stored list.
    validation_excluded_fields: ClassVar[list[str]] = ["interfaces"]

    def _get_base_url(self) -> str:
        return "plugins:netbox_pf:managementacl_{}"

    @classmethod
    def setUpTestData(cls) -> None:
        device = create_test_device("acl-fw")
        ManagementACL.objects.bulk_create(
            [ManagementACL(device=device, source_network=f"192.0.2.{i * 16}/28", interfaces=["lan"]) for i in range(3)]
        )
        cls.form_data = {
            "device": create_test_device("acl-fw-new").pk,
            "source_network": "198.51.100.0/24",
            "interfaces": "wan,lan",
            "description": "new",
        }


class ManagementACLFormTest(TestCase):
    def test_interfaces_are_a_list_and_may_be_cleared(self) -> None:
        acl = ManagementACL.objects.create(
            device=create_test_device("acl-form"), source_network="192.0.2.0/24", interfaces=["wan"]
        )
        data = {"device": acl.device.pk, "source_network": acl.source_network}
        for text, stored in (("wan, opt1", ["wan", "opt1"]), ("", [])):
            with self.subTest(text=text):
                form = ManagementACLForm({**data, "interfaces": text}, instance=acl)
                self.assertTrue(form.is_valid(), form.errors)
                form.save()
                acl.refresh_from_db()
                self.assertEqual(acl.interfaces, stored)
