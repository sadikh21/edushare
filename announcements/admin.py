from django.contrib import admin
from .models import Annonce

@admin.register(Annonce)
class AnnonceAdmin(admin.ModelAdmin):
    list_display = ('titre', 'auteur', 'classe', 'publiee', 'date_publication')
    list_filter = ('publiee', 'classe')
    search_fields = ('titre', 'contenu')
