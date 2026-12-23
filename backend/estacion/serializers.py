from rest_framework import serializers
from .models import Capitulo, Revista, Articulo, Programa, Estado

class ArchivoURL(serializers.FileField):
    def to_representation(self, value):
        return value.url if value else None

class CapituloSerializer(serializers.ModelSerializer):
    audio = ArchivoURL(read_only=True)
    portada = ArchivoURL(read_only=True)
    class Meta:
        model = Capitulo
        fields = ("id", "titulo", "slug", "descripcion", "fecha_emision", "audio", "portada", "duracion_segundos")

class ArticuloSerializer(serializers.ModelSerializer):
    portada = ArchivoURL(read_only=True)
    class Meta:
        model = Articulo
        fields = ("id", "titulo", "slug", "etiqueta", "texto", "portada", "estilo", "revista_id")

class RevistaSerializer(serializers.ModelSerializer):
    portada = ArchivoURL(read_only=True)
    articulos = serializers.SerializerMethodField()
    class Meta:
        model = Revista
        fields = ("id", "titulo", "slug", "mes", "anio", "descripcion", "portada", "articulos")
    def get_articulos(self, obj):
        items = obj.public_articles
        return ArticuloSerializer(items, many=True).data

class ProgramaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Programa
        fields = ("id", "titulo", "slug", "dia", "inicio", "fin", "descripcion")
