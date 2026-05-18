from django.contrib.auth.models import User
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .models import Ticket
from .views import choisir_agent_disponible


@override_settings(
    EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
    CELERY_TASK_ALWAYS_EAGER=True,
)
class TicketSupportTests(TestCase):
    def setUp(self):
        self.client_user = User.objects.create_user(
            username='client',
            email='client@example.com',
            password='testpass123',
        )
        self.agent_1 = User.objects.create_user(
            username='agent1',
            email='agent1@example.com',
            password='testpass123',
        )
        self.agent_1.profil.role = 'AGENT'
        self.agent_1.profil.save()
        self.agent_2 = User.objects.create_user(
            username='agent2',
            email='agent2@example.com',
            password='testpass123',
        )
        self.agent_2.profil.role = 'AGENT'
        self.agent_2.profil.save()

    def test_choisir_agent_disponible_prend_le_moins_charge(self):
        Ticket.objects.create(
            user=self.client_user,
            agent=self.agent_1,
            titre='Ticket existant',
            description='Description',
            categorie='Technique',
            statut='EN_COURS',
        )

        self.assertEqual(choisir_agent_disponible(), self.agent_2)

    def test_creation_ticket_attribue_un_agent(self):
        self.client.force_login(self.client_user)
        response = self.client.post(reverse('creer_ticket'), {
            'titre': 'Probleme reseau',
            'description': 'Connexion instable',
            'categorie': 'Technique',
            'priorite': 'HAUTE',
        })

        ticket = Ticket.objects.get(titre='Probleme reseau')
        self.assertEqual(response.status_code, 302)
        self.assertIsNotNone(ticket.agent)
        self.assertTrue(ticket.historique.filter(action__icontains='Attribution automatique').exists())

    def test_dashboard_filtre_par_statut_et_priorite(self):
        Ticket.objects.create(
            user=self.client_user,
            agent=self.agent_1,
            titre='Ticket urgent',
            description='A traiter',
            categorie='Technique',
            priorite='HAUTE',
            statut='OUVERT',
        )
        Ticket.objects.create(
            user=self.client_user,
            agent=self.agent_2,
            titre='Ticket fini',
            description='Archive',
            categorie='Facturation',
            priorite='BASSE',
            statut='RESOLU',
            date_resolution=timezone.now(),
        )
        self.client.force_login(self.agent_1)

        response = self.client.get(reverse('dashboard'), {'statut': 'OUVERT', 'priorite': 'HAUTE'})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Ticket urgent')
        self.assertNotContains(response, 'Ticket fini')

    def test_dashboard_affiche_temps_moyen_resolution(self):
        ticket = Ticket.objects.create(
            user=self.client_user,
            agent=self.agent_1,
            titre='Ticket resolu',
            description='OK',
            categorie='Technique',
            priorite='MOYENNE',
            statut='RESOLU',
            date_resolution=timezone.now(),
        )
        Ticket.objects.filter(pk=ticket.pk).update(
            date_creation=timezone.now() - timezone.timedelta(hours=2)
        )
        self.client.force_login(self.agent_1)

        response = self.client.get(reverse('dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertIn('temps_moyen_resolution', response.context['stats'])
