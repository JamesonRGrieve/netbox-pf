# SPDX-License-Identifier: AGPL-3.0-or-later
"""FilterSet tests against a real DB (no mocks)."""

from __future__ import annotations

from typing import TYPE_CHECKING, ClassVar

if TYPE_CHECKING:
    from netbox_dns.models import Zone
    from utilities.querysets import RestrictedQuerySet

from datetime import timedelta

from dcim.choices import InterfaceTypeChoices
from dcim.models import Device, Interface
from django.test import TestCase
from django.utils.timezone import localdate
from users.models import Owner
from utilities.testing import create_test_device

try:  # NetBox 4.7 renamed the filterset test mixins with a TestMixin suffix.
    from utilities.testing import ChangeLoggedFilterSetTestMixin
except ImportError:  # NetBox 4.6
    from utilities.testing import ChangeLoggedFilterSetTests as ChangeLoggedFilterSetTestMixin

from netbox_pf.choices import (
    AliasTypeChoices,
    EndpointTypeChoices,
    FirewallActionChoices,
    NATTypeChoices,
)
from netbox_pf.filtersets import (
    AliasFilterSet,
    FirewallRuleFilterSet,
    MSSClampFilterSet,
    NATRuleFilterSet,
    ResolverZoneFilterSet,
)
from netbox_pf.models import Alias, FirewallRule, MSSClamp, NATRule, ResolverZone
from netbox_pf.tests.factories import make_zone


class AliasFilterSetTest(TestCase):
    queryset: RestrictedQuerySet[Alias, Alias] = Alias.objects.all()

    @classmethod
    def setUpTestData(cls) -> None:
        Alias.objects.bulk_create(
            [
                Alias(name="Hosts", type=AliasTypeChoices.HOST, content="1.1.1.1"),
                Alias(name="Nets", type=AliasTypeChoices.NETWORK, content="10.0.0.0/8"),
                Alias(name="Ports", type=AliasTypeChoices.PORT, content="22,80"),
            ]
        )

    def test_type(self) -> None:
        self.assertEqual(AliasFilterSet({"type": [AliasTypeChoices.HOST]}, self.queryset).qs.count(), 1)

    def test_search_name_and_content(self) -> None:
        self.assertEqual(AliasFilterSet({"q": "Hosts"}, self.queryset).qs.count(), 1)
        self.assertEqual(AliasFilterSet({"q": "10.0.0.0"}, self.queryset).qs.count(), 1)


