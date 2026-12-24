# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations

from typing import TYPE_CHECKING, Any

import django_filters
from dcim.models import Device, Interface
from django.db.models import Q
from django.utils.timezone import localdate
from netbox.filtersets import NetBoxModelFilterSet
from netbox_dns.models import Zone
from users.filterset_mixins import OwnerFilterMixin

if TYPE_CHECKING:
    from django.db.models import QuerySet

from .choices import (
    AliasTypeChoices,
    EndpointTypeChoices,
    FirewallActionChoices,
    NATTypeChoices,
    OutboundNATModeChoices,
    RuleOriginChoices,
)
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


class AliasFilterSet(NetBoxModelFilterSet):
    # Choice fields are multi-value (`?type=host&type=network`), like the FK filters below.
    type: django_filters.MultipleChoiceFilter = django_filters.MultipleChoiceFilter(choices=AliasTypeChoices)

    class Meta:
        model = Alias
        fields: tuple[str, ...] = ("id", "name", "type")

    def search(self, queryset: QuerySet[Any], name: str, value: str) -> QuerySet[Any]:
        return queryset.filter(Q(name__icontains=value) | Q(content__icontains=value) | Q(description__icontains=value))


class FirewallRuleFilterSet(OwnerFilterMixin, NetBoxModelFilterSet):
    # Explicit FK filters: django-filter does NOT derive `<fk>_id` from a bare FK in
    # Meta.fields, so `?device_id=` was silently ignored (returned all rules). NetBox
    # convention is `<fk>_id` (by PK) + `<fk>` (by natural key).
    device_id: django_filters.ModelMultipleChoiceFilter = django_filters.ModelMultipleChoiceFilter(
        field_name="device",
        queryset=Device.objects.all(),
        label="Device (ID)",
    )
    device: django_filters.ModelMultipleChoiceFilter = django_filters.ModelMultipleChoiceFilter(
        field_name="device__name",
        to_field_name="name",
        queryset=Device.objects.all(),
        label="Device (name)",
    )
    source_alias_id: django_filters.ModelMultipleChoiceFilter = django_filters.ModelMultipleChoiceFilter(
        field_name="source_alias",
        queryset=Alias.objects.all(),
        label="Source alias (ID)",
    )
    destination_alias_id: django_filters.ModelMultipleChoiceFilter = django_filters.ModelMultipleChoiceFilter(
        field_name="destination_alias",
        queryset=Alias.objects.all(),
        label="Destination alias (ID)",
    )
    action: django_filters.MultipleChoiceFilter = django_filters.MultipleChoiceFilter(choices=FirewallActionChoices)
    source_type: django_filters.MultipleChoiceFilter = django_filters.MultipleChoiceFilter(choices=EndpointTypeChoices)
    destination_type: django_filters.MultipleChoiceFilter = django_filters.MultipleChoiceFilter(
        choices=EndpointTypeChoices
    )
    review_overdue: django_filters.BooleanFilter = django_filters.BooleanFilter(
        method="filter_review_overdue", label="Review overdue"
    )
    origin: django_filters.MultipleChoiceFilter = django_filters.MultipleChoiceFilter(choices=RuleOriginChoices)

    class Meta:
        model = FirewallRule
        fields: tuple[str, ...] = (
            "id",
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
            "destination_type",
            "destination",
            "gateway",
            "log",
            "tag",
            "tagged",
            "os",
            "tracker",
            "uuid",
            "review_due",
        )

    def filter_review_overdue(self, queryset: QuerySet[Any], name: str, value: bool) -> QuerySet[Any]:
        """Yes: rules whose review date has passed. No: rules with no review date or one still ahead.

        django-filter never calls a method filter with an empty value, so value is always a bool here.
        """
        overdue = Q(review_due__lt=localdate())
        return queryset.filter(overdue) if value else queryset.exclude(overdue)

    def search(self, queryset: QuerySet[Any], name: str, value: str) -> QuerySet[Any]:
        return queryset.filter(
            Q(description__icontains=value)
            | Q(interface__icontains=value)
            | Q(source__icontains=value)
            | Q(destination__icontains=value)
            | Q(gateway__icontains=value)
        )


