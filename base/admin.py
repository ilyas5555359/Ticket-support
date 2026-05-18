from django.contrib import admin
from .models import Commentaire, HistoriqueAction, ModeleReponse, Profil, Satisfaction, Ticket

admin.site.register(Ticket)
admin.site.register(Commentaire)
admin.site.register(Profil)
admin.site.register(HistoriqueAction)
admin.site.register(ModeleReponse)
admin.site.register(Satisfaction)