class FirewallRuleFilterSetTest(TestCase):
    device: Device
    device2: Device

    queryset: RestrictedQuerySet[FirewallRule, FirewallRule] = FirewallRule.objects.all()

    @classmethod
    def setUpTestData(cls) -> None:
        cls.device = create_test_device("fw1")
        cls.device2 = create_test_device("fw2")
        FirewallRule.objects.bulk_create(
            [
                FirewallRule(
                    device=cls.device,
                    sequence=0,
                    action=FirewallActionChoices.PASS,
                    source_type=EndpointTypeChoices.ANY,
                    destination_type=EndpointTypeChoices.SELF,
                    description="allow self",
                ),
                FirewallRule(
                    device=cls.device,
                    sequence=1,
                    action=FirewallActionChoices.BLOCK,
                    source_type=EndpointTypeChoices.ANY,
                    destination_type=EndpointTypeChoices.ANY,
                    log=True,
                    description="default block",
                ),
                FirewallRule(
                    device=cls.device,
                    sequence=2,
                    action=FirewallActionChoices.PASS,
                    source_type=EndpointTypeChoices.NETWORK,
                    source="10.0.0.0/8",
                    destination_type=EndpointTypeChoices.ANY,
                    interface="lan",
                ),
                # a second device proves the filter actually scopes (the original bug returned ALL)
                FirewallRule(
                    device=cls.device2,
                    sequence=0,
                    action=FirewallActionChoices.PASS,
                    source_type=EndpointTypeChoices.ANY,
                    destination_type=EndpointTypeChoices.ANY,
                    description="other device rule",
                ),
            ]
        )

    def test_action(self) -> None:
        self.assertEqual(FirewallRuleFilterSet({"action": [FirewallActionChoices.PASS]}, self.queryset).qs.count(), 3)

    def test_device_id(self) -> None:
        # the bug: ?device_id was ignored and returned ALL rules (here 4); these prove it scopes
        self.assertEqual(self.queryset.count(), 4)
        self.assertEqual(FirewallRuleFilterSet({"device_id": [self.device.pk]}, self.queryset).qs.count(), 3)
        self.assertEqual(FirewallRuleFilterSet({"device_id": [self.device2.pk]}, self.queryset).qs.count(), 1)

    def test_device_name(self) -> None:
        self.assertEqual(FirewallRuleFilterSet({"device": [self.device.name]}, self.queryset).qs.count(), 3)
        self.assertEqual(FirewallRuleFilterSet({"device": [self.device2.name]}, self.queryset).qs.count(), 1)

    def test_log_and_source_type(self) -> None:
        self.assertEqual(FirewallRuleFilterSet({"log": True}, self.queryset).qs.count(), 1)
        self.assertEqual(
            FirewallRuleFilterSet({"source_type": [EndpointTypeChoices.NETWORK]}, self.queryset).qs.count(), 1
        )

    def test_search(self) -> None:
        self.assertEqual(FirewallRuleFilterSet({"q": "default block"}, self.queryset).qs.count(), 1)
        self.assertEqual(FirewallRuleFilterSet({"q": "lan"}, self.queryset).qs.count(), 1)

    def test_owner_and_review(self) -> None:
        netops = Owner.objects.create(name="Network operations")
        today = localdate()
        FirewallRule.objects.filter(device=self.device, sequence=0).update(
            owner=netops, review_due=today - timedelta(days=1)
        )
        FirewallRule.objects.filter(device=self.device, sequence=1).update(review_due=today + timedelta(days=30))
        overdue = FirewallRule.objects.get(device=self.device, sequence=0)
        self.assertEqual(list(FirewallRuleFilterSet({"owner_id": [netops.pk]}, self.queryset).qs), [overdue])
        self.assertEqual(list(FirewallRuleFilterSet({"owner": ["Network operations"]}, self.queryset).qs), [overdue])
        self.assertEqual(list(FirewallRuleFilterSet({"review_overdue": True}, self.queryset).qs), [overdue])
        # a rule with no review date, or one still ahead, is not overdue
        self.assertEqual(FirewallRuleFilterSet({"review_overdue": False}, self.queryset).qs.count(), 3)
        self.assertEqual(FirewallRuleFilterSet({"review_due__lte": [today.isoformat()]}, self.queryset).qs.count(), 1)


class NATRuleFilterSetTest(TestCase):
    d1: Device
    d2: Device

    queryset: RestrictedQuerySet[NATRule, NATRule] = NATRule.objects.all()

    @classmethod
    def setUpTestData(cls) -> None:
        cls.d1 = create_test_device("nat1")
        cls.d2 = create_test_device("nat2")
        NATRule.objects.bulk_create(
            [
                NATRule(device=cls.d1, nat_type=NATTypeChoices.PORT_FORWARD, sequence=0, target="192.0.2.10"),
                NATRule(device=cls.d1, nat_type=NATTypeChoices.OUTBOUND, sequence=0, source="10.0.0.0/8"),
                NATRule(device=cls.d2, nat_type=NATTypeChoices.PORT_FORWARD, sequence=0, target="192.0.2.20"),
            ]
        )

    def test_device_id(self) -> None:
        self.assertEqual(NATRuleFilterSet({"device_id": [self.d1.pk]}, self.queryset).qs.count(), 2)
        self.assertEqual(NATRuleFilterSet({"device_id": [self.d2.pk]}, self.queryset).qs.count(), 1)

    def test_nat_type(self) -> None:
        self.assertEqual(NATRuleFilterSet({"nat_type": [NATTypeChoices.PORT_FORWARD]}, self.queryset).qs.count(), 2)


