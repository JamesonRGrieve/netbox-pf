# SPDX-License-Identifier: AGPL-3.0-or-later
from typing import TYPE_CHECKING, Annotated

import strawberry
import strawberry_django
from netbox.graphql.types import NetBoxObjectType

from ..models import MSSClamp, ResolverBlocklist, ResolverZone
from .filters import MSSClampFilter, ResolverBlocklistFilter, ResolverZoneFilter

if TYPE_CHECKING:
    from dcim.graphql.types import DeviceType, InterfaceType
    from netbox_dns.graphql.types import NetBoxDNSZoneType

__all__ = ("MSSClampType", "ResolverBlocklistType", "ResolverZoneType")


@strawberry_django.type(MSSClamp, fields="__all__", filters=MSSClampFilter, pagination=True)
class MSSClampType(NetBoxObjectType):
    device: Annotated["DeviceType", strawberry.lazy("dcim.graphql.types")]
    interface: Annotated["InterfaceType", strawberry.lazy("dcim.graphql.types")]

    # str() names the device and interface, so the optimizer must load them even when unselected.
    @strawberry_django.field(select_related=["device", "interface"])
    def display(self) -> str:
        return str(self)


@strawberry_django.type(ResolverZone, fields="__all__", filters=ResolverZoneFilter, pagination=True)
class ResolverZoneType(NetBoxObjectType):
    device: Annotated["DeviceType", strawberry.lazy("dcim.graphql.types")]
    zone: Annotated["NetBoxDNSZoneType", strawberry.lazy("netbox_dns.graphql.types")]

    @strawberry_django.field(select_related=["device", "zone"])
    def display(self) -> str:
        return str(self)


@strawberry_django.type(ResolverBlocklist, fields="__all__", filters=ResolverBlocklistFilter, pagination=True)
class ResolverBlocklistType(NetBoxObjectType):
    device: Annotated["DeviceType", strawberry.lazy("dcim.graphql.types")]
    domains: list[str]

    @strawberry_django.field(select_related=["device"])
    def display(self) -> str:
        return str(self)
