from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path
from django.contrib.auth import views as auth_views # Import nécessaire pour le logout
from base import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('ticket/<int:pk>/', views.detail_ticket, name='detail_ticket'),
    path('creer-ticket/', views.creer_ticket, name='creer_ticket'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('dashboard/export/', views.export_tickets_csv, name='export_tickets_csv'),
    path('inscription/', views.inscription, name='inscription'),
    path('login/', views.connexion, name='login'), 
    
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
