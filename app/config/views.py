from datetime import date, datetime
from decimal import Decimal

from django.http import Http404, JsonResponse
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from .dosificacion import calcular_dosis, formatear_numero, leer_peso


CLIENTES = [
    {
        'id': 10000001,
        'nombres_c': 'María', 'apellidos_c': 'Pérez',
        'telefono_c': '555-0101', 'correo_c': 'maria.perez@correo.com',
        'direccion_c': 'Av. Principal 120',
    },
    {
        'id': 10000002,
        'nombres_c': 'Juan', 'apellidos_c': 'Quispe',
        'telefono_c': '555-0148', 'correo_c': '',
        'direccion_c': 'Jr. Los Olivos 45',
    },
    {
        'id': 10000003,
        'nombres_c': 'Lucía', 'apellidos_c': 'Ramos',
        'telefono_c': '555-0175', 'correo_c': 'lucia.ramos@correo.com',
        'direccion_c': 'Calle Las Flores 88',
    },
    {
        'id': 10000004,
        'nombres_c': 'Carlos', 'apellidos_c': 'Mendoza',
        'telefono_c': '555-0192', 'correo_c': '',
        'direccion_c': 'Pasaje Sol 7',
    },
    {
        'id': 10000005,
        'nombres_c': 'Pedro', 'apellidos_c': 'Huamán',
        'telefono_c': '555-0233', 'correo_c': '',
        'direccion_c': 'Km 14 carretera a la costa',
    },
]


ANIMALES = [
    {
        'id': 1,
        'nombre_a': 'Luna',
        'nombre_especie': 'Canino',
        'nombre_r': 'Mestizo / sin raza definida',
        'sexo': 'Hembra',
        'fecha_naci': date(2022, 3, 15),
        'peso_inicial': Decimal('4.50'),
        'color': 'Blanco y marrón',
        'cliente_id': 10000001,
    },
    {
        'id': 2,
        'nombre_a': 'Michi',
        'nombre_especie': 'Felino',
        'nombre_r': 'Mestizo / sin raza definida',
        'sexo': 'Macho',
        'fecha_naci': date(2024, 7, 2),
        'peso_inicial': Decimal('3.20'),
        'color': 'Gris',
        'cliente_id': 10000002,
    },
    {
        'id': 3,
        'nombre_a': 'Rocky',
        'nombre_especie': 'Canino',
        'nombre_r': 'Pastor alemán',
        'sexo': 'Macho',
        'fecha_naci': date(2019, 5, 20),
        'peso_inicial': Decimal('28.00'),
        'color': 'Negro y fuego',
        'cliente_id': 10000003,
    },
    {
        'id': 4,
        'nombre_a': 'Pelusa',
        'nombre_especie': 'Otra',
        'nombre_r': 'Mestizo / sin raza definida',
        'sexo': 'Desconocido',
        'fecha_naci': date(2025, 1, 10),
        'peso_inicial': Decimal('1.80'),
        'color': 'Beige',
        'cliente_id': 10000004,
    },
    {
        'id': 5,
        'nombre_a': 'Toby',
        'nombre_especie': 'Canino',
        'nombre_r': 'Mestizo / sin raza definida',
        'sexo': 'Macho',
        'fecha_naci': date(2023, 11, 30),
        'peso_inicial': Decimal('9.10'),
        'color': 'Café',
        'cliente_id': 10000001,
    },
    {
        'id': 6,
        'nombre_a': None,
        'nombre_especie': 'Bovino',
        'nombre_r': 'Holstein',
        'sexo': 'Hembra',
        'fecha_naci': date(2024, 2, 10),
        'peso_inicial': Decimal('380.00'),
        'color': 'Blanco y negro',
        'cliente_id': 10000005,
    },
]


