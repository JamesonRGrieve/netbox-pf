# SPDX-License-Identifier: AGPL-3.0-or-later
"""FirewallRule.origin: the list a rule was imported from (the OT guard approved list, #742, card 593)."""
from __future__ import annotations

from typing import TYPE_CHECKING

from django.db import migrations, models

if TYPE_CHECKING:
    from django.db.migrations.operations.base import Operation


class Migration(migrations.Migration):
    dependencies: list[tuple[str, str]] = [("netbox_pf", "0011_firewallrule_owner_review_due")]

    operations: list[Operation] = [
        migrations.AddField(
            model_name="firewallrule",
            name="origin",
            field=models.CharField(
                blank=True,
                choices=[("", "Written here"), ("otguard", "OT guard approved list")],
                default="",
                editable=False,
                help_text=(
                    "The list this rule was imported from; blank when written here. A re-import updates only its own."
                ),
                max_length=16,
                verbose_name="origin",
            ),
        ),
    ]
