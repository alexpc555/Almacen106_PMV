from django import forms
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.contrib.auth.models import Group
from django.db.models import Q
from .models import Usuario, Capitulo, Revista, Articulo, Programa, Estado

admin.site.site_header = "Almacén 106 · Estación"
admin.site.site_title = "Administración A106"
admin.site.index_title = "Administración de contenidos"
admin.site.site_url = None
admin.site.unregister(Group)

def es_admin(request):
    return request.user.is_active and request.user.is_superuser

class UsuarioAltaForm(UserCreationForm):
    class Meta:
        model = Usuario
        fields = ("email", "first_name", "last_name", "rol")
    def clean_email(self):
        return self.cleaned_data["email"].strip().lower()

class UsuarioEdicionForm(UserChangeForm):
    class Meta:
        model = Usuario
        fields = ("email", "first_name", "last_name", "rol", "is_active")
    def clean_email(self):
        return self.cleaned_data["email"].strip().lower()

@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    add_form = UsuarioAltaForm
    form = UsuarioEdicionForm
    ordering = ("email",)
    list_display = ("email", "first_name", "last_name", "rol", "is_active")
    search_fields = ("email", "first_name", "last_name")
    list_filter = ("rol", "is_active")
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Datos personales", {"fields": ("first_name", "last_name")}),
        ("Acceso", {"fields": ("rol", "is_active")}),
        ("Actividad", {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = ((None, {"classes": ("wide",), "fields": ("email", "first_name", "last_name", "rol", "password1", "password2")}),)
    readonly_fields = ("last_login", "date_joined")
    filter_horizontal = ()
    def has_module_permission(self, request): return es_admin(request)
    def has_view_permission(self, request, obj=None): return es_admin(request)
    def has_add_permission(self, request): return es_admin(request)
    def has_change_permission(self, request, obj=None): return es_admin(request)
    def has_delete_permission(self, request, obj=None):
        return es_admin(request) and (obj is None or obj.pk != request.user.pk)
    def get_readonly_fields(self, request, obj=None):
        fields = list(super().get_readonly_fields(request, obj))
        if obj and obj.pk == request.user.pk: fields += ["rol", "is_active"]
        return fields
    def get_actions(self, request):
        actions = super().get_actions(request)
        actions.pop("delete_selected", None)
        return actions

class ContenidoAdmin(admin.ModelAdmin):
    list_display = ("titulo", "estado", "creado_por", "actualizado")
    list_filter = ("estado",)
    search_fields = ("titulo",)
    readonly_fields = ("creado_por", "creado", "actualizado", "publicado", "slug")
    exclude = ()
    actions = None
    def staff(self, request):
        return request.user.is_authenticated and request.user.is_active and request.user.is_staff
    def has_module_permission(self, request): return self.staff(request)
    def has_view_permission(self, request, obj=None):
        return self.staff(request) and (es_admin(request) or obj is None or obj.creado_por_id == request.user.pk)
    def has_add_permission(self, request): return self.staff(request)
    def has_change_permission(self, request, obj=None):
        return self.staff(request) and (es_admin(request) or obj is None or (obj.creado_por_id == request.user.pk and obj.estado == Estado.BORRADOR))
    def has_delete_permission(self, request, obj=None): return es_admin(request)
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs if es_admin(request) else qs.filter(creado_por=request.user)
    def get_readonly_fields(self, request, obj=None):
        fields = list(super().get_readonly_fields(request, obj))
        if not es_admin(request): fields += ["estado"]
        return fields
    def save_model(self, request, obj, form, change):
        if not change: obj.creado_por = request.user
        if not es_admin(request): obj.estado = Estado.BORRADOR
        super().save_model(request, obj, form, change)

@admin.register(Capitulo)
class CapituloAdmin(ContenidoAdmin):
    list_display = ("titulo", "fecha_emision", "duracion_segundos", "estado", "creado_por")
    readonly_fields = ContenidoAdmin.readonly_fields + ("duracion_segundos",)
    date_hierarchy = "fecha_emision"

@admin.register(Revista)
class RevistaAdmin(ContenidoAdmin):
    list_display = ("titulo", "mes", "anio", "estado", "creado_por")
    list_filter = ("estado", "anio", "mes")

@admin.register(Articulo)
class ArticuloAdmin(ContenidoAdmin):
    list_display = ("titulo", "revista", "estado", "creado_por")
    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "revista" and not es_admin(request):
            kwargs["queryset"] = Revista.objects.filter(Q(creado_por=request.user) | Q(estado=Estado.PUBLICADO))
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

@admin.register(Programa)
class ProgramaAdmin(ContenidoAdmin):
    list_display = ("titulo", "dia", "inicio", "fin", "estado", "creado_por")
    list_filter = ("estado", "dia")