CONSULTAS = [
    {
        'id': 1,
        'animal_id': 1,
        'fecha_hora': datetime(2025, 11, 10, 9, 30),
        'motivo': 'Control general',
        'sintomas': 'Sin síntomas. Revisión rutinaria.',
        'peso_actual': Decimal('4.80'),
        'veterinario': 'Dr. Andrés Castillo',
        'diagnostico': 'Sin hallazgos',
        'observaciones_hm': '',
        'enfermedades': [],
        'receta': None,
    },
    {
        'id': 2,
        'animal_id': 2,
        'fecha_hora': datetime(2026, 9, 3, 16, 0),
        'motivo': 'Herida en pata delantera',
        'sintomas': 'Herida superficial con inflamación leve.',
        'peso_actual': Decimal('3.10'),
        'veterinario': 'Dra. Sofía Vega',
        'diagnostico': 'Herida superficial',
        'observaciones_hm': 'Revisar en 5 días.',
        'enfermedades': [
            {'nombre_enfer': 'Infección de herida',
             'descripcion_enfer': 'Inflamación localizada en el tejido dañado.'},
        ],
        'receta': {
            'indicaciones_rece': 'Limpiar la herida una vez al día con solución salina.',
            'observaciones_rece': 'Evitar que el animal se lama la herida.',
            'fecha_emision': date(2026, 9, 3),
            'detalles': [
                {'medicamento_id': 1,
                 'dosis_calculada_re': '0.5 ml',
                 'frecuencias_horas_re': 'Cada 12 horas',
                 'duracion_dias_re': 5,
                 'instrucciones_re': 'Aplicar sobre la herida limpia.'},
            ],
        },
    },
    {
        'id': 3,
        'animal_id': 3,
        'fecha_hora': datetime(2026, 6, 18, 10, 15),
        'motivo': 'Vacunación anual',
        'sintomas': 'Sin síntomas.',
        'peso_actual': Decimal('27.50'),
        'veterinario': 'Dr. Andrés Castillo',
        'diagnostico': 'Sin hallazgos',
        'observaciones_hm': '',
        'enfermedades': [],
        'receta': None,
    },
    {
        'id': 4,
        'animal_id': 5,
        'fecha_hora': datetime(2026, 11, 20, 11, 0),
        'motivo': 'Desparasitación',
        'sintomas': 'Sin síntomas visibles.',
        'peso_actual': Decimal('9.00'),
        'veterinario': 'Dra. Sofía Vega',
        'diagnostico': 'Parasitosis intestinal',
        'observaciones_hm': '',
        'enfermedades': [
            {'nombre_enfer': 'Parasitosis intestinal',
             'descripcion_enfer': 'Presencia de parásitos en el intestino.'},
        ],
        'receta': {
            'indicaciones_rece': 'Desparasitar según el peso.',
            'observaciones_rece': '',
            'fecha_emision': date(2026, 11, 20),
            'detalles': [
                {'medicamento_id': 2,
                 'dosis_calculada_re': '0.5 ml por cada 10 kg',
                 'frecuencias_horas_re': 'Dosis única',
                 'duracion_dias_re': 1,
                 'instrucciones_re': 'Administrar con alimento.'},
            ],
        },
    },
    {
        'id': 5,
        'animal_id': 6,
        'fecha_hora': datetime(2026, 10, 5, 8, 30),
        'motivo': 'Revisión reproductiva',
        'sintomas': 'Sin síntomas.',
        'peso_actual': Decimal('372.00'),
        'veterinario': 'Dr. Andrés Castillo',
        'diagnostico': 'Sin hallazgos',
        'observaciones_hm': '',
        'enfermedades': [],
        'receta': None,
    },
]


