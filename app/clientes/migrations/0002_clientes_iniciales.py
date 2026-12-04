"""Carga los clientes de ejemplo que ya usan los demás módulos de demostración."""
from django.db import migrations


CLIENTES = [
    (10000001, 'María', 'Pérez', '555-0101', 'maria.perez@correo.com', 'Av. Principal 120'),
    (10000002, 'Juan', 'Quispe', '555-0148', '', 'Jr. Los Olivos 45'),
    (10000003, 'Lucía', 'Ramos', '555-0175', 'lucia.ramos@correo.com', 'Calle Las Flores 88'),
    (10000004, 'Carlos', 'Mendoza', '555-0192', '', 'Pasaje Sol 7'),
    (10000005, 'Pedro', 'Huamán', '555-0233', '', 'Km 14 carretera a la costa'),
]


def crear(apps, schema_editor):
    Cliente = apps.get_model('clientes', 'Cliente')
    for cedula, nombres, apellidos, telefono, correo, direccion in CLIENTES:
        Cliente.objects.get_or_create(cedula=cedula, defaults={
            'nombres_c': nombres, 'apellidos_c': apellidos, 'telefono_c': telefono,
            'correo_c': correo, 'direccion_c': direccion,
        })


def borrar(apps, schema_editor):
    Cliente = apps.get_model('clientes', 'Cliente')
    Cliente.objects.filter(cedula__in=[c[0] for c in CLIENTES]).delete()


class Migration(migrations.Migration):
    dependencies = [('clientes', '0001_initial')]
    operations = [migrations.RunPython(crear, borrar)]
