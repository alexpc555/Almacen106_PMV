# Almacén 106 — Angular 21.2.0

Esta aplicación obtiene el contenido publicado mediante la API de Django.
Consulte el README.md de la carpeta superior para instalar el backend y la base
de datos. Angular 21.2.0 es compatible con Node.js 22.15.1.

```cmd
npm ci
npm start
```

http://localhost:4200/

La configuración de proxy.conf.json redirige /api/ y /media/ a 127.0.0.1:8000.
En producción sirven bajo el mismo origen con proxy inverso. La carpeta
`public/img` conserva el logotipo original; el MP3 original está en
`../docs/recursos` y puede importarse opcionalmente desde Django.

Pruebas: `npm run typecheck` y `npm run build`.
La compilación de producción se encuentra en dist/almacen106/browser.
