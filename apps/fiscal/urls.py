from django.urls import path
from . import views

app_name = "fiscal"

urlpatterns = [
    path("", views.lista_nfe, name="lista"),
    path("emitir/", views.emitir_nfe, name="emitir"),
    path("inutilizar/", views.inutilizar_view, name="inutilizar"),
    path("<int:pk>/cancelar/", views.cancelar_nfe, name="cancelar"),
]
