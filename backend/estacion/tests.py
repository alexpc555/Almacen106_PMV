from pathlib import Path
from tempfile import TemporaryDirectory
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from .models import Usuario, Capitulo, Revista, Articulo, Programa, Estado

class PMVTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = Usuario.objects.create_superuser("admin@example.test", "Test-only-secret-001")
        cls.editor = Usuario.objects.create_user("editor@example.test", "Test-only-secret-002")
        cls.other = Usuario.objects.create_user("otro@example.test", "Test-only-secret-003")
        cls.public = Articulo.objects.create(titulo="Público", texto="Visible", estado=Estado.PUBLICADO, creado_por=cls.admin)
        cls.draft = Articulo.objects.create(titulo="Borrador", texto="Privado", creado_por=cls.editor)
        cls.otherdraft = Articulo.objects.create(titulo="Otro borrador", texto="Privado", creado_por=cls.other)
        cls.magazine = Revista.objects.create(titulo="Revista privada", mes=12, anio=2026, creado_por=cls.admin)
        cls.hidden = Articulo.objects.create(titulo="Artículo revista privada", texto="No mostrar", revista=cls.magazine, estado=Estado.PUBLICADO, creado_por=cls.admin)

    def login_as(self,user):
        self.client.force_login(user,backend="django.contrib.auth.backends.ModelBackend")

    def test_public_api_is_readonly_and_excludes_drafts(self):
        response = self.client.get("/api/articulos/")
        self.assertEqual(response.status_code,200)
        self.assertEqual([x["titulo"] for x in response.json()["results"]],["Público"])
        self.assertEqual(self.client.get(f"/api/articulos/{self.draft.slug}/").status_code,404)
        self.assertEqual(self.client.get("/api/revistas/").json()["count"],0)
        self.assertEqual(self.client.post("/api/articulos/", {"titulo":"ataque"}).status_code,405)
        self.assertEqual(self.client.get("/api/programacion/").json(),[])

    def test_revista_published_content(self):
        self.magazine.estado=Estado.PUBLICADO
        self.magazine.save()
        Articulo.objects.create(titulo="Borrador revista",texto="privado",revista=self.magazine,creado_por=self.editor)
        response=self.client.get("/api/revistas/")
        self.assertEqual(response.status_code,200)
        self.assertEqual(len(response.json()["results"][0]["articulos"]),1)

    def test_anonymous_admin_redirects(self):
        response=self.client.get("/admin/")
        self.assertEqual(response.status_code,302)
        self.assertIn("/admin/login/",response.url)

    def test_role_flags_and_password_hash(self):
        self.assertTrue(self.admin.is_superuser)
        self.assertTrue(self.editor.is_staff)
        self.assertFalse(self.editor.is_superuser)
        self.assertNotEqual(self.editor.password,"Test-only-secret-002")
        self.assertTrue(self.editor.check_password("Test-only-secret-002"))

    def test_collaborator_access(self):
        self.login_as(self.editor)
        response=self.client.get("/admin/estacion/articulo/")
        self.assertContains(response,"Borrador")
        self.assertNotContains(response,"Otro borrador")
        self.assertNotContains(response,"Artículo revista privada")
        self.assertEqual(self.client.get("/admin/estacion/usuario/").status_code,403)
        # IDs ajenos no están en el queryset del colaborador; Django redirige y no muestra.
        response=self.client.get(reverse("admin:estacion_articulo_change",args=[self.otherdraft.pk]))
        self.assertEqual(response.status_code,302)
        response=self.client.post(reverse("admin:estacion_articulo_delete",args=[self.draft.pk]),{"post":"yes"})
        self.assertEqual(response.status_code,403)
        # Intentar alterar el estado mediante POST artesanal tampoco publica.
        response=self.client.post(reverse("admin:estacion_articulo_change",args=[self.draft.pk]),{
            "titulo":"Mi borrador actualizado","texto":"texto","etiqueta":"A106 / GUÍA","estilo":"cover-radio","revista":"","estado":Estado.PUBLICADO,"_save":"Guardar",
        })
        self.assertEqual(response.status_code,302)
        self.draft.refresh_from_db()
        self.assertEqual(self.draft.estado,Estado.BORRADOR)
        self.assertEqual(self.draft.titulo,"Mi borrador actualizado")
        self.assertEqual(self.draft.creado_por,self.editor)
        # Un colaborador no modifica su propio contenido después de publicado.
        self.draft.estado=Estado.PUBLICADO;self.draft.save()
        self.assertEqual(self.client.post(reverse("admin:estacion_articulo_change",args=[self.draft.pk]),{"titulo":"No autorizado"}).status_code,403)

    def test_admin_can_create_collaborator_and_publish(self):
        self.login_as(self.admin)
        response=self.client.post(reverse("admin:estacion_usuario_add"),{
            "email":"nuevo@example.test","first_name":"Nuevo","last_name":"Editor","rol":"colaborador",
            "password1":"Pass-nuevo-test-287!", "password2":"Pass-nuevo-test-287!","_save":"Guardar",
        })
        self.assertEqual(response.status_code,302,response.context and response.context.get("adminform"))
        user=Usuario.objects.get(email="nuevo@example.test")
        self.assertTrue(user.is_staff);self.assertFalse(user.is_superuser)
        response=self.client.post(reverse("admin:estacion_articulo_change",args=[self.draft.pk]),{
            "titulo":self.draft.titulo,"texto":self.draft.texto,"etiqueta":"A106 / GUÍA","estilo":"cover-radio","revista":"","estado":Estado.PUBLICADO,"_save":"Guardar",
        })
        self.assertEqual(response.status_code,302)
        self.draft.refresh_from_db()
        self.assertEqual(self.draft.estado,Estado.PUBLICADO)
        self.assertEqual(self.client.get(f"/api/articulos/{self.draft.slug}/").status_code,200)

    def test_audio_upload_and_private_media_ranges(self):
        source=Path(__file__).resolve().parents[2]/"docs"/"recursos"/"new-song-rich.mp3"
        with TemporaryDirectory() as folder, override_settings(MEDIA_ROOT=folder):
            self.login_as(self.editor)
            with source.open("rb") as mp3:
                response=self.client.post(reverse("admin:estacion_capitulo_add"),{
                    "titulo":"Audio de prueba","descripcion":"Test","fecha_emision":"2026-12-19",
                    "audio":SimpleUploadedFile("prueba.mp3",mp3.read(),content_type="audio/mpeg"),"_save":"Guardar",
                })
            self.assertEqual(response.status_code,302)
            episode=Capitulo.objects.get(titulo="Audio de prueba")
            self.assertGreater(episode.duracion_segundos,0)
            self.assertEqual(episode.estado,Estado.BORRADOR)
            url=episode.audio.url
            self.client.logout()
            self.assertEqual(self.client.get(url).status_code,404)
            self.login_as(self.other)
            self.assertEqual(self.client.get(url).status_code,404)
            self.login_as(self.admin)
            self.assertEqual(self.client.head(url).status_code,200)
            episode.estado=Estado.PUBLICADO;episode.save()
            self.client.logout()
            result=self.client.get("/api/capitulos/").json()["results"][0]
            self.assertEqual(result["audio"],url)
            part=self.client.get(url,HTTP_RANGE="bytes=0-63")
            self.assertEqual(part.status_code,206)
            self.assertEqual(b"".join(part.streaming_content),source.read_bytes()[:64])
            self.assertEqual(self.client.get(url,HTTP_RANGE="bytes=999999999-").status_code,416)
            episode.estado=Estado.BORRADOR;episode.save()
            self.assertEqual(self.client.get(url).status_code,404)
            self.login_as(self.editor)
            bad=self.client.post(reverse("admin:estacion_capitulo_add"),{
                "titulo":"Archivo falso","descripcion":"Test","fecha_emision":"2026-12-19",
                "audio":SimpleUploadedFile("falso.mp3",b"no es un mp3",content_type="audio/mpeg"),"_save":"Guardar",
            })
            self.assertEqual(bad.status_code,200)
            self.assertFalse(Capitulo.objects.filter(titulo="Archivo falso").exists())

    def test_login_by_email(self):
        response=self.client.post("/admin/login/?next=/admin/",{
            "username":"editor@example.test","password":"Test-only-secret-002","next":"/admin/",
        })
        self.assertEqual(response.status_code,302)
        self.assertEqual(self.client.get("/admin/").status_code,200)
