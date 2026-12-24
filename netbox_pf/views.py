# SPDX-License-Identifier: AGPL-3.0-or-later

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from django.http import HttpRequest, HttpResponse
    from utilities.querysets import RestrictedQuerySet
from dcim.models import Device
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import render
from django.utils.translation import gettext_lazy as _
from django.views.generic import View
from netbox.views import generic

from . import filtersets, forms, models, otguard, tables
from .detail import GenericDetailView


class AliasView(GenericDetailView):
    queryset: RestrictedQuerySet[models.Alias, models.Alias] = models.Alias.objects.all()


class AliasListView(generic.ObjectListView):
    queryset: RestrictedQuerySet[models.Alias, models.Alias] = models.Alias.objects.all()
    table = tables.AliasTable
    filterset = filtersets.AliasFilterSet
    filterset_form = forms.AliasFilterForm


class AliasEditView(generic.ObjectEditView):
    queryset: RestrictedQuerySet[models.Alias, models.Alias] = models.Alias.objects.all()
    form = forms.AliasForm


class AliasDeleteView(generic.ObjectDeleteView):
    queryset: RestrictedQuerySet[models.Alias, models.Alias] = models.Alias.objects.all()


class AliasBulkDeleteView(generic.BulkDeleteView):
    queryset: RestrictedQuerySet[models.Alias, models.Alias] = models.Alias.objects.all()
    table = tables.AliasTable


class FirewallRuleView(GenericDetailView):
    queryset: RestrictedQuerySet[models.FirewallRule, models.FirewallRule] = models.FirewallRule.objects.all()


class FirewallRuleListView(generic.ObjectListView):
    queryset: RestrictedQuerySet[models.FirewallRule, models.FirewallRule] = models.FirewallRule.objects.all()
    table = tables.FirewallRuleTable
    filterset = filtersets.FirewallRuleFilterSet
    filterset_form = forms.FirewallRuleFilterForm


class FirewallRuleEditView(generic.ObjectEditView):
    queryset: RestrictedQuerySet[models.FirewallRule, models.FirewallRule] = models.FirewallRule.objects.all()
    form = forms.FirewallRuleForm


class FirewallRuleDeleteView(generic.ObjectDeleteView):
    queryset: RestrictedQuerySet[models.FirewallRule, models.FirewallRule] = models.FirewallRule.objects.all()


class FirewallRuleBulkDeleteView(generic.BulkDeleteView):
    queryset: RestrictedQuerySet[models.FirewallRule, models.FirewallRule] = models.FirewallRule.objects.all()
    table = tables.FirewallRuleTable


class NATRuleView(GenericDetailView):
    queryset: RestrictedQuerySet[models.NATRule, models.NATRule] = models.NATRule.objects.all()


class NATRuleListView(generic.ObjectListView):
    queryset: RestrictedQuerySet[models.NATRule, models.NATRule] = models.NATRule.objects.all()
    table = tables.NATRuleTable
    filterset = filtersets.NATRuleFilterSet
    filterset_form = forms.NATRuleFilterForm


class NATRuleEditView(generic.ObjectEditView):
    queryset: RestrictedQuerySet[models.NATRule, models.NATRule] = models.NATRule.objects.all()
    form = forms.NATRuleForm


class NATRuleDeleteView(generic.ObjectDeleteView):
    queryset: RestrictedQuerySet[models.NATRule, models.NATRule] = models.NATRule.objects.all()


class NATRuleBulkDeleteView(generic.BulkDeleteView):
    queryset: RestrictedQuerySet[models.NATRule, models.NATRule] = models.NATRule.objects.all()
    table = tables.NATRuleTable


class FirewallCategoryView(GenericDetailView):
    queryset: RestrictedQuerySet[models.FirewallCategory, models.FirewallCategory] = (
        models.FirewallCategory.objects.all()
    )


class FirewallCategoryListView(generic.ObjectListView):
    queryset: RestrictedQuerySet[models.FirewallCategory, models.FirewallCategory] = (
        models.FirewallCategory.objects.all()
    )
    table = tables.FirewallCategoryTable
    filterset = filtersets.FirewallCategoryFilterSet
    filterset_form = forms.FirewallCategoryFilterForm


class FirewallCategoryEditView(generic.ObjectEditView):
    queryset: RestrictedQuerySet[models.FirewallCategory, models.FirewallCategory] = (
        models.FirewallCategory.objects.all()
    )
    form = forms.FirewallCategoryForm


class FirewallCategoryDeleteView(generic.ObjectDeleteView):
    queryset: RestrictedQuerySet[models.FirewallCategory, models.FirewallCategory] = (
        models.FirewallCategory.objects.all()
    )


class FirewallCategoryBulkDeleteView(generic.BulkDeleteView):
    queryset: RestrictedQuerySet[models.FirewallCategory, models.FirewallCategory] = (
        models.FirewallCategory.objects.all()
    )
    table = tables.FirewallCategoryTable


class GatewayView(GenericDetailView):
    queryset: RestrictedQuerySet[models.Gateway, models.Gateway] = models.Gateway.objects.all()


