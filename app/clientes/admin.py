from django.contrib import admin

from .models import Cliente


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ('cedula', 'nombres_c', 'apellidos_c', 'telefono_c', 'correo_c')
    search_fields = ('cedula', 'nombres_c', 'apellidos_c')
