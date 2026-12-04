from django.contrib.staticfiles import finders
from django.templatetags.static import static
from django.template.loader import render_to_string
import re
from urllib.parse import unquote
from pathlib import Path

from decimal import Decimal
from importlib import import_module

from django.conf import settings
from django.test import SimpleTestCase
from django.urls import reverse

from config.dosificacion import calcular_dosis, leer_peso


class SesionTestCase(SimpleTestCase):
    def setUp(self):
        super().setUp()
        sesion = import_module(settings.SESSION_ENGINE).SessionStore()
        sesion['sesion_demo'] = True
        sesion['usuario_demo'] = 'laura.rios'
        sesion.save()
        self.client.cookies[settings.SESSION_COOKIE_NAME] = sesion.session_key


class LoginTests(SimpleTestCase):
    def test_login_renders_django_template(self):
        response = self.client.get(reverse('login'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'accounts/login.html')
        self.assertContains(response, 'Iniciar sesión | Mundo Agropecuario CAM')
        self.assertContains(response, 'auth-form-light')
        self.assertContains(response, 'id="username"')
        self.assertContains(response, 'type="password"')
        self.assertContains(response, '<h1 class="h4">Iniciar sesión</h1>')
        self.assertNotContains(response, 'href="pages/')
        self.assertNotContains(response, 'href="index.html"')

    def test_login_resources_are_available(self):
        response = self.client.get(reverse('login'))
        resources = re.findall(r'(?:src|href)="/static/([^"?]+)', response.content.decode())

        self.assertTrue(resources)
        for resource in resources:
            with self.subTest(resource=resource):
                self.assertIsNotNone(finders.find(unquote(resource)))

    def test_login_without_validation_redirects_to_dashboard(self):
        response = self.client.post(reverse('login'), {'username': '', 'password': ''})

        self.assertRedirects(response, reverse('home'))
        self.assertTrue(self.client.session.get('sesion_demo'))

    def test_login_with_credentials_opens_session_and_goes_to_dashboard(self):
        response = self.client.post(reverse('login'), {'username': 'laura.rios', 'password': 'demo'})

        self.assertRedirects(response, reverse('home'))
        self.assertTrue(self.client.session.get('sesion_demo'))
        self.assertEqual(self.client.session.get('usuario_demo'), 'laura.rios')


class SesionDemoTests(SimpleTestCase):
    def test_protected_pages_redirect_to_login_without_session(self):
        for route in ('home', 'animal-list', 'consulta-list', 'venta-new', 'cliente-list', 'personal-list'):
            with self.subTest(route=route):
                response = self.client.get(reverse(route))
                self.assertRedirects(response, reverse('login'), fetch_redirect_response=False)

    def test_public_routes_stay_available_without_session(self):
        self.assertEqual(self.client.get(reverse('login')).status_code, 200)
        self.assertEqual(self.client.get(reverse('health-check')).status_code, 200)

    def test_logout_clears_session_and_requires_post(self):
        self.client.post(reverse('login'), {'username': 'laura.rios', 'password': 'demo'})

        self.assertEqual(self.client.get(reverse('logout')).status_code, 405)
        response = self.client.post(reverse('logout'))

        self.assertRedirects(response, reverse('login'), fetch_redirect_response=False)
        self.assertRedirects(self.client.get(reverse('home')), reverse('login'), fetch_redirect_response=False)

    def test_sidebar_offers_logout_instead_of_login(self):
        self.client.post(reverse('login'), {'username': 'laura.rios', 'password': 'demo'})
        response = self.client.get(reverse('home'))

        self.assertContains(response, f'action="{reverse("logout")}"')
        self.assertContains(response, 'Cerrar sesión')
        self.assertNotContains(response, f'href="{reverse("login")}"')


class HomeTests(SesionTestCase):
    def test_home_renders_django_template(self):
        response = self.client.get(reverse('home'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'dashboard/home.html')
        self.assertContains(response, 'Dashboard | Mundo Agropecuario CAM')
        self.assertContains(response, '/static/staradmin/css/style.css')
        self.assertContains(response, 'id="sidebar"')
        self.assertContains(response, f'href="{reverse("animal-list")}"')
        self.assertNotContains(response, 'Registrar animal</a>')
        self.assertContains(response, '<canvas id="top-diseases-chart"', count=1)
        self.assertNotContains(response, 'href="pages/')
        self.assertNotContains(response, 'href="index.html"')

    def test_dashboard_resources_are_available(self):
        response = self.client.get(reverse('home'))
        resources = re.findall(r'(?:src|href)="/static/([^"?]+)', response.content.decode())

        self.assertTrue(resources)
        for resource in resources:
            with self.subTest(resource=resource):
                self.assertIsNotNone(finders.find(unquote(resource)))

    def test_dashboard_shows_veterinary_and_store_sections_without_appointments(self):
        response = self.client.get(reverse('home'))

        for section in ('Animales registrados', 'Ventas del día',
                        'Productos con stock bajo', 'Medicamentos próximos a vencer',
                        'Alertas de inventario'):
            with self.subTest(section=section):
                self.assertContains(response, section)
        html = response.content.decode().lower()
        self.assertNotIn('citas', html)
        self.assertNotIn('agenda', html)
        self.assertNotContains(response, 'Últimos animales registrados')

    def test_dashboard_labels_unavailable_data_without_fake_records(self):
        response = self.client.get(reverse('home'))

        self.assertContains(response, 'aria-label="Sin información"', count=4)
        self.assertContains(response, 'Sin información disponible.')

    def test_stylesheet_is_available(self):
        self.assertIsNotNone(finders.find('staradmin/css/style.css'))

    def test_health_check_is_preserved(self):
        response = self.client.get(reverse('health-check'))

        self.assertEqual(response.status_code, 200)
        self.assertJSONEqual(response.content, {'status': 'ok', 'service': 'backend'})


class BrandingTests(SesionTestCase):
    def test_theme_colors_are_centralized_in_root(self):
        css = Path(finders.find('css/branding.css')).read_text()
        root, rules = css.split('}', 1)
        for variable in ('primary', 'secondary', 'texto', 'texto-secundario',
                         'texto-inverso', 'fondo', 'superficie', 'borde',
                         'exito', 'error', 'advertencia', 'informacion'):
            with self.subTest(variable=variable):
                self.assertIn(f'--{variable}:', root)
        self.assertNotRegex(rules, r'#[0-9a-fA-F]{3,8}\b|\brgba?\(|\bhsla?\(')
        self.assertNotIn('--cam-', css)
        self.assertIn('var(--primary) 20%, transparent', root)

    def test_pages_share_cam_identity(self):
        for route in ('home', 'login', 'animal-register'):
            with self.subTest(route=route):
                response = self.client.get(reverse(route))
                self.assertContains(response, static('branding/logo CAM.jpg.jpeg'))
                self.assertContains(response, static('css/branding.css'))
                self.assertContains(response, 'Inversiones Mundo Agropecuario CAM')
                self.assertNotContains(response, 'staradmin/images/logo.svg')
                self.assertNotContains(response, 'staradmin/images/logo-mini.svg')
                html = response.content.decode()
                self.assertLess(
                    html.index(static('staradmin/css/style.css')),
                    html.index(static('css/branding.css')),
                )


class PetListTests(SesionTestCase):
    def test_list_shows_pets_with_links_to_detail(self):
        response = self.client.get(reverse('animal-list'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'animals/list.html')
        self.assertContains(response, 'Luna')
        self.assertContains(response, f'href="{reverse("animal-detail", args=[1])}"')
        self.assertContains(response, f'href="{reverse("animal-register")}"')
        self.assertContains(response, f'href="{reverse("animal-list")}" aria-current="page"')
        self.assertContains(response, 'aria-current="page"', count=1)

    def test_list_resources_are_available(self):
        response = self.client.get(reverse('animal-list'))
        resources = re.findall(r'(?:src|href)="/static/([^"?]+)', response.content.decode())

        self.assertTrue(resources)
        for resource in resources:
            with self.subTest(resource=resource):
                self.assertIsNotNone(finders.find(unquote(resource)))


class PetDetailTests(SesionTestCase):
    def test_detail_shows_pet_sections(self):
        response = self.client.get(reverse('animal-detail', args=[1]))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'animals/detail.html')
        for section in ('Datos del animal', 'Propietario',
                        'Consultas', 'Protocolo sanitario'):
            with self.subTest(section=section):
                self.assertContains(response, section)
        self.assertContains(response, 'Vacuna séxtuple')
        self.assertContains(response, f'href="{reverse("animal-list")}" aria-current="page"')

    def test_detail_shows_empty_states_without_records(self):
        response = self.client.get(reverse('animal-detail', args=[4]))

        self.assertContains(response, 'Sin consultas registradas.')
        self.assertContains(response, 'Sin protocolo sanitario asignado.')
        self.assertNotContains(response, 'Observaciones')

    def test_detail_returns_404_for_unknown_pet(self):
        response = self.client.get(reverse('animal-detail', args=[999]))

        self.assertEqual(response.status_code, 404)


class ConsultationTests(SesionTestCase):
    def test_list_shows_consultations_with_links(self):
        response = self.client.get(reverse('consulta-list'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'consultations/list.html')
        self.assertContains(response, 'Herida en pata delantera')
        self.assertContains(response, f'href="{reverse("consulta-detail", args=[2])}"')
        self.assertContains(response, f'href="{reverse("consulta-new")}"')
        self.assertContains(response, f'href="{reverse("consulta-list")}" aria-current="page"')
        self.assertContains(response, 'aria-current="page"', count=1)

    def test_detail_shows_diagnosis_and_prescription(self):
        response = self.client.get(reverse('consulta-detail', args=[2]))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'consultations/detail.html')
        for section in ('Datos de la consulta', 'Diagnóstico', 'Enfermedades', 'Receta'):
            with self.subTest(section=section):
                self.assertContains(response, section)
        self.assertContains(response, 'Clorhexidina')
        self.assertContains(response, 'Infección de herida')

    def test_detail_without_prescription_shows_empty_state(self):
        response = self.client.get(reverse('consulta-detail', args=[3]))

        self.assertContains(response, 'Sin receta para esta consulta.')
        self.assertContains(response, 'Sin enfermedades registradas.')

    def test_detail_returns_404_for_unknown_consultation(self):
        response = self.client.get(reverse('consulta-detail', args=[999]))

        self.assertEqual(response.status_code, 404)

    def test_new_form_renders_fields_without_saving(self):
        response = self.client.get(reverse('consulta-new'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'consultations/new.html')
        for field in ('consulta_animal', 'fecha_hora', 'motivo', 'peso_actual',
                      'sintomas', 'diagnostico', 'indicaciones_rece', 'fecha_emision'):
            with self.subTest(field=field):
                self.assertContains(response, f'id="{field}"')
        for name in ('medicamento', 'dosis_calculada_re', 'frecuencias_horas_re',
                     'duracion_dias_re', 'instrucciones_re'):
            with self.subTest(name=name):
                self.assertContains(response, f'name="{name}"')
        self.assertContains(response, 'id="receta-agregar"')
        self.assertContains(response, 'type="button" disabled>Guardar consulta')
        self.assertEqual(self.client.post(reverse('consulta-new'), {'motivo': 'x'}).status_code, 405)

    def test_consultation_pages_do_not_show_removed_fields(self):
        for route, args in (('consulta-list', []), ('consulta-detail', [2]), ('consulta-new', [])):
            with self.subTest(route=route):
                response = self.client.get(reverse(route, args=args))
                self.assertNotContains(response, 'Observaciones de la mascota')
                self.assertNotContains(response, 'Prototipo')


class ProtocolTests(SesionTestCase):
    def test_list_shows_all_doses_with_states(self):
        response = self.client.get(reverse('protocolo-list'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'protocols/list.html')
        self.assertContains(response, 'Brucelosis')
        self.assertContains(response, 'Pendiente')
        self.assertContains(response, 'Vencida')
        self.assertContains(response, 'Aplicada')
        self.assertContains(response, f'href="{reverse("protocolo-aplicar", args=[2])}"')
        self.assertContains(response, f'href="{reverse("protocolo-list")}" aria-current="page"')
        self.assertContains(response, 'aria-current="page"', count=1)

    def test_list_filters_by_state(self):
        response = self.client.get(reverse('protocolo-list'), {'estado': 'Vencida'})

        self.assertContains(response, 'Triple felina')
        self.assertNotContains(response, 'Brucelosis')
        self.assertContains(response, '<option value="Vencida" selected>')

    def test_list_ignores_unknown_state(self):
        response = self.client.get(reverse('protocolo-list'), {'estado': 'inventado'})

        self.assertContains(response, 'Brucelosis')

    def test_applied_doses_have_no_register_action(self):
        response = self.client.get(reverse('protocolo-list'), {'estado': 'Aplicada'})

        self.assertNotContains(response, 'Registrar aplicación</a>')

    def test_apply_form_renders_fields_without_saving(self):
        response = self.client.get(reverse('protocolo-aplicar', args=[2]))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'protocols/apply.html')
        for field in ('fecha_aplicacion', 'edad_aplicacion', 'observaciones_prot'):
            with self.subTest(field=field):
                self.assertContains(response, f'id="{field}"')
        self.assertContains(response, 'type="button" disabled>Registrar aplicación')
        self.assertEqual(self.client.post(reverse('protocolo-aplicar', args=[2]), {}).status_code, 405)

    def test_unknown_dose_returns_404(self):
        response = self.client.get(reverse('protocolo-aplicar', args=[999]))

        self.assertEqual(response.status_code, 404)


class SalesTests(SesionTestCase):
    def test_list_shows_sales_with_links(self):
        response = self.client.get(reverse('venta-list'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'sales/list.html')
        self.assertContains(response, 'María Pérez')
        self.assertContains(response, f'href="{reverse("venta-detail", args=[1])}"')
        self.assertContains(response, f'href="{reverse("venta-new")}"')
        self.assertContains(response, f'href="{reverse("venta-list")}" aria-current="page"')
        self.assertContains(response, 'aria-current="page"', count=1)

    def test_detail_shows_products_and_payments(self):
        response = self.client.get(reverse('venta-detail', args=[3]))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'sales/detail.html')
        for section in ('Datos de la venta', 'Productos', 'Pago de consulta', 'Método de pago'):
            with self.subTest(section=section):
                self.assertContains(response, section)
        self.assertContains(response, 'Vitamina complejo B')
        self.assertContains(response, 'Incluye pago de consulta de control.')

    def test_detail_returns_404_for_unknown_sale(self):
        response = self.client.get(reverse('venta-detail', args=[999]))

        self.assertEqual(response.status_code, 404)

    def test_new_form_renders_fields_without_saving(self):
        response = self.client.get(reverse('venta-new'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'sales/new.html')
        self.assertContains(response, 'type="search"')
        self.assertContains(response, 'Cédula del cliente')
        self.assertContains(response, 'aria-autocomplete="list"')
        self.assertNotContains(response, 'client-lookup-button')
        self.assertContains(response, 'id="sale-clients"')
        self.assertContains(response, '<time id="fecha_venta" datetime=')
        self.assertContains(response, 'laura.rios')
        self.assertNotContains(response, 'Sin sesión iniciada')
        self.assertNotContains(response, 'name="fecha_venta"')
        self.assertNotContains(response, 'name="empleado"')
        for field in ('venta_cliente', 'fecha_venta', 'empleado', 'metodo_pago',
                      'producto', 'cantidad_prod', 'pago_consulta', 'total'):
            with self.subTest(field=field):
                self.assertContains(response, f'id="{field}"')
        self.assertContains(response, 'type="button" disabled>Guardar venta')
        self.assertEqual(self.client.post(reverse('venta-new'), {'total': '1'}).status_code, 405)


class InventoryTests(SesionTestCase):
    def test_inventory_lists_products_with_stock_range_and_dates(self):
        response = self.client.get(reverse('inventario-list'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'inventory/list.html')
        for text in ('Alimento balanceado', 'Solución de clorhexidina', 'Stock mínimo',
                     'Stock máximo', 'Fecha de elaboración', 'Fecha de vencimiento'):
            with self.subTest(text=text):
                self.assertContains(response, text)
        self.assertContains(response, f'href="{reverse("compra-list")}"')
        self.assertContains(response, f'href="{reverse("inventario-list")}" aria-current="page"')
        self.assertContains(response, 'aria-current="page"', count=1)

    def test_purchases_list_links_to_detail(self):
        response = self.client.get(reverse('compra-list'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'inventory/purchases.html')
        self.assertContains(response, 'Distribuidora Agro Norte')
        self.assertContains(response, f'href="{reverse("compra-detail", args=[1])}"')
        self.assertContains(response, f'href="{reverse("compra-new")}"')
        self.assertContains(response, f'href="{reverse("compra-list")}" aria-current="page"', count=1)
        self.assertContains(response, 'aria-current="page"', count=1)

    def test_purchase_detail_shows_lines(self):
        response = self.client.get(reverse('compra-detail', args=[1]))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'inventory/purchase_detail.html')
        self.assertContains(response, 'F001-0001523')
        self.assertContains(response, 'Productos comprados')
        self.assertContains(response, 'Pipeta antiparasitaria para perro')

    def test_purchase_detail_returns_404_for_unknown_purchase(self):
        response = self.client.get(reverse('compra-detail', args=[999]))

        self.assertEqual(response.status_code, 404)

    def test_new_purchase_form_renders_fields_without_saving(self):
        response = self.client.get(reverse('compra-new'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'inventory/purchase_new.html')
        for field in ('fecha_compra', 'numero_factura', 'nombre_proveedor', 'empleado',
                      'producto', 'cantidad_comprada', 'precio_compra',
                      'subtotal_compra', 'total_compra'):
            with self.subTest(field=field):
                self.assertContains(response, f'id="{field}"')
        self.assertContains(response, 'type="button" disabled>Guardar compra')
        self.assertEqual(self.client.post(reverse('compra-new'), {'total_compra': '1'}).status_code, 405)


class ClientTests(SesionTestCase):
    def test_list_shows_clients_with_animal_counts(self):
        response = self.client.get(reverse('cliente-list'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'clients/list.html')
        self.assertContains(response, 'Pedro Huamán')
        self.assertContains(response, f'href="{reverse("cliente-detail", args=[10000001])}"')
        self.assertContains(response, f'href="{reverse("cliente-new")}"')
        self.assertContains(response, f'href="{reverse("cliente-list")}" aria-current="page"')
        self.assertContains(response, 'aria-current="page"', count=1)

    def test_detail_shows_animals_and_sales(self):
        response = self.client.get(reverse('cliente-detail', args=[10000001]))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'clients/detail.html')
        for section in ('Datos de contacto', 'Animales', 'Ventas'):
            with self.subTest(section=section):
                self.assertContains(response, section)
        self.assertContains(response, 'Luna')
        self.assertContains(response, f'href="{reverse("venta-detail", args=[1])}"')

    def test_detail_without_sales_shows_empty_state(self):
        response = self.client.get(reverse('cliente-detail', args=[10000005]))

        self.assertContains(response, 'Sin ventas registradas.')

    def test_detail_returns_404_for_unknown_client(self):
        response = self.client.get(reverse('cliente-detail', args=[999]))

        self.assertEqual(response.status_code, 404)

    def test_new_form_renders_fields_without_saving(self):
        response = self.client.get(reverse('cliente-new'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'clients/new.html')
        for field in ('idClientes', 'nombres_c', 'apellidos_c', 'telefono_c', 'correo_c', 'direccion_c'):
            with self.subTest(field=field):
                self.assertContains(response, f'id="{field}"')
        self.assertContains(response, 'type="button" disabled>Guardar cliente')
        self.assertEqual(self.client.post(reverse('cliente-new'), {'nombres_c': 'x'}).status_code, 405)


class StaffTests(SesionTestCase):
    def test_list_shows_staff_with_activity_counts(self):
        response = self.client.get(reverse('personal-list'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'staff/list.html')
        self.assertContains(response, 'Laura Ríos')
        self.assertContains(response, 'Vendedor')
        self.assertContains(response, f'href="{reverse("personal-detail", args=[1])}"')
        self.assertContains(response, f'href="{reverse("personal-list")}" aria-current="page"')
        self.assertContains(response, 'aria-current="page"', count=1)

    def test_detail_shows_consultations_sales_and_purchases(self):
        response = self.client.get(reverse('personal-detail', args=[1]))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'staff/detail.html')
        for section in ('Datos del empleado', 'Consultas atendidas',
                        'Ventas registradas', 'Compras registradas'):
            with self.subTest(section=section):
                self.assertContains(response, section)
        self.assertContains(response, f'href="{reverse("venta-detail", args=[1])}"')
        self.assertContains(response, f'href="{reverse("compra-detail", args=[1])}"')

    def test_detail_shows_empty_states(self):
        response = self.client.get(reverse('personal-detail', args=[1]))
        self.assertContains(response, 'Sin consultas atendidas.')

        response = self.client.get(reverse('personal-detail', args=[3]))
        self.assertContains(response, 'Sin ventas registradas.')
        self.assertContains(response, 'Sin compras registradas.')

    def test_detail_returns_404_for_unknown_employee(self):
        response = self.client.get(reverse('personal-detail', args=[999]))

        self.assertEqual(response.status_code, 404)


class TabsTests(SesionTestCase):
    def test_animal_detail_uses_tabs(self):
        response = self.client.get(reverse('animal-detail', args=[1]))

        self.assertContains(response, 'role="tablist"', count=1)
        for tab in ('datos', 'propietario', 'consultas', 'protocolo'):
            with self.subTest(tab=tab):
                self.assertContains(response, f'data-tab="{tab}"')
                self.assertContains(response, f'id="panel-{tab}"')
        self.assertContains(response, 'js/tabs.js')

    def test_consultation_form_keeps_all_fields_in_tabs(self):
        response = self.client.get(reverse('consulta-new'))

        for tab in ('datos', 'diagnostico', 'receta'):
            with self.subTest(tab=tab):
                self.assertContains(response, f'data-tab="{tab}"')
        for field in ('diagnostico', 'consulta_animal', 'fecha_emision'):
            with self.subTest(field=field):
                self.assertContains(response, f'id="{field}"')
        self.assertContains(response, 'js/receta.js')
        self.assertContains(response, '<time id="fecha_hora" datetime=')
        self.assertNotContains(response, 'name="fecha_hora"')
        self.assertContains(response, 'type="button" disabled>Guardar consulta')

    def test_sale_form_has_product_tab_and_visible_save_button(self):
        response = self.client.get(reverse('venta-new'))

        self.assertContains(response, 'data-tab="productos"')
        self.assertContains(response, 'type="button" disabled>Guardar venta')
        self.assertContains(response, 'js/tabs.js')

    def test_client_and_staff_detail_tabs(self):
        client_response = self.client.get(reverse('cliente-detail', args=[10000001]))
        staff_response = self.client.get(reverse('personal-detail', args=[1]))

        self.assertContains(client_response, 'data-tab="ventas"')
        self.assertContains(staff_response, 'data-tab="compras"')
        self.assertContains(staff_response, 'role="tablist"', count=1)


class DosificacionCalculoTests(SimpleTestCase):
    def test_calcula_mg_y_ml_con_redondeo(self):
        medicamento = {'dosis_mg_kg': Decimal('10'), 'concentracion_mg_ml': Decimal('50')}

        resultado = calcular_dosis(medicamento, Decimal('4.8'))

        self.assertEqual(resultado['mg'], Decimal('48.00'))
        self.assertEqual(resultado['ml'], Decimal('0.96'))

    def test_sin_regla_de_peso_no_calcula(self):
        medicamento = {'dosis_mg_kg': None, 'concentracion_mg_ml': None}

        self.assertIsNone(calcular_dosis(medicamento, Decimal('4')))

    def test_lee_peso_con_coma_y_rechaza_valores_invalidos(self):
        self.assertEqual(leer_peso('4,5'), Decimal('4.5'))
        for valor in ('', '0', '-2', 'abc', 'NaN', '5000'):
            with self.subTest(valor=valor):
                self.assertIsNone(leer_peso(valor))


class DosificacionTests(SesionTestCase):
    def test_sugiere_dosis_desde_el_peso(self):
        response = self.client.get(reverse('consulta-dosis'), {'medicamento': 2, 'peso': '4,8'})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['dosis'], '0,48 ml')
        self.assertEqual(response.json()['frecuencia'], 'Dosis única')
        self.assertIn('4,8 kg', response.json()['detalle'])

    def test_medicamento_sin_regla_pide_dosis_manual(self):
        response = self.client.get(reverse('consulta-dosis'), {'medicamento': 1, 'peso': '4.8'})

        self.assertIsNone(response.json()['dosis'])
        self.assertIn('indícala manualmente', response.json()['mensaje'])

    def test_peso_invalido_responde_400(self):
        for peso in ('', '0', 'abc', '5000'):
            with self.subTest(peso=peso):
                response = self.client.get(reverse('consulta-dosis'), {'medicamento': 2, 'peso': peso})
                self.assertEqual(response.status_code, 400)

    def test_medicamento_desconocido_responde_404(self):
        response = self.client.get(reverse('consulta-dosis'), {'medicamento': 999, 'peso': '4'})

        self.assertEqual(response.status_code, 404)

    def test_form_exposes_dose_endpoint_and_helper(self):
        response = self.client.get(reverse('consulta-new'))

        self.assertContains(response, f'data-dosis-url="{reverse("consulta-dosis")}"')
        self.assertContains(response, 'class="form-text receta-dosis-ayuda')
        self.assertContains(response, 'js/receta.js')


class PetRegisterTests(SesionTestCase):
    def test_registration_renders_all_animal_fields(self):
        response = self.client.get(reverse('animal-register'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'animals/register.html')
        self.assertTemplateUsed(response, 'base.html')
        for field in ('id_clientes', 'id_especie', 'id_raza',
                      'nombre_a', 'fecha_nacimiento', 'sexo', 'peso_inicial',
                      'color'):
            with self.subTest(field=field):
                self.assertContains(response, f'id="{field}"')
        self.assertContains(response, 'type="button" disabled>Guardar animal')
        self.assertContains(response, f'href="{reverse("animal-list")}"')

    def test_registration_does_not_save_data(self):
        response = self.client.post(reverse('animal-register'), {'nombre_a': 'Luna'})
        self.assertEqual(response.status_code, 405)

    def test_registration_resources_are_available(self):
        response = self.client.get(reverse('animal-register'))
        resources = re.findall(r'(?:src|href)="/static/([^"?]+)', response.content.decode())
        self.assertTrue(resources)
        for resource in resources:
            with self.subTest(resource=resource):
                self.assertIsNotNone(finders.find(unquote(resource)))


class PresentationTests(SesionTestCase):
    def test_pages_do_not_show_development_notes(self):
        for route in ('home', 'login', 'animal-register'):
            response = self.client.get(reverse(route))
            for text in ('demostración', 'Módulo pendiente', 'Prototipo',
                         'Solo vistas', '(ejemplo)', 'más adelante',
                         'Sin datos conectados'):
                with self.subTest(route=route, text=text):
                    self.assertNotContains(response, text)


class TemplateStructureTests(SesionTestCase):
    def test_all_pages_share_base_and_brand(self):
        for route in ('home', 'login', 'animal-register'):
            with self.subTest(route=route):
                response = self.client.get(reverse(route))
                self.assertTemplateUsed(response, 'base.html')
                self.assertTemplateUsed(response, 'components/brand.html')
                self.assertContains(response, '<!doctype html>', count=1)
                self.assertContains(response, 'href="/static/css/branding.css"', count=1)

    def test_app_pages_share_navigation_and_active_link(self):
        for route in ('home', 'animal-list'):
            with self.subTest(route=route):
                response = self.client.get(reverse(route))
                for template in ('layouts/app.html', 'components/sidebar.html',
                                 'components/header.html', 'components/footer.html'):
                    self.assertTemplateUsed(response, template)
                self.assertContains(response, f'href="{reverse(route)}" aria-current="page"')
                self.assertContains(response, 'aria-current="page"', count=1)

    def test_sidebar_groups_sections_and_lists_purchases(self):
        response = self.client.get(reverse('home'))
        for grupo in ('Clínica', 'Comercial', 'Almacén', 'Administración'):
            self.assertContains(response, f'>{grupo}</p>')
        self.assertContains(response, f'href="{reverse("compra-list")}"')
        self.assertContains(response, 'materialdesignicons.min.css')
        self.assertContains(response, 'aria-controls="sidebar"')
        self.assertContains(response, '/static/js/sidebar.js')

    def test_header_shows_quick_actions_and_user(self):
        response = self.client.get(reverse('animal-list'))
        self.assertContains(response, f'href="{reverse("consulta-new")}"')
        self.assertContains(response, f'href="{reverse("venta-new")}"')
        self.assertContains(response, 'laura.rios')
        self.assertContains(response, 'Sistema de gestión veterinaria y agropecuaria')
        self.assertNotContains(response, 'Gestión de animales')

    def test_login_uses_auth_layout_without_app_navigation(self):
        response = self.client.get(reverse('login'))
        self.assertTemplateUsed(response, 'layouts/auth.html')
        self.assertTemplateNotUsed(response, 'components/sidebar.html')
        self.assertNotContains(response, 'id="sidebar"')

    def test_stat_card_accepts_values_and_escapes_content(self):
        html = render_to_string('components/stat_card.html', {
            'title': '<script>test</script>',
            'value': '12',
        })
        self.assertIn('&lt;script&gt;test&lt;/script&gt;', html)
        self.assertIn('>12</p>', html)
        self.assertNotIn('aria-label=', html)
