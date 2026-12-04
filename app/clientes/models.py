from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models


CEDULA_MAXIMA = 999_999_999

validar_telefono = RegexValidator(
    r'^\+?[0-9][0-9\s()-]{6,24}$',
    'Ingresa un teléfono válido: solo números, espacios, guiones o paréntesis.',
)


class Cliente(models.Model):
    """Propietario de animales y comprador. Corresponde a la tabla Clientes."""

    cedula = models.PositiveIntegerField(
        'cédula',
        primary_key=True,
        db_column='idClientes',
        validators=[MinValueValidator(1), MaxValueValidator(CEDULA_MAXIMA)],
        error_messages={'unique': 'Ya existe un cliente registrado con esta cédula.'},
    )
    nombres_c = models.CharField('nombres', max_length=80)
    apellidos_c = models.CharField('apellidos', max_length=80)
    telefono_c = models.CharField('teléfono', max_length=25, validators=[validar_telefono])
    correo_c = models.EmailField('correo', max_length=100, blank=True)
    direccion_c = models.CharField('dirección', max_length=150, blank=True)

    class Meta:
        db_table = 'Clientes'
        ordering = ['apellidos_c', 'nombres_c']
        verbose_name = 'cliente'
        verbose_name_plural = 'clientes'

    def __str__(self):
        return self.nombre_completo

    @property
    def nombre_completo(self):
        return f'{self.nombres_c} {self.apellidos_c}'.strip()
