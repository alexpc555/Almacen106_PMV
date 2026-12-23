from django.contrib import admin
from django.urls import include, path
from estacion.media import serve_media

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("estacion.urls")),
    path("media/<path:name>", serve_media, name="media-protegido"),
]
