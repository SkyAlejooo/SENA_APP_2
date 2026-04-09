from django.urls import path
from . import views

app_name = 'aprendices'

urlpatterns = [
    path('', views.AprendizListView.as_view(), name='lista_aprendices'),
    path('crear/', views.AprendizCreateView.as_view(), name='crear_aprendiz'),
    path('aprendiz/<int:pk>/', views.AprendizDetailView.as_view(), name='detalle_aprendiz'),
    path('<int:pk>/editar/', views.AprendizUpdateView.as_view(), name='editar_aprendiz'),
    path('<int:pk>/eliminar/', views.AprendizDeleteView.as_view(), name='eliminar_aprendiz'),
]