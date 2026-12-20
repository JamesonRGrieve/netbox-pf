# SPDX-License-Identifier: AGPL-3.0-or-later
"""A cleared JSON box on an edit form is stored as an empty object, never as null (no mocks)."""

from __future__ import annotations

from django.test import TestCase

from netbox_pf.forms import AliasForm, FirewallRuleForm, NATRuleForm
from netbox_pf.models import Alias


class ClearedJSONBoxTest(TestCase):
    def test_null_becomes_an_empty_object_and_values_are_kept(self) -> None:
        for form_class, field in (
            (AliasForm, "advanced"),
            (FirewallRuleForm, "advanced"),
            (NATRuleForm, "advanced"),
        ):
            with self.subTest(form=form_class.__name__):
                form = form_class()
                for submitted, stored in ((None, {}), ({"a": 1}, {"a": 1})):
                    form.cleaned_data = {field: submitted}
                    self.assertEqual(getattr(form, f"clean_{field}")(), stored)

    def test_a_cleared_box_saves(self) -> None:
        alias = Alias.objects.create(name="cleared", type="host", content="192.0.2.1", advanced={"proto": "IPv4"})
        form = AliasForm({"name": "cleared", "type": "host", "content": "192.0.2.1", "advanced": ""}, instance=alias)
        self.assertTrue(form.is_valid(), form.errors)
        form.save()
        alias.refresh_from_db()
        self.assertEqual(alias.advanced, {})
