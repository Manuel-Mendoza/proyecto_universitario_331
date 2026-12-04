from django.contrib import admin

from .models import Animal, Especie, Raza


@admin.register(Especie)
class EspecieAdmin(admin.ModelAdmin):
    list_display = ('nombre_especie', 'descripcion_espe')


@admin.register(Raza)
class RazaAdmin(admin.ModelAdmin):
    list_display = ('nombre_r', 'especie')
    list_filter = ('especie',)


@admin.register(Animal)
class AnimalAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'especie', 'raza', 'sexo', 'cliente')
    list_filter = ('especie', 'sexo')
    search_fields = ('nombre_a', 'cliente__nombres_c', 'cliente__apellidos_c', 'cliente__cedula')
