from django import forms
from .models import Annonce
from accounts.models import Classe


class AnnonceForm(forms.ModelForm):
    class Meta:
        model = Annonce
        fields = ['titre', 'contenu', 'classe', 'publiee']
        widgets = {
            'titre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': "Titre de l'annonce"}),
            'contenu': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'classe': forms.Select(attrs={'class': 'form-control'}),
            'publiee': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user and user.est_responsable and not user.est_admin:
            # Le responsable ne peut publier que pour sa propre classe
            classe = getattr(user, 'classe_geree', None)
            if classe:
                self.fields['classe'].queryset = Classe.objects.filter(pk=classe.pk)
                self.fields['classe'].initial = classe
            else:
                self.fields['classe'].queryset = Classe.objects.none()
            # Masquer le champ classe (auto-rempli côté vue)
            self.fields['classe'].widget = forms.HiddenInput()
        else:
            # Admin : classe optionnelle (vide = annonce globale)
            self.fields['classe'].queryset = Classe.objects.all()
            self.fields['classe'].required = False
            self.fields['classe'].empty_label = "-- Annonce globale (toutes les classes) --"
