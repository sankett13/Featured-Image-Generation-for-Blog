from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('generate-image/', views.generate_image, name='generate_image'),
]