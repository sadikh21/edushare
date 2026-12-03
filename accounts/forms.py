from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm, PasswordChangeForm
from django.core.exceptions import ValidationError
from .models import Utilisateur, Classe, Module


# ─── Authentification ──────────────────────────────────────────────────────────

class InscriptionEtudiantForm(UserCreationForm):
    first_name = forms.CharField(
        max_length=150, label='Prénom',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Prénom'})
    )
    last_name = forms.CharField(
        max_length=150, label='Nom',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom'})
    )
    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'exemple@email.com'})
    )
    telephone = forms.CharField(
        max_length=20, required=False, label='Téléphone',
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    classe = forms.ModelChoiceField(
        queryset=Classe.objects.all(), label='Classe',
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    class Meta:
        model = Utilisateur
        fields = ['username', 'first_name', 'last_name', 'email', 'telephone', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': "Nom d'utilisateur"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({'class': 'form-control'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control'})

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'etudiant'
        user.telephone = self.cleaned_data.get('telephone', '')
        if commit:
            user.save()
            classe = self.cleaned_data.get('classe')
            if classe:
                classe.etudiants.add(user)
        return user


class ConnexionForm(AuthenticationForm):
    username = forms.CharField(
        label="Nom d'utilisateur",
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': "Nom d'utilisateur", 'autofocus': True})
    )
    password = forms.CharField(
        label='Mot de passe',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': '••••••••'})
    )


# ─── Changement de mot de passe (enseignant) ──────────────────────────────────

class ChangerMotDePasseForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control'})
        self.fields['old_password'].label = 'Mot de passe actuel'
        self.fields['new_password1'].label = 'Nouveau mot de passe'
        self.fields['new_password2'].label = 'Confirmer le nouveau mot de passe'


# ─── Gestion des enseignants (admin) ──────────────────────────────────────────

class EnseignantForm(forms.ModelForm):
    class Meta:
        model = Utilisateur
        fields = ['username', 'first_name', 'last_name', 'email', 'telephone', 'role']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Tous les champs obligatoires avec message d'erreur explicite
        champs_requis = {
            'username': ("Nom d'utilisateur", "form-control", "ex: prof.ndiaye"),
            'first_name': ("Prénom", "form-control", "Prénom"),
            'last_name': ("Nom", "form-control", "Nom de famille"),
            'email': ("Email", "form-control", "exemple@ecole.sn"),
            'telephone': ("Téléphone", "form-control", "+221 77 000 00 00"),
        }
        for nom, (label, css, placeholder) in champs_requis.items():
            self.fields[nom].label = label
            self.fields[nom].required = True
            self.fields[nom].error_messages = {
                'required': f"Le champ « {label} » ne peut pas être vide.",
            }
            widget_attrs = {'class': css, 'placeholder': placeholder}
            if nom == 'email':
                self.fields[nom].widget = forms.EmailInput(attrs=widget_attrs)
            else:
                self.fields[nom].widget = forms.TextInput(attrs=widget_attrs)

        self.fields['telephone'].required = True
        self.fields['role'].widget = forms.Select(attrs={'class': 'form-control'})
        self.fields['role'].choices = [
            ('', '-- Choisir un rôle --'),
            ('enseignant', 'Enseignant'),
            ('responsable', 'Responsable de classe'),
        ]
        self.fields['role'].error_messages = {'required': "Veuillez choisir un rôle."}

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip()
        if not email:
            raise ValidationError("Le champ « Email » ne peut pas être vide.")
        # Unicité email (sauf pour l'instance en cours de modification)
        qs = Utilisateur.objects.filter(email=email)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise ValidationError("Un utilisateur avec cet email existe déjà.")
        return email

    def clean_username(self):
        username = self.cleaned_data.get('username', '').strip()
        if not username:
            raise ValidationError("Le champ « Nom d'utilisateur » ne peut pas être vide.")
        return username


# ─── Gestion des classes (admin) ──────────────────────────────────────────────

class ClasseForm(forms.ModelForm):
    class Meta:
        model = Classe
        fields = ['nom', 'niveau', 'annee_scolaire', 'responsable']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'ex: L2 Informatique A'}),
            'niveau': forms.Select(attrs={'class': 'form-control'}),
            'annee_scolaire': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '2024-2025'}),
            'responsable': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Seuls les enseignants NON encore responsables d'une classe
        # (OneToOneField : un responsable déjà lié à une classe ne peut pas en prendre une autre)
        qs = Utilisateur.objects.filter(role__in=['enseignant', 'responsable'])
        # Exclure ceux qui ont déjà une classe_geree, sauf si c'est la classe en cours d'édition
        deja_responsables = Utilisateur.objects.filter(
            classe_geree__isnull=False
        )
        if self.instance.pk and self.instance.responsable:
            # On garde l'actuel responsable dans la liste
            deja_responsables = deja_responsables.exclude(pk=self.instance.responsable.pk)
        qs = qs.exclude(pk__in=deja_responsables)
        self.fields['responsable'].queryset = qs
        self.fields['responsable'].required = False
        self.fields['responsable'].empty_label = "-- Aucun responsable --"

    def clean_nom(self):
        nom = self.cleaned_data.get('nom', '').strip()
        if not nom:
            raise ValidationError("Le nom de la classe ne peut pas être vide.")
        annee = self.cleaned_data.get('annee_scolaire') or (self.instance.annee_scolaire if self.instance.pk else None)
        # Vérification unicité (nom + annee_scolaire)
        qs = Classe.objects.filter(nom__iexact=nom, annee_scolaire=annee)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise ValidationError(f"Une classe nommée « {nom} » existe déjà pour cette année scolaire.")
        return nom


