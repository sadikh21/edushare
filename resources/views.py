from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import FileResponse, Http404
from django.db.models import Q
from django.core.paginator import Paginator

from .models import Ressource, HistoriqueAcces, Notification
from .forms import RessourceForm
from accounts.models import Classe, Module
from accounts.decorators import enseignant_requis, admin_ou_enseignant_requis


def get_client_ip(request):
    """Récupère l'IP réelle même derrière un proxy/Nginx."""
    x_forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded:
        return x_forwarded.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR')


@login_required
def liste_ressources(request):
    user = request.user
    q = request.GET.get('q', '')
    module_id = request.GET.get('module', '')
    type_r = request.GET.get('type', '')

    if user.est_admin:
        qs = Ressource.objects.select_related('auteur', 'module__classe')
    elif user.est_enseignant:
        qs = Ressource.objects.filter(auteur=user).select_related('module__classe')
    else:
        classes = user.classes.all()
        qs = Ressource.objects.filter(
            module__classe__in=classes, visible=True
        ).select_related('auteur', 'module__classe')

    if q:
        qs = qs.filter(Q(titre__icontains=q) | Q(description__icontains=q) | Q(module__intitule__icontains=q))
    if module_id:
        qs = qs.filter(module_id=module_id)
    if type_r:
        qs = qs.filter(type_ressource=type_r)

    # Pagination
    paginator = Paginator(qs, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    modules = (
        Module.objects.all() if user.est_admin
        else Module.objects.filter(enseignant=user) if user.est_enseignant
        else Module.objects.filter(classe__in=user.classes.all())
    )

    return render(request, 'ressources/liste.html', {
        'ressources': page_obj,
        'modules': modules,
        'q': q,
        'module_selectionne': module_id,
        'type_selectionne': type_r,
        'types': Ressource.TYPES,
        'page_obj': page_obj,
    })


@login_required
@enseignant_requis
def ajouter_ressource(request):
    form = RessourceForm(request.POST or None, request.FILES or None, user=request.user)
    if request.method == 'POST' and form.is_valid():
        ressource = form.save(commit=False)
        ressource.auteur = request.user
        ressource.save()
        # Notifier les étudiants via bulk_create (performant)
        etudiants = ressource.module.classe.etudiants.all()
        Notification.objects.bulk_create([
            Notification(
                destinataire=etudiant,
                ressource=ressource,
                message=f"Nouvelle ressource disponible : {ressource.titre} dans {ressource.module.intitule}"
            )
            for etudiant in etudiants
        ])
        messages.success(request, f"Ressource '{ressource.titre}' ajoutée. {etudiants.count()} étudiant(s) notifié(s).")
        return redirect('liste_ressources')
    return render(request, 'composants/form_generique.html', {'form': form, 'titre': 'Ajouter une ressource', 'icone': '📄', 'multipart': True, 'annuler_url': '/ressources/', 'btn_texte': 'Publier la ressource', 'btn_style': 'success', 'btn_icone_bi': 'upload'})


@login_required
@enseignant_requis
def modifier_ressource(request, pk):
    ressource = get_object_or_404(Ressource, pk=pk)
    if ressource.auteur != request.user and not request.user.est_admin:
        messages.error(request, "Vous ne pouvez modifier que vos propres ressources.")
        return redirect('liste_ressources')
    form = RessourceForm(request.POST or None, request.FILES or None, instance=ressource, user=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Ressource modifiée.")
        return redirect('liste_ressources')
    return render(request, 'composants/form_generique.html', {'form': form, 'titre': 'Modifier la ressource', 'icone': '✏️', 'multipart': True, 'annuler_url': '/ressources/', 'btn_texte': 'Enregistrer', 'fichier_actuel': ressource.fichier.name})


@login_required
@enseignant_requis
def supprimer_ressource(request, pk):
    ressource = get_object_or_404(Ressource, pk=pk)
    if ressource.auteur != request.user and not request.user.est_admin:
        messages.error(request, "Accès non autorisé.")
        return redirect('liste_ressources')
    if request.method == 'POST':
        # Suppression du fichier physique avant l'objet
        ressource.fichier.delete(save=False)
        ressource.delete()
        messages.success(request, "Ressource supprimée.")
        return redirect('liste_ressources')
    return render(request, 'composants/confirm_delete.html', {'objet': ressource, 'type': 'la ressource', 'annuler_url': '/ressources/'})


@login_required
def telecharger_ressource(request, pk):
    ressource = get_object_or_404(Ressource, pk=pk)
    user = request.user
    if not user.est_enseignant and not user.est_admin:
        classes = user.classes.all()
        if ressource.module.classe not in classes or not ressource.visible:
            raise Http404("Ressource non disponible.")
    HistoriqueAcces.objects.create(
        utilisateur=user,
        ressource=ressource,
        action='telechargement',
        adresse_ip=get_client_ip(request)
    )
    ressource.nombre_telechargements += 1
    ressource.save(update_fields=['nombre_telechargements'])
    user.notifications.filter(ressource=ressource, lue=False).update(lue=True)
    try:
        response = FileResponse(
            ressource.fichier.open('rb'),
            as_attachment=True,
            filename=ressource.fichier.name.split('/')[-1]
        )
        return response
    except Exception:
        messages.error(request, "Fichier introuvable.")
        return redirect('liste_ressources')


@login_required
@admin_ou_enseignant_requis
def historique_acces(request):
    user = request.user
    if user.est_admin:
        historiques = HistoriqueAcces.objects.select_related(
            'utilisateur', 'ressource'
        ).order_by('-date_acces')
    else:
        historiques = HistoriqueAcces.objects.filter(
            ressource__auteur=user
        ).select_related('utilisateur', 'ressource').order_by('-date_acces')

    paginator = Paginator(historiques, 50)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'ressources/historique.html', {'historiques': page_obj, 'page_obj': page_obj})


@login_required
def notifications(request):
    user = request.user
    notifs = user.notifications.select_related('ressource').order_by('-date_envoi')
    user.notifications.filter(lue=False).update(lue=True)
    paginator = Paginator(notifs, 30)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'ressources/notifications.html', {'notifications': page_obj, 'page_obj': page_obj})
