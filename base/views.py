import csv

from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login, authenticate
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.db.models import Avg, Count, DurationField, ExpressionWrapper, F, Q
from django.utils import timezone
from .models import HistoriqueAction, Ticket
from .forms import DashboardFilterForm, CommentaireForm, GestionTicketForm, InscriptionForm, SatisfactionForm, TicketForm


def est_agent(user):
    return user.is_authenticated and (
        user.is_staff
        or user.is_superuser
        or getattr(getattr(user, 'profil', None), 'role', None) in ['AGENT', 'ADMIN']
    )


def notifier_ticket(ticket, sujet, message):
    destinataires = []
    if ticket.user.email:
        destinataires.append(ticket.user.email)
    if ticket.agent and ticket.agent.email:
        destinataires.append(ticket.agent.email)
    if destinataires:
        try:
            from .tasks import envoyer_notification_email
            envoyer_notification_email.delay(sujet, message, destinataires)
        except Exception:
            send_mail(sujet, message, None, destinataires, fail_silently=True)


def choisir_agent_disponible():
    agents = User.objects.filter(
        Q(profil__role__in=['AGENT', 'ADMIN']) | Q(is_staff=True) | Q(is_superuser=True)
    ).distinct().annotate(
        tickets_actifs=Count(
            'tickets_assignes',
            filter=Q(tickets_assignes__statut__in=['OUVERT', 'EN_COURS', 'EN_ATTENTE'])
        )
    ).order_by('tickets_actifs', 'id')
    return agents.first()


def appliquer_filtres_tickets(tickets, form):
    if not form.is_valid():
        return tickets

    query = form.cleaned_data.get('q')
    if query:
        tickets = tickets.filter(
            Q(titre__icontains=query)
            | Q(description__icontains=query)
            | Q(categorie__icontains=query)
            | Q(statut__icontains=query)
            | Q(priorite__icontains=query)
        )

    statut = form.cleaned_data.get('statut')
    if statut:
        tickets = tickets.filter(statut=statut)

    priorite = form.cleaned_data.get('priorite')
    if priorite:
        tickets = tickets.filter(priorite=priorite)

    categorie = form.cleaned_data.get('categorie')
    if categorie:
        tickets = tickets.filter(categorie__icontains=categorie)

    agent = form.cleaned_data.get('agent')
    if agent:
        tickets = tickets.filter(agent=agent)

    return tickets

def home(request):
    query = request.GET.get('q', '')
    tickets = Ticket.objects.all().order_by('-date_creation')
    if query:
        tickets = tickets.filter(
            Q(titre__icontains=query)
            | Q(description__icontains=query)
            | Q(categorie__icontains=query)
            | Q(statut__icontains=query)
        )
    return render(request, 'base/home.html', {'tickets': tickets, 'query': query})

