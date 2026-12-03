from django.contrib import admin
from .models import Ressource, HistoriqueAcces, Notification

@admin.register(Ressource)
class RessourceAdmin(admin.ModelAdmin):
    list_display = ('titre', 'type_ressource', 'module', 'auteur', 'date_ajout', 'nombre_telechargements', 'visible')
    list_filter = ('type_ressource', 'visible', 'module__classe')
    search_fields = ('titre', 'description')
    readonly_fields = ('nombre_telechargements', 'date_ajout', 'date_modification')

@admin.register(HistoriqueAcces)
class HistoriqueAdmin(admin.ModelAdmin):
    list_display = ('utilisateur', 'ressource', 'action', 'date_acces')
    list_filter = ('action',)
    readonly_fields = ('date_acces',)

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('destinataire', 'ressource', 'lue', 'date_envoi')
    list_filter = ('lue',)
