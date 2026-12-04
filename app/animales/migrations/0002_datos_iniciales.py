"""Especies y razas de uso común, y los animales de ejemplo que ya usan los demás módulos."""
from datetime import date
from decimal import Decimal

from django.db import migrations


MESTIZO = 'Mestizo / sin raza definida'

ESPECIES = {
    'Canino': ['Pastor alemán', 'Labrador retriever', 'Poodle', 'Pitbull'],
    'Felino': ['Siamés', 'Persa'],
    'Bovino': ['Holstein', 'Brahman', 'Carora', 'Jersey'],
    'Equino': ['Criollo', 'Cuarto de milla'],
    'Porcino': ['Landrace', 'Duroc'],
    'Caprino': ['Nubia', 'Saanen'],
    'Ovino': ['Pelibuey', 'Dorper'],
    'Ave': ['Gallina ponedora', 'Pollo de engorde'],
    'Otra': [],
}

# (id, nombre, especie, raza, sexo, nacimiento, peso, color, cédula del propietario)
ANIMALES = [
    (1, 'Luna', 'Canino', MESTIZO, 'Hembra', date(2022, 3, 15), '4.50', 'Blanco y marrón', 10000001),
    (2, 'Michi', 'Felino', MESTIZO, 'Macho', date(2024, 7, 2), '3.20', 'Gris', 10000002),
    (3, 'Rocky', 'Canino', 'Pastor alemán', 'Macho', date(2019, 5, 20), '28.00', 'Negro y fuego', 10000003),
    (4, 'Pelusa', 'Otra', MESTIZO, 'Desconocido', date(2025, 1, 10), '1.80', 'Beige', 10000004),
    (5, 'Toby', 'Canino', MESTIZO, 'Macho', date(2023, 11, 30), '9.10', 'Café', 10000001),
    (6, '', 'Bovino', 'Holstein', 'Hembra', date(2024, 2, 10), '380.00', 'Blanco y negro', 10000005),
]


def crear(apps, schema_editor):
    Especie = apps.get_model('animales', 'Especie')
    Raza = apps.get_model('animales', 'Raza')
    Animal = apps.get_model('animales', 'Animal')
    Cliente = apps.get_model('clientes', 'Cliente')

    for nombre, razas in ESPECIES.items():
        especie, _ = Especie.objects.get_or_create(nombre_especie=nombre)
        for raza in [MESTIZO, *razas]:
            Raza.objects.get_or_create(especie=especie, nombre_r=raza)

    for pk, nombre, especie, raza, sexo, nacimiento, peso, color, cedula in ANIMALES:
        cliente = Cliente.objects.filter(pk=cedula).first()
        if cliente is None:
            continue
        especie = Especie.objects.get(nombre_especie=especie)
        Animal.objects.get_or_create(id=pk, defaults={
            'cliente': cliente, 'especie': especie,
            'raza': Raza.objects.get(especie=especie, nombre_r=raza),
            'nombre_a': nombre, 'sexo': sexo, 'fecha_naci': nacimiento,
            'peso_inicial': Decimal(peso), 'color': color,
        })


def borrar(apps, schema_editor):
    apps.get_model('animales', 'Animal').objects.filter(id__in=[a[0] for a in ANIMALES]).delete()


class Migration(migrations.Migration):
    dependencies = [
        ('animales', '0001_initial'),
        ('clientes', '0002_clientes_iniciales'),
    ]
    operations = [migrations.RunPython(crear, borrar)]