# Dosis de referencia de muestra: NO validadas por un veterinario.
# Un medicamento con dosis_mg_kg None no se calcula por peso (dosis manual).
MEDICAMENTOS = [
    {'id': 1, 'tipo_medicamento': 'Antiséptico', 'principio_activo': 'Clorhexidina',
     'presentacion': 'Solución 2 %', 'dosis_mg_kg': None, 'concentracion_mg_ml': None,
     'frecuencia_sugerida': 'Cada 12 horas'},
    {'id': 2, 'tipo_medicamento': 'Antiparasitario', 'principio_activo': 'Pirantel',
     'presentacion': 'Suspensión oral', 'dosis_mg_kg': Decimal('5'),
     'concentracion_mg_ml': Decimal('50'), 'frecuencia_sugerida': 'Dosis única'},
    {'id': 3, 'tipo_medicamento': 'Antibiótico', 'principio_activo': 'Amoxicilina',
     'presentacion': 'Suspensión oral 250 mg/5 ml', 'dosis_mg_kg': Decimal('10'),
     'concentracion_mg_ml': Decimal('50'), 'frecuencia_sugerida': 'Cada 12 horas'},
    {'id': 4, 'tipo_medicamento': 'Antiinflamatorio', 'principio_activo': 'Meloxicam',
     'presentacion': 'Solución inyectable 0,5 %', 'dosis_mg_kg': Decimal('0.2'),
     'concentracion_mg_ml': Decimal('5'), 'frecuencia_sugerida': 'Cada 24 horas'},
    {'id': 5, 'tipo_medicamento': 'Vitamina', 'principio_activo': 'Complejo B',
     'presentacion': 'Solución oral 250 ml', 'dosis_mg_kg': None,
     'concentracion_mg_ml': None, 'frecuencia_sugerida': 'Cada 24 horas'},
]


PROTOCOLO_ESTADOS = ('Pendiente', 'Vencida', 'Aplicada')

PROTOCOLO_DOSIS = [
    {
        'id': 1,
        'animal_id': 1,
        'nombre_pro': 'Vacuna séxtuple',
        'descripcion_pro': 'Protección contra enfermedades virales y bacterianas.',
        'edad_inicial_refe': '6 semanas',
        'numero_dosis': 1,
        'edad_recomendada': '6 semanas',
        'intervalo_dosis': '3 semanas',
        'fecha_programada': date(2025, 8, 1),
        'estado_dosis': 'Aplicada',
        'aplicacion': {
            'fecha_aplicacion': date(2025, 8, 1),
            'edad_aplicacion': '6 semanas',
            'observaciones_prot': 'Sin reacciones.',
        },
    },
    {
        'id': 2,
        'animal_id': 1,
        'nombre_pro': 'Vacuna séxtuple',
        'descripcion_pro': 'Protección contra enfermedades virales y bacterianas.',
        'edad_inicial_refe': '6 semanas',
        'numero_dosis': 2,
        'edad_recomendada': '9 semanas',
        'intervalo_dosis': '3 semanas',
        'fecha_programada': date(2026, 12, 15),
        'estado_dosis': 'Pendiente',
        'aplicacion': None,
    },
    {
        'id': 3,
        'animal_id': 2,
        'nombre_pro': 'Triple felina',
        'descripcion_pro': 'Protección contra enfermedades respiratorias y digestivas felinas.',
        'edad_inicial_refe': '8 semanas',
        'numero_dosis': 1,
        'edad_recomendada': '8 semanas',
        'intervalo_dosis': '3 semanas',
        'fecha_programada': date(2026, 10, 1),
        'estado_dosis': 'Vencida',
        'aplicacion': None,
    },
    {
        'id': 4,
        'animal_id': 3,
        'nombre_pro': 'Antirrábica',
        'descripcion_pro': 'Protección contra la rabia.',
        'edad_inicial_refe': '3 meses',
        'numero_dosis': 1,
        'edad_recomendada': '3 meses',
        'intervalo_dosis': 'Anual',
        'fecha_programada': date(2026, 6, 18),
        'estado_dosis': 'Aplicada',
        'aplicacion': {
            'fecha_aplicacion': date(2026, 6, 18),
            'edad_aplicacion': '6 años',
            'observaciones_prot': 'Sin reacciones.',
        },
    },
    {
        'id': 5,
        'animal_id': 5,
        'nombre_pro': 'Desparasitación',
        'descripcion_pro': 'Eliminación de parásitos intestinales.',
        'edad_inicial_refe': '2 meses',
        'numero_dosis': 2,
        'edad_recomendada': '2 años',
        'intervalo_dosis': '3 meses',
        'fecha_programada': date(2026, 12, 20),
        'estado_dosis': 'Pendiente',
        'aplicacion': None,
    },
    {
        'id': 6,
        'animal_id': 6,
        'nombre_pro': 'Brucelosis',
        'descripcion_pro': 'Prevención de la brucelosis bovina.',
        'edad_inicial_refe': '3 a 8 meses',
        'numero_dosis': 1,
        'edad_recomendada': '3 a 8 meses',
        'intervalo_dosis': 'Única',
        'fecha_programada': date(2026, 12, 10),
        'estado_dosis': 'Pendiente',
        'aplicacion': None,
    },
]


