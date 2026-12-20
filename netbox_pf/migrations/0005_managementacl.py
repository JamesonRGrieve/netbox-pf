# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations

from typing import TYPE_CHECKING

import django.db.models.deletion
from django.db import migrations, models

if TYPE_CHECKING:
    from django.db.migrations.operations.base import Operation


class Migration(migrations.Migration):

    dependencies: list[tuple[str, str]] = [
        ("dcim", "0001_initial"),
        ("netbox_pf", "0004_firewallcategory"),
    ]

    operations: list[Operation] = [
        migrations.CreateModel(
            name="ManagementACL",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ("created", models.DateTimeField(auto_now_add=True, null=True)),
                ("last_updated", models.DateTimeField(auto_now=True, null=True)),
                ("source_network", models.CharField(max_length=64, help_text="Source CIDR allowed management access.")),
                ("interfaces", models.JSONField(blank=True, default=list, help_text='Interfaces the ACL applies to.')),
                ("description", models.CharField(blank=True, max_length=200)),
                ("device", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="management_acls", to="dcim.device")),
            ],
            options={
                "ordering": ["device", "source_network"],
                "verbose_name": "Management ACL",
            },
        ),
        migrations.AddConstraint(
            model_name="managementacl",
            constraint=models.UniqueConstraint(fields=("device", "source_network"), name="netbox_pf_managementacl_unique_device_source"),
        ),
    ]
