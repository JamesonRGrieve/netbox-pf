# SPDX-License-Identifier: AGPL-3.0-or-later

from __future__ import annotations

import json
from typing import Any, ClassVar

from dcim.models import Device, Interface
from django import forms
from django.core.exceptions import ValidationError
from django.contrib.postgres.forms import SimpleArrayField
from django.utils.translation import gettext_lazy as _
from netbox.forms import NetBoxModelFilterSetForm, NetBoxModelForm
from netbox.forms.mixins import OwnerFilterMixin, OwnerMixin
from netbox_dns.models import Zone
from utilities.forms import BOOLEAN_WITH_BLANK_CHOICES
from utilities.forms.fields import (
    DynamicModelChoiceField,
    DynamicModelMultipleChoiceField,
    TagFilterField,
)
from utilities.forms.rendering import FieldSet
from utilities.forms.widgets import DatePicker

from .choices import (
    AliasTypeChoices,
    DirectionChoices,
    FirewallActionChoices,
    GatewayTriggerChoices,
    IPProtocolChoices,
    NATTypeChoices,
    OutboundNATModeChoices,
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
from .otguard import Wanted, wanted


class AliasForm(NetBoxModelForm):
    class Meta:
        model = Alias
        fields: tuple[str, ...] = ("name", "type", "content", "detail", "description", "advanced", "tags")

    def clean_advanced(self) -> dict[str, Any]:
        """A cleared JSON box submits null, which the column rejects: store an empty object."""
        return self.cleaned_data["advanced"] or {}


class FirewallRuleForm(OwnerMixin, NetBoxModelForm):
    device: DynamicModelChoiceField = DynamicModelChoiceField(queryset=Device.objects.all())
    source_alias: DynamicModelChoiceField = DynamicModelChoiceField(queryset=Alias.objects.all(), required=False)
    destination_alias: DynamicModelChoiceField = DynamicModelChoiceField(queryset=Alias.objects.all(), required=False)

    fieldsets: tuple[FieldSet, ...] = (
        FieldSet("device", "sequence", "action", "disabled", "quick", name="Rule"),
        FieldSet("interface", "floating", "direction", "ipprotocol", "protocol", name="Binding"),
        FieldSet("source_type", "source", "source_alias", "source_invert", "source_port", name="Source"),
        FieldSet(
            "destination_type",
            "destination",
            "destination_alias",
            "destination_invert",
            "destination_port",
            name="Destination",
        ),
        FieldSet(
            "gateway",
            "log",
            "statetype",
            "sched",
            "tcpflags",
            "icmptype",
            "reply_to",
            "tag",
            "tagged",
            "os",
            name="Advanced",
        ),
        FieldSet("tracker", "uuid", "associated_rule_id", "advanced", name="Platform identity"),
        FieldSet("owner_group", "owner", "review_due", name=_("Ownership")),
        FieldSet("description", "tags", name="Misc"),
    )

    class Meta:
        model = FirewallRule
        fields: tuple[str, ...] = (
            "device",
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
            "source_alias",
            "source_invert",
            "source_port",
            "destination_type",
            "destination",
            "destination_alias",
            "destination_invert",
            "destination_port",
            "gateway",
            "log",
            "statetype",
            "sched",
            "tcpflags",
            "icmptype",
            "reply_to",
            "tag",
            "tagged",
            "os",
            "tracker",
            "uuid",
            "associated_rule_id",
            "advanced",
            "owner",
            "review_due",
            "description",
            "tags",
        )
        widgets: ClassVar[dict[str, Any]] = {"review_due": DatePicker()}

    def clean_advanced(self) -> dict[str, Any]:
        """A cleared JSON box submits null, which the column rejects: store an empty object."""
        return self.cleaned_data["advanced"] or {}


class NATRuleForm(NetBoxModelForm):
    device: DynamicModelChoiceField = DynamicModelChoiceField(queryset=Device.objects.all())

    fieldsets: tuple[FieldSet, ...] = (
        FieldSet("device", "nat_type", "sequence", "disabled", "interface", name="Rule"),
        FieldSet("ipprotocol", "protocol", "source", "source_port", "destination", "destination_port", name="Match"),
        FieldSet("target", "local_port", "target_subnet", "external", "nat_port", name="Translation"),
        FieldSet(
            "static_nat_port",
            "nonat",
            "nordr",
            "nosync",
            "natreflection",
            "poolopts",
            "associated_rule_id",
            "advanced",
            name="Options",
        ),
        FieldSet("description", "tags", name="Misc"),
    )

    class Meta:
        model = NATRule
        fields: tuple[str, ...] = (
            "device",
            "nat_type",
            "sequence",
            "disabled",
            "interface",
            "ipprotocol",
            "protocol",
            "source",
            "source_port",
            "destination",
            "destination_port",
            "target",
            "local_port",
            "target_subnet",
            "external",
            "nat_port",
            "static_nat_port",
            "nonat",
            "nordr",
            "nosync",
            "natreflection",
            "poolopts",
            "associated_rule_id",
            "advanced",
            "description",
            "tags",
        )

    def clean_advanced(self) -> dict[str, Any]:
        """A cleared JSON box submits null, which the column rejects: store an empty object."""
        return self.cleaned_data["advanced"] or {}


class AliasFilterForm(NetBoxModelFilterSetForm):
    model = Alias
    type: forms.MultipleChoiceField = forms.MultipleChoiceField(choices=AliasTypeChoices, required=False)
    tag: TagFilterField = TagFilterField(Alias)


class NATRuleFilterForm(NetBoxModelFilterSetForm):
    model = NATRule
    device_id: DynamicModelMultipleChoiceField = DynamicModelMultipleChoiceField(
        queryset=Device.objects.all(), required=False, label="Device"
    )
    nat_type: forms.MultipleChoiceField = forms.MultipleChoiceField(choices=NATTypeChoices, required=False)
    disabled: forms.NullBooleanField = forms.NullBooleanField(required=False)
    tag: TagFilterField = TagFilterField(NATRule)


class FirewallRuleFilterForm(OwnerFilterMixin, NetBoxModelFilterSetForm):
    model = FirewallRule
    fieldsets: tuple[FieldSet, ...] = (
        FieldSet("q", "filter_id", "tag"),
        FieldSet("device_id", "action", "direction", "ipprotocol", "disabled", name=_("Rule")),
        FieldSet("owner_group_id", "owner_id", "review_overdue", name=_("Ownership")),
    )
    review_overdue: forms.NullBooleanField = forms.NullBooleanField(
        required=False,
        label=_("Review overdue"),
        widget=forms.Select(choices=BOOLEAN_WITH_BLANK_CHOICES),
    )
    device_id: DynamicModelMultipleChoiceField = DynamicModelMultipleChoiceField(
        queryset=Device.objects.all(), required=False, label="Device"
    )
    action: forms.MultipleChoiceField = forms.MultipleChoiceField(choices=FirewallActionChoices, required=False)
    direction: forms.MultipleChoiceField = forms.MultipleChoiceField(choices=DirectionChoices, required=False)
    ipprotocol: forms.MultipleChoiceField = forms.MultipleChoiceField(choices=IPProtocolChoices, required=False)
    disabled: forms.NullBooleanField = forms.NullBooleanField(required=False)
    tag: TagFilterField = TagFilterField(FirewallRule)


class FirewallCategoryForm(NetBoxModelForm):
    device: DynamicModelChoiceField = DynamicModelChoiceField(queryset=Device.objects.all())

    fieldsets: tuple[FieldSet, ...] = (
        FieldSet("device", "name", "color", "auto", name="Category"),
        FieldSet("description", "tags", name="Misc"),
    )

    class Meta:
        model = FirewallCategory
        fields: tuple[str, ...] = ("device", "name", "color", "auto", "description", "tags")


class GatewayForm(NetBoxModelForm):
    device: DynamicModelChoiceField = DynamicModelChoiceField(queryset=Device.objects.all())

    fieldsets: tuple[FieldSet, ...] = (
        FieldSet(
            "device", "name", "interface", "ipprotocol", "address", "monitor_ip", "monitor_disable", name="Gateway"
        ),
        FieldSet("weight", "priority", "far_gateway", "default_gateway", "disabled", name="Options"),
        FieldSet("description", "tags", name="Misc"),
    )

    class Meta:
        model = Gateway
        fields: tuple[str, ...] = (
            "device",
            "name",
            "interface",
            "ipprotocol",
            "address",
            "monitor_ip",
            "monitor_disable",
            "weight",
            "priority",
            "far_gateway",
            "default_gateway",
            "disabled",
            "description",
            "tags",
        )


class GatewayGroupForm(NetBoxModelForm):
    device: DynamicModelChoiceField = DynamicModelChoiceField(queryset=Device.objects.all())

    class Meta:
        model = GatewayGroup
        fields: tuple[str, ...] = ("device", "name", "trigger", "description", "tags")


class GatewayGroupMemberForm(NetBoxModelForm):
    group: DynamicModelChoiceField = DynamicModelChoiceField(queryset=GatewayGroup.objects.all())
    gateway: DynamicModelChoiceField = DynamicModelChoiceField(queryset=Gateway.objects.all())

    class Meta:
        model = GatewayGroupMember
        fields: tuple[str, ...] = ("group", "gateway", "tier", "tags")


class FirewallCategoryFilterForm(NetBoxModelFilterSetForm):
    model = FirewallCategory
    device_id: DynamicModelMultipleChoiceField = DynamicModelMultipleChoiceField(
        queryset=Device.objects.all(), required=False, label="Device"
    )
    auto: forms.NullBooleanField = forms.NullBooleanField(required=False)
    tag: TagFilterField = TagFilterField(FirewallCategory)


class GatewayFilterForm(NetBoxModelFilterSetForm):
    model = Gateway
    device_id: DynamicModelMultipleChoiceField = DynamicModelMultipleChoiceField(
        queryset=Device.objects.all(), required=False, label="Device"
    )
    ipprotocol: forms.MultipleChoiceField = forms.MultipleChoiceField(choices=IPProtocolChoices, required=False)
    disabled: forms.NullBooleanField = forms.NullBooleanField(required=False)
    tag: TagFilterField = TagFilterField(Gateway)


class GatewayGroupFilterForm(NetBoxModelFilterSetForm):
    model = GatewayGroup
    device_id: DynamicModelMultipleChoiceField = DynamicModelMultipleChoiceField(
        queryset=Device.objects.all(), required=False, label="Device"
    )
    trigger: forms.MultipleChoiceField = forms.MultipleChoiceField(choices=GatewayTriggerChoices, required=False)
    tag: TagFilterField = TagFilterField(GatewayGroup)


class GatewayGroupMemberFilterForm(NetBoxModelFilterSetForm):
    model = GatewayGroupMember
    group_id: DynamicModelMultipleChoiceField = DynamicModelMultipleChoiceField(
        queryset=GatewayGroup.objects.all(), required=False, label="Group"
    )
    gateway_id: DynamicModelMultipleChoiceField = DynamicModelMultipleChoiceField(
        queryset=Gateway.objects.all(), required=False, label="Gateway"
    )
    tag: TagFilterField = TagFilterField(GatewayGroupMember)


class MSSClampForm(NetBoxModelForm):
    device: DynamicModelChoiceField = DynamicModelChoiceField(queryset=Device.objects.all())
    interface: DynamicModelChoiceField = DynamicModelChoiceField(
        queryset=Interface.objects.all(), query_params={"device_id": "$device"}
    )

    fieldsets: tuple[FieldSet, ...] = (
        FieldSet("device", "interface", "mss", "description", name="MSS clamp"),
        FieldSet("tags", name="Misc"),
    )

    class Meta:
        model = MSSClamp
        fields: tuple[str, ...] = ("device", "interface", "mss", "description", "tags")


class MSSClampFilterForm(NetBoxModelFilterSetForm):
    model = MSSClamp
    device_id: DynamicModelMultipleChoiceField = DynamicModelMultipleChoiceField(
        queryset=Device.objects.all(), required=False, label="Device"
    )
    interface_id: DynamicModelMultipleChoiceField = DynamicModelMultipleChoiceField(
        queryset=Interface.objects.all(), required=False, query_params={"device_id": "$device_id"}, label="Interface"
    )
    mss: forms.IntegerField = forms.IntegerField(required=False, label="MSS")
    tag: TagFilterField = TagFilterField(MSSClamp)


class ResolverZoneForm(NetBoxModelForm):
    device: DynamicModelChoiceField = DynamicModelChoiceField(queryset=Device.objects.all())
    zone: DynamicModelChoiceField = DynamicModelChoiceField(queryset=Zone.objects.all())

    fieldsets: tuple[FieldSet, ...] = (
        FieldSet("device", "zone", "description", name="Resolver zone"),
        FieldSet("tags", name="Misc"),
    )

    class Meta:
        model = ResolverZone
        fields: tuple[str, ...] = ("device", "zone", "description", "tags")


class ResolverZoneFilterForm(NetBoxModelFilterSetForm):
    model = ResolverZone
    device_id: DynamicModelMultipleChoiceField = DynamicModelMultipleChoiceField(
        queryset=Device.objects.all(), required=False, label="Device"
    )
    zone_id: DynamicModelMultipleChoiceField = DynamicModelMultipleChoiceField(
        queryset=Zone.objects.all(), required=False, label="Zone"
    )
    tag: TagFilterField = TagFilterField(ResolverZone)


class NATSettingsForm(NetBoxModelForm):
    device: DynamicModelChoiceField = DynamicModelChoiceField(queryset=Device.objects.all())

    fieldsets: tuple[FieldSet, ...] = (
        FieldSet("device", "outbound_mode", "description", name="NAT settings"),
        FieldSet("tags", name="Misc"),
    )

    class Meta:
        model = NATSettings
        fields: tuple[str, ...] = ("device", "outbound_mode", "description", "tags")


class NATSettingsFilterForm(NetBoxModelFilterSetForm):
    model = NATSettings
    device_id: DynamicModelMultipleChoiceField = DynamicModelMultipleChoiceField(
        queryset=Device.objects.all(), required=False, label="Device"
    )
    outbound_mode: forms.MultipleChoiceField = forms.MultipleChoiceField(choices=OutboundNATModeChoices, required=False)
    tag: TagFilterField = TagFilterField(NATSettings)


class ManagementACLForm(NetBoxModelForm):
    device: DynamicModelChoiceField = DynamicModelChoiceField(queryset=Device.objects.all())
    # A cleared JSON box would submit null, which the column rejects; a comma-separated list submits [].
    interfaces: SimpleArrayField = SimpleArrayField(
        forms.CharField(), required=False, help_text="Comma-separated, e.g. wan, lan. Empty = the default, wan and lan."
    )

    fieldsets: tuple[FieldSet, ...] = (
        FieldSet("device", "source_network", "interfaces", "description", name="Management ACL"),
        FieldSet("tags", name="Misc"),
    )

    class Meta:
        model = ManagementACL
        fields: tuple[str, ...] = ("device", "source_network", "interfaces", "description", "tags")


class ManagementACLFilterForm(NetBoxModelFilterSetForm):
    model = ManagementACL
    device_id: DynamicModelMultipleChoiceField = DynamicModelMultipleChoiceField(
        queryset=Device.objects.all(), required=False, label="Device"
    )
    source_network: forms.CharField = forms.CharField(required=False)
    tag: TagFilterField = TagFilterField(ManagementACL)


class OTGuardImportForm(forms.Form):
    """Loads an OT guard export onto one firewall (#742). ``export`` cleans to the rules the file asks for."""

    device: DynamicModelChoiceField = DynamicModelChoiceField(queryset=Device.objects.all(), label=_("Firewall"))
    interface: forms.CharField = forms.CharField(
        max_length=512, label=_("Interface"), help_text=_("The pf interface the new rules go on, such as lan or opt2.")
    )
    direction: forms.ChoiceField = forms.ChoiceField(
        choices=DirectionChoices, initial=DirectionChoices.IN, label=_("Direction")
    )
    first_sequence: forms.IntegerField = forms.IntegerField(
        min_value=0, label=_("First rule number"), help_text=_("New rules take the free numbers from here up.")
    )
    export: forms.FileField = forms.FileField(
        label=_("OT guard export"), help_text=_("The JSON from OT guard's export (format otguard-approved/1).")
    )

    def clean_export(self) -> list[Wanted]:
        try:
            data: object = json.loads(self.cleaned_data["export"].read())
        except ValueError:
            raise forms.ValidationError(_("The file is not JSON.")) from None
        try:
            return wanted(data)
        except ValidationError as error:
            raise forms.ValidationError(error.messages) from None
