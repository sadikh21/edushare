from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.forms import SetPasswordForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q
from django.utils.crypto import get_random_string

from .decorators import admin_requis, responsable_requis, admin_ou_enseignant_requis
from .forms import (
    InscriptionEtudiantForm, ConnexionForm, EnseignantForm,
    ClasseForm, ModuleForm, MigrationEtudiantForm, ChangerMotDePasseForm
)
from .models import Utilisateur, Classe, Module
from resources.models import Ressource, HistoriqueAcces
from announcements.models import Annonce


# ─── Auth ─────────────────────────────────────────────────────────────────────

def connexion(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = ConnexionForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        login(request, user)
        messages.success(request, f"Bienvenue, {user.get_full_name() or user.username} !")
        return redirect('dashboard')
    return render(request, 'authentification/login.html', {'form': form})


def inscription(request):
    form = InscriptionEtudiantForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Inscription réussie ! Bienvenue sur la plateforme.")
        return redirect('dashboard')
    return render(request, 'authentification/register.html', {'form': form})


@login_required
def deconnexion(request):
    logout(request)
    messages.info(request, "Vous avez été déconnecté.")
    return redirect('connexion')


# ─── Changement de mot de passe (enseignant + tous rôles) ─────────────────────

@login_required
def changer_mot_de_passe(request):
    form = ChangerMotDePasseForm(user=request.user, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        # Maintenir la session active après changement de mot de passe
        update_session_auth_hash(request, user)
        messages.success(request, "Mot de passe modifié avec succès.")
        return redirect('dashboard')
    return render(request, 'composants/form_generique.html', {'form': form, 'titre': 'Changer mon mot de passe', 'icone': '🔐', 'annuler_url': '/dashboard/', 'btn_texte': 'Enregistrer le nouveau mot de passe', 'btn_style': 'success', 'btn_icone_bi': 'check-circle'})


# ─── Dashboard ────────────────────────────────────────────────────────────────

@login_required
def dashboard(request):
    user = request.user
    ctx = {}
    if user.est_admin:
        ctx['nb_enseignants'] = Utilisateur.objects.filter(role__in=['enseignant', 'responsable']).count()
        ctx['nb_etudiants'] = Utilisateur.objects.filter(role='etudiant').count()
        ctx['nb_classes'] = Classe.objects.count()
        ctx['nb_ressources'] = Ressource.objects.count()
        ctx['nb_modules'] = Module.objects.count()
        ctx['nb_annonces'] = Annonce.objects.filter(publiee=True).count()
        ctx['nb_telechargements'] = HistoriqueAcces.objects.filter(action='telechargement').count()
        ctx['annonces'] = Annonce.objects.filter(publiee=True).order_by('-date_publication')[:5]
    elif user.est_responsable:
        classe = getattr(user, 'classe_geree', None)
        ctx['classe'] = classe
        if classe:
            ctx['modules'] = Module.objects.filter(classe=classe)
            ctx['annonces'] = Annonce.objects.filter(publiee=True, classe=classe).order_by('-date_publication')[:5]
        else:
            ctx['modules'] = Module.objects.none()
            ctx['annonces'] = Annonce.objects.none()
    elif user.est_enseignant:
        ctx['modules'] = Module.objects.filter(enseignant=user)
        ctx['ressources'] = Ressource.objects.filter(auteur=user).order_by('-date_ajout')[:5]
        ctx['annonces'] = Annonce.objects.filter(publiee=True).order_by('-date_publication')[:5]
    else:  # étudiant
        classes = user.classes.all()
        ctx['classes'] = classes
        ctx['ressources'] = Ressource.objects.filter(
            module__classe__in=classes, visible=True
        ).select_related('auteur', 'module').order_by('-date_ajout')[:6]
        ctx['notifications'] = user.notifications.filter(lue=False).select_related('ressource').order_by('-date_envoi')[:5]
        ctx['annonces'] = Annonce.objects.filter(
            publiee=True
        ).filter(Q(classe__in=classes) | Q(classe__isnull=True)).order_by('-date_publication')[:5]
    return render(request, 'tableau_bord/index.html', ctx)


# ─── Gestion des enseignants (admin) ──────────────────────────────────────────

@login_required
@admin_requis
def liste_enseignants(request):
    q = request.GET.get('q', '').strip()
    enseignants = Utilisateur.objects.filter(role__in=['enseignant', 'responsable'])
    if q:
        enseignants = enseignants.filter(
            Q(first_name__icontains=q) |
            Q(last_name__icontains=q) |
            Q(username__icontains=q) |
            Q(email__icontains=q)
        )
    return render(request, 'enseignants/liste.html', {
        'enseignants': enseignants,
        'q': q,
    })


@login_required
@admin_requis
def ajouter_enseignant(request):
    form = EnseignantForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save(commit=False)
        password = get_random_string(12)
        user.set_password(password)
        user.save()
        messages.success(
            request,
            f"Enseignant {user.get_full_name() or user.username} ajouté. "
            f"Mot de passe temporaire : {password}"
        )
        return redirect('liste_enseignants')
    return render(request, 'composants/form_generique.html', {'form': form, 'titre': 'Ajouter un enseignant', 'icone': '👤', 'annuler_url': '/admin-panel/enseignants/', 'btn_texte': 'Enregistrer'})


@login_required
@admin_requis
def modifier_enseignant(request, pk):
    enseignant = get_object_or_404(Utilisateur, pk=pk, role__in=['enseignant', 'responsable'])
    form = EnseignantForm(request.POST or None, instance=enseignant)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Enseignant modifié avec succès.")
        return redirect('liste_enseignants')
    return render(request, 'composants/form_generique.html', {'form': form, 'titre': 'Modifier enseignant', 'icone': '✏️', 'annuler_url': '/admin-panel/enseignants/', 'btn_texte': 'Enregistrer'})


@login_required
@admin_requis
def supprimer_enseignant(request, pk):
    enseignant = get_object_or_404(Utilisateur, pk=pk, role__in=['enseignant', 'responsable'])
    # Bloquer la suppression si l'enseignant est responsable d'une classe
    if hasattr(enseignant, 'classe_geree'):
        messages.error(
            request,
            f"Impossible de supprimer {enseignant.get_full_name() or enseignant.username} : "
            f"il est responsable de la classe « {enseignant.classe_geree} ». "
            f"Retirez-le d'abord de la classe avant de le supprimer."
        )
        return redirect('liste_enseignants')
    if request.method == 'POST':
        enseignant.delete()
        messages.success(request, "Enseignant supprimé.")
        return redirect('liste_enseignants')
    return render(request, 'composants/confirm_delete.html', {'objet': enseignant, 'type': "l'enseignant", 'annuler_url': '/admin-panel/enseignants/'})

@login_required
@admin_requis
def reinitialiser_mdp_enseignant(request, pk):
    """Admin réinitialise le mot de passe d'un enseignant sans connaître l'ancien."""
    enseignant = get_object_or_404(Utilisateur, pk=pk, role__in=['enseignant', 'responsable'])
    form = SetPasswordForm(user=enseignant, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(
            request,
            f"Mot de passe de {enseignant.get_full_name() or enseignant.username} réinitialisé avec succès."
        )
        return redirect('liste_enseignants')
    return render(request, 'composants/form_generique.html', {
        'form': form,
        'titre': f"Réinitialiser le mot de passe — {enseignant.get_full_name() or enseignant.username}",
        'icone': 'key',
        'use_bi': True,
        'annuler_url': '/admin-panel/enseignants/',
        'btn_texte': 'Enregistrer le nouveau mot de passe',
        'btn_style': 'warning',
        'btn_icone_bi': 'key',
    })



# ─── Gestion des classes (admin) ──────────────────────────────────────────────

@login_required
@admin_requis
def liste_classes(request):
    classes = Classe.objects.annotate(nb_etudiants=Count('etudiants'), nb_modules=Count('modules'))
    return render(request, 'classes/liste.html', {'classes': classes})


@login_required
@admin_requis
def ajouter_classe(request):
    form = ClasseForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        classe = form.save()
        if classe.responsable:
            classe.responsable.role = 'responsable'
            classe.responsable.save()
        messages.success(request, f"Classe {classe.nom} créée avec succès.")
        return redirect('liste_classes')
    return render(request, 'composants/form_generique.html', {'form': form, 'titre': 'Ajouter une classe', 'icone': '🏫', 'annuler_url': '/admin-panel/classes/', 'btn_texte': 'Créer la classe'})


@login_required
@admin_requis
def modifier_classe(request, pk):
    classe = get_object_or_404(Classe, pk=pk)
    form = ClasseForm(request.POST or None, instance=classe)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Classe modifiée.")
        return redirect('liste_classes')
    return render(request, 'composants/form_generique.html', {'form': form, 'titre': 'Modifier la classe', 'icone': '✏️', 'annuler_url': '/admin-panel/classes/', 'btn_texte': 'Enregistrer'})


@login_required
@admin_requis
def supprimer_classe(request, pk):
    classe = get_object_or_404(Classe, pk=pk)
    if request.method == 'POST':
        classe.delete()
        messages.success(request, "Classe supprimée.")
        return redirect('liste_classes')
    return render(request, 'composants/confirm_delete.html', {'objet': classe, 'type': 'la classe', 'annuler_url': '/admin-panel/classes/'})


# ─── Migration d'étudiant (admin) ─────────────────────────────────────────────

@login_required
@admin_requis
def migrer_etudiant(request):
    form = MigrationEtudiantForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        etudiant = form.cleaned_data['etudiant']
        destination = form.cleaned_data['classe_destination']
        # Retirer de toutes les classes actuelles et inscrire dans la nouvelle
        etudiant.classes.clear()
        destination.etudiants.add(etudiant)
        messages.success(
            request,
            f"{etudiant.get_full_name() or etudiant.username} a été migré vers la classe {destination}."
        )
        return redirect('liste_classes')
    return render(request, 'composants/form_generique.html', {'form': form, 'titre': 'Migrer un étudiant', 'icone': '🔄', 'annuler_url': '/admin-panel/classes/', 'btn_texte': 'Effectuer la migration', 'btn_style': 'primary', 'btn_icone_bi': 'arrow-left-right', 'warning': "⚠️ L'étudiant sera retiré de sa classe actuelle et inscrit dans la nouvelle classe."})


# ─── Gestion des étudiants par classe (responsable) ───────────────────────────

@login_required
@responsable_requis
def gerer_etudiants_classe(request, classe_pk):
    classe = get_object_or_404(Classe, pk=classe_pk)
    if not request.user.est_admin and classe.responsable != request.user:
        messages.error(request, "Vous n'êtes pas responsable de cette classe.")
        return redirect('dashboard')
    etudiants = classe.etudiants.all()
    return render(request, 'classes/etudiants.html', {'classe': classe, 'etudiants': etudiants})


@login_required
@responsable_requis
def retirer_etudiant(request, classe_pk, etudiant_pk):
    classe = get_object_or_404(Classe, pk=classe_pk)
    if not request.user.est_admin and classe.responsable != request.user:
        messages.error(request, "Vous n'êtes pas responsable de cette classe.")
        return redirect('dashboard')
    etudiant = get_object_or_404(Utilisateur, pk=etudiant_pk)
    if request.method == 'POST':
        classe.etudiants.remove(etudiant)
        messages.success(request, f"{etudiant.get_full_name() or etudiant.username} retiré de la classe.")
    return redirect('gerer_etudiants_classe', classe_pk=classe_pk)


# ─── Modules (responsable) ────────────────────────────────────────────────────

@login_required
@responsable_requis
def liste_modules(request):
    user = request.user
    if user.est_admin:
        modules = Module.objects.select_related('classe', 'enseignant').all()
    else:
        classe = getattr(user, 'classe_geree', None)
        modules = Module.objects.filter(classe=classe).select_related('classe', 'enseignant') if classe else Module.objects.none()
    return render(request, 'modules/liste.html', {'modules': modules})


@login_required
@responsable_requis
def ajouter_module(request):
    form = ModuleForm(request.POST or None, user=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Module ajouté.")
        return redirect('liste_modules')
    return render(request, 'composants/form_generique.html', {'form': form, 'titre': 'Ajouter un module', 'icone': '📚', 'annuler_url': '/modules/', 'btn_texte': 'Créer le module'})


@login_required
@responsable_requis
def modifier_module(request, pk):
    module = get_object_or_404(Module, pk=pk)
    if not request.user.est_admin:
        classe = getattr(request.user, 'classe_geree', None)
        if not classe or module.classe != classe:
            messages.error(request, "Accès non autorisé à ce module.")
            return redirect('liste_modules')
    form = ModuleForm(request.POST or None, instance=module, user=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Module modifié.")
        return redirect('liste_modules')
    return render(request, 'composants/form_generique.html', {'form': form, 'titre': 'Modifier le module', 'icone': '✏️', 'annuler_url': '/modules/', 'btn_texte': 'Enregistrer'})


@login_required
@responsable_requis
def supprimer_module(request, pk):
    module = get_object_or_404(Module, pk=pk)
    if not request.user.est_admin:
        classe = getattr(request.user, 'classe_geree', None)
        if not classe or module.classe != classe:
            messages.error(request, "Accès non autorisé à ce module.")
            return redirect('liste_modules')
    if request.method == 'POST':
        module.delete()
        messages.success(request, "Module supprimé.")
        return redirect('liste_modules')
    return render(request, 'composants/confirm_delete.html', {'objet': module, 'type': 'le module', 'annuler_url': '/modules/'})
