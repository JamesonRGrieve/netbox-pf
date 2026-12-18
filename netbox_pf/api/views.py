# SPDX-License-Identifier: AGPL-3.0-or-later
from netbox.api.viewsets import NetBoxModelViewSet

from .. import filtersets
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
from .serializers import (
    AliasSerializer,
    FirewallCategorySerializer,
    FirewallRuleSerializer,
    GatewayGroupMemberSerializer,
    GatewayGroupSerializer,
    GatewaySerializer,
    ManagementACLSerializer,
    MSSClampSerializer,
    NATRuleSerializer,
    NATSettingsSerializer,
    ResolverZoneSerializer,
)


class AliasViewSet(NetBoxModelViewSet):
    queryset = Alias.objects.prefetch_related("tags")
    serializer_class = AliasSerializer
    filterset_class = filtersets.AliasFilterSet


class FirewallRuleViewSet(NetBoxModelViewSet):
    queryset = FirewallRule.objects.prefetch_related("device", "source_alias", "destination_alias", "tags")
    serializer_class = FirewallRuleSerializer
    filterset_class = filtersets.FirewallRuleFilterSet


class NATRuleViewSet(NetBoxModelViewSet):
    queryset = NATRule.objects.prefetch_related("device", "tags")
    serializer_class = NATRuleSerializer
    filterset_class = filtersets.NATRuleFilterSet


class FirewallCategoryViewSet(NetBoxModelViewSet):
    queryset = FirewallCategory.objects.prefetch_related("device", "tags")
    serializer_class = FirewallCategorySerializer
    filterset_class = filtersets.FirewallCategoryFilterSet


class GatewayViewSet(NetBoxModelViewSet):
    queryset = Gateway.objects.prefetch_related("device", "tags")
    serializer_class = GatewaySerializer
    filterset_class = filtersets.GatewayFilterSet


class GatewayGroupViewSet(NetBoxModelViewSet):
    queryset = GatewayGroup.objects.prefetch_related("device", "tags")
    serializer_class = GatewayGroupSerializer
    filterset_class = filtersets.GatewayGroupFilterSet


class GatewayGroupMemberViewSet(NetBoxModelViewSet):
    queryset = GatewayGroupMember.objects.prefetch_related("group", "gateway", "tags")
    serializer_class = GatewayGroupMemberSerializer
    filterset_class = filtersets.GatewayGroupMemberFilterSet


class ManagementACLViewSet(NetBoxModelViewSet):
    queryset = ManagementACL.objects.prefetch_related("device", "tags")
    serializer_class = ManagementACLSerializer
    filterset_class = filtersets.ManagementACLFilterSet


class MSSClampViewSet(NetBoxModelViewSet):
    queryset = MSSClamp.objects.prefetch_related("device", "interface", "tags")
    serializer_class = MSSClampSerializer
    filterset_class = filtersets.MSSClampFilterSet


class ResolverZoneViewSet(NetBoxModelViewSet):
    queryset = ResolverZone.objects.prefetch_related("device", "zone", "tags")
    serializer_class = ResolverZoneSerializer
    filterset_class = filtersets.ResolverZoneFilterSet


class NATSettingsViewSet(NetBoxModelViewSet):
    queryset = NATSettings.objects.prefetch_related("device", "tags")
    serializer_class = NATSettingsSerializer
    filterset_class = filtersets.NATSettingsFilterSet