EMPLEADOS = [
    {'id': 1, 'nombre_em': 'Laura Ríos', 'tipo_em': 'Vendedor', 'telefono_em': '555-0301'},
    {'id': 2, 'nombre_em': 'Dr. Andrés Castillo', 'tipo_em': 'Veterinario', 'telefono_em': '555-0311'},
    {'id': 3, 'nombre_em': 'Dra. Sofía Vega', 'tipo_em': 'Veterinaria', 'telefono_em': '555-0322'},
]


PRODUCTOS = [
    {'id': 1, 'nombre_prod': 'Alimento balanceado para perro adulto (15 kg)',
     'descripcion_prod': 'Alimento completo para perros adultos.',
     'tipo_prod': 'Alimento', 'stock_minimo': 5, 'stock_maximo': 40,
     'precio_venta': Decimal('85.00'),
     'fecha_elab': date(2026, 3, 1), 'fecha_venc': date(2027, 3, 1)},
    {'id': 2, 'nombre_prod': 'Vitamina complejo B (250 ml)',
     'descripcion_prod': 'Suplemento vitamínico oral.',
     'tipo_prod': 'Suplemento', 'stock_minimo': 3, 'stock_maximo': 20,
     'precio_venta': Decimal('30.00'),
     'fecha_elab': date(2026, 5, 10), 'fecha_venc': date(2027, 5, 10)},
    {'id': 3, 'nombre_prod': 'Pipeta antiparasitaria para perro',
     'descripcion_prod': 'Pipeta de aplicación tópica.',
     'tipo_prod': 'Antiparasitario', 'stock_minimo': 4, 'stock_maximo': 30,
     'precio_venta': Decimal('45.00'),
     'fecha_elab': date(2026, 2, 1), 'fecha_venc': date(2027, 2, 1)},
    {'id': 4, 'nombre_prod': 'Shampoo dermatológico (500 ml)',
     'descripcion_prod': 'Shampoo para piel sensible.',
     'tipo_prod': 'Higiene', 'stock_minimo': 2, 'stock_maximo': 15,
     'precio_venta': Decimal('38.00'),
     'fecha_elab': date(2026, 7, 1), 'fecha_venc': date(2027, 7, 1)},
    {'id': 5, 'nombre_prod': 'Solución de clorhexidina 2 %',
     'descripcion_prod': 'Antiséptico para heridas y limpieza de piel.',
     'tipo_prod': 'Medicamento', 'stock_minimo': 2, 'stock_maximo': 12,
     'precio_venta': Decimal('25.00'),
     'fecha_elab': date(2025, 10, 1), 'fecha_venc': date(2026, 9, 30)},
]


COMPRAS = [
    {
        'id': 1,
        'fecha_compra': datetime(2026, 10, 15, 9, 0),
        'numero_factura': 'F001-0001523',
        'nombre_proveedor': 'Distribuidora Agro Norte',
        'total_compra': Decimal('960.00'),
        'observaciones_compra': '',
        'empleado_id': 1,
        'detalles': [
            {'producto_id': 1, 'cantidad_comprada': 12,
             'precio_compra': Decimal('60.00'), 'subtotal_compra': Decimal('720.00')},
            {'producto_id': 3, 'cantidad_comprada': 8,
             'precio_compra': Decimal('30.00'), 'subtotal_compra': Decimal('240.00')},
        ],
    },
    {
        'id': 2,
        'fecha_compra': datetime(2026, 11, 20, 11, 30),
        'numero_factura': 'F001-0001544',
        'nombre_proveedor': 'Laboratorio Veterinario Sur',
        'total_compra': Decimal('150.00'),
        'observaciones_compra': 'Pedido de reposición.',
        'empleado_id': 1,
        'detalles': [
            {'producto_id': 5, 'cantidad_comprada': 10,
             'precio_compra': Decimal('15.00'), 'subtotal_compra': Decimal('150.00')},
        ],
    },
]


