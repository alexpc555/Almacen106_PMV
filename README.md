# Almacén 106 — PMV (Angular + Django + PostgreSQL)

Primera versión funcional en desarrollo local: contenidos administrables y
página pública alimentada por la base de datos. NO es una transmisión real
ni un despliegue de producción listo para abrir al público sin revisión.

## 1. Requisitos

- Windows 10/11, CMD.
- Node.js 22.15.1, npm 10.9.2 y Angular CLI 21.2.0 (ya instalados).
- Python 3.12 o 3.13 (recomendado 3.12). Comprueba con `py -3.12 --version`.
- PostgreSQL 17 (o PostgreSQL 16). Puedes usar instalación nativa y pgAdmin 4,
  o Docker Desktop si ya lo tienes. SQLite es una opción temporal solo local.
- Internet para instalar dependencias de Python y npm.

El ZIP no trae contraseñas reales, entornos virtuales, paquetes instalados ni
una base de datos de usuarios. Se crearán en tu computadora.

## 2. Preparar la base de datos

Descomprime el ZIP y abre CMD en la carpeta Almacen106_PMV.

```cmd
cd backend
copy .env.example .env
notepad .env
```

Cambia POSTGRES_PASSWORD por una contraseña elegida por ti. No subas .env a
GitHub. Si instalaste PostgreSQL con pgAdmin, abre Query Tool conectado a la
base postgres y ejecuta (sustituye la clave por la misma que escribiste en .env):

```sql
CREATE ROLE almacen106 WITH LOGIN PASSWORD 'tu_clave_elegida';
CREATE DATABASE almacen106 OWNER almacen106;
```

Si prefieres Docker, desde **la raíz** del proyecto (no backend):

```cmd
docker compose --env-file backend/.env up -d db
docker compose --env-file backend/.env ps
```

Ambas opciones usan localhost:5432. No levantes las dos a la vez en el mismo puerto.
Si Docker indica que 5432 está ocupado, cambia POSTGRES_PORT en .env o detén
la instancia que no estés utilizando. El volumen postgres_data conserva la BD.
Nunca ejecutes docker compose down -v si quieres conservar los datos.

**Solo para una prueba rápida sin PostgreSQL:** cambia DB_ENGINE=sqlite en .env
(mantén DJANGO_DEBUG=1). Se creará db.sqlite3. No se recomienda para producción;
los datos de SQLite no se trasladan automáticamente al cambiar a PostgreSQL.
La opción principal y recomendada es PostgreSQL.

## 3. Backend (terminal 1)

Desde Almacen106_PMV/backend:

