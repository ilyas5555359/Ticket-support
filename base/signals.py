from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import Profil

@receiver(post_save, sender=User, dispatch_uid='base.creer_profil_utilisateur')
def creer_profil_utilisateur(sender, instance, created, **kwargs):
    """
    Creates a Profil object automatically when a new User is created.
    """
    if created:
        profil, _ = Profil.objects.get_or_create(user=instance)
        if instance.is_staff or instance.is_superuser:
            profil.role = 'ADMIN'
            profil.save(update_fields=['role'])

@receiver(post_save, sender=User, dispatch_uid='base.sauvegarder_profil_utilisateur')
def sauvegarder_profil_utilisateur(sender, instance, **kwargs):
    """
    Saves the Profil object whenever the User object is updated.
    The hasattr check prevents the 'RelatedObjectDoesNotExist' error.
    """
    if hasattr(instance, 'profil'):
        instance.profil.save()
    else:
        Profil.objects.get_or_create(user=instance)
