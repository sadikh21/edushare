# EduShare

EduShare est une plateforme de partage de ressources pédagogiques développée avec Django. Elle permet aux étudiants et aux enseignants de consulter les cours, TD, TP et examens associés à leur classe.

## Fonctionnalités

- Espaces et droits adaptés aux étudiants, enseignants, responsables de classe et administrateurs
- Publication et téléchargement de ressources pédagogiques
- Annonces et notifications par classe
- Historique des accès aux ressources

## Technologies

- Python et Django 6
- SQLite par défaut en local
- PostgreSQL configurable avec les variables d’environnement `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST` et `DB_PORT`

## Démarrage local

Prérequis : Python 3.12 ou une version compatible avec Django 6.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

La base SQLite créée localement est ignorée par Git. Une clé de développement est utilisée si `DJANGO_SECRET_KEY` n’est pas définie ; définis une clé privée via cette variable avant tout déploiement. En production, règle également `DJANGO_DEBUG=False` et `DJANGO_ALLOWED_HOSTS` avec les noms de domaine autorisés.

Les fichiers déposés par les utilisateurs restent dans `media/` et ne sont pas inclus dans ce dépôt.