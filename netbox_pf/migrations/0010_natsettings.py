# SPDX-License-Identifier: AGPL-3.0-or-later
"""NATSettings: a firewall's device-wide NAT settings (outbound NAT mode), the typed home of the
pf_outbound_nat_mode device custom field (N1, card 593)."""
from __future__ import annotations

from typing import TYPE_CHECKING

import django.db.models.deletion
import netbox.models.deletion
import taggit.managers
import utilities.json
from django.db import migrations, models

if TYPE_CHECKING:
    from django.db.migrations.operations.base import Operation


class Migration(migrations.Migration):

    dependencies: list[tuple[str, str]] = [
        ("dcim", "0234_cablepath_nodes_index"),
        ("extras", "0138_customfieldchoiceset_choice_colors"),
        ("netbox_pf", "0009_resolverzone"),
    ]

    operations: list[Operation] = [
        migrations.CreateModel(
            name="NATSettings",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ("created", models.DateTimeField(auto_now_add=True, null=True)),
                ("last_updated", models.DateTimeField(auto_now=True, null=True)),
                ("custom_field_data", models.JSONField(blank=True, default=dict, encoder=utilities.json.CustomFieldJSONEncoder)),
                ("outbound_mode", models.CharField(blank=True, help_text="Outbound NAT mode. Blank = leave the box's mode untouched.", max_length=16)),
                ("description", models.CharField(blank=True, max_length=200)),
                ("device", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="pf_nat_settings", to="dcim.device")),
                ("tags", taggit.managers.TaggableManager(through="extras.TaggedItem", to="extras.Tag")),
            ],
            options={"verbose_name": "NAT settings", "verbose_name_plural": "NAT settings", "ordering": ("device",)},
            bases=(netbox.models.deletion.DeleteMixin, models.Model),
        ),
    ]
