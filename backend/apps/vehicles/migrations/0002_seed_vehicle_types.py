from django.db import migrations

VEHICLE_TYPES = [
    ("automovil", "Automóvil"),
    ("suv", "SUV"),
    ("camioneta", "Camioneta"),
    ("motocicleta", "Motocicleta"),
    ("van", "Van"),
    ("camion", "Camión"),
]


def seed_vehicle_types(apps, schema_editor):
    VehicleType = apps.get_model("vehicles", "VehicleType")
    for code, name in VEHICLE_TYPES:
        VehicleType.objects.update_or_create(
            code=code, defaults={"name": name, "is_active": True}
        )


def unseed_vehicle_types(apps, schema_editor):
    VehicleType = apps.get_model("vehicles", "VehicleType")
    VehicleType.objects.filter(code__in=[code for code, _ in VEHICLE_TYPES]).delete()


class Migration(migrations.Migration):
    dependencies = [("vehicles", "0001_initial")]

    operations = [migrations.RunPython(seed_vehicle_types, unseed_vehicle_types)]
