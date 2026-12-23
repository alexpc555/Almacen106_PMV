from django.db.models import Q, Prefetch
from rest_framework import viewsets
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Capitulo, Revista, Articulo, Programa, Estado
from .serializers import CapituloSerializer, RevistaSerializer, ArticuloSerializer, ProgramaSerializer

class PublicViewSet(viewsets.ReadOnlyModelViewSet):
    lookup_field = "slug"

class CapituloViewSet(PublicViewSet):
    serializer_class = CapituloSerializer
    def get_queryset(self):
        qs = Capitulo.objects.filter(estado=Estado.PUBLICADO)
        q = self.request.query_params.get("q", "").strip()[:100]
        return qs.filter(titulo__icontains=q) if q else qs

class RevistaViewSet(PublicViewSet):
    serializer_class = RevistaSerializer
    def get_queryset(self):
        return Revista.objects.filter(estado=Estado.PUBLICADO).prefetch_related(
            Prefetch("articulos", queryset=Articulo.objects.filter(estado=Estado.PUBLICADO), to_attr="public_articles"))

class ArticuloViewSet(PublicViewSet):
    serializer_class = ArticuloSerializer
    def get_queryset(self):
        return Articulo.objects.filter(estado=Estado.PUBLICADO).filter(Q(revista__isnull=True) | Q(revista__estado=Estado.PUBLICADO))

class ProgramaViewSet(PublicViewSet):
    serializer_class = ProgramaSerializer
    pagination_class = None
    queryset = Programa.objects.filter(estado=Estado.PUBLICADO)

@api_view(["GET"])
def status(request):
    return Response({"servicio": "Almacén 106", "estado": "ok", "version": "1"})
