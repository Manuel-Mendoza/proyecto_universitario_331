from django import forms

from .models import Cliente


class ClienteForm(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = ['cedula', 'nombres_c', 'apellidos_c', 'telefono_c', 'correo_c', 'direccion_c']
        widgets = {
            'cedula': forms.TextInput(attrs={
                'inputmode': 'numeric', 'autocomplete': 'off', 'placeholder': 'Ej.: 12345678',
            }),
            'nombres_c': forms.TextInput(attrs={'autocomplete': 'given-name'}),
            'apellidos_c': forms.TextInput(attrs={'autocomplete': 'family-name'}),
            'telefono_c': forms.TextInput(attrs={
                'type': 'tel', 'autocomplete': 'tel', 'placeholder': 'Ej.: 0414-1234567',
            }),
            'correo_c': forms.EmailInput(attrs={'autocomplete': 'email', 'placeholder': 'Opcional'}),
            'direccion_c': forms.TextInput(attrs={'autocomplete': 'street-address', 'placeholder': 'Opcional'}),
        }
        help_texts = {'cedula': 'Solo números, sin puntos ni letras.'}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # La cédula es la clave primaria: no se cambia al editar.
        if not self.instance._state.adding:
            self.fields['cedula'].disabled = True
            self.fields['cedula'].help_text = 'La cédula no se puede modificar.'
        for campo in self.fields.values():
            campo.widget.attrs.setdefault('class', 'form-control')

    def _limpiar_texto(self, campo):
        return ' '.join(self.cleaned_data[campo].split())

    def clean_nombres_c(self):
        return self._limpiar_texto('nombres_c')

    def clean_apellidos_c(self):
        return self._limpiar_texto('apellidos_c')

    def clean_direccion_c(self):
        return self._limpiar_texto('direccion_c')

    def clean_telefono_c(self):
        return self.cleaned_data['telefono_c'].strip()

    def clean_correo_c(self):
        return self.cleaned_data['correo_c'].strip().lower()
