# Plan de trabajo para llevar Mapa-Farmacias a un segundo nivel

## Objetivo general

Evolucionar el proyecto hacia una plataforma mas segura, mantenible y escalable, consolidando una sola arquitectura backend, incorporando autenticacion corporativa con LDAP, control de acceso por roles, auditoria de acciones y una estructura de carpetas mas ordenada.

## Vision objetivo

El estado objetivo del proyecto debe ser:

- Un solo backend oficial en FastAPI.
- Frontend conectado a una API unificada.
- Autenticacion contra LDAP o Active Directory.
- Autorizacion por roles y permisos.
- Auditoria de acciones sensibles.
- Estructura del proyecto limpia, modular y facil de mantener.
- Despliegue mas seguro y predecible.

## Roles funcionales definidos

Estos roles deben quedar incorporados desde el diseno de autenticacion y permisos:

### `admin`

- Gestiona usuarios.
- Gestiona roles.
- Gestiona configuracion.
- Tiene acceso completo al CRUD.
- Puede acceder a reportes, auditoria, soporte y configuraciones del sistema.

### `operador`

- Crea farmacias.
- Edita farmacias.
- Genera casos o incidencias.
- Consulta reportes.

### `consulta`

- Solo lectura del mapa.
- Solo lectura del listado.
- Puede compartir por WhatsApp.
- Puede consultar reportes.

### `soporte`

- Acceso a incidentes.
- Acceso a chequeos de conectividad.
- Acceso a auditoria.
- Acceso a reportes tecnicos.

## Matriz inicial de permisos

| Modulo / accion | admin | operador | consulta | soporte |
|---|---|---|---|---|
| Ver mapa | Si | Si | Si | Si |
| Ver listado de farmacias | Si | Si | Si | Si |
| Ver detalle de farmacia | Si | Si | Si | Si |
| Crear farmacia | Si | Si | No | No |
| Editar farmacia | Si | Si | No | No |
| Eliminar farmacia | Si | No | No | No |
| Compartir por WhatsApp | Si | Si | Si | Si |
| Generar caso de soporte | Si | Si | No | Si |
| Ver casos / incidencias | Si | Limitado | No | Si |
| Ejecutar chequeos de conectividad | Si | No | No | Si |
| Ver reportes generales | Si | Si | Si | Si |
| Ver reportes tecnicos | Si | No | No | Si |
| Ver auditoria | Si | No | No | Si |
| Gestionar usuarios | Si | No | No | No |
| Gestionar roles | Si | No | No | No |
| Gestionar configuracion del sistema | Si | No | No | No |

Nota: esta matriz es la base inicial. Se puede ajustar luego por modulo o por permiso fino.

## Estrategia recomendada

La recomendacion es consolidar el proyecto sobre FastAPI como backend unico. Esto permitira:

- Implementar LDAP y roles en un solo punto.
- Evitar mantener seguridad duplicada en PHP y Python.
- Centralizar auditoria, validaciones y reglas de negocio.
- Reducir la deuda tecnica actual.

## Fases de trabajo

## Fase 1: saneamiento y consolidacion tecnica

### Objetivo

Preparar una base limpia antes de agregar seguridad avanzada.

### Tareas

- Definir FastAPI como backend oficial.
- Identificar y planificar retiro gradual de `api/` en PHP.
- Mover secretos fuera del codigo fuente.
- Eliminar credenciales hardcodeadas.
- Revisar y actualizar `.env.example`.
- Corregir el esquema SQL para reflejar el modelo real.
- Excluir `venv/`, ZIPs y artefactos pesados del proyecto operativo.
- Mover scripts sueltos a carpetas organizadas.

### Entregables

- Arquitectura oficial definida.
- Configuracion sensible fuera del codigo.
- Base de datos alineada con el sistema real.
- Proyecto mas limpio y estructurado.

## Fase 2: reorganizacion del proyecto

### Objetivo

Reducir el desorden visual y estructural del repositorio.

### Estructura sugerida

```text
Mapa-Farmacias/
  backend/
    app/
      api/
        v1/
          endpoints/
      core/
      db/
        models/
        migrations/
      schemas/
      services/
      repositories/
      middleware/
      main.py
    tests/
    requirements/
  frontend/
    public/
    src/
      components/
      pages/
      services/
      utils/
      styles/
  scripts/
    db/
    import/
    maintenance/
    deploy/
      windows/
      linux/
  deployment/
    apache/
    systemd/
    docker/
  docs/
    arquitectura/
    seguridad/
    despliegue/
    analisis/
  data/
    samples/
  .env.example
  README.md
```

### Reubicacion recomendada de archivos actuales

- Scripts Python auxiliares a `scripts/db/` y `scripts/import/`.
- PowerShell de despliegue a `scripts/deploy/windows/`.
- Shell scripts de servidor a `scripts/deploy/linux/`.
- Guias y manuales a `docs/`.
- SQL y migraciones a `backend/app/db/migrations/` o `database/` segun la estrategia elegida.
- Archivos temporales y ZIPs fuera del proyecto versionado o en una carpeta ignorada.

