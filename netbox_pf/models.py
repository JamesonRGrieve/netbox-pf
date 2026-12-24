# SPDX-License-Identifier: AGPL-3.0-or-later
"""Native pf/OPNsense firewall model. Each pf field is a real column → zero-loss SoT."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, Any, ClassVar

from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from netbox.models import NetBoxModel

if TYPE_CHECKING:
    from django.db.models.manager import RelatedManager
    from users.models import Owner

from .choices import (
    AliasTypeChoices,
    DirectionChoices,
    EndpointTypeChoices,
    FirewallActionChoices,
    GatewayTriggerChoices,
    IPProtocolChoices,
    NATTypeChoices,
    OutboundNATModeChoices,
    RuleOriginChoices,
)


class Alias(NetBoxModel):
    """A pf alias: a named, typed group of hosts/networks/ports/urls referenced by rules.

    Covers both OPNsense and pfSense alias dialects; the long-tail (proto, dynamic
    interface, categories, …) lives in ``advanced`` for zero-loss round-trip.
    """

    name: models.CharField[str] = models.CharField(max_length=128, unique=True)
    type: models.CharField[str] = models.CharField(max_length=16, choices=AliasTypeChoices)
    content: models.TextField[str] = models.TextField(
        blank=True,
        help_text="Members, one per line or comma-separated; may name other aliases (nesting).",
    )
    detail: models.TextField[str] = models.TextField(
        blank=True, help_text="Per-member descriptions (pfSense), aligned to content."
    )
    description: models.CharField[str] = models.CharField(max_length=200, blank=True)
    advanced: models.JSONField[Any] = models.JSONField(
        default=dict, blank=True, help_text="Lossless catch-all (proto, interface, categories, …)."
    )

    class Meta:
        ordering: ClassVar[list[str]] = ["name"]
        verbose_name = "Firewall Alias"
        verbose_name_plural = "Firewall Aliases"

    def __str__(self) -> str:
        return self.name

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_pf:alias", args=[self.pk])


class FirewallRule(NetBoxModel):
    """A single pf rule on a device — the full ``<filter><rule>`` shape, lossless.

    Platform-agnostic across **OPNsense and pfSense** (both FreeBSD pf): the common
    fields are explicit columns; platform-specific identifiers (pfSense ``tracker``,
    OPNsense MVC ``uuid``) and the long-tail pf options live in ``advanced`` (JSON), so
    either platform's config round-trips with zero loss. The device's ``platform`` says
    which dialect it came from.
    """

    device: models.ForeignKey[Any] = models.ForeignKey(
        "dcim.Device", on_delete=models.CASCADE, related_name="pf_firewall_rules"
    )
    sequence: models.PositiveIntegerField[int] = models.PositiveIntegerField(
        validators=[MinValueValidator(0)], help_text="Evaluation order within the device."
    )
    action: models.CharField[str] = models.CharField(max_length=8, choices=FirewallActionChoices)
    disabled: models.BooleanField[bool] = models.BooleanField(default=False)
    quick: models.BooleanField[bool] = models.BooleanField(default=True, help_text="pf first-match-wins for this rule.")

    # Binding
    interface: models.CharField[str] = models.CharField(
        max_length=512, blank=True, help_text="pf interface(s), comma-separated (raw)."
    )
    floating: models.BooleanField[bool] = models.BooleanField(default=False)
    direction: models.CharField[str] = models.CharField(
        max_length=4, choices=DirectionChoices, default=DirectionChoices.IN
    )
    ipprotocol: models.CharField[str] = models.CharField(
        max_length=8, choices=IPProtocolChoices, default=IPProtocolChoices.INET
    )
    protocol: models.CharField[str] = models.CharField(
        max_length=32, blank=True, help_text="tcp/udp/tcp-udp/icmp/esp/…; blank = any."
    )

    # Source (polymorphic pf endpoint)
    source_type: models.CharField[str] = models.CharField(
        max_length=16, choices=EndpointTypeChoices, default=EndpointTypeChoices.ANY
    )
    source: models.CharField[str] = models.CharField(max_length=255, blank=True, help_text="CIDR/host/interface value.")
    source_alias: models.ForeignKey[Alias | None] = models.ForeignKey(
        Alias, on_delete=models.PROTECT, null=True, blank=True, related_name="+"
    )
    source_invert: models.BooleanField[bool] = models.BooleanField(default=False)
    source_port: models.CharField[str] = models.CharField(max_length=128, blank=True)

    # Destination (polymorphic pf endpoint)
    destination_type: models.CharField[str] = models.CharField(
        max_length=16, choices=EndpointTypeChoices, default=EndpointTypeChoices.ANY
    )
    destination: models.CharField[str] = models.CharField(max_length=255, blank=True)
    destination_alias: models.ForeignKey[Alias | None] = models.ForeignKey(
        Alias, on_delete=models.PROTECT, null=True, blank=True, related_name="+"
    )
    destination_invert: models.BooleanField[bool] = models.BooleanField(default=False)
    destination_port: models.CharField[str] = models.CharField(max_length=128, blank=True)

    # pf-specific advanced fields (the "holes" no foreign ACL model has)
    gateway: models.CharField[str] = models.CharField(max_length=128, blank=True, help_text="Policy-route gateway.")
    log: models.BooleanField[bool] = models.BooleanField(default=False)
    statetype: models.CharField[str] = models.CharField(max_length=32, blank=True)
    sched: models.CharField[str] = models.CharField(max_length=128, blank=True)
    tcpflags: models.CharField[str] = models.CharField(max_length=64, blank=True)
    icmptype: models.CharField[str] = models.CharField(max_length=255, blank=True)
    reply_to: models.CharField[str] = models.CharField(max_length=128, blank=True)
    tag: models.CharField[str] = models.CharField(
        max_length=128, blank=True, help_text="Tag to set on matching packets."
    )
    tagged: models.CharField[str] = models.CharField(
        max_length=128, blank=True, help_text="Match packets already carrying this tag."
    )
    os: models.CharField[str] = models.CharField(max_length=64, blank=True, help_text="OS fingerprint match.")
    description: models.CharField[str] = models.CharField(max_length=255, blank=True)
    # NetBox's own owner (users.Owner), declared here as NetBox 4.7's OwnerMixin declares it, with no reverse
    # accessor. 4.6's mixin adds one, so taking the mixin would give 4.6 and 4.7 different migration states.
    owner: models.ForeignKey[Owner | None] = models.ForeignKey(
        "users.Owner", on_delete=models.PROTECT, related_name="+", blank=True, null=True
    )
    owner_id: int | None
    review_due: models.DateField[date | None] = models.DateField(
        null=True,
        blank=True,
        verbose_name=_("review due"),
        help_text=_("When the rule's owner next confirms it is still needed."),
    )

    origin: models.CharField[str] = models.CharField(
        max_length=16,
        choices=RuleOriginChoices,
        default=RuleOriginChoices.MANUAL,
        blank=True,
        editable=False,
        verbose_name=_("origin"),
        help_text=_("The list this rule was imported from; blank when written here. A re-import updates only its own."),
    )

    # Platform-specific rule identity (kept verbatim for round-trip)
    tracker: models.CharField[str] = models.CharField(max_length=64, blank=True, help_text="pfSense rule tracker ID.")
    uuid: models.CharField[str] = models.CharField(max_length=64, blank=True, help_text="OPNsense MVC rule UUID.")
    associated_rule_id: models.CharField[str] = models.CharField(
        max_length=64, blank=True, help_text="Linked NAT/assoc rule id."
    )
    advanced: models.JSONField[Any] = models.JSONField(
        default=dict,
        blank=True,
        help_text="Lossless catch-all for long-tail pf options (max-states, statetimeout, "
        "tcpflags1/2, sloppy/no-sync state, prio/set-prio, shaper/dnpipe, …).",
    )

    class Meta:
        ordering: ClassVar[list[str]] = ["device", "sequence"]
        unique_together: ClassVar[Any] = [["device", "sequence"]]
        verbose_name = "Firewall Rule"

    def __str__(self) -> str:
        return f"{self.device}: {self.sequence:04d} {self.action}"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_pf:firewallrule", args=[self.pk])

    def get_action_color(self) -> str | None:
        return FirewallActionChoices.colors.get(self.action)


class NATRule(NetBoxModel):
    """A pf NAT rule — port-forward (DNAT), outbound (SNAT), or 1:1 (binat). A single
    polymorphic model over all three pfSense/OPNsense NAT tables; every field is a real
    column and ``advanced`` (JSON) holds the long-tail, so a NAT entry round-trips losslessly.
    """

    device: models.ForeignKey[Any] = models.ForeignKey(
        "dcim.Device", on_delete=models.CASCADE, related_name="pf_nat_rules"
    )
    nat_type: models.CharField[str] = models.CharField(max_length=16, choices=NATTypeChoices)
    sequence: models.PositiveIntegerField[int] = models.PositiveIntegerField(
        validators=[MinValueValidator(0)], help_text="Order within the device's NAT table of this type."
    )
    disabled: models.BooleanField[bool] = models.BooleanField(default=False)
    interface: models.CharField[str] = models.CharField(max_length=128, blank=True, help_text="pf interface (raw).")
    ipprotocol: models.CharField[str] = models.CharField(
        max_length=8, blank=True, help_text="inet/inet6 (port-forward)."
    )
    protocol: models.CharField[str] = models.CharField(max_length=32, blank=True, help_text="tcp/udp/…; blank = any.")

    # Match (original packet)
    source: models.CharField[str] = models.CharField(max_length=255, blank=True)
    source_port: models.CharField[str] = models.CharField(max_length=128, blank=True)
    destination: models.CharField[str] = models.CharField(max_length=255, blank=True)
    destination_port: models.CharField[str] = models.CharField(max_length=128, blank=True)

    # Translation
    target: models.CharField[str] = models.CharField(
        max_length=255, blank=True, help_text="Translation/redirect target (NAT IP/subnet)."
    )
    local_port: models.CharField[str] = models.CharField(
        max_length=128, blank=True, help_text="Port-forward redirect (internal) port."
    )
    target_subnet: models.CharField[str] = models.CharField(
        max_length=64, blank=True, help_text="Outbound translation subnet bits."
    )
    external: models.CharField[str] = models.CharField(max_length=255, blank=True, help_text="1:1 external address.")

    # Options
    nat_port: models.CharField[str] = models.CharField(
        max_length=128, blank=True, help_text="Outbound static NAT port."
    )
    static_nat_port: models.BooleanField[bool] = models.BooleanField(default=False)
    nonat: models.BooleanField[bool] = models.BooleanField(
        default=False, help_text="Outbound: do-not-NAT (exclusion) rule."
    )
    nordr: models.BooleanField[bool] = models.BooleanField(
        default=False, help_text="Port-forward: no redirect (negate)."
    )
    nosync: models.BooleanField[bool] = models.BooleanField(default=False, help_text="Do not sync to CARP peer.")
    natreflection: models.CharField[str] = models.CharField(max_length=32, blank=True)
    poolopts: models.CharField[str] = models.CharField(max_length=64, blank=True, help_text="Outbound pool option.")
    associated_rule_id: models.CharField[str] = models.CharField(
        max_length=64, blank=True, help_text="Linked firewall rule (port-forward)."
    )
    description: models.CharField[str] = models.CharField(max_length=255, blank=True)
    advanced: models.JSONField[Any] = models.JSONField(
        default=dict, blank=True, help_text="Lossless catch-all (source_hash_key, natport ranges, …)."
    )

    class Meta:
        ordering: ClassVar[list[str]] = ["device", "nat_type", "sequence"]
        unique_together: ClassVar[Any] = [["device", "nat_type", "sequence"]]
        verbose_name = "NAT Rule"

    def __str__(self) -> str:
        return f"{self.device}: {self.nat_type} {self.sequence:04d}"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_pf:natrule", args=[self.pk])

    def get_nat_type_color(self) -> str | None:
        return NATTypeChoices.colors.get(self.nat_type)


class Gateway(NetBoxModel):
    """An OPNsense/pfSense gateway (System > Gateways): a named next-hop on an interface, with
    optional health monitoring and multi-WAN weighting/priority. netbox-routing models static
    routes but has no gateway concept; this is the OPNsense gateway surface, lossless."""

    device: models.ForeignKey[Any] = models.ForeignKey(
        "dcim.Device", on_delete=models.CASCADE, related_name="pf_gateways"
    )
    device_id: int
    name: models.CharField[str] = models.CharField(max_length=64)
    interface: models.CharField[str] = models.CharField(
        max_length=64, help_text="pf interface the gateway is reached on."
    )
    address: models.GenericIPAddressField[str | None] = models.GenericIPAddressField(
        null=True, blank=True, help_text="Gateway IP (blank = dynamic / interface-assigned)."
    )
    ipprotocol: models.CharField[str] = models.CharField(
        max_length=8, choices=IPProtocolChoices, default=IPProtocolChoices.INET
    )
    monitor_ip: models.GenericIPAddressField[str | None] = models.GenericIPAddressField(
        null=True, blank=True, help_text="Address to probe for health (blank = the gateway IP)."
    )
    monitor_disable: models.BooleanField[bool] = models.BooleanField(
        default=False,
        help_text="Disable dpinger health monitoring (pfSense monitor_disable / OPNsense disable "
        "monitoring) — for a gateway whose next-hop does not answer ICMP, e.g. a WG tunnel peer.",
    )
    weight: models.PositiveSmallIntegerField[int] = models.PositiveSmallIntegerField(
        default=1, validators=[MinValueValidator(1)]
    )
    priority: models.PositiveSmallIntegerField[int] = models.PositiveSmallIntegerField(
        default=255, help_text="pf gateway priority; lower is preferred."
    )
    far_gateway: models.BooleanField[bool] = models.BooleanField(
        default=False, help_text="Gateway is outside the interface subnet."
    )
    default_gateway: models.BooleanField[bool] = models.BooleanField(
        default=False, help_text="Use as the system default gateway."
    )
    disabled: models.BooleanField[bool] = models.BooleanField(default=False)
    description: models.CharField[str] = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering: ClassVar[list[str]] = ["device", "name"]
        verbose_name = "Gateway"
        unique_together: ClassVar[Any] = [["device", "name"]]

    def __str__(self) -> str:
        return f"{self.device}: {self.name}"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_pf:gateway", args=[self.pk])


class GatewayGroup(NetBoxModel):
    """A gateway group for multi-WAN failover / load-balancing; members are placed at tiers."""

    members: RelatedManager[GatewayGroupMember]

    device: models.ForeignKey[Any] = models.ForeignKey(
        "dcim.Device", on_delete=models.CASCADE, related_name="pf_gateway_groups"
    )
    device_id: int
    name: models.CharField[str] = models.CharField(max_length=64)
    trigger: models.CharField[str] = models.CharField(
        max_length=20, choices=GatewayTriggerChoices, default=GatewayTriggerChoices.DOWN
    )
    description: models.CharField[str] = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering: ClassVar[list[str]] = ["device", "name"]
        verbose_name = "Gateway Group"
        unique_together: ClassVar[Any] = [["device", "name"]]

    def __str__(self) -> str:
        return f"{self.device}: {self.name}"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_pf:gatewaygroup", args=[self.pk])


class FirewallCategory(NetBoxModel):
    """An OPNsense firewall category: a named, optionally-colored tag used to group rules
    in the GUI. ``auto`` marks categories OPNsense created/manages internally."""

    device: models.ForeignKey[Any] = models.ForeignKey(
        "dcim.Device", on_delete=models.CASCADE, related_name="firewall_categories"
    )
    name: models.CharField[str] = models.CharField(max_length=128)
    color: models.CharField[str] = models.CharField(max_length=6, blank=True, help_text="Hex color without #")
    auto: models.BooleanField[bool] = models.BooleanField(default=False)
    description: models.CharField[str] = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering: ClassVar[list[str]] = ["device", "name"]
        verbose_name = "Firewall Category"
        verbose_name_plural = "Firewall Categories"
        constraints: tuple[models.BaseConstraint, ...] = (
            models.UniqueConstraint(fields=["device", "name"], name="%(app_label)s_%(class)s_unique_device_name"),
        )

    def __str__(self) -> str:
        return f"{self.device}: {self.name}"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_pf:firewallcategory", args=[self.pk])


class GatewayGroupMember(NetBoxModel):
    """Membership of a Gateway in a GatewayGroup at a failover tier (1 = primary)."""

    group: models.ForeignKey[GatewayGroup] = models.ForeignKey(
        GatewayGroup, on_delete=models.CASCADE, related_name="members"
    )
    group_id: int
    gateway: models.ForeignKey[Gateway] = models.ForeignKey(
        Gateway, on_delete=models.PROTECT, related_name="group_memberships"
    )
    gateway_id: int
    tier: models.PositiveSmallIntegerField[int] = models.PositiveSmallIntegerField(
        default=1, validators=[MinValueValidator(1)], help_text="Failover tier; lower is preferred."
    )

    class Meta:
        ordering: ClassVar[list[str]] = ["group", "tier"]
        verbose_name = "Gateway Group Member"
        unique_together: ClassVar[Any] = [["group", "gateway"]]

    def __str__(self) -> str:
        return f"{self.group.name}: {self.gateway.name} (tier {self.tier})"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_pf:gatewaygroupmember", args=[self.pk])


class ManagementACL(NetBoxModel):
    """A per-device management-plane access source (CIDR) and the interfaces it applies to.
    Realized as always-on anti-lockout firewall rules so the pipeline never locks itself out."""

    device: models.ForeignKey[Any] = models.ForeignKey(
        "dcim.Device", on_delete=models.CASCADE, related_name="management_acls"
    )
    source_network: models.CharField[str] = models.CharField(
        max_length=64, help_text="Source CIDR (e.g. 192.168.7.0/24) allowed management access."
    )
    interfaces: models.JSONField[Any] = models.JSONField(
        default=list,
        blank=True,
        help_text='Interfaces the ACL applies to (e.g. ["wan", "lan"]). Empty = default wan+lan.',
    )
    description: models.CharField[str] = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering: ClassVar[list[str]] = ["device", "source_network"]
        verbose_name = "Management ACL"
        constraints: tuple[models.BaseConstraint, ...] = (
            models.UniqueConstraint(
                fields=["device", "source_network"],
                name="netbox_pf_managementacl_unique_device_source",
            ),
        )

    def __str__(self) -> str:
        return f"{self.device}: {self.source_network}"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_pf:managementacl", args=[self.pk])


MSS_MIN = 576
MSS_MAX = 9000


class MSSClamp(NetBoxModel):
    """A TCP MSS clamp on one firewall interface: OPNsense's interface `<mss>` (realized as a pf
    scrub max-mss rule). `interface` is the NetBox interface the clamp belongs to — a physical
    device interface, or the gateway interface of an overlay segment, which the pipeline realizes
    on that box's segment bridge."""

    device_id: int
    interface_id: int

    device: models.ForeignKey[Any] = models.ForeignKey(
        "dcim.Device", on_delete=models.CASCADE, related_name="pf_mss_clamps"
    )
    interface: models.OneToOneField[Any] = models.OneToOneField(
        "dcim.Interface",
        on_delete=models.CASCADE,
        related_name="pf_mss_clamp",
        help_text="Interface of `device` the clamp applies to (one clamp per interface).",
    )
    mss: models.PositiveSmallIntegerField[int] = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(MSS_MIN), MaxValueValidator(MSS_MAX)],
        help_text="OPNsense interface MSS value; the box clamps TCP MSS to this minus the TCP/IP header size.",
    )
    description: models.CharField[str] = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering: ClassVar[tuple[str, ...]] = ("device", "interface")
        verbose_name = "MSS clamp"

    def __str__(self) -> str:
        return f"{self.device}: {self.interface.name}"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_pf:mssclamp", args=[self.pk])

    def clean(self) -> None:
        super().clean()
        if self.device_id and self.interface_id and self.interface.device_id != self.device_id:
            raise ValidationError({"interface": f"Interface {self.interface} does not belong to {self.device}."})