@login_required(login_url='login')
def detail_ticket(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    if not est_agent(request.user) and ticket.user != request.user:
        messages.error(request, "Vous n'avez pas accès à ce ticket.")
        return redirect('dashboard')

    gestion_form = GestionTicketForm(instance=ticket)
    commentaire_form = CommentaireForm()
    satisfaction_form = SatisfactionForm()

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'gestion' and est_agent(request.user):
            ancien_statut = ticket.statut
            gestion_form = GestionTicketForm(request.POST, instance=ticket)
            if gestion_form.is_valid():
                ticket = gestion_form.save(commit=False)
                if ticket.statut in ['RESOLU', 'FERME'] and ancien_statut != ticket.statut:
                    ticket.date_resolution = timezone.now()
                ticket.save()
                HistoriqueAction.objects.create(
                    ticket=ticket,
                    auteur=request.user,
                    action=f"Ticket mis à jour: {ticket.get_statut_display()}"
                )
                modele = gestion_form.cleaned_data.get('modele_reponse')
                if modele:
                    ticket.commentaires.create(auteur=request.user, contenu=modele.contenu)
                notifier_ticket(
                    ticket,
                    f"Mise à jour du ticket #{ticket.id}",
                    f"Le ticket '{ticket.titre}' est maintenant: {ticket.get_statut_display()}."
                )
                messages.success(request, "Le ticket a été mis à jour.")
                return redirect('detail_ticket', pk=ticket.pk)

        elif action == 'commentaire':
            commentaire_form = CommentaireForm(request.POST)
            if commentaire_form.is_valid():
                commentaire = commentaire_form.save(commit=False)
                commentaire.ticket = ticket
                commentaire.auteur = request.user
                commentaire.save()
                HistoriqueAction.objects.create(
                    ticket=ticket,
                    auteur=request.user,
                    action="Commentaire ajouté"
                )
                notifier_ticket(
                    ticket,
                    f"Nouveau commentaire sur le ticket #{ticket.id}",
                    commentaire.contenu
                )
                messages.success(request, "Commentaire ajouté.")
                return redirect('detail_ticket', pk=ticket.pk)

        elif action == 'satisfaction' and ticket.user == request.user and ticket.statut in ['RESOLU', 'FERME']:
            satisfaction_form = SatisfactionForm(request.POST)
            if satisfaction_form.is_valid():
                satisfaction = satisfaction_form.save(commit=False)
                satisfaction.ticket = ticket
                satisfaction.save()
                HistoriqueAction.objects.create(
                    ticket=ticket,
                    auteur=request.user,
                    action=f"Satisfaction enregistrée: {satisfaction.note}/5"
                )
                messages.success(request, "Merci pour votre retour.")
                return redirect('detail_ticket', pk=ticket.pk)

        messages.error(request, "Impossible de traiter cette action.")
        return redirect('detail_ticket', pk=ticket.pk)

    return render(request, 'base/detail_ticket.html', {
        'ticket': ticket,
        'gestion_form': gestion_form,
        'commentaire_form': commentaire_form,
        'satisfaction_form': satisfaction_form,
        'peut_gerer': est_agent(request.user),
        'satisfaction': getattr(ticket, 'satisfaction', None),
        'peut_evaluer': ticket.user == request.user and ticket.statut in ['RESOLU', 'FERME'] and not hasattr(ticket, 'satisfaction'),
    })

@login_required(login_url='login')
def creer_ticket(request):
    if request.method == 'POST':
        form = TicketForm(request.POST, request.FILES)
        if form.is_valid():
            ticket = form.save(commit=False)
            ticket.user = request.user
            ticket.agent = choisir_agent_disponible()
            ticket.save()
            HistoriqueAction.objects.create(
                ticket=ticket,
                auteur=request.user,
                action="Ticket créé"
            )
            if ticket.agent:
                HistoriqueAction.objects.create(
                    ticket=ticket,
                    auteur=None,
                    action=f"Attribution automatique à {ticket.agent.username}"
                )
            notifier_ticket(
                ticket,
                f"Nouveau ticket #{ticket.id}",
                f"Un nouveau ticket a été créé: {ticket.titre}."
            )
            messages.success(request, "Le ticket a été créé avec succès.")
            return redirect('detail_ticket', pk=ticket.pk)
    else:
        form = TicketForm()
    return render(request, 'base/creer_ticket.html', {'form': form})

@login_required(login_url='login')
def dashboard(request):
    peut_gerer = est_agent(request.user)
    if peut_gerer:
        tickets = Ticket.objects.select_related('user', 'agent').all().order_by('-date_creation')
    else:
        tickets = Ticket.objects.select_related('user', 'agent').filter(user=request.user).order_by('-date_creation')

    filter_form = DashboardFilterForm(request.GET or None, include_agent=peut_gerer)
    tickets = appliquer_filtres_tickets(tickets, filter_form)
    tickets_resolus = tickets.filter(date_resolution__isnull=False).annotate(
        duree_resolution=ExpressionWrapper(
            F('date_resolution') - F('date_creation'),
            output_field=DurationField()
        )
    )
    temps_moyen = tickets_resolus.aggregate(Avg('duree_resolution'))['duree_resolution__avg']

    stats = {
        'total': tickets.count(),
        'ouverts': tickets.filter(statut='OUVERT').count(),
        'en_cours': tickets.filter(statut='EN_COURS').count(),
        'resolus': tickets.filter(statut='RESOLU').count(),
        'sla_depasse': sum(1 for ticket in tickets if ticket.sla_depasse),
        'satisfaction': tickets.filter(satisfaction__isnull=False).aggregate(Avg('satisfaction__note'))['satisfaction__note__avg'],
        'temps_moyen_resolution': temps_moyen,
    }
    return render(request, 'base/dashboard.html', {
        'tickets': tickets,
        'stats': stats,
        'filter_form': filter_form,
        'peut_gerer': peut_gerer,
    })


@login_required(login_url='login')
def export_tickets_csv(request):
    if not est_agent(request.user):
        messages.error(request, "Export réservé aux agents.")
        return redirect('dashboard')

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="rapport_tickets.csv"'
    writer = csv.writer(response)
    writer.writerow(['ID', 'Titre', 'Client', 'Agent', 'Catégorie', 'Priorité', 'Statut', 'Création', 'Résolution', 'SLA dépassé'])

    for ticket in Ticket.objects.select_related('user', 'agent').order_by('-date_creation'):
        writer.writerow([
            ticket.id,
            ticket.titre,
            ticket.user.username,
            ticket.agent.username if ticket.agent else '',
            ticket.categorie,
            ticket.get_priorite_display(),
            ticket.get_statut_display(),
            ticket.date_creation,
            ticket.date_resolution or '',
            'Oui' if ticket.sla_depasse else 'Non',
        ])
    return response

def inscription(request):
    if request.method == 'POST':
        form = InscriptionForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Bienvenue ! Votre compte a été créé.")
            return redirect('home')
    else:
        form = InscriptionForm()
    return render(request, 'base/inscription.html', {'form': form})

def connexion(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'base/login.html', {'form': form})
