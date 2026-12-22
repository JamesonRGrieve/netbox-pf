# SPDX-License-Identifier: AGPL-3.0-or-later
"""FirewallRule gets NetBox's own owner (users.Owner, as core's primary models have) and a review date
(batch 3, card 593)."""
from __future__ import annotations

from typing import TYPE_CHECKING

import django.db.models.deletion
from django.db import migrations, models

if TYPE_CHECKING:
    from django.db.migrations.operations.base import Operation


class Migration(migrations.Migration):
    dependencies: list[tuple[str, str]] = [
        ("netbox_pf", "0010_natsettings"),
        ("users", "0015_owner"),
    ]

    operations: list[Operation] = [
        migrations.AddField(
            model_name="firewallrule",
            name="owner",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="+",
                to="users.owner",
            ),
        ),
        migrations.AddField(
            model_name="firewallrule",
            name="review_due",
            field=models.DateField(
                blank=True,
                help_text="When the rule's owner next confirms it is still needed.",
                null=True,
                verbose_name="review due",
            ),
        ),
    ]
