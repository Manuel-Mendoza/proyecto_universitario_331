from datetime import date

from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone

from clientes.models import Cliente


class Especie(models.Model):
    """Tabla Especie del script SQL."""

    id = models.AutoField(primary_key=True, db_column='idEspecie')
    nombre_especie = models.CharField('especie', max_length=60, unique=True)
    descripcion_espe = models.CharField('descripción', max_length=150, blank=True)

    class Meta:
        db_table = 'Especie'
        ordering = ['nombre_especie']
        verbose_name = 'especie'
        verbose_name_plural = 'especies'

    def __str__(self):
        return self.nombre_especie


class Raza(models.Model):
    """Tabla Raza del script SQL: cada raza pertenece a una especie."""

    id = models.AutoField(primary_key=True, db_column='idRaza')
    especie = models.ForeignKey(
        Especie, on_delete=models.PROTECT, related_name='razas', db_column='Especie_idEspecie',
    )
    nombre_r = models.CharField('raza', max_length=60)
    descripcion_r = models.CharField('descripción', max_length=150, blank=True)

    class Meta:
        db_table = 'Raza'
        ordering = ['especie__nombre_especie', 'nombre_r']
        constraints = [
            models.UniqueConstraint(fields=['especie', 'nombre_r'], name='raza_unica_por_especie'),
        ]
        verbose_name = 'raza'
        verbose_name_plural = 'razas'

    def __str__(self):
        return self.nombre_r


class Animal(models.Model):
    """Tabla Animal del script SQL. Se elimina junto con su propietario (cascada)."""

    class Sexo(models.TextChoices):
        MACHO = 'Macho', 'Macho'
        HEMBRA = 'Hembra', 'Hembra'
        DESCONOCIDO = 'Desconocido', 'Desconocido'

    id = models.AutoField(primary_key=True, db_column='idAnimal')
    cliente = models.ForeignKey(
        Cliente, on_delete=models.CASCADE, related_name='animales',
        db_column='Clientes_idClientes', verbose_name='propietario',
    )
    especie = models.ForeignKey(
        Especie, on_delete=models.PROTECT, related_name='animales', db_column='Especie_idEspecie',
    )
    raza = models.ForeignKey(
        Raza, on_delete=models.PROTECT, related_name='animales', db_column='Raza_idRaza',
    )
    nombre_a = models.CharField('nombre', max_length=60, blank=True)
    fecha_naci = models.DateField('fecha de nacimiento')
    sexo = models.CharField(max_length=20, choices=Sexo.choices)
    peso_inicial = models.DecimalField(
        'peso inicial (kg)', max_digits=7, decimal_places=2,
        validators=[MinValueValidator(0.01)],
    )
    color = models.CharField(max_length=45, blank=True)

    class Meta:
        db_table = 'Animal'
        ordering = ['nombre_a', 'id']
        verbose_name = 'animal'
        verbose_name_plural = 'animales'

    def __str__(self):
        return self.nombre_a or f'{self.especie} sin nombre'

    @property
    def nombre_especie(self):
        return self.especie.nombre_especie

    @property
    def nombre_r(self):
        return self.raza.nombre_r

    @property
    def edad(self):
        hoy = timezone.localdate()
        nacimiento = self.fecha_naci
        anios = hoy.year - nacimiento.year - ((hoy.month, hoy.day) < (nacimiento.month, nacimiento.day))
        if anios < 1:
            meses = (hoy.year - nacimiento.year) * 12 + hoy.month - nacimiento.month - (hoy.day < nacimiento.day)
            if meses < 1:
                return 'Menos de 1 mes'
            return '1 mes' if meses == 1 else f'{meses} meses'
        return '1 año' if anios == 1 else f'{anios} años'

    def clean(self):
        from django.core.exceptions import ValidationError

        errores = {}
        if self.raza_id and self.especie_id and self.raza.especie_id != self.especie_id:
            errores['raza'] = 'La raza no corresponde a la especie seleccionada.'
        if self.fecha_naci and self.fecha_naci > timezone.localdate():
            errores['fecha_naci'] = 'La fecha de nacimiento no puede ser futura.'
        if errores:
            raise ValidationError(errores)
