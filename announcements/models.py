from django.db import models
from accounts.models import Utilisateur, Classe


class Annonce(models.Model):
    titre = models.CharField(max_length=255)
    contenu = models.TextField()
    auteur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE, related_name='annonces_creees')
    classe = models.ForeignKey(
        Classe, on_delete=models.CASCADE, related_name='annonces',
        null=True, blank=True, help_text="Laisser vide pour une annonce globale"
    )
    publiee = models.BooleanField(default=True)
    date_publication = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Annonce'
        ordering = ['-date_publication']
        indexes = [
            models.Index(fields=['date_publication']),
        ]

    def __str__(self):
        return self.titre
