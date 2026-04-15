# Analisis del proyecto Mapa-Farmacias

## Resumen ejecutivo

Este proyecto es una plataforma web para visualizar y administrar farmacias sobre un mapa de Republica Dominicana. La solucion combina:

- Un frontend estatico en HTML/CSS/JavaScript con Leaflet y Chart.js.
- Un backend en FastAPI con SQLAlchemy y soporte adicional para correo.
- Una capa `api/` en PHP que hoy parece ser la via real de consumo del frontend para CRUD y estadisticas.
- Scripts de despliegue orientados a Linux con Apache, Gunicorn y SQL Server.

La principal conclusion es que el proyecto funciona como una solucion hibrida con dos backends parciales: `backend/` en Python y `api/` en PHP. Esa coexistencia es el rasgo arquitectonico mas importante del repo porque introduce duplicidad, ambiguedad de despliegue y riesgo de divergencia funcional.

## Objetivo funcional del sistema

El sistema permite:

- Listar farmacias en una tabla y en un mapa interactivo.
- Crear, editar y eliminar registros.
- Filtrar por nombre, codigo o IP.
- Ver estadisticas y reportes.
- Compartir datos por WhatsApp.
- Preparar reportes de incidencias para mesa de ayuda.

## Estructura general observada

### `frontend/`

Contiene la interfaz principal:

- `index.html`: dashboard principal y modales.
- `app.js`: carga de datos, mapa, CRUD, busqueda, paginacion, WhatsApp y flujo de reporte.
- `reportes.html` y `reportes.js`: panel de estadisticas.
- `style.css`: estilos visuales.

### `backend/`

Implementa una API en FastAPI:

- `main.py`: inicializa la app, CORS, rutas y frontend estatico.
- `routes.py`: CRUD de farmacias, chequeo por ping, estadisticas y caso de soporte.
- `database.py`: conexion SQL Server por `pyodbc`.
- `models.py` y `schemas.py`: modelo ORM y validaciones.
- `email_service.py` y `email_routes.py`: envio SMTP y endpoints de correo.

### `api/`

Expone endpoints PHP conectados directamente a SQL Server:

- `farmacias.php`: CRUD.
- `stats.php`: estadisticas agregadas.
- `config.php`: conexion PDO y credenciales.

### `database/`

Incluye scripts SQL y archivos auxiliares de datos:

- `schema.sql`
- `FarmaciasDB.sql`
- `FarmaciasDB-2.sql`
- archivos de apoyo para importacion y migracion

### `deployment/`

Scripts y configuracion para publicar en servidor Linux:

- `remote_setup.sh`
- `farmacias.service`
- `farmacias.conf`
- scripts alternos de instalacion y despliegue

## Arquitectura real vs arquitectura declarada

### Lo que la documentacion sugiere

El `README.md` presenta el proyecto como una aplicacion FastAPI + frontend estatico, donde el frontend se sirve desde FastAPI y la API principal vive en `/api`.

### Lo que el codigo actual muestra

El frontend principal usa:

```js
const API_BASE_URL = 'api';
fetch(`${API_BASE_URL}/farmacias.php`)
```

Eso indica que la interfaz hoy consume PHP, no FastAPI, para el flujo central del CRUD.

### Implicacion

Hay dos arquitecturas coexistiendo:

1. Arquitectura Python:
   frontend servido por FastAPI + endpoints FastAPI.
2. Arquitectura PHP/Apache:
   frontend estatico en Apache + endpoints PHP bajo `api/`.

Ademas, `deployment/farmacias.conf` hace `ProxyPass /api` hacia Gunicorn/FastAPI, lo que entra en tension con el hecho de que el frontend llama archivos fisicos como `api/farmacias.php`. Si Apache esta redirigiendo `/api` al backend Python, esos `.php` pueden dejar de ser accesibles como espera el frontend.

## Flujo principal de la aplicacion

