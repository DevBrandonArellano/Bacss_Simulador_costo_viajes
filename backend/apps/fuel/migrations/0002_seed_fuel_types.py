from django.db import migrations

FUEL_TYPES = [
    # code, name, energy_type
    ("gasolina", "Gasolina", "liquid"),
    ("diesel", "Diésel", "liquid"),
    ("gasolina_extra", "Gasolina Extra", "liquid"),
    ("gasolina_super", "Gasolina Súper", "liquid"),
    ("diesel_premium", "Diésel Premium", "liquid"),
    ("glp", "GLP", "liquid"),
    ("gnv", "GNV", "liquid"),
    ("etanol", "Etanol", "liquid"),
    ("hibrido", "Híbrido", "hybrid"),
    ("electricidad", "Electricidad", "electric"),
]


def seed_fuel_types(apps, schema_editor):
    FuelType = apps.get_model("fuel", "FuelType")
    for code, name, energy_type in FUEL_TYPES:
        FuelType.objects.update_or_create(
            code=code, defaults={"name": name, "energy_type": energy_type, "is_active": True}
        )


def unseed_fuel_types(apps, schema_editor):
    FuelType = apps.get_model("fuel", "FuelType")
    FuelType.objects.filter(code__in=[code for code, _, _ in FUEL_TYPES]).delete()


class Migration(migrations.Migration):
    dependencies = [("fuel", "0001_initial")]

    operations = [migrations.RunPython(seed_fuel_types, unseed_fuel_types)]