class GatewayListView(generic.ObjectListView):
    queryset: RestrictedQuerySet[models.Gateway, models.Gateway] = models.Gateway.objects.all()
    table = tables.GatewayTable
    filterset = filtersets.GatewayFilterSet
    filterset_form = forms.GatewayFilterForm


class GatewayEditView(generic.ObjectEditView):
    queryset: RestrictedQuerySet[models.Gateway, models.Gateway] = models.Gateway.objects.all()
    form = forms.GatewayForm


class GatewayDeleteView(generic.ObjectDeleteView):
    queryset: RestrictedQuerySet[models.Gateway, models.Gateway] = models.Gateway.objects.all()


class GatewayBulkDeleteView(generic.BulkDeleteView):
    queryset: RestrictedQuerySet[models.Gateway, models.Gateway] = models.Gateway.objects.all()
    table = tables.GatewayTable


class GatewayGroupView(GenericDetailView):
    queryset: RestrictedQuerySet[models.GatewayGroup, models.GatewayGroup] = models.GatewayGroup.objects.all()


class GatewayGroupListView(generic.ObjectListView):
    queryset: RestrictedQuerySet[models.GatewayGroup, models.GatewayGroup] = models.GatewayGroup.objects.all()
    table = tables.GatewayGroupTable
    filterset = filtersets.GatewayGroupFilterSet
    filterset_form = forms.GatewayGroupFilterForm


class GatewayGroupEditView(generic.ObjectEditView):
    queryset: RestrictedQuerySet[models.GatewayGroup, models.GatewayGroup] = models.GatewayGroup.objects.all()
    form = forms.GatewayGroupForm


class GatewayGroupDeleteView(generic.ObjectDeleteView):
    queryset: RestrictedQuerySet[models.GatewayGroup, models.GatewayGroup] = models.GatewayGroup.objects.all()


class GatewayGroupBulkDeleteView(generic.BulkDeleteView):
    queryset: RestrictedQuerySet[models.GatewayGroup, models.GatewayGroup] = models.GatewayGroup.objects.all()
    table = tables.GatewayGroupTable


class GatewayGroupMemberView(GenericDetailView):
    queryset: RestrictedQuerySet[models.GatewayGroupMember, models.GatewayGroupMember] = (
        models.GatewayGroupMember.objects.all()
    )


class GatewayGroupMemberListView(generic.ObjectListView):
    queryset: RestrictedQuerySet[models.GatewayGroupMember, models.GatewayGroupMember] = (
        models.GatewayGroupMember.objects.all()
    )
    table = tables.GatewayGroupMemberTable
    filterset = filtersets.GatewayGroupMemberFilterSet
    filterset_form = forms.GatewayGroupMemberFilterForm


class GatewayGroupMemberEditView(generic.ObjectEditView):
    queryset: RestrictedQuerySet[models.GatewayGroupMember, models.GatewayGroupMember] = (
        models.GatewayGroupMember.objects.all()
    )
    form = forms.GatewayGroupMemberForm


class GatewayGroupMemberDeleteView(generic.ObjectDeleteView):
    queryset: RestrictedQuerySet[models.GatewayGroupMember, models.GatewayGroupMember] = (
        models.GatewayGroupMember.objects.all()
    )


class GatewayGroupMemberBulkDeleteView(generic.BulkDeleteView):
    queryset: RestrictedQuerySet[models.GatewayGroupMember, models.GatewayGroupMember] = (
        models.GatewayGroupMember.objects.all()
    )
    table = tables.GatewayGroupMemberTable


class MSSClampView(GenericDetailView):
    queryset: RestrictedQuerySet[models.MSSClamp, models.MSSClamp] = models.MSSClamp.objects.all()


class MSSClampListView(generic.ObjectListView):
    queryset: RestrictedQuerySet[models.MSSClamp, models.MSSClamp] = models.MSSClamp.objects.all()
    table = tables.MSSClampTable
    filterset = filtersets.MSSClampFilterSet
    filterset_form = forms.MSSClampFilterForm


class MSSClampEditView(generic.ObjectEditView):
    queryset: RestrictedQuerySet[models.MSSClamp, models.MSSClamp] = models.MSSClamp.objects.all()
    form = forms.MSSClampForm


class MSSClampDeleteView(generic.ObjectDeleteView):
    queryset: RestrictedQuerySet[models.MSSClamp, models.MSSClamp] = models.MSSClamp.objects.all()


class MSSClampBulkDeleteView(generic.BulkDeleteView):
    queryset: RestrictedQuerySet[models.MSSClamp, models.MSSClamp] = models.MSSClamp.objects.all()
    table = tables.MSSClampTable


class ResolverZoneView(GenericDetailView):
    queryset: RestrictedQuerySet[models.ResolverZone, models.ResolverZone] = models.ResolverZone.objects.all()


class ResolverZoneListView(generic.ObjectListView):
    queryset: RestrictedQuerySet[models.ResolverZone, models.ResolverZone] = models.ResolverZone.objects.all()
    table = tables.ResolverZoneTable
    filterset = filtersets.ResolverZoneFilterSet
    filterset_form = forms.ResolverZoneFilterForm


