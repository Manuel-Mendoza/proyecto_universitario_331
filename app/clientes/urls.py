from django.urls import path

from . import views


urlpatterns = [
    path('', views.cliente_list, name='cliente-list'),
    path('nuevo/', views.cliente_new, name='cliente-new'),
    path('registro-rapido/', views.cliente_quick_create, name='cliente-quick-create'),
    path('<int:cedula>/', views.cliente_detail, name='cliente-detail'),
    path('<int:cedula>/editar/', views.cliente_edit, name='cliente-edit'),
    path('<int:cedula>/eliminar/', views.cliente_delete, name='cliente-delete'),
]
