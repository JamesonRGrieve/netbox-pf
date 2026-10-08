# SPDX-License-Identifier: AGPL-3.0-or-later
from typing import TYPE_CHECKING, Annotated

import strawberry
import strawberry_django
from netbox.graphql.types import NetBoxObjectType

from ..models import MSSClamp
from .filters import MSSClampFilter

if TYPE_CHECKING:
    from dcim.graphql.types import DeviceType, InterfaceType

__all__ = ("MSSClampType",)


@strawberry_django.type(MSSClamp, fields="__all__", filters=MSSClampFilter, pagination=True)
class MSSClampType(NetBoxObjectType):
    device: Annotated["DeviceType", strawberry.lazy("dcim.graphql.types")]
    interface: Annotated["InterfaceType", strawberry.lazy("dcim.graphql.types")]

    # str() names the device and interface, so the optimizer must load them even when unselected.
    @strawberry_django.field(select_related=["device", "interface"])
    def display(self) -> str:
        return str(self)
