from django.db import models
from accounts.models import Utilisateur, Module
from django.utils.text import slugify
import os


def ressource_upload_path(instance, filename):
    classe = slugify(instance.module.classe.nom)
    module = slugify(instance.module.code)
    return f"ressources/{classe}/{module}/{filename}"


class Ressource(models.Model):
    TYPES = [
        ('cours', 'Cours'), ('td', 'TD'), ('tp', 'TP'),
        ('examen', 'Examen'), ('correction', 'Correction'), ('autre', 'Autre'),
    ]
    titre = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    type_ressource = models.CharField(max_length=20, choices=TYPES, default='cours')
    fichier = models.FileField(upload_to=ressource_upload_path)
    auteur = models.ForeignKey(
        Utilisateur, on_delete=models.CASCADE, related_name='ressources_creees'
    )
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='ressources')
    date_ajout = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    nombre_telechargements = models.PositiveIntegerField(default=0)
    visible = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Ressource'
        ordering = ['-date_ajout']

    def __str__(self):
        return self.titre

    @property
    def extension(self):
        _, ext = os.path.splitext(self.fichier.name)
        return ext.lower().lstrip('.')

    @property
    def taille_lisible(self):
        try:
            taille = self.fichier.size
            for unite in ['o', 'Ko', 'Mo', 'Go']:
                if taille < 1024:
                    return f"{taille:.1f} {unite}"
                taille /= 1024
        except Exception:
            return "N/A"


class HistoriqueAcces(models.Model):
    ACTIONS = [
        ('consultation', 'Consultation'),
        ('telechargement', 'Téléchargement'),
    ]
    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE, related_name='historiques')
    ressource = models.ForeignKey(Ressource, on_delete=models.CASCADE, related_name='historiques')
    action = models.CharField(max_length=20, choices=ACTIONS)
    date_acces = models.DateTimeField(auto_now_add=True)
    adresse_ip = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        verbose_name = "Historique d'accès"
        ordering = ['-date_acces']
        indexes = [
            models.Index(fields=['utilisateur']),
            models.Index(fields=['ressource']),
            models.Index(fields=['date_acces']),
        ]

    def __str__(self):
        return f"{self.utilisateur} - {self.action} - {self.ressource}"


class Notification(models.Model):
    destinataire = models.ForeignKey(
        Utilisateur, on_delete=models.CASCADE, related_name='notifications'
    )
    # SET_NULL pour conserver la notification si la ressource est supprimée
    ressource = models.ForeignKey(
        Ressource, on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='notifications'
    )
    message = models.TextField()
    lue = models.BooleanField(default=False)
    date_envoi = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Notification'
        ordering = ['-date_envoi']

    def __str__(self):
        return f"Notif → {self.destinataire}: {self.message[:50]}"