class MSSClampFilterSetTest(TestCase):
    house: Device
    shop: Device
    bge4: Interface
    house_hh: Interface
    shop_hh: Interface

    queryset: RestrictedQuerySet[MSSClamp, MSSClamp] = MSSClamp.objects.all()

    @classmethod
    def setUpTestData(cls) -> None:
        cls.house = create_test_device("house")
        cls.shop = create_test_device("shop")
        virtual = InterfaceTypeChoices.TYPE_VIRTUAL
        cls.bge4 = Interface.objects.create(device=cls.house, name="bge4", type=virtual)
        cls.house_hh = Interface.objects.create(device=cls.house, name="HOME_HOSTS", type=virtual)
        cls.shop_hh = Interface.objects.create(device=cls.shop, name="HOME_HOSTS", type=virtual)
        MSSClamp.objects.bulk_create(
            [
                MSSClamp(device=cls.house, interface=cls.bge4, mss=1340, description="wan"),
                MSSClamp(device=cls.house, interface=cls.house_hh, mss=1240),
                MSSClamp(device=cls.shop, interface=cls.shop_hh, mss=1240),
            ]
        )

    def test_device_id(self) -> None:
        self.assertEqual(MSSClampFilterSet({"device_id": [self.house.pk]}, self.queryset).qs.count(), 2)
        self.assertEqual(MSSClampFilterSet({"device_id": [self.shop.pk]}, self.queryset).qs.count(), 1)

    def test_device_name(self) -> None:
        self.assertEqual(MSSClampFilterSet({"device": ["house"]}, self.queryset).qs.count(), 2)

    def test_interface_id(self) -> None:
        qs = MSSClampFilterSet({"interface_id": [self.shop_hh.pk]}, self.queryset).qs
        self.assertEqual([c.device for c in qs], [self.shop])

    def test_mss(self) -> None:
        self.assertEqual(MSSClampFilterSet({"mss": [1240]}, self.queryset).qs.count(), 2)
        self.assertEqual(MSSClampFilterSet({"mss": [1340]}, self.queryset).qs.count(), 1)

    def test_search(self) -> None:
        self.assertEqual(MSSClampFilterSet({"q": "HOME_HOSTS"}, self.queryset).qs.count(), 2)
        self.assertEqual(MSSClampFilterSet({"q": "shop"}, self.queryset).qs.count(), 1)
        self.assertEqual(MSSClampFilterSet({"q": "wan"}, self.queryset).qs.count(), 1)


class ResolverZoneFilterSetTest(TestCase, ChangeLoggedFilterSetTestMixin):
    mgmt: Zone
    lan: Zone
    house: Device
    shop: Device

    queryset: ClassVar[RestrictedQuerySet[ResolverZone, ResolverZone]] = ResolverZone.objects.all()
    filterset = ResolverZoneFilterSet

    @classmethod
    def setUpTestData(cls) -> None:
        cls.house = create_test_device("house")
        cls.shop = create_test_device("shop")
        cls.lan = make_zone("lan.example.com")
        cls.mgmt = make_zone("mgmt.example.com")
        ResolverZone.objects.bulk_create(
            [
                ResolverZone(device=cls.house, zone=cls.lan, description="home lan"),
                ResolverZone(device=cls.house, zone=cls.mgmt),
                ResolverZone(device=cls.shop, zone=cls.lan),
            ]
        )

    def test_device_id(self) -> None:
        self.assertEqual(self.filterset({"device_id": [self.house.pk]}, self.queryset).qs.count(), 2)
        self.assertEqual(self.filterset({"device_id": [self.shop.pk]}, self.queryset).qs.count(), 1)

    def test_device(self) -> None:
        self.assertEqual(self.filterset({"device": ["house"]}, self.queryset).qs.count(), 2)
        self.assertEqual(self.filterset({"device": ["house", "shop"]}, self.queryset).qs.count(), 3)

    def test_zone_id(self) -> None:
        self.assertEqual(self.filterset({"zone_id": [self.lan.pk]}, self.queryset).qs.count(), 2)
        self.assertEqual(self.filterset({"zone_id": [self.mgmt.pk]}, self.queryset).qs.count(), 1)

    def test_zone(self) -> None:
        self.assertEqual(self.filterset({"zone": ["lan.example.com"]}, self.queryset).qs.count(), 2)
        qs = self.filterset({"zone": ["mgmt.example.com"], "device": ["house"]}, self.queryset).qs
        self.assertEqual([(rz.device, rz.zone) for rz in qs], [(self.house, self.mgmt)])

    def test_description(self) -> None:
        self.assertEqual(self.filterset({"description": ["home lan"]}, self.queryset).qs.count(), 1)

    def test_q(self) -> None:
        self.assertEqual(self.filterset({"q": "mgmt"}, self.queryset).qs.count(), 1)
        self.assertEqual(self.filterset({"q": "shop"}, self.queryset).qs.count(), 1)
        self.assertEqual(self.filterset({"q": "home"}, self.queryset).qs.count(), 1)
