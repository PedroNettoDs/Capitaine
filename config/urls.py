from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("fiscal/", include("apps.fiscal.urls")),
    path("produtos/", include("apps.produtos.urls")),
    path("integracoes/", include("apps.integracoes.urls")),
    path("", RedirectView.as_view(url="/integracoes/", permanent=False)),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
