from django.urls import path
from . import views

app_name = "produtos"

urlpatterns = [
    path("", views.lista_produtos, name="lista"),
    path("criar/", views.criar_produto, name="criar"),
    path("json/", views.produtos_json, name="json"),
]
