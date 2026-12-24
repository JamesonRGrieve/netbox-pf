# SPDX-License-Identifier: AGPL-3.0-or-later

from __future__ import annotations

from netbox.plugins import PluginMenu, PluginMenuButton, PluginMenuItem

from .menuperms import guarded

_rules = PluginMenuItem(
    link="plugins:netbox_pf:firewallrule_list",
    link_text="Firewall Rules",
    buttons=[
        PluginMenuButton("plugins:netbox_pf:firewallrule_add", "Add", "mdi mdi-plus-thick"),
        PluginMenuButton(
            "plugins:netbox_pf:firewallrule_otguard_import",
            "Import the OT guard approved list",
            "mdi mdi-shield-check",
            permissions=["netbox_pf.add_firewallrule", "netbox_pf.change_firewallrule"],
        ),
    ],
)
_nat = PluginMenuItem(
    link="plugins:netbox_pf:natrule_list",
    link_text="NAT Rules",
    buttons=[PluginMenuButton("plugins:netbox_pf:natrule_add", "Add", "mdi mdi-plus-thick")],
)
_aliases = PluginMenuItem(
    link="plugins:netbox_pf:alias_list",
    link_text="Aliases",
    buttons=[PluginMenuButton("plugins:netbox_pf:alias_add", "Add", "mdi mdi-plus-thick")],
)
_categories = PluginMenuItem(
    link="plugins:netbox_pf:firewallcategory_list",
    link_text="Categories",
    buttons=[PluginMenuButton("plugins:netbox_pf:firewallcategory_add", "Add", "mdi mdi-plus-thick")],
)

_mss_clamps = PluginMenuItem(
    link="plugins:netbox_pf:mssclamp_list",
    link_text="MSS Clamps",
    buttons=[PluginMenuButton("plugins:netbox_pf:mssclamp_add", "Add", "mdi mdi-plus-thick")],
)
_nat_settings = PluginMenuItem(
    link="plugins:netbox_pf:natsettings_list",
    link_text="NAT Settings",
    buttons=[PluginMenuButton("plugins:netbox_pf:natsettings_add", "Add", "mdi mdi-plus-thick")],
)
_resolver_zones = PluginMenuItem(
    link="plugins:netbox_pf:resolverzone_list",
    link_text="Resolver Zones",
    buttons=[PluginMenuButton("plugins:netbox_pf:resolverzone_add", "Add", "mdi mdi-plus-thick")],
)

_gateways = PluginMenuItem(
    link="plugins:netbox_pf:gateway_list",
    link_text="Gateways",
    buttons=[PluginMenuButton("plugins:netbox_pf:gateway_add", "Add", "mdi mdi-plus-thick")],
)
_gw_groups = PluginMenuItem(
    link="plugins:netbox_pf:gatewaygroup_list",
    link_text="Gateway Groups",
    buttons=[PluginMenuButton("plugins:netbox_pf:gatewaygroup_add", "Add", "mdi mdi-plus-thick")],
)
_gw_members = PluginMenuItem(
    link="plugins:netbox_pf:gatewaygroupmember_list",
    link_text="Group Members",
    buttons=[PluginMenuButton("plugins:netbox_pf:gatewaygroupmember_add", "Add", "mdi mdi-plus-thick")],
)

_management_acls = PluginMenuItem(
    link="plugins:netbox_pf:managementacl_list",
    link_text="Management ACLs",
    buttons=[PluginMenuButton("plugins:netbox_pf:managementacl_add", "Add", "mdi mdi-plus-thick")],
)

menu: PluginMenu = PluginMenu(
    label="Firewall (pf)",
    groups=(
        ("pf", (_rules, _nat, _nat_settings, _aliases, _categories, _mss_clamps, _management_acls)),
        ("Resolver", (_resolver_zones,)),
        ("Routing", (_gateways, _gw_groups, _gw_members)),
    ),
    icon_class="mdi mdi-firewall",
)
menu = guarded(menu)
