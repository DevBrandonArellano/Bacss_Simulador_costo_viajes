"""No `pytestmark = pytest.mark.django_db` here on purpose: the whole point
of the RouteProvider abstraction (section 64-68) is that it doesn't need a
database or any external service to be usable, so these tests run without
Postgres."""
from decimal import Decimal

import pytest

from apps.integrations.route_providers import (
    ManualRouteProvider,
    RouteProvider,
    RouteResult,
    get_route_provider,
)


def test_route_provider_section_64_is_an_abstract_interface():
    with pytest.raises(TypeError):
        RouteProvider()


def test_route_provider_section_65_manual_is_the_default():
    provider = get_route_provider()
    assert isinstance(provider, ManualRouteProvider)


def test_route_provider_section_65_manual_is_always_available():
    assert ManualRouteProvider().is_available() is True


def test_route_provider_section_66_manual_never_resolves_a_route():
    # The manual provider represents "the user types one_way_km themselves"
    # (current trip creation behavior) — there's nothing to look up.
    result = ManualRouteProvider().get_route("Quito", "Ibarra")
    assert result is None


def test_route_provider_section_66_manual_name_identifies_the_source():
    assert ManualRouteProvider().name == "manual"


def test_route_provider_section_67_a_real_provider_can_be_plugged_in():
    """Strategy/Adapter shape check: a hypothetical real implementation only
    has to satisfy the RouteProvider interface — no other part of the system
    needs to change to accept it (section 65 abstraction requirement)."""

    class FakeOpenStreetMapProvider(RouteProvider):
        name = "openstreetmap"

        def is_available(self) -> bool:
            return True

        def get_route(self, origin: str, destination: str) -> RouteResult | None:
            return RouteResult(one_way_km=Decimal("187.4"), source=self.name, duration_minutes=Decimal("165"))

    provider = FakeOpenStreetMapProvider()
    result = provider.get_route("Quito", "Ibarra")
    assert result.one_way_km == Decimal("187.4")
    assert result.source == "openstreetmap"


def test_route_provider_section_68_unavailable_provider_reports_it():
    class UnconfiguredProvider(RouteProvider):
        name = "mapbox"

        def is_available(self) -> bool:
            return False

        def get_route(self, origin: str, destination: str) -> RouteResult | None:
            raise AssertionError("should not be called when is_available() is False")

    provider = UnconfiguredProvider()
    assert provider.is_available() is False


def test_route_provider_section_68_incomplete_implementation_cannot_be_instantiated():
    # A subclass that forgets to implement part of the interface stays
    # abstract too — this is what keeps the contract enforced (section 65).
    class MissingGetRoute(RouteProvider):
        name = "broken"

        def is_available(self) -> bool:
            return True

    with pytest.raises(TypeError):
        MissingGetRoute()
