# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations

from typing import Any

from .schema import MSSClampQuery, NATSettingsQuery, ResolverZoneQuery

schema: list[Any] = [MSSClampQuery, ResolverZoneQuery, NATSettingsQuery]
