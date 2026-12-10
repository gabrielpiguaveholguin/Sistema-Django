from django.contrib import admin
from django.urls import path
from paginasusuario import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.v_paginainicio, name='paginainicial'),
    path('registro/', views.v_paginaregistro, name='paginaregistrar'),
    path('sesion/', views.v_paginasesion, name='paginasesion'),
    path('cerrar-sesion/', views.v_cerrarsesion, name='cerrarsesion'),
    path('tareas/', views.v_paginatareas, name='paginatareas'),
    path('tareas/completadas/', views.v_tareascompletadas, name='tareascompletadas'),
    path('tareas/crear/', views.v_creartarea, name='creartarea'),
    path('tareas/<int:tarea_id>/', views.v_detalletarea, name='detalletarea'),
    path('tareas/<int:tarea_id>/completar/', views.v_completartarea, name='completartarea'),
    path('tareas/<int:tarea_id>/eliminar/', views.v_eliminartarea, name='eliminartarea'),
]
