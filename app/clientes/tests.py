from importlib import import_module

from django.conf import settings
from django.test import TestCase
from django.urls import reverse

from animales.models import Animal

from .forms import ClienteForm
from .models import Cliente


DATOS_VALIDOS = {
    'cedula': '20123456',
    'nombres_c': '  Ana   María ',
    'apellidos_c': 'Torres',
    'telefono_c': '0414-1234567',
    'correo_c': 'ANA@Correo.com',
    'direccion_c': 'Calle 5',
}


class ClienteTestCase(TestCase):
    def setUp(self):
        sesion = import_module(settings.SESSION_ENGINE).SessionStore()
        sesion['sesion_demo'] = True
        sesion['usuario_demo'] = 'laura.rios'
        sesion.save()
        self.client.cookies[settings.SESSION_COOKIE_NAME] = sesion.session_key


class ClienteModelTests(ClienteTestCase):
    def test_migracion_carga_clientes_de_ejemplo(self):
        self.assertEqual(Cliente.objects.count(), 5)
        self.assertEqual(str(Cliente.objects.get(pk=10000005)), 'Pedro Huamán')

    def test_tabla_coincide_con_el_script_sql(self):
        self.assertEqual(Cliente._meta.db_table, 'Clientes')
        self.assertEqual(Cliente._meta.pk.column, 'idClientes')


class ClienteFormTests(ClienteTestCase):
    def test_normaliza_espacios_y_correo(self):
        form = ClienteForm(DATOS_VALIDOS)
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data['nombres_c'], 'Ana María')
        self.assertEqual(form.cleaned_data['correo_c'], 'ana@correo.com')

    def test_campos_obligatorios(self):
        form = ClienteForm({})
        self.assertFalse(form.is_valid())
        for campo in ('cedula', 'nombres_c', 'apellidos_c', 'telefono_c'):
            self.assertIn(campo, form.errors)
        for campo in ('correo_c', 'direccion_c'):
            self.assertNotIn(campo, form.errors)

    def test_rechaza_datos_invalidos(self):
        casos = {
            'cedula': ['abc', '0', '-5', '1000000000'],
            'telefono_c': ['abc', '12', '555 abc 1234'],
            'correo_c': ['no-es-correo'],
        }
        for campo, valores in casos.items():
            for valor in valores:
                with self.subTest(campo=campo, valor=valor):
                    form = ClienteForm({**DATOS_VALIDOS, campo: valor})
                    self.assertIn(campo, form.errors)

    def test_rechaza_cedula_duplicada(self):
        form = ClienteForm({**DATOS_VALIDOS, 'cedula': '10000001'})
        self.assertEqual(form.errors['cedula'], ['Ya existe un cliente registrado con esta cédula.'])

    def test_cedula_no_se_puede_cambiar_al_editar(self):
        cliente = Cliente.objects.get(pk=10000002)
        form = ClienteForm({**DATOS_VALIDOS, 'cedula': '99999999'}, instance=cliente)
        self.assertTrue(form.is_valid(), form.errors)
        form.save()
        self.assertFalse(Cliente.objects.filter(pk=99999999).exists())
        self.assertEqual(Cliente.objects.get(pk=10000002).apellidos_c, 'Torres')


