# SPDX-License-Identifier: AGPL-3.0-or-later
import strawberry
import strawberry_django

from .types import MSSClampType, ResolverBlocklistType, ResolverZoneType


@strawberry.type(name="Query")
class MSSClampQuery:
    netbox_pf_mss_clamp: MSSClampType = strawberry_django.field()
    netbox_pf_mss_clamp_list: list[MSSClampType] = strawberry_django.field()


@strawberry.type(name="Query")
class ResolverZoneQuery:
    netbox_pf_resolver_zone: ResolverZoneType = strawberry_django.field()
    netbox_pf_resolver_zone_list: list[ResolverZoneType] = strawberry_django.field()


@strawberry.type(name="Query")
class ResolverBlocklistQuery:
    netbox_pf_resolver_blocklist: ResolverBlocklistType = strawberry_django.field()
    netbox_pf_resolver_blocklist_list: list[ResolverBlocklistType] = strawberry_django.field()
