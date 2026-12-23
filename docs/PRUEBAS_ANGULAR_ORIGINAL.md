# Validación de la migración

Versión verificada: Angular y CLI 21.2.0. Entorno de comprobación: Linux,
Node.js 24.24.0 y npm 11.21.3. La versión de Node.js 22.15.1 del usuario
está incluida en el rango oficial de compatibilidad de Angular 21.
No se ejecutó una prueba en Windows; se incluye el lockfile multiplataforma.

| Comprobación | Resultado |
|---|---|
| npm install | Correcto |
| npm run typecheck | Correcto |
| npm run build (producción) | Correcto |
| ng serve (desarrollo) | Correcto |
| Carga de todas las secciones en Chromium | Correcto |
| Reproducción MP3 y pausa | Correcto |
| Cambio de volumen | Correcto |
| Continuidad al navegar mediante anclas y abrir artículos | Correcto |
| Cuatro artículos, cierre por Escape y botón | Correcto |
| Menú móvil (390 px), apertura/cierre | Correcto |
| Sin desplazamiento horizontal de toda la página en móvil | Correcto |
| URL del iframe Spotify y enlace YouTube | Correcto |
| Reproducción externa Spotify y YouTube | No verificada (requiere plataformas externas) |
| Archivos DOCX y MP3 originales, comparación byte a byte | Idénticos |

Las pruebas de interfaz se realizaron en Chromium con las solicitudes externas
bloqueadas para aislar el código local. El diseño se revisó en tamaños de escritorio
y teléfono, usando fuentes de respaldo cuando las fuentes remotas no estaban
disponibles. Probar Spotify, YouTube, fuentes externas y la reproducción en los
navegadores reales del público antes de publicar.
