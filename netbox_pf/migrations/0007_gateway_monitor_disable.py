from __future__ import annotations

from typing import TYPE_CHECKING

from django.db import migrations, models

if TYPE_CHECKING:
    from django.db.migrations.operations.base import Operation


class Migration(migrations.Migration):

    dependencies: list[tuple[str, str]] = [
        ("netbox_pf", "0006_managementacl_netboxmodel_fields"),
    ]

    operations: list[Operation] = [
        migrations.AddField(
            model_name="gateway",
            name="monitor_disable",
            field=models.BooleanField(
                default=False,
                help_text="Disable dpinger health monitoring (pfSense monitor_disable / OPNsense "
                "disable monitoring) — for a gateway whose next-hop does not answer ICMP, e.g. a "
                "WG tunnel peer.",
            ),
        ),
    ]
