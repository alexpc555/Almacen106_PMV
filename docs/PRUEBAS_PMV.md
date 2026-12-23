# Verificación del PMV

Entorno de comprobación: Linux, Node.js 24, Angular 21.2.0, Python 3.12 y PostgreSQL 16.2. El proyecto mantiene la compatibilidad declarada con Node.js 22.15.1 de la instalación de Alejandro. No se ejecutó en Windows ni se probó la imagen Docker de PostgreSQL 17 directamente.

- Django: `manage.py check`, migraciones y 8 pruebas automatizadas correctas tanto con SQLite como con PostgreSQL. Se verificó autenticación por correo, roles, permisos efectivos de edición y publicación, acceso a borradores, API pública de solo lectura, carga de MP3 real, validación de audio y respuesta HTTP Range.
- Angular: compilación de producción y comprobación de tipos correctas.
- Navegador Chromium: conexión real Angular/proxy/Django/PostgreSQL, episodio consultado desde la BD, reproducción y pausa del MP3, reproductor compacto al desplazarse, revista desplegable, diálogo de artículos, navegación móvil, inicio de sesión administrativo y formulario de carga.

No se verificó la disponibilidad de servicios externos (Spotify, YouTube, fuentes web), el despliegue con Nginx/Gunicorn, capacidad de cien oyentes simultáneos ni la operación continua de una señal de radio. Antes de publicar se necesitan pruebas del hosting y red, revisión de seguridad y confirmación editorial del cliente. Los datos de demostración no se incluyen en una base de datos preconfigurada.
