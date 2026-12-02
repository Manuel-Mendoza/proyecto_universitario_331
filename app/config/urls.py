"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf import settings
from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path
from django.views.generic import TemplateView

from . import views


def health_check(request):
    return JsonResponse({'status': 'ok', 'service': 'backend'})

urlpatterns = [
    path('', TemplateView.as_view(template_name='dashboard/home.html'), name='home'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('animales/', views.animal_list, name='animal-list'),
    path('animales/<int:animal_id>/', views.animal_detail, name='animal-detail'),
    path('animales/registrar/', TemplateView.as_view(template_name='animals/register.html'), name='animal-register'),
    path('consultas/', views.consulta_list, name='consulta-list'),
    path('consultas/nueva/', views.consulta_new, name='consulta-new'),
    path('consultas/dosis/', views.consulta_dosis, name='consulta-dosis'),
    path('consultas/<int:consulta_id>/', views.consulta_detail, name='consulta-detail'),
    path('protocolos/', views.protocolo_list, name='protocolo-list'),
    path('protocolos/<int:dosis_id>/aplicar/', views.protocolo_aplicar, name='protocolo-aplicar'),
    path('ventas/', views.venta_list, name='venta-list'),
    path('ventas/nueva/', views.venta_new, name='venta-new'),
    path('ventas/<int:venta_id>/', views.venta_detail, name='venta-detail'),
    path('inventario/', views.inventario_list, name='inventario-list'),
    path('compras/', views.compra_list, name='compra-list'),
    path('compras/nueva/', views.compra_new, name='compra-new'),
    path('compras/<int:compra_id>/', views.compra_detail, name='compra-detail'),
    path('clientes/', views.cliente_list, name='cliente-list'),
    path('clientes/nuevo/', views.cliente_new, name='cliente-new'),
    path('clientes/<int:cliente_id>/', views.cliente_detail, name='cliente-detail'),
    path('personal/', views.personal_list, name='personal-list'),
    path('personal/<int:empleado_id>/', views.personal_detail, name='personal-detail'),
    path('api/health/', health_check, name='health-check'),
    path('admin/', admin.site.urls),
]

if settings.DEBUG:
    urlpatterns += [
        path('__reload__/', include('django_browser_reload.urls')),
    ]