VENTAS = [
    {
        'id': 1,
        'fecha_venta': datetime(2026, 11, 28, 10, 15),
        'cliente_id': 10000001,
        'empleado_id': 1,
        'metodo_pago': 'Efectivo',
        'pago_consulta': Decimal('0.00'),
        'total': Decimal('85.00'),
        'observaciones_vent': '',
        'detalles': [{'producto_id': 1, 'cantidad_prod': 1}],
    },
    {
        'id': 2,
        'fecha_venta': datetime(2026, 11, 29, 16, 40),
        'cliente_id': 10000002,
        'empleado_id': 1,
        'metodo_pago': 'Tarjeta',
        'pago_consulta': Decimal('0.00'),
        'total': Decimal('45.00'),
        'observaciones_vent': '',
        'detalles': [{'producto_id': 3, 'cantidad_prod': 1}],
    },
    {
        'id': 3,
        'fecha_venta': datetime(2026, 11, 30, 9, 5),
        'cliente_id': 10000003,
        'empleado_id': 2,
        'metodo_pago': 'Efectivo',
        'pago_consulta': Decimal('50.00'),
        'total': Decimal('110.00'),
        'observaciones_vent': 'Incluye pago de consulta de control.',
        'detalles': [{'producto_id': 2, 'cantidad_prod': 2}],
    },
    {
        'id': 4,
        'fecha_venta': datetime(2026, 12, 1, 8, 20),
        'cliente_id': 10000004,
        'empleado_id': 1,
        'metodo_pago': 'Efectivo',
        'pago_consulta': Decimal('0.00'),
        'total': Decimal('76.00'),
        'observaciones_vent': '',
        'detalles': [{'producto_id': 4, 'cantidad_prod': 2}],
    },
]


METODOS_PAGO = ('Efectivo', 'Tarjeta', 'Transferencia')


def _edad(fecha_nacimiento):
    hoy = date.today()
    anios = hoy.year - fecha_nacimiento.year - (
        (hoy.month, hoy.day) < (fecha_nacimiento.month, fecha_nacimiento.day)
    )
    if anios < 1:
        return 'Menos de 1 año'
    if anios == 1:
        return '1 año'
    return f'{anios} años'


def _por_id(coleccion, item_id):
    return next(item for item in coleccion if item['id'] == item_id)


def _animal(animal):
    return {
        **animal,
        'edad': _edad(animal['fecha_naci']),
        'cliente': _por_id(CLIENTES, animal['cliente_id']),
        'consultas': [c for c in CONSULTAS if c['animal_id'] == animal['id']],
        'protocolo': [d for d in PROTOCOLO_DOSIS if d['animal_id'] == animal['id']],
    }


def _animal_por_id(animal_id):
    return _por_id(ANIMALES, animal_id)


def animal_list(request):
    animales = [_animal(animal) for animal in ANIMALES]
    return render(request, 'animals/list.html', {'animales': animales})


def animal_detail(request, animal_id):
    animal = next((a for a in ANIMALES if a['id'] == animal_id), None)
    if animal is None:
        raise Http404('Animal no encontrado')
    return render(request, 'animals/detail.html', {'animal': _animal(animal)})


def consulta_list(request):
    consultas = sorted(CONSULTAS, key=lambda c: c['fecha_hora'], reverse=True)
    filas = [{**c, 'animal': _animal_por_id(c['animal_id'])} for c in consultas]
    return render(request, 'consultations/list.html', {'consultas': filas})


def consulta_detail(request, consulta_id):
    consulta = next((c for c in CONSULTAS if c['id'] == consulta_id), None)
    if consulta is None:
        raise Http404('Consulta no encontrada')
    receta = consulta['receta']
    if receta:
        receta = {
            **receta,
            'detalles': [
                {**d, 'medicamento': _por_id(MEDICAMENTOS, d['medicamento_id'])}
                for d in receta['detalles']
            ],
        }
    return render(request, 'consultations/detail.html', {
        'consulta': {
            **consulta,
            'animal': _animal_por_id(consulta['animal_id']),
            'receta': receta,
        },
    })


