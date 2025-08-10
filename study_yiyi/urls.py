from .views import *
from django.urls import path
from . import views
urlpatterns = [
    path('', views.home, name='home'),
    path('auto_crawl/', views.auto_crawl, name='auto_crawl'),
    path('Tableau/', views.Tableau, name='Tableau'),
    path('refresh_tableau/', views.refresh_tableau, name='refresh_tableau'),
]
