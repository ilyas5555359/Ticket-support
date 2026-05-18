from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.db.models import Q
from .models import Commentaire, ModeleReponse, Satisfaction, Ticket

class TicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ['titre', 'description', 'categorie', 'priorite', 'fichier_joint']
        
        widgets = {
            'titre': forms.TextInput(attrs={'class': 'form-control'}),
            'categorie': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'priorite': forms.Select(attrs={'class': 'form-select'}),
            'fichier_joint': forms.FileInput(attrs={'class': 'form-control'}),
        }


class DashboardFilterForm(forms.Form):
    q = forms.CharField(
        required=False,
        label='Recherche',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Titre, description, catégorie...',
        })
    )
    statut = forms.ChoiceField(
        choices=[('', 'Tous les statuts')] + Ticket.STATUT_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    priorite = forms.ChoiceField(
        choices=[('', 'Toutes les priorités')] + Ticket.PRIORITE_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    categorie = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Catégorie',
        })
    )
    agent = forms.ModelChoiceField(
        queryset=User.objects.none(),
        required=False,
        empty_label='Tous les agents',
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    def __init__(self, *args, include_agent=False, **kwargs):
        super().__init__(*args, **kwargs)
        if include_agent:
            self.fields['agent'].queryset = User.objects.filter(
                Q(profil__role__in=['AGENT', 'ADMIN']) | Q(is_staff=True)
            ).distinct()
        else:
            self.fields.pop('agent')


class GestionTicketForm(forms.ModelForm):
    modele_reponse = forms.ModelChoiceField(
        queryset=ModeleReponse.objects.all(),
        required=False,
        label='Réponse prédéfinie',
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    class Meta:
        model = Ticket
        fields = ['statut', 'agent', 'temps_resolution_estime']
        widgets = {
            'statut': forms.Select(attrs={'class': 'form-select'}),
            'agent': forms.Select(attrs={'class': 'form-select'}),
            'temps_resolution_estime': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['agent'].queryset = User.objects.filter(
            profil__role__in=['AGENT', 'ADMIN']
        ) | User.objects.filter(is_staff=True)


class CommentaireForm(forms.ModelForm):
    class Meta:
        model = Commentaire
        fields = ['contenu']
        widgets = {
            'contenu': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Ajouter un commentaire...'}),
        }


class SatisfactionForm(forms.ModelForm):
    class Meta:
        model = Satisfaction
        fields = ['note', 'commentaire']
        widgets = {
            'note': forms.Select(attrs={'class': 'form-select'}),
            'commentaire': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

class InscriptionForm(UserCreationForm):
    email = forms.EmailField(required=True)
    telephone = forms.CharField(max_length=15, required=False)

    class Meta(UserCreationForm.Meta):
        fields = UserCreationForm.Meta.fields + ('email',)

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            user.profil.telephone = self.cleaned_data.get('telephone')
            user.profil.save()
        return user
