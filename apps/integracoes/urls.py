from django.urls import path
from . import views

app_name = "integracoes"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("sincronizar/", views.sincronizar, name="sincronizar"),
    path("ml/conectar/", views.ml_connect, name="ml_connect"),
    path("ml/callback/", views.ml_callback, name="ml_callback"),
    path("shopee/conectar/", views.shopee_connect, name="shopee_connect"),
    path("shopee/callback/", views.shopee_callback, name="shopee_callback"),
    path("pedido/<int:pk>/emitir/", views.emitir_nfe_pedido, name="emitir_nfe_pedido"),
]
