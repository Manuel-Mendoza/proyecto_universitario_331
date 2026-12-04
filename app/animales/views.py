from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from clientes.models import Cliente
from config.views import consultas_de_animal, dosis_de_animal

from .forms import AnimalForm
from .models import Animal


@require_http_methods(['GET'])
def animal_list(request):
    animales = Animal.objects.select_related('cliente', 'especie', 'raza')
    return render(request, 'animals/list.html', {'animales': animales})


@require_http_methods(['GET'])
def animal_detail(request, animal_id):
    animal = get_object_or_404(Animal.objects.select_related('cliente', 'especie', 'raza'), pk=animal_id)
    animal.consultas = consultas_de_animal(animal.pk)
    animal.protocolo = dosis_de_animal(animal.pk)
    return render(request, 'animals/detail.html', {'animal': animal})


@require_http_methods(['GET', 'POST'])
def animal_new(request):
    inicial = {}
    cedula = request.GET.get('cliente', '')
    if cedula.isdigit() and Cliente.objects.filter(pk=cedula).exists():
        inicial['cliente'] = cedula

    form = AnimalForm(request.POST or None, initial=inicial)
    if request.method == 'POST' and form.is_valid():
        animal = form.save()
        messages.success(request, f'{animal} registrado para {animal.cliente.nombre_completo}.')
        return redirect('animal-detail', animal_id=animal.pk)
    return render(request, 'animals/register.html', {'form': form})
