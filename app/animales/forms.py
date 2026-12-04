from django import forms

from .models import Animal, Raza


class RazaSelect(forms.Select):
    """Select de razas que indica la especie de cada opción para filtrarlas en el navegador."""

    def create_option(self, name, value, label, selected, index, subindex=None, attrs=None):
        opcion = super().create_option(name, value, label, selected, index, subindex, attrs)
        instancia = getattr(value, 'instance', None)
        if instancia is not None:
            opcion['attrs']['data-especie'] = instancia.especie_id
        return opcion


class AnimalForm(forms.ModelForm):
    class Meta:
        model = Animal
        fields = ['cliente', 'nombre_a', 'especie', 'raza', 'fecha_naci', 'sexo', 'peso_inicial', 'color']
        widgets = {
            'raza': RazaSelect(),
            'nombre_a': forms.TextInput(attrs={'placeholder': 'Opcional. Ej.: Luna'}),
            'fecha_naci': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'peso_inicial': forms.NumberInput(attrs={'min': '0.01', 'step': '0.01', 'placeholder': 'Ej.: 4.50'}),
            'color': forms.TextInput(attrs={'placeholder': 'Opcional. Ej.: Blanco y marrón'}),
        }
        labels = {'cliente': 'Propietario'}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['raza'].queryset = Raza.objects.select_related('especie')
        self.fields['cliente'].empty_label = 'Selecciona un propietario'
        self.fields['especie'].empty_label = 'Selecciona una especie'
        self.fields['raza'].empty_label = 'Selecciona una raza'
        self.fields['sexo'].choices = [('', 'Selecciona el sexo'), *self.fields['sexo'].choices[1:]]
        for campo in self.fields.values():
            clase = 'form-select' if isinstance(campo.widget, forms.Select) else 'form-control'
            campo.widget.attrs.setdefault('class', clase)

    def clean_nombre_a(self):
        return ' '.join(self.cleaned_data['nombre_a'].split())

    def clean_color(self):
        return ' '.join(self.cleaned_data['color'].split())
