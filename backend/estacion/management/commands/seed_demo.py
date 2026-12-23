import json
from pathlib import Path
from django.core.files import File
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from estacion.models import Usuario, Articulo, Capitulo, Estado

class Command(BaseCommand):
    help = "Carga artículos originales como publicados y, opcionalmente, el MP3 de prueba."
    def add_arguments(self, parser):
        parser.add_argument("--email", required=True, help="Correo del administrador existente")
        parser.add_argument("--con-audio", action="store_true", help="Publica el audio de prueba; úsalo solo localmente o con autorización.")
    @transaction.atomic
    def handle(self, *args, **options):
        user = Usuario.objects.filter(email=options["email"].strip().lower(), rol=Usuario.Rol.ADMIN, is_active=True).first()
        if not user: raise CommandError("Primero crea un administrador con createsuperuser.")
        data = json.loads(Path(__file__).with_name("articulos_demo.json").read_text(encoding="utf-8"))
        for item in data:
            Articulo.objects.get_or_create(titulo=item["titulo"], revista=None, defaults={**item, "creado_por": user, "estado": Estado.PUBLICADO})
        if options["con_audio"] and not Capitulo.objects.filter(titulo="Primer episodio piloto (prueba)").exists():
            audio = Path(__file__).resolve().parents[4] / "docs" / "recursos" / "new-song-rich.mp3"
            if not audio.exists(): raise CommandError("No se encuentra el audio original en docs/recursos.")
            with audio.open("rb") as f:
                episode = Capitulo(titulo="Primer episodio piloto (prueba)", descripcion="Audio original de demostración.", fecha_emision=timezone.localdate(), creado_por=user, estado=Estado.PUBLICADO)
                episode.audio = File(f, name=audio.name)
                episode.full_clean()
                episode.save()
        self.stdout.write(self.style.SUCCESS("Datos de demostración preparados."))
