from datetime import date, timedelta
from importlib import import_module
from unittest import mock

from django.conf import settings
from django.test import TestCase
from django.urls import reverse

from clientes.models import Cliente

from .forms import AnimalForm
from .models import Animal, Especie, Raza


class AnimalTestCase(TestCase):
    def setUp(self):
        sesion = import_module(settings.SESSION_ENGINE).SessionStore()
        sesion['sesion_demo'] = True
        sesion.save()
        self.client.cookies[settings.SESSION_COOKIE_NAME] = sesion.session_key
        self.canino = Especie.objects.get(nombre_especie='Canino')
        self.bovino = Especie.objects.get(nombre_especie='Bovino')
        self.labrador = Raza.objects.get(especie=self.canino, nombre_r='Labrador retriever')
        self.holstein = Raza.objects.get(especie=self.bovino, nombre_r='Holstein')

    def datos(self, **cambios):
        return {
            'cliente': '10000002', 'nombre_a': '  Max ', 'especie': self.canino.pk,
            'raza': self.labrador.pk, 'fecha_naci': '2024-05-01', 'sexo': 'Macho',
            'peso_inicial': '12.50', 'color': 'Dorado', **cambios,
        }


class AnimalModelTests(AnimalTestCase):
    def test_migracion_carga_especies_razas_y_animales(self):
        self.assertEqual(Animal.objects.count(), 6)
        self.assertTrue(Especie.objects.filter(nombre_especie='Bovino').exists())
        self.assertEqual(Animal.objects.get(pk=6).raza, self.holstein)
        self.assertEqual(Animal.objects.get(pk=1).cliente_id, 10000001)

    def test_tablas_coinciden_con_el_script_sql(self):
        self.assertEqual(Animal._meta.db_table, 'Animal')
        self.assertEqual(Animal._meta.get_field('cliente').column, 'Clientes_idClientes')
        self.assertEqual(Raza._meta.db_table, 'Raza')
        self.assertEqual(Especie._meta.db_table, 'Especie')

    def test_edad(self):
        animal = Animal(fecha_naci=date(2020, 6, 15))
        casos = [(date(2026, 6, 14), '5 años'), (date(2026, 6, 15), '6 años'),
                 (date(2021, 6, 15), '1 año')]
        for hoy, esperado in casos:
            with self.subTest(hoy=hoy), mock.patch('animales.models.timezone.localdate', return_value=hoy):
                self.assertEqual(animal.edad, esperado)
        with mock.patch('animales.models.timezone.localdate', return_value=date(2020, 9, 20)):
            self.assertEqual(animal.edad, '3 meses')

    def test_borrar_cliente_borra_sus_animales_en_cascada(self):
        Cliente.objects.get(pk=10000001).delete()
        self.assertFalse(Animal.objects.filter(pk__in=[1, 5]).exists())
        self.assertEqual(Animal.objects.count(), 4)


class AnimalFormTests(AnimalTestCase):
    def test_datos_validos(self):
        form = AnimalForm(self.datos())
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data['nombre_a'], 'Max')

    def test_nombre_y_color_son_opcionales(self):
        form = AnimalForm(self.datos(nombre_a='', color=''))
        self.assertTrue(form.is_valid(), form.errors)

    def test_campos_obligatorios(self):
        form = AnimalForm({})
        for campo in ('cliente', 'especie', 'raza', 'fecha_naci', 'sexo', 'peso_inicial'):
            self.assertIn(campo, form.errors)

    def test_raza_debe_ser_de_la_especie(self):
        form = AnimalForm(self.datos(raza=self.holstein.pk))
        self.assertEqual(form.errors['raza'], ['La raza no corresponde a la especie seleccionada.'])

    def test_rechaza_fecha_futura_y_peso_invalido(self):
        manana = (date.today() + timedelta(days=2)).isoformat()
        self.assertIn('fecha_naci', AnimalForm(self.datos(fecha_naci=manana)).errors)
        for peso in ('0', '-3', 'abc'):
            with self.subTest(peso=peso):
                self.assertIn('peso_inicial', AnimalForm(self.datos(peso_inicial=peso)).errors)

    def test_opciones_de_raza_indican_su_especie(self):
        html = str(AnimalForm()['raza'])
        self.assertIn(f'value="{self.labrador.pk}" data-especie="{self.canino.pk}"', html)


class AnimalViewTests(AnimalTestCase):
    def test_lista_desde_la_base_de_datos(self):
        response = self.client.get(reverse('animal-list'))
        self.assertContains(response, 'Luna')
        self.assertContains(response, 'Holstein')
        self.assertContains(response, f'href="{reverse("cliente-detail", args=[10000001])}"')

    def test_detalle_con_consultas_y_protocolo(self):
        response = self.client.get(reverse('animal-detail', args=[1]))
        self.assertContains(response, 'Vacuna séxtuple')
        self.assertContains(response, 'María Pérez')
        self.assertEqual(self.client.get(reverse('animal-detail', args=[999])).status_code, 404)

    def test_registrar_animal(self):
        response = self.client.post(reverse('animal-register'), self.datos(), follow=True)
        animal = Animal.objects.get(nombre_a='Max')
        self.assertRedirects(response, reverse('animal-detail', args=[animal.pk]))
        self.assertContains(response, 'Max registrado para Juan Quispe.')
        self.assertEqual(animal.cliente_id, 10000002)

        response = self.client.get(reverse('cliente-detail', args=[10000002]))
        self.assertContains(response, 'Max')

    def test_registrar_con_errores_no_guarda(self):
        response = self.client.post(reverse('animal-register'), self.datos(raza=self.holstein.pk))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Revisa los campos marcados para continuar.')
        self.assertEqual(Animal.objects.count(), 6)

    def test_propietario_preseleccionado_desde_el_cliente(self):
        response = self.client.get(reverse('animal-register'), {'cliente': '10000003'})
        self.assertContains(response, '<option value="10000003" selected>')
        detalle = self.client.get(reverse('cliente-detail', args=[10000003]))
        self.assertContains(detalle, f'{reverse("animal-register")}?cliente=10000003')

    def test_nueva_consulta_lista_animales_de_la_base_de_datos(self):
        Animal.objects.create(cliente_id=10000002, especie=self.canino, raza=self.labrador,
                              nombre_a='Firulais', fecha_naci=date(2024, 1, 1), sexo='Macho',
                              peso_inicial='10')
        self.assertContains(self.client.get(reverse('consulta-new')), 'Firulais (Canino)')
