from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Utilisateur, Classe, Module

@admin.register(Utilisateur)
class UtilisateurAdmin(UserAdmin):
    list_display = ('username', 'get_full_name', 'email', 'role', 'is_active')
    list_filter = ('role', 'is_active')
    search_fields = ('username', 'first_name', 'last_name', 'email')
    fieldsets = UserAdmin.fieldsets + (
        ('Informations supplémentaires', {'fields': ('role', 'telephone', 'photo')}),
    )

@admin.register(Classe)
class ClasseAdmin(admin.ModelAdmin):
    list_display = ('nom', 'niveau', 'annee_scolaire', 'responsable')
    list_filter = ('niveau', 'annee_scolaire')
    filter_horizontal = ('etudiants',)

@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    list_display = ('code', 'intitule', 'classe', 'enseignant', 'volume_horaire')
    list_filter = ('classe',)
    search_fields = ('intitule', 'code')
