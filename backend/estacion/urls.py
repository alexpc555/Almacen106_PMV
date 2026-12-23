from django.urls import path
from rest_framework.routers import SimpleRouter
from .views import CapituloViewSet, RevistaViewSet, ArticuloViewSet, ProgramaViewSet, status

router = SimpleRouter()
router.register("capitulos", CapituloViewSet, basename="capitulo")
router.register("revistas", RevistaViewSet, basename="revista")
router.register("articulos", ArticuloViewSet, basename="articulo")
router.register("programacion", ProgramaViewSet, basename="programa")
urlpatterns = [path("estado/", status), *router.urls]