# ─── Migration d'étudiant (admin) ─────────────────────────────────────────────

class MigrationEtudiantForm(forms.Form):
    etudiant = forms.ModelChoiceField(
        queryset=Utilisateur.objects.filter(role='etudiant').order_by('last_name', 'first_name'),
        label='Étudiant',
        widget=forms.Select(attrs={'class': 'form-control'}),
        error_messages={'required': "Veuillez sélectionner un étudiant."}
    )
    classe_destination = forms.ModelChoiceField(
        queryset=Classe.objects.all().order_by('niveau', 'nom'),
        label='Nouvelle classe',
        widget=forms.Select(attrs={'class': 'form-control'}),
        error_messages={'required': "Veuillez sélectionner la classe de destination."}
    )

    def clean(self):
        cleaned = super().clean()
        etudiant = cleaned.get('etudiant')
        destination = cleaned.get('classe_destination')
        if etudiant and destination:
            if destination in etudiant.classes.all():
                raise ValidationError(f"{etudiant.get_full_name() or etudiant.username} est déjà inscrit dans cette classe.")
        return cleaned


# ─── Gestion des modules (responsable) ────────────────────────────────────────

class ModuleForm(forms.ModelForm):
    class Meta:
        model = Module
        fields = ['intitule', 'code', 'description', 'volume_horaire', 'credits', 'classe', 'enseignant']
        widgets = {
            'intitule': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Intitulé du module'}),
            'code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'ex: INF201'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'volume_horaire': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 120}),
            'credits': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 30}),
            'classe': forms.Select(attrs={'class': 'form-control'}),
            'enseignant': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user and user.est_responsable and not user.est_admin:
            self.fields['classe'].queryset = Classe.objects.filter(responsable=user)

    def clean_volume_horaire(self):
        vh = self.cleaned_data.get('volume_horaire')
        if vh is None:
            raise ValidationError("Le volume horaire ne peut pas être vide.")
        if vh < 1 or vh > 120:
            raise ValidationError("Le volume horaire doit être compris entre 1 et 120 heures.")
        return vh

    def clean_credits(self):
        credits = self.cleaned_data.get('credits')
        if credits is None:
            raise ValidationError("Le nombre de crédits ne peut pas être vide.")
        if credits < 1 or credits > 30:
            raise ValidationError("Les crédits doivent être compris entre 1 et 30.")
        return credits
