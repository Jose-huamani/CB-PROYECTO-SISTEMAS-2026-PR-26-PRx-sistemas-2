# PRX

Aplicación web de repositorios, notas y colaboración. Frontend Angular y backend NestJS con Prisma y MySQL.

## Desarrollo local

Requisitos: Node.js 22.12 o posterior compatible con Angular 21, npm y MySQL.

Backend, desde `prx-backend`:

```sh
npm ci
# Copiar .env.example a .env y completar valores privados localmente.
npm run prisma:generate
npm run migrate:deploy
npm run start:dev
```

Frontend, desde `prx-frontend`:

```sh
npm ci
npm start
```

Frontend: http://localhost:4200. API: http://localhost:3000/prx. Swagger: http://localhost:3000/docs.
Si el puerto ya está ocupado, cerrar la instancia duplicada antes de iniciar otra.

## Compilación y pruebas

```sh
# Backend
npm run build
npm test -- --runInBand
# Frontend
npm run build
npm test -- --watch=false
```

## Base de datos

`npm run prisma:generate` genera el cliente en `generated/prisma-auth`.
`npm run migrate:deploy` aplica las migraciones existentes sin restablecer datos.
Para una base nueva, `npx prisma db seed` requiere `SEED_ADMIN_PASSWORD` configurada localmente.
No se publica una contraseña predeterminada ni se debe ejecutar el seed sobre datos existentes sin revisar su alcance.

### MySQL en Aiven

La aplicación puede conectarse al servicio MySQL de Aiven con estos datos:

| Campo | Valor |
| --- | --- |
| Host | `mysql-21a7c1a9-guarachiramosv-2837.g.aivencloud.com` |
| Puerto | `12925` |
| Base de datos | `defaultdb` |
| Usuario | `avnadmin` |
| SSL | Requerido |

Descarga el certificado CA desde la consola de Aiven y guárdalo localmente como `prx-backend/ca.pem`. Configura `DATABASE_URL` en `prx-backend/.env` con el formato siguiente; reemplaza el marcador con la contraseña de Aiven codificada para URL:

```env
DATABASE_URL="mysql://avnadmin:<CONTRASENA_AIVEN_CODIFICADA>@mysql-21a7c1a9-guarachiramosv-2837.g.aivencloud.com:12925/defaultdb?sslcert=../ca.pem&sslaccept=strict"
```

No subas la contraseña, el archivo `.env` ni el certificado local a GitHub. Para un despliegue, configura `DATABASE_URL` como variable secreta en el servicio de hosting. Desde `prx-backend`, ejecuta `npm run migrate:deploy` para aplicar las migraciones.

## Documentación

`prx-documentation` contiene los documentos de Sprint 1 y Sprint 2.
El Manual Técnico original se conserva intacto localmente y se excluye de Git porque contiene contraseñas, según autorización del propietario.
Los documentos explican los cambios y las diferencias respecto al manual original.

No subir `.env`, `node_modules`, archivos generados, copias temporales ni credenciales.
