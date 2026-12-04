from django.urls import path

from . import views


urlpatterns = [
    path('', views.animal_list, name='animal-list'),
    path('registrar/', views.animal_new, name='animal-register'),
    path('<int:animal_id>/', views.animal_detail, name='animal-detail'),
]
