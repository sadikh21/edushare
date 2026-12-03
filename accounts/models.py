from django.contrib.auth.models import AbstractUser
from django.db import models


class Utilisateur(AbstractUser):
    ROLES = [
        ('etudiant', 'Étudiant'),
        ('enseignant', 'Enseignant'),
        ('responsable', 'Responsable de classe'),
        ('admin', 'Administrateur'),
    ]
    role = models.CharField(max_length=20, choices=ROLES, default='etudiant')
    telephone = models.CharField(max_length=20, blank=True, null=True)
    photo = models.ImageField(upload_to='photos/', blank=True, null=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'

    def __str__(self):
        nom = self.get_full_name()
        if nom:
            return f"{nom} ({self.get_role_display()})"
        return f"{self.username} ({self.get_role_display()})"

    @property
    def est_etudiant(self):
        return self.role == 'etudiant'

    @property
    def est_enseignant(self):
        return self.role in ('enseignant', 'responsable')

    @property
    def est_responsable(self):
        return self.role == 'responsable'

    @property
    def est_admin(self):
        return self.role == 'admin' or self.is_superuser


class Classe(models.Model):
    NIVEAUX = [
        ('L1', 'Licence 1'), ('L2', 'Licence 2'), ('L3', 'Licence 3'),
        ('M1', 'Master 1'), ('M2', 'Master 2'),
    ]
    nom = models.CharField(max_length=100)
    niveau = models.CharField(max_length=10, choices=NIVEAUX)
    annee_scolaire = models.CharField(max_length=9)  # ex: 2024-2025
    # OneToOneField : 1 responsable = 1 seule classe
    responsable = models.OneToOneField(
        Utilisateur,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='classe_geree',
        limit_choices_to={'role': 'responsable'}
    )
    etudiants = models.ManyToManyField(
        Utilisateur, related_name='classes', blank=True,
        limit_choices_to={'role': 'etudiant'}
    )

    class Meta:
        verbose_name = 'Classe'
        ordering = ['niveau', 'nom']
        constraints = [
            models.UniqueConstraint(
                fields=['nom', 'annee_scolaire'],
                name='classe_unique_annee'
            )
        ]

    def __str__(self):
        return f"{self.nom} - {self.annee_scolaire}"


class Module(models.Model):
    intitule = models.CharField(max_length=200)
    code = models.CharField(max_length=20, unique=True)
    description = models.TextField(blank=True)
    volume_horaire = models.PositiveIntegerField(default=30)
    credits = models.PositiveIntegerField(default=3)
    classe = models.ForeignKey(Classe, on_delete=models.CASCADE, related_name='modules')
    enseignant = models.ForeignKey(
        Utilisateur, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='modules_enseignes', limit_choices_to={'role__in': ['enseignant', 'responsable']}
    )

    class Meta:
        verbose_name = 'Module'
        ordering = ['intitule']
        constraints = [
            models.UniqueConstraint(
                fields=['classe', 'intitule'],
                name='module_unique_par_classe'
            )
        ]

    def __str__(self):
        return f"{self.code} - {self.intitule}"
