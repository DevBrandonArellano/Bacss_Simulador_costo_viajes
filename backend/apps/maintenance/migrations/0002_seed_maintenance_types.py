from django.db import migrations

MAINTENANCE_TYPES = [
    # code, name, default_interval_km (section 35)
    ("aceite", "Cambio de aceite", 5000),
    ("neumaticos", "Neumáticos", 40000),
    ("frenos", "Frenos", 30000),
    ("bateria", "Batería", 60000),
    ("filtro_aire", "Filtro de aire", 15000),
    ("alineacion_balanceo", "Alineación y balanceo", 10000),
    ("otro", "Otro", None),
]


def seed_maintenance_types(apps, schema_editor):
    MaintenanceType = apps.get_model("maintenance", "MaintenanceType")
    for code, name, interval_km in MAINTENANCE_TYPES:
        MaintenanceType.objects.update_or_create(
            code=code,
            defaults={"name": name, "default_interval_km": interval_km, "is_active": True},
        )


def unseed_maintenance_types(apps, schema_editor):
    MaintenanceType = apps.get_model("maintenance", "MaintenanceType")
    MaintenanceType.objects.filter(code__in=[code for code, _, _ in MAINTENANCE_TYPES]).delete()


class Migration(migrations.Migration):
    dependencies = [("maintenance", "0001_initial")]

    operations = [migrations.RunPython(seed_maintenance_types, unseed_maintenance_types)]
