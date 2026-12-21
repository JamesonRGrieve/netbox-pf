# SPDX-License-Identifier: AGPL-3.0-or-later
"""Global search: NetBox's search box finds these records by name first, then by their other text."""

from __future__ import annotations

from netbox.search import SearchIndex

from .models import (
    Alias,
    FirewallCategory,
    FirewallRule,
    Gateway,
    GatewayGroup,
    ManagementACL,
    MSSClamp,
    NATRule,
    NATSettings,
    ResolverZone,
)


class AliasIndex(SearchIndex):
    model = Alias
    fields: tuple[tuple[str, int], ...] = (("name", 100), ("description", 500))
    display_attrs: tuple[str, ...] = ("description",)


class FirewallCategoryIndex(SearchIndex):
    model = FirewallCategory
    fields: tuple[tuple[str, int], ...] = (("name", 100), ("description", 500))
    display_attrs: tuple[str, ...] = ("description",)


class FirewallRuleIndex(SearchIndex):
    model = FirewallRule
    fields: tuple[tuple[str, int], ...] = (("description", 100), ("source", 300), ("destination", 300))
    display_attrs: tuple[str, ...] = ("description",)


class GatewayIndex(SearchIndex):
    model = Gateway
    fields: tuple[tuple[str, int], ...] = (("name", 100), ("address", 150), ("description", 500))
    display_attrs: tuple[str, ...] = ("description",)


class GatewayGroupIndex(SearchIndex):
    model = GatewayGroup
    fields: tuple[tuple[str, int], ...] = (("name", 100), ("description", 500))
    display_attrs: tuple[str, ...] = ("description",)


class MSSClampIndex(SearchIndex):
    model = MSSClamp
    fields: tuple[tuple[str, int], ...] = (("description", 500),)
    display_attrs: tuple[str, ...] = ("description",)


class ManagementACLIndex(SearchIndex):
    model = ManagementACL
    fields: tuple[tuple[str, int], ...] = (("source_network", 150), ("description", 500))
    display_attrs: tuple[str, ...] = ("description",)


class NATRuleIndex(SearchIndex):
    model = NATRule
    fields: tuple[tuple[str, int], ...] = (("description", 100), ("target", 150))
    display_attrs: tuple[str, ...] = ("description",)


class NATSettingsIndex(SearchIndex):
    model = NATSettings
    fields: tuple[tuple[str, int], ...] = (("description", 500),)
    display_attrs: tuple[str, ...] = ("description",)


class ResolverZoneIndex(SearchIndex):
    model = ResolverZone
    fields: tuple[tuple[str, int], ...] = (("description", 500),)
    display_attrs: tuple[str, ...] = ("description",)


indexes: tuple[type[SearchIndex], ...] = (
    AliasIndex,
    FirewallCategoryIndex,
    FirewallRuleIndex,
    GatewayIndex,
    GatewayGroupIndex,
    MSSClampIndex,
    ManagementACLIndex,
    NATRuleIndex,
    NATSettingsIndex,
    ResolverZoneIndex,
)
