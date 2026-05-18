from django.apps import AppConfig

class BaseConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'base'  # Doit correspondre exactement au nom du dossier

    def ready(self):
        import base.signals  # On importe les signaux du dossier 'base'