@require_GET
def consulta_new(request):
    return render(request, 'consultations/new.html', {
        'animales': ANIMALES,
        'medicamentos': MEDICAMENTOS,
        'fecha_emision': timezone.localdate(),
        'fecha_consulta': timezone.localtime(),
    })


@require_GET
def consulta_dosis(request):
    medicamento = next(
        (m for m in MEDICAMENTOS if str(m['id']) == request.GET.get('medicamento')), None,
    )
    if medicamento is None:
        return JsonResponse({'error': 'Medicamento no encontrado.'}, status=404)

    peso = leer_peso(request.GET.get('peso', ''))
    if peso is None:
        return JsonResponse({'error': 'Ingresa un peso válido en kg.'}, status=400)

    frecuencia = medicamento['frecuencia_sugerida']
    dosis = calcular_dosis(medicamento, peso)
    if dosis is None:
        return JsonResponse({
            'frecuencia': frecuencia,
            'dosis': None,
            'mensaje': 'Este medicamento no se dosifica por peso; indícala manualmente.',
        })

    return JsonResponse({
        'frecuencia': frecuencia,
        'dosis': f"{formatear_numero(dosis['ml'])} ml",
        'detalle': (
            f"{formatear_numero(peso)} kg × {formatear_numero(dosis['mg_kg'])} mg/kg = "
            f"{formatear_numero(dosis['mg'])} mg; concentración "
            f"{formatear_numero(dosis['concentracion'])} mg/ml"
        ),
    })


@require_GET
def protocolo_list(request):
    estado = request.GET.get('estado', '')
    if estado not in PROTOCOLO_ESTADOS:
        estado = ''
    dosis = sorted(PROTOCOLO_DOSIS, key=lambda d: d['fecha_programada'])
    if estado:
        dosis = [d for d in dosis if d['estado_dosis'] == estado]
    filas = [{**d, 'animal': _animal_por_id(d['animal_id'])} for d in dosis]
    return render(request, 'protocols/list.html', {
        'filas': filas,
        'estado': estado,
        'estados': PROTOCOLO_ESTADOS,
    })


@require_GET
def protocolo_aplicar(request, dosis_id):
    dosis = next((d for d in PROTOCOLO_DOSIS if d['id'] == dosis_id), None)
    if dosis is None:
        raise Http404('Dosis no encontrada')
    return render(request, 'protocols/apply.html', {
        'dosis': {**dosis, 'animal': _animal_por_id(dosis['animal_id'])},
    })


def _venta(venta):
    detalles = [
        {**d, 'producto': _por_id(PRODUCTOS, d['producto_id'])}
        for d in venta['detalles']
    ]
    return {
        **venta,
        'cliente': _por_id(CLIENTES, venta['cliente_id']),
        'empleado': _por_id(EMPLEADOS, venta['empleado_id']),
        'detalles': detalles,
    }


@require_GET
def venta_list(request):
    ventas = sorted(VENTAS, key=lambda v: v['fecha_venta'], reverse=True)
    return render(request, 'sales/list.html', {'ventas': [_venta(v) for v in ventas]})


@require_GET
def venta_detail(request, venta_id):
    venta = next((v for v in VENTAS if v['id'] == venta_id), None)
    if venta is None:
        raise Http404('Venta no encontrada')
    return render(request, 'sales/detail.html', {'venta': _venta(venta)})


@require_http_methods(['GET', 'POST'])
def login_view(request):
    if request.method == 'POST':
        request.session['sesion_demo'] = True
        request.session['usuario_demo'] = request.POST.get('username', '').strip()
        return redirect('home')
    return render(request, 'accounts/login.html')


@require_POST
def logout_view(request):
    request.session.flush()
    return redirect('login')


