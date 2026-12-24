# SPDX-License-Identifier: AGPL-3.0-or-later

from __future__ import annotations

from dcim.api.serializers import DeviceSerializer, InterfaceSerializer
from netbox.api.serializers import NetBoxModelSerializer
from netbox_dns.api.serializers import ZoneSerializer
from rest_framework import serializers
from users.api.serializers_.mixins import OwnerMixin

from ..models import (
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


class AliasSerializer(NetBoxModelSerializer):
    url: serializers.HyperlinkedIdentityField = serializers.HyperlinkedIdentityField(
        view_name="plugins-api:netbox_pf-api:alias-detail"
    )

    class Meta:
        model = Alias
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
            "name",
            "type",
            "content",
            "detail",
            "description",
            "advanced",
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "name", "type")


class FirewallRuleSerializer(OwnerMixin, NetBoxModelSerializer):
    url: serializers.HyperlinkedIdentityField = serializers.HyperlinkedIdentityField(
        view_name="plugins-api:netbox_pf-api:firewallrule-detail"
    )
    device: DeviceSerializer = DeviceSerializer(nested=True)
    source_alias: AliasSerializer = AliasSerializer(nested=True, required=False, allow_null=True)
    destination_alias: AliasSerializer = AliasSerializer(nested=True, required=False, allow_null=True)

    class Meta:
        model = FirewallRule
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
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
            "source_invert",
            "source_port",
            "destination_type",
            "destination",
            "destination_alias",
            "destination_invert",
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
            "description",
            "tracker",
            "uuid",
            "associated_rule_id",
            "advanced",
            "origin",
            "owner",
            "review_due",
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "device", "sequence", "action")


class NATRuleSerializer(NetBoxModelSerializer):
    url: serializers.HyperlinkedIdentityField = serializers.HyperlinkedIdentityField(
        view_name="plugins-api:netbox_pf-api:natrule-detail"
    )
    device: DeviceSerializer = DeviceSerializer(nested=True)

    class Meta:
        model = NATRule
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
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
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "device", "nat_type", "sequence")


class GatewaySerializer(NetBoxModelSerializer):
    url: serializers.HyperlinkedIdentityField = serializers.HyperlinkedIdentityField(
        view_name="plugins-api:netbox_pf-api:gateway-detail"
    )
    device: DeviceSerializer = DeviceSerializer(nested=True)

    class Meta:
        model = Gateway
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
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
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "device", "name")


class GatewayGroupSerializer(NetBoxModelSerializer):
    url: serializers.HyperlinkedIdentityField = serializers.HyperlinkedIdentityField(
        view_name="plugins-api:netbox_pf-api:gatewaygroup-detail"
    )
    device: DeviceSerializer = DeviceSerializer(nested=True)

    class Meta:
        model = GatewayGroup
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
            "device",
            "name",
            "trigger",
            "description",
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "device", "name")


class FirewallCategorySerializer(NetBoxModelSerializer):
    url: serializers.HyperlinkedIdentityField = serializers.HyperlinkedIdentityField(
        view_name="plugins-api:netbox_pf-api:firewallcategory-detail"
    )
    device: DeviceSerializer = DeviceSerializer(nested=True)

    class Meta:
        model = FirewallCategory
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
            "device",
            "name",
            "color",
            "auto",
            "description",
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "device", "name")


class GatewayGroupMemberSerializer(NetBoxModelSerializer):
    url: serializers.HyperlinkedIdentityField = serializers.HyperlinkedIdentityField(
        view_name="plugins-api:netbox_pf-api:gatewaygroupmember-detail"
    )
    group: GatewayGroupSerializer = GatewayGroupSerializer(nested=True)
    gateway: GatewaySerializer = GatewaySerializer(nested=True)

    class Meta:
        model = GatewayGroupMember
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
            "group",
            "gateway",
            "tier",
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "group", "gateway", "tier")


class ManagementACLSerializer(NetBoxModelSerializer):
    url: serializers.HyperlinkedIdentityField = serializers.HyperlinkedIdentityField(
        view_name="plugins-api:netbox_pf-api:managementacl-detail"
    )
    device: DeviceSerializer = DeviceSerializer(nested=True)

    class Meta:
        model = ManagementACL
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
            "device",
            "source_network",
            "interfaces",
            "description",
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "device", "source_network")


class MSSClampSerializer(NetBoxModelSerializer):
    url: serializers.HyperlinkedIdentityField = serializers.HyperlinkedIdentityField(
        view_name="plugins-api:netbox_pf-api:mssclamp-detail"
    )
    device: DeviceSerializer = DeviceSerializer(nested=True)
    interface: InterfaceSerializer = InterfaceSerializer(nested=True)

    class Meta:
        model = MSSClamp
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
            "device",
            "interface",
            "mss",
            "description",
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "device", "interface", "mss")


class ResolverZoneSerializer(NetBoxModelSerializer):
    url: serializers.HyperlinkedIdentityField = serializers.HyperlinkedIdentityField(
        view_name="plugins-api:netbox_pf-api:resolverzone-detail"
    )
    device: DeviceSerializer = DeviceSerializer(nested=True)
    zone: ZoneSerializer = ZoneSerializer(nested=True)

    class Meta:
        model = ResolverZone
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
            "device",
            "zone",
            "description",
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "device", "zone")


class NATSettingsSerializer(NetBoxModelSerializer):
    url: serializers.HyperlinkedIdentityField = serializers.HyperlinkedIdentityField(
        view_name="plugins-api:netbox_pf-api:natsettings-detail"
    )
    device: DeviceSerializer = DeviceSerializer(nested=True)

    class Meta:
        model = NATSettings
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
            "device",
            "outbound_mode",
            "description",
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "device", "outbound_mode")
