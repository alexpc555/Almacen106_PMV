from pathlib import Path
from django.core.exceptions import ValidationError
from mutagen.mp3 import MP3
from PIL import Image, UnidentifiedImageError

def mp3_duration(file):
    try:
        file.seek(0)
        audio = MP3(file)
        length = round(audio.info.length)
        if length <= 0:
            raise ValueError("Duración inválida")
        return length
    except Exception as exc:
        raise ValidationError("Selecciona un archivo MP3 válido.") from exc
    finally:
        file.seek(0)

def validate_mp3(file):
    if Path(file.name).suffix.lower() != ".mp3" or file.size > 150 * 1024 * 1024:
        raise ValidationError("Solo MP3 de hasta 150 MiB.")
    mp3_duration(file)

def validate_cover(file):
    formats = {".jpg": "JPEG", ".jpeg": "JPEG", ".png": "PNG", ".webp": "WEBP"}
    suffix = Path(file.name).suffix.lower()
    if suffix not in formats or file.size > 5 * 1024 * 1024:
        raise ValidationError("Solo imágenes JPG, PNG o WebP de hasta 5 MiB.")
    try:
        file.seek(0)
        with Image.open(file) as im:
            if im.format != formats[suffix] or im.width * im.height > 24_000_000:
                raise ValidationError("Formato o dimensiones de imagen no válidos.")
            im.verify()
    except (OSError, UnidentifiedImageError, Image.DecompressionBombError) as exc:
        raise ValidationError("Imagen dañada o inválida.") from exc
    finally:
        file.seek(0)