@require_GET
def venta_new(request):
    vendedor = request.session.get('usuario_demo') or 'Sesión iniciada'

    return render(request, 'sales/new.html', {
        'clientes': [
            {field: cliente[field] for field in ('id', 'nombres_c', 'apellidos_c')}
            for cliente in CLIENTES
        ],
        'fecha_venta': timezone.localtime(),
        'vendedor': vendedor,
        'productos': PRODUCTOS,
        'metodos_pago': METODOS_PAGO,
    })


@require_GET
def inventario_list(request):
    hoy = date.today()
    productos = [
        {**p, 'vencido': p['fecha_venc'] < hoy}
        for p in sorted(PRODUCTOS, key=lambda p: p['nombre_prod'])
    ]
    return render(request, 'inventory/list.html', {'productos': productos})


def _compra(compra):
    detalles = [
        {**d, 'producto': _por_id(PRODUCTOS, d['producto_id'])}
        for d in compra['detalles']
    ]
    return {
        **compra,
        'empleado': _por_id(EMPLEADOS, compra['empleado_id']),
        'detalles': detalles,
    }


@require_GET
def compra_list(request):
    compras = sorted(COMPRAS, key=lambda c: c['fecha_compra'], reverse=True)
    return render(request, 'inventory/purchases.html', {
        'compras': [_compra(c) for c in compras],
    })


@require_GET
def compra_detail(request, compra_id):
    compra = next((c for c in COMPRAS if c['id'] == compra_id), None)
    if compra is None:
        raise Http404('Compra no encontrada')
    return render(request, 'inventory/purchase_detail.html', {'compra': _compra(compra)})


@require_GET
def compra_new(request):
    return render(request, 'inventory/purchase_new.html', {
        'empleados': EMPLEADOS,
        'productos': PRODUCTOS,
    })


def _cliente_con_relaciones(cliente):
    return {
        **cliente,
        'animales': [a for a in ANIMALES if a['cliente_id'] == cliente['id']],
        'ventas': [_venta(v) for v in VENTAS if v['cliente_id'] == cliente['id']],
    }


@require_GET
def cliente_list(request):
    clientes = sorted(CLIENTES, key=lambda c: (c['apellidos_c'], c['nombres_c']))
    filas = [
        {**c, 'total_animales': sum(1 for a in ANIMALES if a['cliente_id'] == c['id'])}
        for c in clientes
    ]
    return render(request, 'clients/list.html', {'clientes': filas})


@require_GET
def cliente_detail(request, cliente_id):
    cliente = next((c for c in CLIENTES if c['id'] == cliente_id), None)
    if cliente is None:
        raise Http404('Cliente no encontrado')
    return render(request, 'clients/detail.html', {
        'cliente': _cliente_con_relaciones(cliente),
    })


@require_GET
def cliente_new(request):
    return render(request, 'clients/new.html')


def _consultas_de(empleado):
    return [
        {**c, 'animal': _animal_por_id(c['animal_id'])}
        for c in sorted(CONSULTAS, key=lambda c: c['fecha_hora'], reverse=True)
        if c['veterinario'] == empleado['nombre_em']
    ]


def _ventas_de(empleado):
    return [_venta(v) for v in VENTAS if v['empleado_id'] == empleado['id']]


def _compras_de(empleado):
    return [_compra(c) for c in COMPRAS if c['empleado_id'] == empleado['id']]


@require_GET
def personal_list(request):
    empleados = sorted(EMPLEADOS, key=lambda e: e['nombre_em'])
    filas = [
        {
            **e,
            'total_ventas': len(_ventas_de(e)),
            'total_consultas': len(_consultas_de(e)),
        }
        for e in empleados
    ]
    return render(request, 'staff/list.html', {'empleados': filas})


@require_GET
def personal_detail(request, empleado_id):
    empleado = next((e for e in EMPLEADOS if e['id'] == empleado_id), None)
    if empleado is None:
        raise Http404('Empleado no encontrado')
    return render(request, 'staff/detail.html', {
        'empleado': {
            **empleado,
            'ventas': _ventas_de(empleado),
            'compras': _compras_de(empleado),
            'consultas': _consultas_de(empleado),
        },
    })
