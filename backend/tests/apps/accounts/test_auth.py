import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from apps.accounts.models import User, UserPreference

pytestmark = pytest.mark.django_db


@pytest.fixture
def client():
    return APIClient()


def test_register_creates_user_with_default_preferences(client):
    response = client.post(
        reverse("auth-register"),
        {"username": "brandon", "email": "brandon@example.com", "password": "S3curePass!"},
    )
    assert response.status_code == 201

    user = User.objects.get(username="brandon")
    assert user.check_password("S3curePass!")

    preferences = UserPreference.objects.get(user=user)
    assert preferences.currency == UserPreference.Currency.USD
    assert preferences.distance_unit == UserPreference.DistanceUnit.KM
    assert preferences.consumption_unit == UserPreference.ConsumptionUnit.LITERS


def test_register_rejects_weak_password(client):
    response = client.post(
        reverse("auth-register"),
        {"username": "weakuser", "email": "weak@example.com", "password": "123"},
    )
    assert response.status_code == 400
    assert not User.objects.filter(username="weakuser").exists()


def test_login_with_valid_credentials(client):
    User.objects.create_user(username="brandon", password="S3curePass!")
    response = client.post(
        reverse("auth-login"), {"username": "brandon", "password": "S3curePass!"}
    )
    assert response.status_code == 200
    assert response.data["username"] == "brandon"


def test_login_with_invalid_credentials(client):
    User.objects.create_user(username="brandon", password="S3curePass!")
    response = client.post(
        reverse("auth-login"), {"username": "brandon", "password": "wrong"}
    )
    assert response.status_code == 401


def test_me_requires_authentication(client):
    response = client.get(reverse("auth-me"))
    assert response.status_code in (401, 403)


def test_me_returns_authenticated_user(client):
    user = User.objects.create_user(username="brandon", password="S3curePass!")
    client.force_authenticate(user=user)
    response = client.get(reverse("auth-me"))
    assert response.status_code == 200
    assert response.data["username"] == "brandon"


def test_logout_clears_session(client):
    user = User.objects.create_user(username="brandon", password="S3curePass!")
    client.login(username="brandon", password="S3curePass!")
    response = client.post(reverse("auth-logout"))
    assert response.status_code == 204

    me_response = client.get(reverse("auth-me"))
    assert me_response.status_code in (401, 403)


def test_update_own_preferences(client):
    user = User.objects.create_user(username="brandon", password="S3curePass!")
    client.force_authenticate(user=user)
    response = client.patch(
        reverse("auth-me-preferences"), {"currency": "COP", "distance_unit": "mi"}
    )
    assert response.status_code == 200
    user.refresh_from_db()
    assert user.preferences.currency == "COP"
    assert user.preferences.distance_unit == "mi"


def test_preferences_are_isolated_per_user(client):
    user_a = User.objects.create_user(username="alice", password="S3curePass!")
    user_b = User.objects.create_user(username="bob", password="S3curePass!")
    user_a.preferences.currency = "EUR"
    user_a.preferences.save()

    client.force_authenticate(user=user_b)
    response = client.get(reverse("auth-me-preferences"))
    assert response.status_code == 200
    assert response.data["currency"] == UserPreference.Currency.USD