1. El usuario abre `frontend/index.html`.
2. `frontend/app.js` carga el mapa Leaflet centrado en Republica Dominicana.
3. El cliente hace peticiones a `api/farmacias.php`.
4. PHP consulta SQL Server y devuelve JSON.
5. El frontend renderiza:
   - tabla paginada
   - marcadores agrupados
   - contadores por ISP
6. El usuario puede crear o editar farmacias desde un modal.
7. Para incidencias, el flujo actual del frontend abre un `mailto:` en lugar de subir el caso al backend.

## Modelo de datos

### Modelo esperado por la aplicacion

El modelo de `backend/models.py` y el frontend asumen campos como:

- `nombre`
- `direccion`
- `latitud`
- `longitud`
- `categoria`
- `region`
- `provincia`
- `contacto`
- `codigo`
- `ip`
- `isp`
- `estado_conexion`
- `fecha_ultimo_chequeo`
- `estado`

### Inconsistencia importante

`database/schema.sql` solo crea una tabla minima con:

- `id`
- `nombre`
- `direccion`
- `latitud`
- `longitud`
- `created_at`
- `updated_at`

Eso no coincide con el modelo actual de la aplicacion. Por tanto, el schema principal del repo no representa el estado funcional real de la base usada hoy o quedo desactualizado.

## Fortalezas del proyecto

- La solucion cubre un caso de negocio claro y concreto.
- El frontend esta orientado a operacion diaria y tiene funciones utiles para usuarios no tecnicos.
- El uso de Leaflet + clustering encaja bien con el dominio geografico.
- La capa FastAPI tiene una base razonable para evolucionar a una API mas mantenible.
- Hay esfuerzo visible de despliegue, documentacion operativa y automatizacion.
- El sistema incorpora valor practico adicional: WhatsApp, estadisticas y soporte por correo.

## Hallazgos tecnicos clave

### 1. Duplicidad de backend

El repo mantiene logica de acceso a datos tanto en Python como en PHP. Esto aumenta:

- costo de mantenimiento
- riesgo de bugs inconsistentes
- confusiones de despliegue
- deuda tecnica

### 2. Credenciales sensibles expuestas en codigo

`api/config.php` contiene host, usuario y password de SQL Server directamente en el archivo. Eso es un hallazgo critico de seguridad.

### 3. El esquema SQL del repo no coincide con el sistema operativo actual

La base declarada en `database/schema.sql` no contiene muchos campos usados por frontend y backend. Esto dificulta:

- levantar ambientes desde cero
- reproducir bugs
- migrar a otro servidor

### 4. Despliegue ambiguo

`deployment/remote_setup.sh` instala Apache + Gunicorn y elimina por completo el directorio objetivo antes de descomprimir. A la vez, la app cliente apunta a PHP. La configuracion actual no deja claro si produccion debe ejecutar:

- solo PHP
- solo FastAPI
- ambos

### 5. Riesgo operativo por borrado total en despliegue

Este fragmento de `remote_setup.sh`:

```bash
if [ -d "$PROJECT_DIR" ]; then
    sudo rm -rf "$PROJECT_DIR"
fi
```

borra todo el directorio de despliegue antes de reinstalar. Eso es peligroso si existen archivos no versionados, configuraciones locales o activos operativos.

### 6. Mezcla de responsabilidades en `backend/routes.py`

Ese archivo concentra:

- CRUD
- chequeo de conectividad por ping
- estadisticas
- integracion con Microsoft Graph
- creacion de casos de soporte

Funciona, pero complica pruebas, lectura y evolucion.

### 7. Logging demasiado verboso para produccion

Se observan:

- `print()` de requests y rutas
- `echo=True` en SQLAlchemy
- trazas de depuracion en updates

Eso es util en desarrollo, pero no deberia quedar activo en produccion.

### 8. Inconsistencia entre soporte implementado y soporte usado

El frontend actualmente desactiva el envio server-side del caso y en su lugar usa `mailto:`. Sin embargo, el backend mantiene endpoints y servicio SMTP para envio automatizado. Eso sugiere una migracion inconclusa o un cambio parcial de estrategia.

### 9. Dependencia de campos no garantizados

