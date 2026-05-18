from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('ticket/<int:pk>/', views.detail_ticket, name='detail_ticket'),
    path('creer-ticket/', views.creer_ticket, name='creer_ticket'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('inscription/', views.inscription, name='inscription'),
    path('login/', views.connexion, name='login'),
    # Cette ligne corrige l'erreur NoReverseMatch
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
]