class ClienteListTests(ClienteTestCase):
    def test_lista_muestra_clientes_y_acciones(self):
        response = self.client.get(reverse('cliente-list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'clients/list.html')
        self.assertContains(response, 'Pedro Huamán')
        self.assertContains(response, '5 clientes registrados')
        self.assertContains(response, f'href="{reverse("cliente-new")}"')
        self.assertContains(response, f'href="{reverse("cliente-edit", args=[10000001])}"')
        self.assertContains(response, f'href="{reverse("cliente-delete", args=[10000001])}"')
        self.assertContains(response, f'href="{reverse("cliente-list")}" aria-current="page"')

    def test_busqueda_por_nombre_y_cedula(self):
        response = self.client.get(reverse('cliente-list'), {'q': 'lucía'})
        self.assertContains(response, 'Lucía Ramos')
        self.assertNotContains(response, 'Pedro Huamán')

        response = self.client.get(reverse('cliente-list'), {'q': '10000005'})
        self.assertContains(response, 'Pedro Huamán')
        self.assertContains(response, '1 resultado para')

        response = self.client.get(reverse('cliente-list'), {'q': 'zzz'})
        self.assertContains(response, 'Ningún cliente coincide con la búsqueda.')

    def test_paginacion(self):
        for i in range(10):
            Cliente.objects.create(cedula=30000000 + i, nombres_c='Extra', apellidos_c=f'Z{i:02}',
                                   telefono_c='0414-0000000')
        primera = self.client.get(reverse('cliente-list'))
        self.assertContains(primera, 'Página 1 de 2')
        segunda = self.client.get(reverse('cliente-list'), {'pagina': 2})
        self.assertContains(segunda, 'Extra Z09')


class ClienteCrudTests(ClienteTestCase):
    def test_crear_cliente(self):
        response = self.client.get(reverse('cliente-new'))
        self.assertTemplateUsed(response, 'clients/form.html')
        self.assertContains(response, 'csrfmiddlewaretoken')

        response = self.client.post(reverse('cliente-new'), DATOS_VALIDOS, follow=True)
        self.assertRedirects(response, reverse('cliente-detail', args=[20123456]))
        self.assertContains(response, 'Cliente Ana María Torres registrado correctamente.')
        self.assertTrue(Cliente.objects.filter(pk=20123456).exists())

    def test_crear_con_errores_muestra_formulario(self):
        response = self.client.post(reverse('cliente-new'), {**DATOS_VALIDOS, 'nombres_c': ''})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Revisa los campos marcados para continuar.')
        self.assertContains(response, 'aria-invalid="true"')
        self.assertEqual(Cliente.objects.count(), 5)

    def test_detalle(self):
        response = self.client.get(reverse('cliente-detail', args=[10000001]))
        self.assertTemplateUsed(response, 'clients/detail.html')
        self.assertContains(response, 'Luna')
        self.assertContains(response, f'href="{reverse("venta-detail", args=[1])}"')
        self.assertContains(response, 'data-tab="ventas"')
        self.assertEqual(self.client.get(reverse('cliente-detail', args=[999])).status_code, 404)

    def test_detalle_sin_ventas(self):
        response = self.client.get(reverse('cliente-detail', args=[10000005]))
        self.assertContains(response, 'Sin ventas registradas.')

    def test_editar_cliente(self):
        url = reverse('cliente-edit', args=[10000004])
        response = self.client.get(url)
        self.assertContains(response, 'value="Carlos"')
        self.assertContains(response, 'disabled')

        datos = {**DATOS_VALIDOS, 'cedula': '10000004', 'telefono_c': '0412-7654321'}
        response = self.client.post(url, datos, follow=True)
        self.assertRedirects(response, reverse('cliente-detail', args=[10000004]))
        self.assertContains(response, 'actualizados')
        self.assertEqual(Cliente.objects.get(pk=10000004).telefono_c, '0412-7654321')

    def test_eliminar_cliente_sin_registros(self):
        cliente = Cliente.objects.create(cedula=40000000, nombres_c='Sin', apellidos_c='Registros',
                                         telefono_c='0414-0000000')
        url = reverse('cliente-delete', args=[cliente.pk])
        response = self.client.get(url)
        self.assertContains(response, 'Sí, eliminar cliente')
        self.assertTrue(Cliente.objects.filter(pk=cliente.pk).exists())

        response = self.client.post(url, follow=True)
        self.assertRedirects(response, reverse('cliente-list'))
        self.assertContains(response, 'Cliente Sin Registros eliminado.')
        self.assertFalse(Cliente.objects.filter(pk=cliente.pk).exists())

    def test_confirmacion_lista_lo_que_se_eliminara(self):
        response = self.client.get(reverse('cliente-delete', args=[10000001]))
        self.assertContains(response, 'se eliminará todo esto: 2 animales, 2 consultas, 3 dosis de protocolo y 1 venta.')
        self.assertContains(response, 'Animal: Luna (Canino)')
        self.assertContains(response, 'Animal: Toby (Canino)')
        self.assertContains(response, 'Sí, eliminar todo')

    def test_elimina_en_cascada_animales_consultas_dosis_y_ventas(self):
        response = self.client.post(reverse('cliente-delete', args=[10000001]), follow=True)

        self.assertRedirects(response, reverse('cliente-list'))
        self.assertContains(response, 'Cliente María Pérez eliminado junto con 2 animales')
        self.assertFalse(Cliente.objects.filter(pk=10000001).exists())
        self.assertFalse(Animal.objects.filter(pk__in=[1, 5]).exists())
        # Los animales de otros clientes se conservan.
        self.assertEqual(Animal.objects.count(), 4)

        for ruta, args in (('animal-detail', [1]), ('consulta-detail', [4]),
                           ('protocolo-aplicar', [2]), ('venta-detail', [1])):
            with self.subTest(ruta=ruta):
                self.assertEqual(self.client.get(reverse(ruta, args=args)).status_code, 404)
        for ruta, texto in (('animal-list', 'Luna'), ('consulta-list', 'Desparasitación'),
                            ('protocolo-list', 'Vacuna séxtuple'), ('venta-list', 'María Pérez')):
            with self.subTest(ruta=ruta):
                response = self.client.get(reverse(ruta))
                self.assertEqual(response.status_code, 200)
                self.assertNotContains(response, texto)
        self.assertEqual(self.client.get(reverse('personal-list')).status_code, 200)

    def test_acciones_de_cliente_inexistente_dan_404(self):
        for nombre in ('cliente-edit', 'cliente-delete'):
            with self.subTest(nombre=nombre):
                self.assertEqual(self.client.get(reverse(nombre, args=[999])).status_code, 404)

    def test_requiere_sesion(self):
        self.client.cookies.clear()
        response = self.client.post(reverse('cliente-new'), DATOS_VALIDOS)
        self.assertRedirects(response, reverse('login'), fetch_redirect_response=False)
        self.assertFalse(Cliente.objects.filter(pk=20123456).exists())


class ClienteIntegracionTests(ClienteTestCase):
    def test_cliente_nuevo_aparece_en_busqueda_de_ventas(self):
        Cliente.objects.create(cedula=50000000, nombres_c='Nueva', apellidos_c='Clienta',
                               telefono_c='0414-0000000')
        response = self.client.get(reverse('venta-new'))
        self.assertContains(response, '50000000')

    def test_animales_muestran_propietario_desde_la_base_de_datos(self):
        Cliente.objects.filter(pk=10000003).update(nombres_c='Lucy')
        response = self.client.get(reverse('animal-list'))
        self.assertContains(response, 'Lucy Ramos')


class ClienteRegistroRapidoTests(ClienteTestCase):
    url = reverse('cliente-quick-create')

    def test_guarda_cliente_y_responde_json(self):
        response = self.client.post(self.url, DATOS_VALIDOS)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json(), {'cliente': {
            'id': 20123456, 'nombres_c': 'Ana María', 'apellidos_c': 'Torres',
        }})
        self.assertTrue(Cliente.objects.filter(pk=20123456).exists())
        self.assertContains(self.client.get(reverse('cliente-list')), 'Ana María Torres')

    def test_devuelve_errores_por_campo(self):
        response = self.client.post(self.url, {**DATOS_VALIDOS, 'cedula': '10000001', 'telefono_c': 'x'})
        self.assertEqual(response.status_code, 400)
        errores = response.json()['errores']
        self.assertEqual(errores['cedula'], ['Ya existe un cliente registrado con esta cédula.'])
        self.assertIn('telefono_c', errores)
        self.assertEqual(Cliente.objects.count(), 5)

    def test_solo_acepta_post(self):
        self.assertEqual(self.client.get(self.url).status_code, 405)

    def test_exige_token_csrf(self):
        from django.test import Client

        cliente_http = Client(enforce_csrf_checks=True)
        cliente_http.cookies = self.client.cookies
        response = cliente_http.post(self.url, DATOS_VALIDOS)
        self.assertEqual(response.status_code, 403)
        self.assertFalse(Cliente.objects.filter(pk=20123456).exists())

    def test_ventana_de_ventas_envia_al_servidor(self):
        response = self.client.get(reverse('venta-new'))
        self.assertContains(response, f'data-url="{self.url}"')
        self.assertContains(response, 'name="cedula"')
        self.assertNotContains(response, 'El registro se simula')
        formulario = response.content.decode().split('id="sale-client-form"')[1].split('</form>')[0]
        self.assertIn('csrfmiddlewaretoken', formulario)
