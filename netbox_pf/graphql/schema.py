# SPDX-License-Identifier: AGPL-3.0-or-later
import strawberry
import strawberry_django

from .types import MSSClampType, NATSettingsType, ResolverZoneType


@strawberry.type(name="Query")
class MSSClampQuery:
    netbox_pf_mss_clamp: MSSClampType = strawberry_django.field()
    netbox_pf_mss_clamp_list: list[MSSClampType] = strawberry_django.field()


@strawberry.type(name="Query")
class ResolverZoneQuery:
    netbox_pf_resolver_zone: ResolverZoneType = strawberry_django.field()
    netbox_pf_resolver_zone_list: list[ResolverZoneType] = strawberry_django.field()


@strawberry.type(name="Query")
class NATSettingsQuery:
    netbox_pf_nat_settings: NATSettingsType = strawberry_django.field()
    netbox_pf_nat_settings_list: list[NATSettingsType] = strawberry_django.field()
