# SPDX-License-Identifier: AGPL-3.0-or-later

from __future__ import annotations

from netbox.api.routers import NetBoxRouter

from . import views

app_name = "netbox_pf"

router: NetBoxRouter = NetBoxRouter()
router.register("aliases", views.AliasViewSet)
router.register("firewall-rules", views.FirewallRuleViewSet)
router.register("nat-rules", views.NATRuleViewSet)
router.register("categories", views.FirewallCategoryViewSet)
router.register("gateways", views.GatewayViewSet)
router.register("gateway-groups", views.GatewayGroupViewSet)
router.register("gateway-group-members", views.GatewayGroupMemberViewSet)
router.register("management-acls", views.ManagementACLViewSet)
router.register("mss-clamps", views.MSSClampViewSet)
router.register("resolver-zones", views.ResolverZoneViewSet)
router.register("nat-settings", views.NATSettingsViewSet)

urlpatterns = router.urls
