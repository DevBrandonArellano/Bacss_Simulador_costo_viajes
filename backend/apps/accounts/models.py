from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Custom user model (section 6), set as AUTH_USER_MODEL from project
    start so it can grow without a disruptive migration later."""


class UserPreference(models.Model):
    """Per-user display preferences (section 6). Defaults: USD, kilometers,
    liters, decimal system — as required by the spec."""

    class Currency(models.TextChoices):
        USD = "USD", "USD"
        EUR = "EUR", "EUR"
        COP = "COP", "COP"
        PEN = "PEN", "PEN"
        MXN = "MXN", "MXN"

    class DistanceUnit(models.TextChoices):
        KM = "km", "Kilómetros"
        MI = "mi", "Millas"

    class ConsumptionUnit(models.TextChoices):
        LITERS = "liters", "Litros"
        GALLONS = "gallons", "Galones"

    class DateFormat(models.TextChoices):
        DMY = "DD/MM/YYYY", "DD/MM/YYYY"
        MDY = "MM/DD/YYYY", "MM/DD/YYYY"
        YMD = "YYYY-MM-DD", "YYYY-MM-DD"

    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="preferences"
    )
    currency = models.CharField(
        max_length=3, choices=Currency.choices, default=Currency.USD
    )
    distance_unit = models.CharField(
        max_length=2, choices=DistanceUnit.choices, default=DistanceUnit.KM
    )
    consumption_unit = models.CharField(
        max_length=7, choices=ConsumptionUnit.choices, default=ConsumptionUnit.LITERS
    )
    date_format = models.CharField(
        max_length=10, choices=DateFormat.choices, default=DateFormat.DMY
    )
    timezone = models.CharField(max_length=64, default="America/Guayaquil")

    def __str__(self) -> str:
        return f"Preferences({self.user})"