`frontend/reportes.js` usa `municipio`, pero ese campo no aparece en el modelo ORM mostrado ni en el schema base revisado. Eso puede generar reportes incompletos o dependencia de una tabla distinta a la documentada.

### 10. Calidad de codificacion y consistencia

Se observan varios sintomas de evolucion rapida:

- textos con problemas de encoding
- comentarios que no coinciden con el estado actual
- multiples scripts de despliegue alternativos
- archivos ZIP grandes dentro del proyecto
- presencia de `venv/` dentro del repo

No impiden que funcione, pero reducen claridad y portabilidad.

## Riesgos principales

### Seguridad

- Credenciales de base de datos en texto plano dentro de `api/config.php`.
- Posible presencia de `.env` real en el proyecto.
- CORS abierto completamente en FastAPI.
- Uso de `TrustServerCertificate=yes` y `Encrypt=no` en la conexion Python.

### Mantenibilidad

- Dos backends para un mismo dominio.
- Scripts y documentacion desalineados.
- Esquema SQL desactualizado respecto al codigo.
- Poca separacion modular en ciertas areas.

### Operacion

- Despliegue destructivo.
- Dificultad para saber cual stack es el oficial.
- Dependencia fuerte del entorno del servidor y de configuraciones manuales.

## Estado de madurez del proyecto

El proyecto parece estar en una fase funcional-operativa, probablemente construido para resolver una necesidad real y evolucionado por iteraciones. No se ve como un prototipo vacio: tiene bastante funcionalidad. Pero tampoco luce totalmente consolidado como producto con una sola arquitectura estable. La impresion general es:

- funcional para uso interno
- util para operacion diaria
- con deuda tecnica acumulada
- necesitado de una consolidacion arquitectonica

## Recomendaciones priorizadas

### Prioridad alta

1. Retirar inmediatamente credenciales del codigo fuente.
2. Definir una sola arquitectura oficial:
   - o FastAPI como backend unico
   - o PHP como backend unico
3. Alinear el despliegue con esa decision.
4. Crear un esquema SQL real y actualizado que refleje todos los campos en uso.
5. Excluir `venv/`, ZIPs y artefactos pesados del proyecto operativo.

### Prioridad media

1. Separar `routes.py` por dominios:
   - farmacias
   - conectividad
   - soporte
   - correo
2. Reemplazar `print()` por logging estructurado.
3. Revisar `reportes.js` para asegurar que todos los campos usados existan realmente.
4. Sustituir el despliegue destructivo por uno incremental o por versionado de releases.

### Prioridad baja

1. Normalizar encoding UTF-8 en archivos y documentacion.
2. Unificar nombres, comentarios y guias.
3. Agregar pruebas basicas para CRUD y conectividad.
4. Documentar claramente el flujo de datos de punta a punta.

## Recomendacion arquitectonica

Si el objetivo es tener una base mas mantenible a mediano plazo, la mejor ruta parece ser consolidar todo en FastAPI y dejar PHP fuera gradualmente. Motivos:

- ya existe estructura ORM y validacion
- hay endpoints de negocio adicionales en Python
- la integracion SMTP ya vive ahi
- la configuracion de despliegue con Gunicorn/Apache apunta hacia esa direccion

La alternativa seria quedarse en PHP para CRUD simple y frontend estatico, pero eso dejaria fragmentadas las funciones avanzadas de soporte y correo.

## Conclusion

Mapa-Farmacias es un proyecto util, con valor operativo real y suficiente trabajo encima como para considerarlo una base seria. Su principal problema no es funcional sino estructural: hoy conviven varias decisiones tecnicas de etapas distintas del proyecto. El mayor paso de mejora no seria agregar otra caracteristica, sino consolidar la arquitectura, asegurar secretos, normalizar la base de datos y simplificar el despliegue.

## Archivo generado

Este analisis fue elaborado a partir de la inspeccion directa de:

- `frontend/`
- `backend/`
- `api/`
- `database/`
- `deployment/`
- documentacion y scripts raiz del proyecto
