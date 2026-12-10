from django.urls import path
from . import views
from django.conf import settings
from django.contrib.staticfiles.urls import static

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('suscriptores', views.suscriptores, name='suscriptores'),
    path('suscriptores/crear', views.crear, name='crear'),
    path('suscriptores/editar/<int:id>', views.editar, name='editar'),
    path('suscriptores/eliminar/<int:id>', views.eliminar, name='eliminar'),
    path('registro', views.registro, name='registro'),
    path('contratar', views.contratar, name='contratar'),
    path('mis-compras', views.mis_compras, name='mis_compras'),  
    path('api/suscripciones/', views.suscripcion_list),
    path('api/suscripciones/<int:pk>', views.suscripcion_detail),
    ] + static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT) 