```cmd
py -3.12 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Si usas Python 3.13 cambia `py -3.12` por `py -3.13`.
El comando createsuperuser te pide correo y contraseña (no hay usuario prefijado).
Panel: http://localhost:8000/admin/
Verificación de API: http://localhost:8000/api/estado/

Para crear otro usuario entra al panel como administrador, abre Usuarios >
Añadir usuario, elige el rol Colaborador, escribe correo y contraseña.
No hay registro público. Para recuperar intentos bloqueados, si eres operador
autorizado, consulta `python manage.py axes_reset --help`.

## 4. Frontend (terminal 2)

Abre un segundo CMD en Almacen106_PMV/frontend:

```cmd
npm ci
npm start
```

Abre http://localhost:4200/ (equivalente a ng serve).
El proxy de Angular reenvía /api/ y /media/ a Django en 127.0.0.1:8000.
Mantén ambas terminales abiertas. No necesitas CORS ni configurar una URL
diferente en cada componente en desarrollo.

## 5. Primera prueba desde el panel

1. Inicia sesión con el administrador en http://localhost:8000/admin/.
2. En Capítulos > Añadir, escribe título, descripción y fecha de emisión.
3. Selecciona un archivo MP3 (hasta 150 MiB); opcionalmente una portada JPG,
   PNG o WebP (hasta 5 MiB). La duración se calcula automáticamente.
4. Elige **Publicado** y guarda. Actualiza la página pública para verlo.
5. Presiona Escuchar; prueba pausar, volumen, buscar capítulos y adelantar/retroceder.
   Al desplazarte fuera del reproductor principal aparece un reproductor compacto.
6. En Revistas crea una edición con mes y año. Solo puede existir una edición por mes.
   En Artículos, asigna la edición correspondiente. Publica tanto la edición como
   los artículos que deseas mostrar. Sin edición, un artículo aparece en ¿Sabías que?
7. En Programas, coloca día y horario. El calendario también señala los martes y
   jueves y fin de mes como fechas previstas, aún no confirmadas por el cliente.

El proyecto inicia sin publicaciones inventadas. Los datos de prueba son opcionales.
Si deseas importar los cuatro artículos originales y el audio que venía en el
prototipo, ejecuta desde backend con el entorno virtual activo:

```cmd
python manage.py seed_demo --email TU_CORREO_DE_ADMINISTRADOR --con-audio
```

Sustituye TU_CORREO_DE_ADMINISTRADOR por el correo del usuario creado.
Sin --con-audio solo importa los artículos. Usa el MP3 de demostración únicamente
en pruebas o si tienes permiso para publicarlo. No se copia al sitio público de
Angular: solo Django lo expone cuando existe un capítulo publicado.

## 6. Permisos: decisión provisional del PMV

| Acción | Visitante | Colaborador | Administrador |
|---|---|---|---|
| Consultar contenido publicado | Sí | Sí | Sí |
| Acceder al panel | No | Sí | Sí |
| Crear capítulos, revistas, artículos y programas | No | Sí (borrador) | Sí |
| Editar borradores propios | No | Sí | Sí |
| Consultar sus publicaciones propias en panel | No | Sí (lectura) | Sí |
| Editar contenido publicado, ajeno o retirarlo | No | No | Sí |
| Publicar / despublicar | No | No | Sí |
| Eliminar registros | No | No | Sí |
| Crear/desactivar usuarios | No | No | Sí |

El colaborador puede vincular un artículo a una revista publicada o a un borrador
propio. Una revista y sus artículos deben publicarse individualmente.
Los permisos se verifican en Django, no solo en la interfaz. Se presupone una
revisión editorial por los administradores; puede cambiarse al confirmar requisitos.

## 7. Estructura

```
Almacen106_PMV/
├── backend/
│   ├── config/                  # Settings, URLs, WSGI, ASGI
│   ├── estacion/
│   │   ├── models.py            # Usuario, capítulo, revista, artículo, programa
│   │   ├── admin.py             # Panel y permisos
│   │   ├── serializers.py       # Respuesta JSON
│   │   ├── views.py, urls.py    # API pública solo lectura
│   │   ├── media.py             # Archivos autorizados + rango HTTP
│   │   ├── validators.py
│   │   ├── migrations/
│   │   └── tests.py
│   ├── .env.example
│   ├── requirements.txt
│   └── manage.py
├── frontend/                   # Angular 21.2.0
│   ├── src/app/components/
│   ├── src/app/core/services/
│   │   ├── contenido.service.ts # Consultas a Django
│   │   └── audio.service.ts     # Reproducción persistente
│   ├── proxy.conf.json
│   └── package-lock.json
├── compose.yml                  # PostgreSQL local opcional en Docker
├── infrastructure/nginx.conf.example
└── docs/
```

## 8. API pública

| Método | Ruta | Función |
|---|---|---|
| GET | /api/estado/ | Estado básico |
| GET | /api/capitulos/ | Lista paginada de capítulos publicados |
| GET | /api/capitulos/{slug}/ | Detalle |
| GET | /api/capitulos/?q=texto | Búsqueda por título |
| GET | /api/revistas/ | Ediciones publicadas, artículos publicados |
| GET | /api/revistas/{slug}/ | Detalle de edición |
| GET | /api/articulos/ | Artículos publicados visibles |
| GET | /api/articulos/{slug}/ | Detalle |
| GET | /api/programacion/ | Horarios publicados |
| GET, HEAD | /media/{nombre} | Archivo autorizado, admite Range |

No se habilitan escrituras anónimas. La API utiliza JSON. El panel utiliza sesiones
de Django y protección CSRF. Los borradores (incluidos audios y portadas) no
están disponibles para visitantes mediante URL directa. Las contraseñas se guardan
con hash; django-axes limita los intentos fallidos de acceso.

## 9. Pruebas

```cmd
cd backend
.venv\Scripts\activate.bat
python manage.py check
python manage.py test
```

Con PostgreSQL, el rol local debe contar con permiso temporal para crear la BD
de prueba. Desde pgAdmin conectado como postgres:
`ALTER ROLE almacen106 CREATEDB;` y al terminar `ALTER ROLE almacen106 NOCREATEDB;`.
Con Docker, el usuario inicial es propietario/superusuario de esa instancia local;
para producción configura un rol de aplicación sin privilegios administrativos.

En frontend:
```cmd
npm run typecheck
npm run build
```

## 10. Publicación futura

Preparamos las rutas relativas para alojar Angular y la API bajo el mismo dominio.
No necesitas comprar otro dominio para el panel; puede mantenerse en /admin/
sin enlaces públicos o exponerse más adelante en un subdominio con control de acceso.

* Producción: PostgreSQL con un rol de aplicación limitado y volumen persistente;
  guarda además copias de seguridad de la BD **y** de media/.
* Genera una clave de Django con `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`.
  Define DJANGO_DEBUG=0, DJANGO_SECRET_KEY, DJANGO_ALLOWED_HOSTS,
  DJANGO_CSRF_TRUSTED_ORIGINS y contraseñas reales como secretos del servidor.
* Ejecuta migrate, collectstatic, check --deploy, y gunicorn config.wsgi:application
  --bind 127.0.0.1:8000 (Linux). No utilices runserver en producción.
* npm run build y sirve frontend/dist/almacen106/browser.
* Usa HTTPS y un proxy Nginx. Ajusta el ejemplo de infrastructure/ a los paths,
  dominio y certificados reales. Activa DJANGO_TRUST_PROXY=1 solo si Nginx
  sobrescribe los encabezados, y DJANGO_X_ACCEL_MEDIA=1 solo con la ubicación
  interna configurada. Nginx puede enviar el MP3 directamente tras la autorización
  de Django, evitando ocupar un proceso por oyente durante toda la escucha.
* Nunca publiques directamente el directorio de archivos de borradores.
* No se implementó eliminación física automática de medios huérfanos;
  planifica una limpieza controlada y copias de seguridad.
* Agrega MFA, monitoreo, pruebas de carga, restablecimiento de contraseñas,
  política de privacidad y control de derechos musicales antes del lanzamiento.

## 11. Fuera del PMV

Radio en vivo (AzuraCast/Icecast), automatización de radio, suscripción y envío de
correo, publicación automática programada, estadísticas de audiencia, chat,
descarga pública, MFA y SEO avanzado quedan pendientes de confirmar con el cliente.
El reproductor usa capítulos MP3 bajo demanda y no una señal continua en vivo.
No se ha contratado alojamiento ni modificado el repositorio de GitHub.
