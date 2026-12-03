from functools import wraps
from django.contrib import messages
from django.shortcuts import redirect


def admin_requis(f):
    @wraps(f)
    def inner(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.est_admin:
            messages.error(request, "Accès réservé aux administrateurs.")
            return redirect('dashboard')
        return f(request, *args, **kwargs)
    return inner


def enseignant_requis(f):
    @wraps(f)
    def inner(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.est_enseignant:
            messages.error(request, "Accès réservé aux enseignants.")
            return redirect('dashboard')
        return f(request, *args, **kwargs)
    return inner


def responsable_requis(f):
    @wraps(f)
    def inner(request, *args, **kwargs):
        if not request.user.is_authenticated or not (request.user.est_responsable or request.user.est_admin):
            messages.error(request, "Accès réservé aux responsables de classe.")
            return redirect('dashboard')
        return f(request, *args, **kwargs)
    return inner


def admin_ou_enseignant_requis(f):
    @wraps(f)
    def inner(request, *args, **kwargs):
        if not request.user.is_authenticated or not (request.user.est_enseignant or request.user.est_admin):
            messages.error(request, "Accès réservé aux enseignants et administrateurs.")
            return redirect('dashboard')
        return f(request, *args, **kwargs)
    return inner


def responsable_ou_admin(f):
    @wraps(f)
    def inner(request, *args, **kwargs):
        u = request.user
        if not u.is_authenticated or not (u.est_responsable or u.est_admin):
            messages.error(request, "Accès réservé aux responsables et administrateurs.")
            return redirect('dashboard')
        return f(request, *args, **kwargs)
    return inner