### Entregables

- Estructura de carpetas limpia.
- Menos archivos sueltos en la raiz.
- Mejor legibilidad y mantenibilidad.

## Fase 3: autenticacion con LDAP

### Objetivo

Integrar autenticacion corporativa centralizada.

### Tareas

- Crear modulo de autenticacion LDAP o Active Directory.
- Definir configuracion LDAP en variables de entorno.
- Implementar login seguro contra el directorio corporativo.
- Crear endpoint de autenticacion.
- Crear endpoint `me` para devolver usuario y permisos.
- Registrar ultimo acceso y datos basicos del usuario autenticado.
- Manejar errores de autenticacion y accesos fallidos.

### Datos minimos del usuario local

- `username`
- `display_name`
- `email`
- `ldap_groups`
- `last_login`
- `is_active`

### Entregables

- Login corporativo funcional.
- Usuario autenticado disponible en backend y frontend.

## Fase 4: roles y permisos

### Objetivo

Aplicar seguridad por autorizacion segun perfil operativo.

### Tareas

- Crear modelos `User`, `Role`, `Permission`, `UserRole` y opcionalmente `RolePermission`.
- Mapear grupos LDAP a roles internos.
- Implementar middleware o dependencias de autorizacion.
- Proteger endpoints por rol y permiso.
- Adaptar frontend para mostrar solo acciones permitidas.
- Evitar confiar solo en ocultar botones; validar siempre en backend.

### Reglas iniciales sugeridas

- `admin` tiene acceso total.
- `operador` puede crear y editar, pero no administrar usuarios ni configuracion.
- `consulta` es un rol de solo lectura operativa.
- `soporte` trabaja sobre incidentes, conectividad y trazabilidad tecnica.

### Entregables

- Roles operativos activos.
- API protegida por permisos.
- Interfaz alineada con capacidades reales del usuario.

## Fase 5: auditoria y trazabilidad

### Objetivo

Saber quien hizo que, cuando y sobre cual recurso.

### Tareas

- Registrar inicio y cierre de sesion.
- Registrar creacion, edicion y eliminacion de farmacias.
- Registrar cambios en IP, ISP, estado, categoria, region y provincia.
- Registrar ejecucion de chequeos de conectividad.
- Registrar creacion y gestion de incidencias.
- Registrar accesos denegados.

### Datos de auditoria recomendados

- usuario
- accion
- modulo
- recurso
- valores anteriores
- valores nuevos
- fecha y hora
- direccion IP cliente

### Entregables

- Bitacora de auditoria funcional.
- Reportes tecnicos con trazabilidad.

## Fase 6: endurecimiento de seguridad

### Objetivo

Reducir superficie de riesgo en produccion.

### Tareas

- Restringir CORS a dominios autorizados.
- Eliminar `echo=True` y `print()` de depuracion en produccion.
- Implementar manejo seguro de sesiones o JWT.
- Ajustar expiracion de tokens o sesiones.
- Proteger cabeceras HTTP.
- Revisar politicas de contrasena solo si existen cuentas locales complementarias.
- Cifrar trafico y revisar configuracion de conexion a base de datos.

### Entregables

- Configuracion mas segura para ambiente productivo.

## Fase 7: calidad, pruebas y despliegue

### Objetivo

Hacer que el proyecto sea mas confiable y facil de evolucionar.

### Tareas

- Crear pruebas para autenticacion, permisos y CRUD.
- Probar escenarios por rol.
- Agregar pruebas de autorizacion negativa.
- Rehacer el despliegue para evitar `rm -rf` destructivo.
- Separar configuraciones de `dev`, `test` y `prod`.
- Mejorar documentacion tecnica y operativa.

### Entregables

- Base de pruebas minima.
- Despliegue mas robusto.
- Documentacion alineada con la nueva arquitectura.

## Orden recomendado de ejecucion

1. Consolidar FastAPI como backend oficial.
2. Reorganizar carpetas y mover archivos sueltos.
3. Corregir configuracion sensible y esquema de base de datos.
4. Implementar autenticacion LDAP.
5. Implementar roles y permisos.
6. Agregar auditoria.
7. Fortalecer seguridad productiva.
8. Agregar pruebas y mejorar despliegue.

## Prioridades inmediatas

### Prioridad alta

- Eliminar secretos del codigo.
- Definir backend unico.
- Reorganizar estructura base del proyecto.
- Diseñar modelo de usuarios, roles y permisos.
- Diseñar integracion LDAP.

### Prioridad media

- Migrar frontend para depender solo de la API oficial.
- Implementar auditoria.
- Limpiar scripts y documentacion heredada.

### Prioridad baja

- Mejoras visuales adicionales.
- Automatizaciones complementarias.
- Exportaciones y reportes avanzados.

## Resultado esperado al final de esta segunda etapa

Al cerrar esta etapa, el proyecto deberia quedar como una plataforma interna empresarial con:

- acceso corporativo controlado
- permisos claros por rol
- trazabilidad de acciones
- arquitectura mas limpia
- despliegue mas estable
- repositorio mas ordenado y profesional
