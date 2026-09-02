from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("netbox_pf", "0006_managementacl_netboxmodel_fields"),
    ]

    operations = [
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
