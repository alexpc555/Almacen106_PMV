"""Entrega local de archivos por rangos; nunca expone directamente el directorio media."""
import mimetypes
from django.conf import settings
import re
from django.db.models import Q
from django.http import FileResponse, Http404, HttpResponse, StreamingHttpResponse
from django.views.decorators.http import require_http_methods
from .models import Capitulo, Articulo, Revista, Estado

def visible(obj):
    return obj.estado == Estado.PUBLICADO and (
        not isinstance(obj, Articulo) or not obj.revista_id or obj.revista.estado == Estado.PUBLICADO
    )

def permitted(user, obj):
    return visible(obj) or (user.is_authenticated and user.is_active and user.is_staff and (user.is_superuser or obj.creado_por_id == user.pk))

def lookup(name, user):
    for model, fields in ((Capitulo, ("audio", "portada")), (Revista, ("portada",)), (Articulo, ("portada",))):
        condition = Q()
        for field in fields:
            condition |= Q(**{field: name})
        for obj in model.objects.filter(condition):
            if permitted(user, obj):
                for field in fields:
                    value = getattr(obj, field)
                    if value and value.name == name:
                        return value
    raise Http404

def chunks(file, start, count):
    try:
        file.seek(start)
        while count:
            block = file.read(min(count, 64 * 1024))
            if not block: break
            count -= len(block)
            yield block
    finally:
        file.close()

@require_http_methods(["GET", "HEAD"])
def serve_media(request, name):
    value = lookup(name, request.user)
    try:
        size = value.size
    except OSError as exc:
        raise Http404 from exc
    content_type = mimetypes.guess_type(value.name)[0] or "application/octet-stream"
    if settings.X_ACCEL_MEDIA:
        # El nombre se obtuvo de un FileField validado, no del parámetro sin comprobar.
        return HttpResponse(headers={"X-Accel-Redirect": "/_protected_media/" + value.name, "Cache-Control": "private, no-store"}, content_type=content_type)
    raw = request.headers.get("Range")
    start, end = 0, size - 1
    if raw:
        match = re.fullmatch(r"bytes=(\d*)-(\d*)", raw)
        try:
            if not match or not size or not any(match.groups()):
                raise ValueError()
            first, last = match.groups()
            if first:
                start = int(first)
                end = min(int(last), end) if last else end
            else:
                start = max(0, size - int(last))
            if start < 0 or start >= size or end < start: raise ValueError()
        except (ValueError, OverflowError):
            return HttpResponse(status=416, headers={"Content-Range": f"bytes */{size}", "Accept-Ranges": "bytes"})
    length = end - start + 1
    if request.method == "HEAD":
        response = HttpResponse(status=206 if raw else 200, content_type=content_type)
    else:
        try:
            file = value.open("rb")
        except OSError as exc:
            raise Http404 from exc
        if raw:
            response = StreamingHttpResponse(chunks(file, start, length), status=206, content_type=content_type)
        else:
            response = FileResponse(file, content_type=content_type)
    response["Content-Length"] = str(length)
    response["Accept-Ranges"] = "bytes"
    response["Cache-Control"] = "private, no-store"
    if raw: response["Content-Range"] = f"bytes {start}-{end}/{size}"
    return response
