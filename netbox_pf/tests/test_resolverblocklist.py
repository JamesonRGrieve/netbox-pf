# SPDX-License-Identifier: AGPL-3.0-or-later
"""ResolverBlocklist model + UI view tests against a real DB (no mocks): str/url, the reverse accessor,
domain validation and normalisation, one list per (device, name), the device cascade, and the generic
object views."""
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.utils import IntegrityError
from django.test import TestCase
from utilities.testing import ViewTestCases, create_test_device

from netbox_pf.models import ResolverBlocklist


class ResolverBlocklistModelTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.device = create_test_device("fw1")

    def test_create_str_url(self):
        bl = ResolverBlocklist.objects.create(device=self.device, name="TRACKERS", domains=["tracker.example.org"])
        self.assertEqual(str(bl), f"{self.device}: TRACKERS")
        self.assertIn("/plugins/pf/resolver-blocklists/", bl.get_absolute_url())
        self.assertFalse(bl.wildcard)

    def test_reverse_accessor(self):
        ResolverBlocklist.objects.create(device=self.device, name="A", domains=["a.example.org"])
        ResolverBlocklist.objects.create(device=self.device, name="B", domains=["b.example.org"], wildcard=True)
        self.assertEqual(set(self.device.resolver_blocklists.values_list("name", flat=True)), {"A", "B"})

    def test_clean_dedupes_and_sorts(self):
        bl = ResolverBlocklist(device=self.device, name="T", domains=["b.example.org", "a.example.org", "b.example.org"])
        bl.full_clean()
        self.assertEqual(bl.domains, ["a.example.org", "b.example.org"])

    def test_rejects_invalid_domains(self):
        for bad in ("Upper.Example.org", "trailing.dot.", "spa ce.org", "-lead.example.org", "a" * 64 + ".org", "x/y"):
            with self.subTest(bad=bad), self.assertRaises(ValidationError):
                ResolverBlocklist(device=self.device, name="T", domains=[bad]).full_clean()

    def test_accepts_tracker_style_names(self):
        bl = ResolverBlocklist(device=self.device, name="T", domains=["1337.abcvg.info", "tracker-zhuqiy.dgj055.icu", "t_1.example.org"])
        bl.full_clean()

    def test_rejects_empty(self):
        with self.assertRaises(ValidationError):
            ResolverBlocklist(device=self.device, name="T", domains=[]).full_clean()

    def test_unique_device_name(self):
        ResolverBlocklist.objects.create(device=self.device, name="T", domains=["a.example.org"])
        with self.assertRaises(IntegrityError), transaction.atomic():
            ResolverBlocklist.objects.create(device=self.device, name="T", domains=["b.example.org"])

    def test_same_name_on_another_device(self):
        ResolverBlocklist.objects.create(device=self.device, name="T", domains=["a.example.org"])
        ResolverBlocklist.objects.create(device=create_test_device("fw2"), name="T", domains=["a.example.org"])
        self.assertEqual(ResolverBlocklist.objects.filter(name="T").count(), 2)

    def test_device_delete_cascades(self):
        device = create_test_device("fw3")
        ResolverBlocklist.objects.create(device=device, name="T", domains=["a.example.org"])
        device.delete()
        self.assertFalse(ResolverBlocklist.objects.filter(device__name="fw3").exists())


class ResolverBlocklistViewTest(
    ViewTestCases.GetObjectViewTestCase,
    ViewTestCases.GetObjectChangelogViewTestCase,
    ViewTestCases.CreateObjectViewTestCase,
    ViewTestCases.EditObjectViewTestCase,
    ViewTestCases.DeleteObjectViewTestCase,
    ViewTestCases.ListObjectsViewTestCase,
    ViewTestCases.BulkDeleteObjectsViewTestCase,
):
    model = ResolverBlocklist

    def _get_base_url(self):
        return "plugins:netbox_pf:resolverblocklist_{}"

    @classmethod
    def setUpTestData(cls):
        device = create_test_device("fw1")
        ResolverBlocklist.objects.bulk_create([
            ResolverBlocklist(device=device, name=f"L{i}", domains=[f"d{i}.example.org"]) for i in range(3)
        ])
        cls.form_data = {"device": device.pk, "name": "NEW", "domains": "a.example.org,b.example.org", "wildcard": True, "description": "new"}
