"""RouteProvider abstraction (sections 64-68).

Strategy interface for turning an origin/destination into a suggested route
distance. This exists so a real provider (OpenStreetMap, Mapbox, Google
Maps) can be plugged in later without touching trip creation — but the spec
is explicit that no external API may ever be a hard dependency to calculate
a trip's cost (ISO/IEC 25010 reliability): the system must keep working at
100% with no provider configured. `ManualRouteProvider` is that guaranteed
fallback — it's also exactly today's actual behavior (the user types
`one_way_km` directly, section 19), not a stub bolted on for this phase.

Deliberately has no Django model and no `pytest.mark.django_db` in its
tests: the abstraction itself must not depend on the database either.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class RouteResult:
    """A distance *suggestion* from a provider — kept separate from the
    `one_way_km` a user actually saves on a Trip (section 19). A provider
    only ever proposes a value; the manually-entered/confirmed number is
    what gets persisted, so a bad or unavailable provider can never corrupt
    or block a trip's cost calculation."""

    one_way_km: Decimal
    source: str
    duration_minutes: Decimal | None = None


class RouteProvider(ABC):
    """A strategy for resolving a route between two free-text locations.

    Implementations must never raise for "I don't know this route" — return
    None so the caller falls back to manual entry. Raising is reserved for
    programmer error, not for an unresolved route or a missing API key
    (that's what `is_available()` is for).
    """

    name: str

    @abstractmethod
    def is_available(self) -> bool:
        """Whether this provider can be used right now (e.g. has a
        configured API key/reachable service). Callers should check this —
        or simply always fall back to `ManualRouteProvider` — before relying
        on `get_route`."""

    @abstractmethod
    def get_route(self, origin: str, destination: str) -> RouteResult | None:
        """Best-effort route lookup. Returns None if unavailable or the
        route can't be resolved; never raises for that case."""


class ManualRouteProvider(RouteProvider):
    """The only provider that exists today: the user types `one_way_km`
    directly and there is no lookup. Always available, and `get_route`
    always returns None because there is nothing to look up — this is the
    zero-configuration default the system runs on, satisfying the "never a
    hard dependency" requirement by construction rather than by wrapping a
    real provider in a try/except."""

    name = "manual"

    def is_available(self) -> bool:
        return True

    def get_route(self, origin: str, destination: str) -> RouteResult | None:
        return None


def get_route_provider() -> RouteProvider:
    """Single seam the rest of the system should call through (section 65:
    RouteProvider abstracto). Today it always returns the manual provider;
    swapping in a real one later (OpenStreetMap/Mapbox/Google) means
    changing this function only — no caller needs to know the difference."""
    return ManualRouteProvider()
