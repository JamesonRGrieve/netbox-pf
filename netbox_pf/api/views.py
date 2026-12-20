# SPDX-License-Identifier: AGPL-3.0-or-later

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from rest_framework.serializers import BaseSerializer
    from utilities.querysets import RestrictedQuerySet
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
    queryset: RestrictedQuerySet[Alias, Alias] = Alias.objects.prefetch_related("tags")
    serializer_class: type[BaseSerializer] | None = AliasSerializer
    filterset_class = filtersets.AliasFilterSet


class FirewallRuleViewSet(NetBoxModelViewSet):
    queryset: RestrictedQuerySet[FirewallRule, FirewallRule] = FirewallRule.objects.prefetch_related(
        "device", "source_alias", "destination_alias", "tags"
    )
    serializer_class: type[BaseSerializer] | None = FirewallRuleSerializer
    filterset_class = filtersets.FirewallRuleFilterSet


class NATRuleViewSet(NetBoxModelViewSet):
    queryset: RestrictedQuerySet[NATRule, NATRule] = NATRule.objects.prefetch_related("device", "tags")
    serializer_class: type[BaseSerializer] | None = NATRuleSerializer
    filterset_class = filtersets.NATRuleFilterSet


class FirewallCategoryViewSet(NetBoxModelViewSet):
    queryset: RestrictedQuerySet[FirewallCategory, FirewallCategory] = FirewallCategory.objects.prefetch_related(
        "device", "tags"
    )
    serializer_class: type[BaseSerializer] | None = FirewallCategorySerializer
    filterset_class = filtersets.FirewallCategoryFilterSet


class GatewayViewSet(NetBoxModelViewSet):
    queryset: RestrictedQuerySet[Gateway, Gateway] = Gateway.objects.prefetch_related("device", "tags")
    serializer_class: type[BaseSerializer] | None = GatewaySerializer
    filterset_class = filtersets.GatewayFilterSet


class GatewayGroupViewSet(NetBoxModelViewSet):
    queryset: RestrictedQuerySet[GatewayGroup, GatewayGroup] = GatewayGroup.objects.prefetch_related("device", "tags")
    serializer_class: type[BaseSerializer] | None = GatewayGroupSerializer
    filterset_class = filtersets.GatewayGroupFilterSet


class GatewayGroupMemberViewSet(NetBoxModelViewSet):
    queryset: RestrictedQuerySet[GatewayGroupMember, GatewayGroupMember] = GatewayGroupMember.objects.prefetch_related(
        "group", "gateway", "tags"
    )
    serializer_class: type[BaseSerializer] | None = GatewayGroupMemberSerializer
    filterset_class = filtersets.GatewayGroupMemberFilterSet


class ManagementACLViewSet(NetBoxModelViewSet):
    queryset: RestrictedQuerySet[ManagementACL, ManagementACL] = ManagementACL.objects.prefetch_related(
        "device", "tags"
    )
    serializer_class: type[BaseSerializer] | None = ManagementACLSerializer
    filterset_class = filtersets.ManagementACLFilterSet


class MSSClampViewSet(NetBoxModelViewSet):
    queryset: RestrictedQuerySet[MSSClamp, MSSClamp] = MSSClamp.objects.prefetch_related("device", "interface", "tags")
    serializer_class: type[BaseSerializer] | None = MSSClampSerializer
    filterset_class = filtersets.MSSClampFilterSet


class ResolverZoneViewSet(NetBoxModelViewSet):
    queryset: RestrictedQuerySet[ResolverZone, ResolverZone] = ResolverZone.objects.prefetch_related(
        "device", "zone", "tags"
    )
    serializer_class: type[BaseSerializer] | None = ResolverZoneSerializer
    filterset_class = filtersets.ResolverZoneFilterSet


class NATSettingsViewSet(NetBoxModelViewSet):
    queryset: RestrictedQuerySet[NATSettings, NATSettings] = NATSettings.objects.prefetch_related("device", "tags")
    serializer_class: type[BaseSerializer] | None = NATSettingsSerializer
    filterset_class = filtersets.NATSettingsFilterSet