class ResolverZone(NetBoxModel):
    """A netbox-dns zone served by a firewall's resolver (Unbound): the pipeline derives the box's
    host overrides from the A/AAAA records of every zone assigned to the device."""

    device_id: int
    zone_id: int

    device: models.ForeignKey[Any] = models.ForeignKey(
        "dcim.Device", on_delete=models.CASCADE, related_name="resolver_zones"
    )
    zone: models.ForeignKey[Any] = models.ForeignKey(
        "netbox_dns.Zone", on_delete=models.CASCADE, related_name="pf_resolver_zones"
    )
    description: models.CharField[str] = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering: ClassVar[tuple[str, ...]] = ("device", "zone")
        verbose_name = "Resolver zone"
        constraints: tuple[models.BaseConstraint, ...] = (
            models.UniqueConstraint(fields=("device", "zone"), name="%(app_label)s_%(class)s_unique_device_zone"),
        )

    def __str__(self) -> str:
        return f"{self.device}: {self.zone.name}"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_pf:resolverzone", args=[self.pk])


class NATSettings(NetBoxModel):
    """A firewall's device-wide NAT settings. `outbound_mode` is OPNsense's outbound (source) NAT mode; blank leaves
    the box's live mode unmanaged. Typed home of the retired `pf_outbound_nat_mode` device custom field."""

    device: models.OneToOneField[Any] = models.OneToOneField(
        "dcim.Device", on_delete=models.CASCADE, related_name="pf_nat_settings"
    )
    outbound_mode: models.CharField[str] = models.CharField(
        max_length=16,
        choices=OutboundNATModeChoices,
        blank=True,
        help_text="Outbound NAT mode. Blank = leave the box's mode untouched.",
    )
    description: models.CharField[str] = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering: ClassVar[tuple[str, ...]] = ("device",)
        verbose_name = "NAT settings"
        verbose_name_plural = "NAT settings"

    def __str__(self) -> str:
        return f"{self.device}: NAT settings"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_pf:natsettings", args=[self.pk])

    def get_outbound_mode_color(self) -> str | None:
        return OutboundNATModeChoices.colors.get(self.outbound_mode)
