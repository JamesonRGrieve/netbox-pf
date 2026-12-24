# SPDX-License-Identifier: AGPL-3.0-or-later

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

import django_tables2 as tables
from django.db.models import Model
from netbox.tables import NetBoxTable, columns

from .models import (
    Alias,
    FirewallCategory,
    FirewallRule,
    Gateway,
    GatewayGroup,
    GatewayGroupMember,
    ManagementACL,
    MSSClamp,
    NATRule,
    NATSettings,
    ResolverZone,
)


class AliasTable(NetBoxTable):
    name: Any = tables.Column(linkify=True)
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_pf:alias_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = Alias
        fields: Sequence[str] = (
            "pk",
            "id",
            "name",
            "type",
            "content",
            "detail",
            "description",
            "advanced",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = ("name", "type", "description")


class FirewallRuleTable(NetBoxTable):
    device: tables.Column = tables.Column(linkify=True)
    sequence: Any = tables.Column(linkify=True)
    action: columns.ChoiceFieldColumn = columns.ChoiceFieldColumn()
    source_alias: tables.Column = tables.Column(linkify=True)
    destination_alias: tables.Column = tables.Column(linkify=True)
    owner: tables.Column = tables.Column(linkify=True)
    review_due: columns.DateColumn = columns.DateColumn()
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_pf:firewallrule_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = FirewallRule
        fields: Sequence[str] = (
            "pk",
            "id",
            "device",
            "sequence",
            "action",
            "disabled",
            "quick",
            "interface",
            "floating",
            "direction",
            "ipprotocol",
            "protocol",
            "source_type",
            "source",
            "source_alias",
            "source_port",
            "destination_type",
            "destination",
            "destination_alias",
            "destination_port",
            "gateway",
            "log",
            "statetype",
            "sched",
            "tcpflags",
            "icmptype",
            "reply_to",
            "tag",
            "tagged",
            "os",
            "tracker",
            "uuid",
            "associated_rule_id",
            "origin",
            "owner",
            "review_due",
            "description",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = (
            "device",
            "sequence",
            "action",
            "interface",
            "protocol",
            "source",
            "destination",
            "destination_port",
            "description",
        )


class NATRuleTable(NetBoxTable):
    device: tables.Column = tables.Column(linkify=True)
    nat_type: columns.ChoiceFieldColumn = columns.ChoiceFieldColumn()
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_pf:natrule_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = NATRule
        fields: Sequence[str] = (
            "pk",
            "id",
            "device",
            "nat_type",
            "sequence",
            "disabled",
            "interface",
            "ipprotocol",
            "protocol",
            "source",
            "source_port",
            "destination",
            "destination_port",
            "target",
            "local_port",
            "target_subnet",
            "external",
            "nat_port",
            "static_nat_port",
            "nonat",
            "nordr",
            "nosync",
            "natreflection",
            "poolopts",
            "associated_rule_id",
            "description",
            "advanced",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = (
            "id",
            "device",
            "nat_type",
            "sequence",
            "interface",
            "protocol",
            "source",
            "destination",
            "destination_port",
            "target",
            "local_port",
            "description",
        )


class FirewallCategoryTable(NetBoxTable):
    device: tables.Column = tables.Column(linkify=True)
    name: Any = tables.Column(linkify=True)
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_pf:firewallcategory_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = FirewallCategory
        fields: Sequence[str] = (
            "pk",
            "id",
            "device",
            "name",
            "color",
            "auto",
            "description",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = ("device", "name", "color", "auto", "description")


class GatewayTable(NetBoxTable):
    device: tables.Column = tables.Column(linkify=True)
    name: Any = tables.Column(linkify=True)
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_pf:gateway_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = Gateway
        fields: Sequence[str] = (
            "pk",
            "id",
            "device",
            "name",
            "interface",
            "address",
            "ipprotocol",
            "monitor_ip",
            "monitor_disable",
            "weight",
            "priority",
            "far_gateway",
            "default_gateway",
            "disabled",
            "description",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = ("device", "name", "interface", "address", "priority", "default_gateway")


class GatewayGroupTable(NetBoxTable):
    device: tables.Column = tables.Column(linkify=True)
    name: Any = tables.Column(linkify=True)
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_pf:gatewaygroup_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = GatewayGroup
        fields: Sequence[str] = (
            "pk",
            "id",
            "device",
            "name",
            "trigger",
            "description",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = ("device", "name", "trigger")


class GatewayGroupMemberTable(NetBoxTable):
    group: tables.Column = tables.Column(linkify=True)
    gateway: tables.Column = tables.Column(linkify=True)
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_pf:gatewaygroupmember_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = GatewayGroupMember
        fields: Sequence[str] = ("pk", "id", "group", "gateway", "tier", "tags", "created", "last_updated")
        default_columns: Sequence[str] = ("id", "group", "gateway", "tier")


class MSSClampTable(NetBoxTable):
    device: tables.Column = tables.Column(linkify=True)
    interface: tables.Column = tables.Column(linkify=True)
    mss: tables.Column = tables.Column(linkify=True, verbose_name="MSS")
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_pf:mssclamp_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = MSSClamp
        fields: Sequence[str] = (
            "pk",
            "id",
            "device",
            "interface",
            "mss",
            "description",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = ("device", "interface", "mss", "description")


class ResolverZoneTable(NetBoxTable):
    device: tables.Column = tables.Column(linkify=True)
    zone: tables.Column = tables.Column(linkify=True)
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_pf:resolverzone_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = ResolverZone
        fields: Sequence[str] = ("pk", "id", "device", "zone", "description", "tags", "created", "last_updated")
        default_columns: Sequence[str] = ("id", "device", "zone", "description")


class NATSettingsTable(NetBoxTable):
    device: tables.Column = tables.Column(linkify=True)
    outbound_mode: columns.ChoiceFieldColumn = columns.ChoiceFieldColumn()
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_pf:natsettings_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = NATSettings
        fields: Sequence[str] = (
            "pk",
            "id",
            "device",
            "outbound_mode",
            "description",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = ("id", "device", "outbound_mode", "description")


class ManagementACLTable(NetBoxTable):
    device: tables.Column = tables.Column(linkify=True)
    source_network: Any = tables.Column(linkify=True)
    interfaces: columns.ArrayColumn = columns.ArrayColumn(empty_values=(None, "", list[str]()))
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_pf:managementacl_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = ManagementACL
        fields: Sequence[str] = (
            "pk",
            "id",
            "device",
            "source_network",
            "interfaces",
            "description",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = ("device", "source_network", "interfaces", "description")