class NATRuleFilterSet(NetBoxModelFilterSet):
    device_id: django_filters.ModelMultipleChoiceFilter = django_filters.ModelMultipleChoiceFilter(
        field_name="device",
        queryset=Device.objects.all(),
        label="Device (ID)",
    )
    device: django_filters.ModelMultipleChoiceFilter = django_filters.ModelMultipleChoiceFilter(
        field_name="device__name",
        to_field_name="name",
        queryset=Device.objects.all(),
        label="Device (name)",
    )
    nat_type: django_filters.MultipleChoiceFilter = django_filters.MultipleChoiceFilter(choices=NATTypeChoices)

    class Meta:
        model = NATRule
        fields: tuple[str, ...] = (
            "id",
            "nat_type",
            "sequence",
            "disabled",
            "interface",
            "ipprotocol",
            "protocol",
            "source",
            "destination",
            "target",
            "description",
        )

    def search(self, queryset: QuerySet[Any], name: str, value: str) -> QuerySet[Any]:
        return queryset.filter(
            Q(description__icontains=value)
            | Q(interface__icontains=value)
            | Q(source__icontains=value)
            | Q(destination__icontains=value)
            | Q(target__icontains=value)
        )


class FirewallCategoryFilterSet(NetBoxModelFilterSet):
    device_id: django_filters.ModelMultipleChoiceFilter = django_filters.ModelMultipleChoiceFilter(
        field_name="device", queryset=Device.objects.all(), label="Device (ID)"
    )
    device: django_filters.ModelMultipleChoiceFilter = django_filters.ModelMultipleChoiceFilter(
        field_name="device__name", to_field_name="name", queryset=Device.objects.all(), label="Device (name)"
    )

    class Meta:
        model = FirewallCategory
        fields: tuple[str, ...] = ("id", "name", "color", "auto")

    def search(self, queryset: QuerySet[Any], name: str, value: str) -> QuerySet[Any]:
        return queryset.filter(Q(name__icontains=value) | Q(description__icontains=value))


class GatewayFilterSet(NetBoxModelFilterSet):
    device_id: django_filters.ModelMultipleChoiceFilter = django_filters.ModelMultipleChoiceFilter(
        field_name="device", queryset=Device.objects.all(), label="Device (ID)"
    )
    device: django_filters.ModelMultipleChoiceFilter = django_filters.ModelMultipleChoiceFilter(
        field_name="device__name", to_field_name="name", queryset=Device.objects.all(), label="Device (name)"
    )

    class Meta:
        model = Gateway
        fields: tuple[str, ...] = (
            "id",
            "name",
            "interface",
            "address",
            "ipprotocol",
            "priority",
            "default_gateway",
            "disabled",
        )

    def search(self, queryset: QuerySet[Any], name: str, value: str) -> QuerySet[Any]:
        return queryset.filter(
            Q(name__icontains=value) | Q(interface__icontains=value) | Q(description__icontains=value)
        )


class GatewayGroupFilterSet(NetBoxModelFilterSet):
    device_id: django_filters.ModelMultipleChoiceFilter = django_filters.ModelMultipleChoiceFilter(
        field_name="device", queryset=Device.objects.all(), label="Device (ID)"
    )
    device: django_filters.ModelMultipleChoiceFilter = django_filters.ModelMultipleChoiceFilter(
        field_name="device__name", to_field_name="name", queryset=Device.objects.all(), label="Device (name)"
    )

    class Meta:
        model = GatewayGroup
        fields: tuple[str, ...] = ("id", "name", "trigger")

    def search(self, queryset: QuerySet[Any], name: str, value: str) -> QuerySet[Any]:
        return queryset.filter(Q(name__icontains=value) | Q(description__icontains=value))


class GatewayGroupMemberFilterSet(NetBoxModelFilterSet):
    group_id: django_filters.ModelMultipleChoiceFilter = django_filters.ModelMultipleChoiceFilter(
        field_name="group", queryset=GatewayGroup.objects.all(), label="Group (ID)"
    )
    gateway_id: django_filters.ModelMultipleChoiceFilter = django_filters.ModelMultipleChoiceFilter(
        field_name="gateway", queryset=Gateway.objects.all(), label="Gateway (ID)"
    )

    class Meta:
        model = GatewayGroupMember
        fields: tuple[str, ...] = ("id", "tier")

    def search(self, queryset: QuerySet[Any], name: str, value: str) -> QuerySet[Any]:
        return queryset.filter(Q(group__name__icontains=value) | Q(gateway__name__icontains=value))


