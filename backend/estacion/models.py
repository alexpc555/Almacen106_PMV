from pathlib import Path
from uuid import uuid4

from django.conf import settings
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone
from django.utils.text import slugify

from .validators import validate_mp3, validate_cover, mp3_duration

class UsuarioManager(BaseUserManager):
    use_in_migrations = True
    def get_by_natural_key(self, username):
        return self.get(email=username.strip().lower())

    def _create_user(self, email, password, **fields):
        if not email:
            raise ValueError("El correo es obligatorio.")
        user = self.model(email=self.normalize_email(email).lower(), **fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **fields):
        fields.setdefault("rol", Usuario.Rol.COLABORADOR)
        return self._create_user(email, password, **fields)

    def create_superuser(self, email, password=None, **fields):
        fields["rol"] = Usuario.Rol.ADMIN
        fields.setdefault("is_active", True)
        if not fields["is_active"]:
            raise ValueError("El administrador debe estar activo.")
        return self._create_user(email, password, **fields)

class Usuario(AbstractUser):
    class Rol(models.TextChoices):
        ADMIN = "admin", "Administrador"
        COLABORADOR = "colaborador", "Colaborador"

    username = None
    email = models.EmailField("correo electrónico", unique=True)
    rol = models.CharField(max_length=15, choices=Rol.choices, default=Rol.COLABORADOR)
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []
    objects = UsuarioManager()

    def save(self, *args, **kwargs):
        self.email = self.email.strip().lower()
        self.is_staff = True
        self.is_superuser = self.rol == self.Rol.ADMIN
        if kwargs.get("update_fields") is not None:
            kwargs["update_fields"] = set(kwargs["update_fields"]) | {"email", "is_staff", "is_superuser"}
        super().save(*args, **kwargs)

    def __str__(self):
        return self.email

def audio_path(instance, filename):
    return f"capitulos/audio/{uuid4().hex}.mp3"

def cover_path(instance, filename):
    return f"portadas/{uuid4().hex}{Path(filename).suffix.lower()}"

class Estado(models.TextChoices):
    BORRADOR = "borrador", "Borrador"
    PUBLICADO = "publicado", "Publicado"

class Publicable(models.Model):
    titulo = models.CharField(max_length=180)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    estado = models.CharField(max_length=12, choices=Estado.choices, default=Estado.BORRADOR)
    creado_por = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="%(class)s_creados", editable=False)
    creado = models.DateTimeField(auto_now_add=True)
    actualizado = models.DateTimeField(auto_now=True)
    publicado = models.DateTimeField(null=True, blank=True, editable=False)

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = f"{slugify(self.titulo)[:180] or 'contenido'}-{uuid4().hex[:10]}"
        if self.estado == Estado.PUBLICADO and not self.publicado:
            self.publicado = timezone.now()
        elif self.estado == Estado.BORRADOR:
            self.publicado = None
        super().save(*args, **kwargs)

    def __str__(self):
        return self.titulo

class Capitulo(Publicable):
    descripcion = models.TextField()
    fecha_emision = models.DateField()
    audio = models.FileField(upload_to=audio_path, validators=[validate_mp3])
    portada = models.ImageField(upload_to=cover_path, validators=[validate_cover], blank=True)
    duracion_segundos = models.PositiveIntegerField(default=0, editable=False)
    class Meta:
        ordering = ["-fecha_emision", "-id"]
        verbose_name_plural = "Capítulos"

    def clean(self):
        super().clean()
        if self.audio and not self.audio._committed:
            self.duracion_segundos = mp3_duration(self.audio.file)

class Revista(Publicable):
    mes = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(12)])
    anio = models.PositiveSmallIntegerField("año", validators=[MinValueValidator(2000), MaxValueValidator(2100)])
    portada = models.ImageField(upload_to=cover_path, validators=[validate_cover], blank=True)
    descripcion = models.TextField(blank=True)
    class Meta:
        ordering = ["-anio", "-mes"]
        constraints = [models.UniqueConstraint(fields=["anio", "mes"], name="una_revista_por_mes")]

class Articulo(Publicable):
    revista = models.ForeignKey(Revista, null=True, blank=True, on_delete=models.CASCADE, related_name="articulos")
    etiqueta = models.CharField(max_length=50, default="A106 / GUÍA")
    texto = models.TextField(help_text="Texto sin HTML. Separa párrafos con una línea en blanco.")
    portada = models.ImageField(upload_to=cover_path, validators=[validate_cover], blank=True)
    estilo = models.CharField(max_length=20, default="cover-radio", choices=[
        ("cover-radio", "Radio"), ("cover-music", "Música"),
        ("cover-studio", "Cabina"), ("cover-session", "Sesión"),
    ])
    class Meta:
        ordering = ["-publicado", "-id"]
        verbose_name = "Artículo"
        verbose_name_plural = "Artículos"

class Programa(Publicable):
    class Dia(models.IntegerChoices):
        LUNES=1, "Lunes"
        MARTES=2, "Martes"
        MIERCOLES=3, "Miércoles"
        JUEVES=4, "Jueves"
        VIERNES=5, "Viernes"
        SABADO=6, "Sábado"
        DOMINGO=7, "Domingo"
    dia = models.PositiveSmallIntegerField(choices=Dia.choices)
    inicio = models.TimeField()
    fin = models.TimeField()
    descripcion = models.TextField(blank=True)
    class Meta:
        ordering = ["dia", "inicio"]
    def clean(self):
        super().clean()
        if self.inicio and self.fin and self.fin <= self.inicio:
            raise ValidationError({"fin": "La hora de fin debe ser posterior al inicio."})
