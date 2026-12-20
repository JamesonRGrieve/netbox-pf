# SPDX-License-Identifier: AGPL-3.0-or-later
# Hand-authored (NetBox disables makemigrations in production). Verify with:
#   python manage.py makemigrations netbox_pf --check --dry-run   (on a dev/ephemeral NetBox)
from __future__ import annotations

from typing import TYPE_CHECKING

import django.db.models.deletion
import taggit.managers
import utilities.json
from django.db import migrations, models

if TYPE_CHECKING:
    from django.db.migrations.operations.base import Operation


class Migration(migrations.Migration):
    dependencies: list[tuple[str, str]] = [
        ("dcim", "0001_initial"),
        ("extras", "0001_initial"),
        ("netbox_pf", "0003_gateways"),
    ]
    operations: list[Operation] = [
        migrations.CreateModel(
            name="FirewallCategory",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ("created", models.DateTimeField(auto_now_add=True, blank=True, null=True)),
                ("last_updated", models.DateTimeField(auto_now=True, blank=True, null=True)),
                ("custom_field_data", models.JSONField(blank=True, default=dict, encoder=utilities.json.CustomFieldJSONEncoder)),
                ("name", models.CharField(max_length=128)),
                ("color", models.CharField(blank=True, max_length=6)),
                ("auto", models.BooleanField(default=False)),
                ("description", models.CharField(blank=True, max_length=200)),
                ("device", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="firewall_categories", to="dcim.device")),
                ("tags", taggit.managers.TaggableManager(through="extras.TaggedItem", to="extras.Tag")),
            ],
            options={
                "verbose_name": "Firewall Category",
                "verbose_name_plural": "Firewall Categories",
                "ordering": ["device", "name"],
                "constraints": [
                    models.UniqueConstraint(
                        fields=("device", "name"),
                        name="netbox_pf_firewallcategory_unique_device_name",
                    )
                ],
            },
        ),
    ]