class ManagementACLFilterSet(NetBoxModelFilterSet):
    device_id: django_filters.ModelMultipleChoiceFilter = django_filters.ModelMultipleChoiceFilter(
        field_name="device", queryset=Device.objects.all(), label="Device (ID)"
    )

    class Meta:
        model = ManagementACL
        fields: tuple[str, ...] = ("id", "source_network")

    def search(self, queryset: QuerySet[Any], name: str, value: str) -> QuerySet[Any]:
        return queryset.filter(Q(source_network__icontains=value) | Q(device__name__icontains=value))


class MSSClampFilterSet(NetBoxModelFilterSet):
    device_id: django_filters.ModelMultipleChoiceFilter = django_filters.ModelMultipleChoiceFilter(
        field_name="device", queryset=Device.objects.all(), label="Device (ID)"
    )
    device: django_filters.ModelMultipleChoiceFilter = django_filters.ModelMultipleChoiceFilter(
        field_name="device__name", to_field_name="name", queryset=Device.objects.all(), label="Device (name)"
    )
    interface_id: django_filters.ModelMultipleChoiceFilter = django_filters.ModelMultipleChoiceFilter(
        field_name="interface", queryset=Interface.objects.all(), label="Interface (ID)"
    )

    class Meta:
        model = MSSClamp
        fields: tuple[str, ...] = ("id", "mss", "description")

    def search(self, queryset: QuerySet[Any], name: str, value: str) -> QuerySet[Any]:
        return queryset.filter(
            Q(interface__name__icontains=value) | Q(device__name__icontains=value) | Q(description__icontains=value)
        )


class ResolverZoneFilterSet(NetBoxModelFilterSet):
    device_id: django_filters.ModelMultipleChoiceFilter = django_filters.ModelMultipleChoiceFilter(
        field_name="device", queryset=Device.objects.all(), label="Device (ID)"
    )
    device: django_filters.ModelMultipleChoiceFilter = django_filters.ModelMultipleChoiceFilter(
        field_name="device__name", to_field_name="name", queryset=Device.objects.all(), label="Device (name)"
    )
    zone_id: django_filters.ModelMultipleChoiceFilter = django_filters.ModelMultipleChoiceFilter(
        field_name="zone", queryset=Zone.objects.all(), label="Zone (ID)"
    )
    zone: django_filters.ModelMultipleChoiceFilter = django_filters.ModelMultipleChoiceFilter(
        field_name="zone__name", to_field_name="name", queryset=Zone.objects.all(), label="Zone (name)"
    )

    class Meta:
        model = ResolverZone
        fields: tuple[str, ...] = ("id", "description")

    def search(self, queryset: QuerySet[Any], name: str, value: str) -> QuerySet[Any]:
        return queryset.filter(
            Q(zone__name__icontains=value) | Q(device__name__icontains=value) | Q(description__icontains=value)
        )


class NATSettingsFilterSet(NetBoxModelFilterSet):
    device_id: django_filters.ModelMultipleChoiceFilter = django_filters.ModelMultipleChoiceFilter(
        field_name="device", queryset=Device.objects.all(), label="Device (ID)"
    )
    device: django_filters.ModelMultipleChoiceFilter = django_filters.ModelMultipleChoiceFilter(
        field_name="device__name", to_field_name="name", queryset=Device.objects.all(), label="Device (name)"
    )
    outbound_mode: django_filters.MultipleChoiceFilter = django_filters.MultipleChoiceFilter(
        choices=OutboundNATModeChoices
    )

    class Meta:
        model = NATSettings
        fields: tuple[str, ...] = ("id", "description")

    def search(self, queryset: QuerySet[Any], name: str, value: str) -> QuerySet[Any]:
        return queryset.filter(Q(device__name__icontains=value) | Q(description__icontains=value))
