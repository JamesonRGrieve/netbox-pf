# SPDX-License-Identifier: AGPL-3.0-or-later
import strawberry
import strawberry_django

from .types import MSSClampType


@strawberry.type(name="Query")
class MSSClampQuery:
    netbox_pf_mss_clamp: MSSClampType = strawberry_django.field()
    netbox_pf_mss_clamp_list: list[MSSClampType] = strawberry_django.field()
