# SPDX-License-Identifier: AGPL-3.0-or-later
"""Import of the OT guard approved list as firewall rules (#742, card 593). Format reference: opnsense-ot-guard
86079f9 (its README's API section), which keeps client, server and protocol unique.

The file is os-ot-guard's export (``GET /api/otguard/settings/export``, format ``otguard-approved/1``):
``conversations``, each with ``client``, ``server``, ``protocol``, ``description`` and ``ports`` (``transport``,
``port``). Every conversation and port becomes one pass quick rule from the client to the server's port; EtherNet/IP's
implicit I/O (UDP 2222) also gets the rule back from the server to the client's 2222, which the scanner's state does not
always cover. The file has no ID per entry, so a rule is found again by its source, destination, transport and port
among the firewall's imported rules (``origin`` = otguard). A re-import adds what is new and updates a changed
description; it deletes nothing, and lists the imported rules no longer in the file for a person to remove.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from ipaddress import ip_address
from typing import TYPE_CHECKING, Any, cast

from django.core.exceptions import ValidationError
from django.db import transaction

from .choices import EndpointTypeChoices, FirewallActionChoices, IPProtocolChoices, RuleOriginChoices
from .models import FirewallRule

if TYPE_CHECKING:
    from dcim.models import Device

FORMAT = "otguard-approved/1"
PROTOCOLS = {
    "modbus": "Modbus/TCP",
    "dnp3": "DNP3",
    "enip": "EtherNet/IP",
    "s7": "Siemens S7",
    "bacnet": "BACnet/IP",
    "iec104": "IEC 60870-5-104",
    "opcua": "OPC UA",
}
RETURN_PORTS = frozenset({("enip", "udp", 2222)})
TRANSPORTS = frozenset({"tcp", "udp"})
DESCRIPTION_MAX = 255

Key = tuple[str, str, str, str]


@dataclass(frozen=True)
class Wanted:
    """One rule the file asks for."""

    source: str
    destination: str
    transport: str
    port: int
    ipprotocol: str
    description: str

    @property
    def key(self) -> Key:
        return (self.source, self.destination, self.transport, str(self.port))


@dataclass
class Result:
    created: list[FirewallRule] = field(default_factory=list[FirewallRule])
    updated: list[FirewallRule] = field(default_factory=list[FirewallRule])
    unchanged: list[FirewallRule] = field(default_factory=list[FirewallRule])
    stale: list[FirewallRule] = field(default_factory=list[FirewallRule])


def _mapping(value: object) -> dict[str, object]:
    return cast("dict[str, object]", value) if isinstance(value, dict) else {}


def _items(value: object) -> list[object]:
    return cast("list[object]", value) if isinstance(value, list) else []


def _address(row: int, what: str, value: object) -> str:
    try:
        return str(ip_address(str(value)))
    except ValueError:
        raise ValidationError(f"Row {row}: the {what} {value!r} is not a single address.") from None


def _port(row: int, port: object) -> tuple[str, int]:
    entry = _mapping(port)
    transport, number = entry.get("transport"), entry.get("port")
    if transport not in TRANSPORTS or type(number) is not int or not 0 < number < 65536:
        raise ValidationError(f"Row {row}: {port!r} is not a TCP or UDP port.")
    return str(transport), number


def _rules(row: int, conversation: object) -> list[Wanted]:
    entry = _mapping(conversation)
    client = _address(row, "client", entry.get("client"))
    server = _address(row, "server", entry.get("server"))
    if ip_address(client).version != ip_address(server).version:
        raise ValidationError(f"Row {row}: the client and the server are not the same IP version.")
    protocol = str(entry.get("protocol"))
    if protocol not in PROTOCOLS:
        raise ValidationError(f"Row {row}: {protocol!r} is not a protocol OT guard knows.")
    ports = _items(entry.get("ports"))
    if not ports:
        raise ValidationError(f"Row {row}: the conversation has no ports.")
    ipprotocol = IPProtocolChoices.INET if ip_address(client).version == 4 else IPProtocolChoices.INET6
    text = str(entry.get("description") or "")
    described = f"OT guard {PROTOCOLS[protocol]}: {text}" if text else f"OT guard {PROTOCOLS[protocol]}"
    found: list[Wanted] = []
    for port in ports:
        transport, number = _port(row, port)
        found.append(Wanted(client, server, transport, number, ipprotocol, described[:DESCRIPTION_MAX]))
        if (protocol, transport, number) in RETURN_PORTS:
            back = f"{described} (return)"[:DESCRIPTION_MAX]
            found.append(Wanted(server, client, transport, number, ipprotocol, back))
    return found


def wanted(data: object) -> list[Wanted]:
    """The rules an export asks for, one per source, destination, transport and port (the first row's description
    wins). A ValidationError names the first thing wrong; nothing is half-read."""
    export = _mapping(data)
    if export.get("format") != FORMAT:
        raise ValidationError(f"This is not an OT guard export (format {FORMAT}).")
    if not isinstance(export.get("conversations"), list):
        raise ValidationError("The export has no list of conversations.")
    conversations = _items(export.get("conversations"))
    found: dict[Key, Wanted] = {}
    for row, conversation in enumerate(conversations, 1):
        for rule in _rules(row, conversation):
            found.setdefault(rule.key, rule)
    return list(found.values())


def _key(rule: FirewallRule) -> Key:
    return (rule.source, rule.destination, rule.protocol, rule.destination_port)


def apply(device: Device, interface: str, direction: str, first_sequence: int, rules: list[Wanted]) -> Result:
    """Adds the rules ``device`` lacks on ``interface`` and ``direction``, numbered from ``first_sequence`` up through
    the free numbers, and updates an imported rule whose description changed. All or nothing."""
    mine: Any = FirewallRule.objects.filter(device=device, origin=RuleOriginChoices.OTGUARD)
    existing: dict[Key, FirewallRule] = {_key(rule): rule for rule in mine}
    taken: set[int] = set(FirewallRule.objects.filter(device=device).values_list("sequence", flat=True))
    result = Result()
    sequence = first_sequence
    with transaction.atomic():
        for want in rules:
            rule = existing.pop(want.key, None)
            if rule is None:
                while sequence in taken:
                    sequence += 1
                taken.add(sequence)
                rule = FirewallRule(
                    device=device,
                    sequence=sequence,
                    action=FirewallActionChoices.PASS,
                    quick=True,
                    interface=interface,
                    direction=direction,
                    ipprotocol=want.ipprotocol,
                    protocol=want.transport,
                    source_type=EndpointTypeChoices.ADDRESS,
                    source=want.source,
                    destination_type=EndpointTypeChoices.ADDRESS,
                    destination=want.destination,
                    destination_port=str(want.port),
                    description=want.description,
                    origin=RuleOriginChoices.OTGUARD,
                )
                rule.full_clean()
                rule.save()
                result.created.append(rule)
            elif rule.description != want.description:
                rule.snapshot()
                rule.description = want.description
                rule.full_clean()
                rule.save()
                result.updated.append(rule)
            else:
                result.unchanged.append(rule)
    result.stale = sorted(existing.values(), key=lambda rule: rule.sequence)
    return result
