# SPDX-License-Identifier: AGPL-3.0-or-later
from typing import TYPE_CHECKING, Annotated

import strawberry
import strawberry_django
from netbox.graphql.filters import NetBoxModelFilter
from strawberry import ID
from strawberry_django import FilterLookup, StrFilterLookup

from ..models import MSSClamp, ResolverBlocklist, ResolverZone

if TYPE_CHECKING:
    from dcim.graphql.filters import DeviceFilter, InterfaceFilter
    from netbox.graphql.filter_lookups import IntegerLookup
    from netbox_dns.graphql.filters import NetBoxDNSZoneFilter

__all__ = ("MSSClampFilter", "ResolverBlocklistFilter", "ResolverZoneFilter")


@strawberry_django.filter_type(MSSClamp, lookups=True)
class MSSClampFilter(NetBoxModelFilter):
    device: Annotated["DeviceFilter", strawberry.lazy("dcim.graphql.filters")] | None = strawberry_django.filter_field()
    device_id: ID | None = strawberry_django.filter_field()
    interface: Annotated["InterfaceFilter", strawberry.lazy("dcim.graphql.filters")] | None = (
        strawberry_django.filter_field()
    )
    interface_id: ID | None = strawberry_django.filter_field()
    mss: Annotated["IntegerLookup", strawberry.lazy("netbox.graphql.filter_lookups")] | None = (
        strawberry_django.filter_field()
    )
    description: StrFilterLookup[str] | None = strawberry_django.filter_field()


@strawberry_django.filter_type(ResolverZone, lookups=True)
class ResolverZoneFilter(NetBoxModelFilter):
    device: Annotated["DeviceFilter", strawberry.lazy("dcim.graphql.filters")] | None = strawberry_django.filter_field()
    device_id: ID | None = strawberry_django.filter_field()
    zone: Annotated["NetBoxDNSZoneFilter", strawberry.lazy("netbox_dns.graphql.filters")] | None = (
        strawberry_django.filter_field()
    )
    zone_id: ID | None = strawberry_django.filter_field()
    description: StrFilterLookup[str] | None = strawberry_django.filter_field()


@strawberry_django.filter_type(ResolverBlocklist, lookups=True)
class ResolverBlocklistFilter(NetBoxModelFilter):
    device: Annotated["DeviceFilter", strawberry.lazy("dcim.graphql.filters")] | None = strawberry_django.filter_field()
    device_id: ID | None = strawberry_django.filter_field()
    name: StrFilterLookup[str] | None = strawberry_django.filter_field()
    wildcard: FilterLookup[bool] | None = strawberry_django.filter_field()
    source: StrFilterLookup[str] | None = strawberry_django.filter_field()
    description: StrFilterLookup[str] | None = strawberry_django.filter_field()
