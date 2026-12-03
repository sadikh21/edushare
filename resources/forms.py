import os
from django import forms
from django.conf import settings
from .models import Ressource
from accounts.models import Module


class RessourceForm(forms.ModelForm):
    class Meta:
        model = Ressource
        fields = ['titre', 'description', 'type_ressource', 'fichier', 'module', 'visible']
        widgets = {
            'titre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Titre de la ressource'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Description optionnelle...'}),
            'type_ressource': forms.Select(attrs={'class': 'form-control'}),
            'fichier': forms.FileInput(attrs={'class': 'form-control'}),
            'module': forms.Select(attrs={'class': 'form-control'}),
            'visible': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user:
            self.fields['module'].queryset = Module.objects.filter(enseignant=user)

    def clean_fichier(self):
        fichier = self.cleaned_data.get('fichier')
        if fichier:
            # Vérification de l'extension
            ext = os.path.splitext(fichier.name)[1].lower()
            extensions_autorisees = getattr(settings, 'EXTENSIONS_AUTORISEES', [])
            if extensions_autorisees and ext not in extensions_autorisees:
                raise forms.ValidationError(
                    f"Extension '{ext}' non autorisée. Extensions acceptées : "
                    f"{', '.join(extensions_autorisees)}"
                )
            # Vérification de la taille
            taille_max = getattr(settings, 'TAILLE_MAX_FICHIER', 50 * 1024 * 1024)
            if fichier.size > taille_max:
                raise forms.ValidationError(
                    f"Fichier trop volumineux. Taille maximale : {taille_max // (1024*1024)} Mo."
                )
        return fichier
