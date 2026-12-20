# SPDX-License-Identifier: AGPL-3.0-or-later
"""Filterset free-text search and model display helpers, against a real DB (no mocks)."""

from dcim.models import Device
from django.test import TestCase
from utilities.testing import create_test_device

from netbox_pf.choices import NATTypeChoices
from netbox_pf.filtersets import (
    FirewallCategoryFilterSet,
    GatewayFilterSet,
    GatewayGroupFilterSet,
    GatewayGroupMemberFilterSet,
    ManagementACLFilterSet,
    NATRuleFilterSet,
)
from netbox_pf.models import (
    FirewallCategory,
    Gateway,
    GatewayGroup,
    GatewayGroupMember,
    ManagementACL,
    NATRule,
    NATSettings,
)


class SearchTest(TestCase):
    device: Device

    @classmethod
    def setUpTestData(cls) -> None:
        cls.device = create_test_device("srch-fw")

    def test_nat_rule_search(self) -> None:
        NATRule.objects.create(
            device=self.device, nat_type=NATTypeChoices.OUTBOUND, sequence=0, description="uplink masquerade"
        )
        NATRule.objects.create(
            device=self.device, nat_type=NATTypeChoices.PORT_FORWARD, sequence=1, target="192.0.2.44"
        )
        qs = NATRule.objects.all()
        self.assertEqual(NATRuleFilterSet({"q": "masquerade"}, qs).qs.get().sequence, 0)
        self.assertEqual(NATRuleFilterSet({"q": "192.0.2.44"}, qs).qs.get().sequence, 1)
        self.assertEqual(NATRuleFilterSet({"q": "nomatch"}, qs).qs.count(), 0)

    def test_category_search(self) -> None:
        FirewallCategory.objects.create(device=self.device, name="Ingress", description="inbound traffic")
        FirewallCategory.objects.create(device=self.device, name="Egress")
        qs = FirewallCategory.objects.all()
        self.assertEqual(FirewallCategoryFilterSet({"q": "ingress"}, qs).qs.get().name, "Ingress")
        self.assertEqual(FirewallCategoryFilterSet({"q": "inbound"}, qs).qs.get().name, "Ingress")

    def test_gateway_search(self) -> None:
        Gateway.objects.create(device=self.device, name="WAN_A", interface="igb0", address="192.0.2.1")
        Gateway.objects.create(device=self.device, name="WAN_B", interface="igb1", description="backup link")
        qs = Gateway.objects.all()
        self.assertEqual(GatewayFilterSet({"q": "wan_a"}, qs).qs.get().name, "WAN_A")
        self.assertEqual(GatewayFilterSet({"q": "igb1"}, qs).qs.get().name, "WAN_B")
        self.assertEqual(GatewayFilterSet({"q": "backup"}, qs).qs.get().name, "WAN_B")

    def test_group_and_member_search(self) -> None:
        gw = Gateway.objects.create(device=self.device, name="WAN_A", interface="igb0", address="192.0.2.1")
        grp = GatewayGroup.objects.create(device=self.device, name="FAILOVER", description="primary pair")
        GatewayGroup.objects.create(device=self.device, name="OTHER")
        GatewayGroupMember.objects.create(group=grp, gateway=gw, tier=1)
        groups = GatewayGroup.objects.all()
        self.assertEqual(GatewayGroupFilterSet({"q": "failover"}, groups).qs.get().name, "FAILOVER")
        self.assertEqual(GatewayGroupFilterSet({"q": "pair"}, groups).qs.get().name, "FAILOVER")
        members = GatewayGroupMember.objects.all()
        self.assertEqual(GatewayGroupMemberFilterSet({"q": "failover"}, members).qs.count(), 1)
        self.assertEqual(GatewayGroupMemberFilterSet({"q": "wan_a"}, members).qs.count(), 1)
        self.assertEqual(GatewayGroupMemberFilterSet({"q": "other"}, members).qs.count(), 0)

    def test_management_acl_search(self) -> None:
        ManagementACL.objects.create(device=self.device, source_network="192.0.2.0/24")
        ManagementACL.objects.create(device=self.device, source_network="198.51.100.0/24")
        qs = ManagementACL.objects.all()
        self.assertEqual(ManagementACLFilterSet({"q": "198.51.100"}, qs).qs.get().source_network, "198.51.100.0/24")
        self.assertEqual(ManagementACLFilterSet({"q": "srch-fw"}, qs).qs.count(), 2)


class LabelTest(TestCase):
    device: Device

    @classmethod
    def setUpTestData(cls) -> None:
        cls.device = create_test_device("lbl-fw")

    def test_gateway_group_str_and_url(self) -> None:
        grp = GatewayGroup.objects.create(device=self.device, name="GRP")
        self.assertEqual(str(grp), f"{self.device}: GRP")
        self.assertEqual(grp.get_absolute_url(), f"/plugins/pf/gateway-groups/{grp.pk}/")

    def test_member_str(self) -> None:
        gw = Gateway.objects.create(device=self.device, name="WAN_A", interface="igb0", address="192.0.2.1")
        grp = GatewayGroup.objects.create(device=self.device, name="GRP")
        member = GatewayGroupMember.objects.create(group=grp, gateway=gw, tier=2)
        self.assertEqual(str(member), "GRP: WAN_A (tier 2)")

    def test_outbound_mode_color(self) -> None:
        self.assertEqual(NATSettings(device=self.device, outbound_mode="hybrid").get_outbound_mode_color(), "blue")
        self.assertEqual(NATSettings(device=self.device, outbound_mode="disabled").get_outbound_mode_color(), "gray")