class ResolverZoneEditView(generic.ObjectEditView):
    queryset: RestrictedQuerySet[models.ResolverZone, models.ResolverZone] = models.ResolverZone.objects.all()
    form = forms.ResolverZoneForm


class ResolverZoneDeleteView(generic.ObjectDeleteView):
    queryset: RestrictedQuerySet[models.ResolverZone, models.ResolverZone] = models.ResolverZone.objects.all()


class ResolverZoneBulkDeleteView(generic.BulkDeleteView):
    queryset: RestrictedQuerySet[models.ResolverZone, models.ResolverZone] = models.ResolverZone.objects.all()
    table = tables.ResolverZoneTable


class NATSettingsView(GenericDetailView):
    queryset: RestrictedQuerySet[models.NATSettings, models.NATSettings] = models.NATSettings.objects.all()


class NATSettingsListView(generic.ObjectListView):
    queryset: RestrictedQuerySet[models.NATSettings, models.NATSettings] = models.NATSettings.objects.all()
    table = tables.NATSettingsTable
    filterset = filtersets.NATSettingsFilterSet
    filterset_form = forms.NATSettingsFilterForm


class NATSettingsEditView(generic.ObjectEditView):
    queryset: RestrictedQuerySet[models.NATSettings, models.NATSettings] = models.NATSettings.objects.all()
    form = forms.NATSettingsForm


class NATSettingsDeleteView(generic.ObjectDeleteView):
    queryset: RestrictedQuerySet[models.NATSettings, models.NATSettings] = models.NATSettings.objects.all()


class NATSettingsBulkDeleteView(generic.BulkDeleteView):
    queryset: RestrictedQuerySet[models.NATSettings, models.NATSettings] = models.NATSettings.objects.all()
    table = tables.NATSettingsTable


class ManagementACLView(GenericDetailView):
    queryset: RestrictedQuerySet[models.ManagementACL, models.ManagementACL] = models.ManagementACL.objects.all()


class ManagementACLListView(generic.ObjectListView):
    queryset: RestrictedQuerySet[models.ManagementACL, models.ManagementACL] = models.ManagementACL.objects.all()
    table = tables.ManagementACLTable
    filterset = filtersets.ManagementACLFilterSet
    filterset_form = forms.ManagementACLFilterForm


class ManagementACLEditView(generic.ObjectEditView):
    queryset: RestrictedQuerySet[models.ManagementACL, models.ManagementACL] = models.ManagementACL.objects.all()
    form = forms.ManagementACLForm


class ManagementACLDeleteView(generic.ObjectDeleteView):
    queryset: RestrictedQuerySet[models.ManagementACL, models.ManagementACL] = models.ManagementACL.objects.all()


class ManagementACLBulkDeleteView(generic.BulkDeleteView):
    queryset: RestrictedQuerySet[models.ManagementACL, models.ManagementACL] = models.ManagementACL.objects.all()
    table = tables.ManagementACLTable


def _covered(user: Any, action: str, rules: list[models.FirewallRule]) -> bool:
    """Whether ``user``'s object permissions for ``action`` take in every one of ``rules``."""
    pks = [rule.pk for rule in rules]
    return models.FirewallRule.objects.restrict(user, action).filter(pk__in=pks).count() == len(pks)


class OTGuardImportView(View):
    """Loads OT guard's approved list onto one firewall as pass rules (#742, see ``otguard.py``). Needs add and change
    on firewall rules; a rule the person's object permissions do not take in undoes the whole import."""

    template_name = "netbox_pf/otguard_import.html"

    def _form(self, request: HttpRequest) -> forms.OTGuardImportForm:
        if not request.user.has_perms(("netbox_pf.add_firewallrule", "netbox_pf.change_firewallrule")):
            raise PermissionDenied
        form = forms.OTGuardImportForm(request.POST or None, request.FILES or None)
        device: Any = form.fields["device"]
        device.queryset = Device.objects.restrict(request.user, "view")
        return form

    def get(self, request: HttpRequest) -> HttpResponse:
        return render(request, self.template_name, {"form": self._form(request)})

    def post(self, request: HttpRequest) -> HttpResponse:
        form = self._form(request)
        if not form.is_valid():
            return render(request, self.template_name, {"form": form})
        data = form.cleaned_data
        try:
            with transaction.atomic():
                result = otguard.apply(
                    data["device"], data["interface"], data["direction"], data["first_sequence"], data["export"]
                )
                user = request.user
                if not (_covered(user, "add", result.created) and _covered(user, "change", result.updated)):
                    raise PermissionDenied
        except PermissionDenied:
            form.add_error(None, _("Your permissions do not cover these rules on this firewall; nothing was imported."))
            return render(request, self.template_name, {"form": form})
        sections = (
            (_("Added"), result.created),
            (_("Description updated"), result.updated),
            (_("Already there"), result.unchanged),
            (_("Imported earlier and no longer in the file: remove them if they are not needed"), result.stale),
        )
        return render(request, self.template_name, {"device": data["device"], "sections": sections})
