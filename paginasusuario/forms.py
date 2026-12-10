from django import forms
from .models import Tarea


class TareaForm(forms.ModelForm):
    class Meta:
        model = Tarea
        fields = ['titulo', 'descripcion', 'importante']
        labels = {'titulo': 'Título', 'descripcion': 'Descripción', 'importante': 'Importante'}
        widgets = {
            'titulo': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Escribe un título',
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control', 'placeholder': 'Escribe una descripción',
            }),
            'importante': forms.CheckboxInput(attrs={
                'class': 'form-check-input m-auto',
            }),
        }
