# SPDX-License-Identifier: AGPL-3.0-or-later
# 0005 hand-created ManagementACL without the NetBoxModel base fields —
# any full-field SELECT then explodes on the missing custom_field_data
# column (first hit: the lab sandboxify deletion cascade, 2026-08-20).
from __future__ import annotations

from typing import TYPE_CHECKING

import taggit.managers
from django.db import migrations, models

import utilities.json

if TYPE_CHECKING:
    from django.db.migrations.operations.base import Operation


class Migration(migrations.Migration):

    dependencies: list[tuple[str, str]] = [
        ("extras", "0001_initial"),
        ("netbox_pf", "0005_managementacl"),
    ]

    operations: list[Operation] = [
        migrations.AddField(
            model_name="managementacl",
            name="custom_field_data",
            field=models.JSONField(blank=True, default=dict, encoder=utilities.json.CustomFieldJSONEncoder),
        ),
        migrations.AddField(
            model_name="managementacl",
            name="tags",
            field=taggit.managers.TaggableManager(through="extras.TaggedItem", to="extras.Tag"),
        ),
    ]
