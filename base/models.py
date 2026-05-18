from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

# --- MODÈLE PROFIL ---
# Gère les informations supplémentaires de l'utilisateur
class Profil(models.Model):
    ROLE_CHOICES = [
        ('CLIENT', 'Client'),
        ('AGENT', 'Agent de support'),
        ('ADMIN', 'Administrateur'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profil')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='CLIENT')
    telephone = models.CharField(max_length=20, blank=True, null=True)

    def __str__(self):
        return f"Profil de {self.user.username}"


# --- MODÈLE TICKET ---
# Gère les demandes de support
class Ticket(models.Model):
    STATUT_CHOICES = [
        ('OUVERT', 'Ouvert'),
        ('EN_COURS', 'En Cours'),
        ('EN_ATTENTE', 'En attente'),
        ('RESOLU', 'Résolu'),
        ('FERME', 'Fermé'),
    ]
    
    PRIORITE_CHOICES = [
        ('BASSE', 'Basse'),
        ('MOYENNE', 'Moyenne'),
        ('HAUTE', 'Haute'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tickets')
    agent = models.ForeignKey(User, on_delete=models.SET_NULL, blank=True, null=True, related_name='tickets_assignes')
    titre = models.CharField(max_length=200)
    description = models.TextField()
    categorie = models.CharField(max_length=100)
    fichier_joint = models.FileField(upload_to='pieces_jointes/', blank=True, null=True)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='OUVERT')
    priorite = models.CharField(max_length=20, choices=PRIORITE_CHOICES, default='MOYENNE')
    temps_resolution_estime = models.PositiveIntegerField(default=24, help_text='Temps estimé en heures')
    date_resolution = models.DateTimeField(blank=True, null=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_mise_a_jour = models.DateTimeField(auto_now=True)

    @property
    def sla_depasse(self):
        limite = self.date_creation + timezone.timedelta(hours=self.temps_resolution_estime)
        return self.statut not in ['RESOLU', 'FERME'] and timezone.now() > limite

    @property
    def temps_resolution_reel(self):
        if not self.date_resolution:
            return None
        return self.date_resolution - self.date_creation

    def __str__(self):
        return f"Ticket #{self.id} : {self.titre}"


# --- MODÈLE COMMENTAIRE ---
# Gère les échanges entre l'admin et l'utilisateur sur un ticket
class Commentaire(models.Model):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name='commentaires')
    auteur = models.ForeignKey(User, on_delete=models.CASCADE)
    contenu = models.TextField()
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_creation'] # Les plus récents s'affichent en premier

    def __str__(self):
        return f"Commentaire de {self.auteur.username} sur Ticket #{self.ticket.id}"


class HistoriqueAction(models.Model):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name='historique')
    auteur = models.ForeignKey(User, on_delete=models.SET_NULL, blank=True, null=True)
    action = models.CharField(max_length=255)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_creation']

    def __str__(self):
        return f"{self.action} - Ticket #{self.ticket.id}"


class ModeleReponse(models.Model):
    titre = models.CharField(max_length=100)
    contenu = models.TextField()

    def __str__(self):
        return self.titre


class Satisfaction(models.Model):
    ticket = models.OneToOneField(Ticket, on_delete=models.CASCADE, related_name='satisfaction')
    note = models.PositiveSmallIntegerField(choices=[(i, f'{i}/5') for i in range(1, 6)])
    commentaire = models.TextField(blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Satisfaction {self.note}/5 - Ticket #{self.ticket.id}"
