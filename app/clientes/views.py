from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST

from config.views import relaciones_de_cliente

from .forms import ClienteForm
from .models import Cliente


CLIENTES_POR_PAGINA = 10


@require_http_methods(['GET'])
def cliente_list(request):
    busqueda = ' '.join(request.GET.get('q', '').split())
    clientes = Cliente.objects.annotate(total_animales=Count('animales'))
    if busqueda:
        filtro = Q()
        for palabra in busqueda.split():
            condicion = Q(nombres_c__icontains=palabra) | Q(apellidos_c__icontains=palabra)
            if palabra.isdigit():
                condicion |= Q(cedula__startswith=palabra)
            filtro &= condicion
        clientes = clientes.filter(filtro)

    pagina = Paginator(clientes, CLIENTES_POR_PAGINA).get_page(request.GET.get('pagina'))

    return render(request, 'clients/list.html', {
        'pagina': pagina,
        'clientes': pagina.object_list,
        'busqueda': busqueda,
        'total': Cliente.objects.count(),
    })


@require_http_methods(['GET'])
def cliente_detail(request, cedula):
    cliente = get_object_or_404(Cliente, pk=cedula)
    return render(request, 'clients/detail.html', {
        'cliente': cliente,
        **relaciones_de_cliente(cliente.pk),
    })


@require_http_methods(['GET', 'POST'])
def cliente_new(request):
    form = ClienteForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        cliente = form.save()
        messages.success(request, f'Cliente {cliente.nombre_completo} registrado correctamente.')
        return redirect('cliente-detail', cedula=cliente.pk)
    return render(request, 'clients/form.html', {'form': form, 'cliente': None})


@require_http_methods(['GET', 'POST'])
def cliente_edit(request, cedula):
    cliente = get_object_or_404(Cliente, pk=cedula)
    form = ClienteForm(request.POST or None, instance=cliente)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, f'Datos de {cliente.nombre_completo} actualizados.')
        return redirect('cliente-detail', cedula=cliente.pk)
    return render(request, 'clients/form.html', {'form': form, 'cliente': cliente})


@require_http_methods(['GET', 'POST'])
def cliente_delete(request, cedula):
    cliente = get_object_or_404(Cliente, pk=cedula)

    if request.method == 'POST':
        nombre = cliente.nombre_completo
        relaciones = relaciones_de_cliente(cliente.pk)
        # La base de datos elimina sus animales en cascada (on_delete=CASCADE);
        # las consultas, dosis y ventas de demostración dejan de mostrarse.
        cliente.delete()
        detalle = _resumen_relaciones(relaciones)
        messages.success(
            request,
            f'Cliente {nombre} eliminado' + (f' junto con {detalle}.' if detalle else '.'),
        )
        return redirect('cliente-list')

    relaciones = relaciones_de_cliente(cliente.pk)
    return render(request, 'clients/confirm_delete.html', {
        'cliente': cliente,
        'resumen': _resumen_relaciones(relaciones),
        **relaciones,
    })


def _resumen_relaciones(relaciones):
    partes = []
    for clave, singular, plural in (
        ('animales', 'animal', 'animales'),
        ('consultas', 'consulta', 'consultas'),
        ('dosis', 'dosis de protocolo', 'dosis de protocolo'),
        ('ventas', 'venta', 'ventas'),
    ):
        total = len(relaciones[clave])
        if total:
            partes.append(f'{total} {singular if total == 1 else plural}')
    if len(partes) > 1:
        return ', '.join(partes[:-1]) + ' y ' + partes[-1]
    return ''.join(partes)


@require_POST
def cliente_quick_create(request):
    """Registro de cliente desde otra pantalla (Nueva venta). Responde en JSON."""
    form = ClienteForm(request.POST)
    if not form.is_valid():
        return JsonResponse({'errores': form.errors}, status=400)
    cliente = form.save()
    return JsonResponse({'cliente': {
        'id': cliente.pk,
        'nombres_c': cliente.nombres_c,
        'apellidos_c': cliente.apellidos_c,
    }}, status=201)
