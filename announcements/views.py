from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q

from .models import Annonce
from .forms import AnnonceForm
from accounts.models import Classe
from accounts.decorators import responsable_ou_admin


@login_required
def liste_annonces(request):
    user = request.user
    if user.est_admin:
        annonces = Annonce.objects.select_related('auteur', 'classe').all()
    elif user.est_responsable:
        # L'enseignant responsable voit uniquement les annonces de sa classe
        classe = getattr(user, 'classe_geree', None)
        if classe:
            annonces = Annonce.objects.filter(classe=classe).select_related('auteur', 'classe')
        else:
            annonces = Annonce.objects.none()
    elif user.est_enseignant:
        # Enseignant simple : annonces globales uniquement
        annonces = Annonce.objects.filter(publiee=True, classe__isnull=True).select_related('auteur')
    else:
        # Étudiant : annonces de sa classe + annonces globales
        classes = user.classes.all()
        annonces = Annonce.objects.filter(
            publiee=True
        ).filter(
            Q(classe__in=classes) | Q(classe__isnull=True)
        ).select_related('auteur', 'classe').distinct().order_by('-date_publication')
    return render(request, 'annonces/liste.html', {'annonces': annonces})


@login_required
@responsable_ou_admin
def ajouter_annonce(request):
    form = AnnonceForm(request.POST or None, user=request.user)
    if request.method == 'POST' and form.is_valid():
        annonce = form.save(commit=False)
        annonce.auteur = request.user
        # Si responsable (non admin) : forcer la classe à sa propre classe
        if request.user.est_responsable and not request.user.est_admin:
            classe = getattr(request.user, 'classe_geree', None)
            annonce.classe = classe
        annonce.save()
        messages.success(request, "Annonce publiée avec succès.")
        return redirect('liste_annonces')
    return render(request, 'composants/form_generique.html', {'form': form, 'titre': 'Nouvelle annonce', 'icone': '📢', 'annuler_url': '/annonces/', 'btn_texte': 'Publier', 'btn_icone_bi': 'megaphone', 'btn_style': 'primary'})


@login_required
@responsable_ou_admin
def modifier_annonce(request, pk):
    annonce = get_object_or_404(Annonce, pk=pk)
    # Vérification que le responsable ne modifie que ses propres annonces de sa classe
    if not request.user.est_admin:
        classe = getattr(request.user, 'classe_geree', None)
        if annonce.auteur != request.user or annonce.classe != classe:
            messages.error(request, "Accès non autorisé.")
            return redirect('liste_annonces')
    form = AnnonceForm(request.POST or None, instance=annonce, user=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Annonce modifiée.")
        return redirect('liste_annonces')
    return render(request, 'composants/form_generique.html', {'form': form, 'titre': "Modifier l'annonce", 'icone': '✏️', 'annuler_url': '/annonces/', 'btn_texte': 'Enregistrer'})


@login_required
@responsable_ou_admin
def supprimer_annonce(request, pk):
    annonce = get_object_or_404(Annonce, pk=pk)
    if not request.user.est_admin:
        classe = getattr(request.user, 'classe_geree', None)
        if annonce.auteur != request.user or annonce.classe != classe:
            messages.error(request, "Accès non autorisé.")
            return redirect('liste_annonces')
    if request.method == 'POST':
        annonce.delete()
        messages.success(request, "Annonce supprimée.")
        return redirect('liste_annonces')
    return render(request, 'composants/confirm_delete.html', {'objet': annonce, 'type': "l'annonce", 'annuler_url': '/annonces/'})
