from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from accounts import views as acc_views
from resources import views as res_views
from announcements import views as ann_views

urlpatterns = [
    path('admin/', admin.site.urls),

    # Auth
    path('accounts/login/', acc_views.connexion, name='connexion'),
    path('accounts/logout/', acc_views.deconnexion, name='deconnexion'),
    path('accounts/register/', acc_views.inscription, name='inscription'),
    path('accounts/changer-mot-de-passe/', acc_views.changer_mot_de_passe, name='changer_mot_de_passe'),

    # Dashboard
    path('dashboard/', acc_views.dashboard, name='dashboard'),
    path('', acc_views.dashboard, name='home'),

    # Enseignants (admin)
    path('admin-panel/enseignants/', acc_views.liste_enseignants, name='liste_enseignants'),
    path('admin-panel/enseignants/ajouter/', acc_views.ajouter_enseignant, name='ajouter_enseignant'),
    path('admin-panel/enseignants/<int:pk>/modifier/', acc_views.modifier_enseignant, name='modifier_enseignant'),
    path('admin-panel/enseignants/<int:pk>/supprimer/', acc_views.supprimer_enseignant, name='supprimer_enseignant'),
    path('admin-panel/enseignants/<int:pk>/reinitialiser-mdp/', acc_views.reinitialiser_mdp_enseignant, name='reinitialiser_mdp_enseignant'),

    # Classes (admin)
    path('admin-panel/classes/', acc_views.liste_classes, name='liste_classes'),
    path('admin-panel/classes/ajouter/', acc_views.ajouter_classe, name='ajouter_classe'),
    path('admin-panel/classes/<int:pk>/modifier/', acc_views.modifier_classe, name='modifier_classe'),
    path('admin-panel/classes/<int:pk>/supprimer/', acc_views.supprimer_classe, name='supprimer_classe'),
    path('admin-panel/classes/<int:classe_pk>/etudiants/', acc_views.gerer_etudiants_classe, name='gerer_etudiants_classe'),
    path('admin-panel/classes/<int:classe_pk>/etudiants/<int:etudiant_pk>/retirer/', acc_views.retirer_etudiant, name='retirer_etudiant'),

    # Migration étudiant (admin)
    path('admin-panel/migrer-etudiant/', acc_views.migrer_etudiant, name='migrer_etudiant'),

    # Modules (responsable)
    path('modules/', acc_views.liste_modules, name='liste_modules'),
    path('modules/ajouter/', acc_views.ajouter_module, name='ajouter_module'),
    path('modules/<int:pk>/modifier/', acc_views.modifier_module, name='modifier_module'),
    path('modules/<int:pk>/supprimer/', acc_views.supprimer_module, name='supprimer_module'),

    # Ressources
    path('ressources/', res_views.liste_ressources, name='liste_ressources'),
    path('ressources/ajouter/', res_views.ajouter_ressource, name='ajouter_ressource'),
    path('ressources/<int:pk>/modifier/', res_views.modifier_ressource, name='modifier_ressource'),
    path('ressources/<int:pk>/supprimer/', res_views.supprimer_ressource, name='supprimer_ressource'),
    path('ressources/<int:pk>/telecharger/', res_views.telecharger_ressource, name='telecharger_ressource'),
    path('ressources/historique/', res_views.historique_acces, name='historique_acces'),
    path('notifications/', res_views.notifications, name='notifications'),

    # Annonces
    path('annonces/', ann_views.liste_annonces, name='liste_annonces'),
    path('annonces/ajouter/', ann_views.ajouter_annonce, name='ajouter_annonce'),
    path('annonces/<int:pk>/modifier/', ann_views.modifier_annonce, name='modifier_annonce'),
    path('annonces/<int:pk>/supprimer/', ann_views.supprimer_annonce, name='supprimer_annonce'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
