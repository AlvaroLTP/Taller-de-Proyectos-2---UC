# Sprint 4: operación, contratos y despliegue pendiente

**Operaciones administrativas añadidas:** administración/operaciones pueden editar o eliminar pedidos asignados y cancelar rutas iniciadas con motivo y trazabilidad. Ver `OPERACIONES_ADMINISTRATIVAS_PEDIDOS_Y_RUTAS.md`. La cuarta migración `20261129010000_route_cancellation.sql` ya está aplicada en el entorno configurado. Las restricciones de planificación inicial y del CRUD normal descritas abajo se mantienen; las correcciones excepcionales usan endpoints administrativos específicos.

## Antes de iniciar contra PostgreSQL

La auditoría inicial del 29/11/2026 solo leyó metadatos y contadores remotos. Posteriormente, con autorización explícita del usuario, se aplicaron las tres migraciones indicadas abajo en una transacción. Se validaron 21 restricciones y se conservaron todos los registros existentes. **El esquema remoto ya permite leer rutas, pedidos y sostenibilidad con la versión actual.** Ver `SPRINT_4_MIGRACIONES_EJECUTADAS.json` y `SPRINT_4_VERIFICACION_ARRANQUE.json` en esta carpeta.

Orden de revisión y aplicación, con respaldo y autorización del responsable del entorno:

1. `Frontend/supabase/migrations/20261026150000_secure_api_access.sql`: revoca acceso REST a tablas operativas y conserva lectura del perfil propio.
2. `Frontend/supabase/migrations/20261026151000_data_constraints.sql`: índices únicos, CHECK y referencias. Es una migración de ejecución única; no repetir sobre restricciones existentes. Revisar datos históricos antes y validar posteriormente los CHECK/FK `NOT VALID`.
3. `Frontend/supabase/migrations/20261129000000_sprint4_audit_and_sustainability.sql`: versiones y metodología en rutas; tablas de configuración ambiental e historial; índices y RLS para las tablas nuevas; conversión de `orders.route_id` a UUID y clave foránea hacia rutas, conservando strings UUID en la API. La conversión requiere prechequeo y puede bloquear/reescribir la tabla; no descarta valores inválidos silenciosamente. No contiene datos de demostración. La migración completa es de aplicación única, especialmente la nueva clave foránea.

No aplicar automáticamente toda la carpeta: contiene la migración histórica de rutas simuladas y el bloque de cuentas de demostración. No se modificaron esos archivos históricos. Las tres migraciones indicadas ya se ejecutaron en el PostgreSQL configurado, tras prechequeos y con validación transaccional. **No repetir los archivos de ejecución única.** Para otra instalación, revisar primero una copia desechable y el rol SQL utilizado por FastAPI. El ejecutor `scripts/apply-sprint4-migrations.py --apply` detecta restricciones nuevas existentes y rechaza estados parciales; necesita autorización explícita para cada entorno externo.

Prechequeo de solo lectura:

```powershell
Backend/.venv/Scripts/python.exe scripts/check-sprint4-database.py
```

El resultado incluye únicamente metadatos y contadores, nunca URLs de conexión ni valores personales. Cero duplicados/huérfanos en sus consultas no certifica todos los CHECK ni todas las correspondencias de stops JSON.

## Reoptimización

Se conserva el motor existente `BasicOptimizationService`. La reoptimización usa la misma heurística con prioridades, peso, volumen, límites de entregas, distancia, jornada, duración, ventanas y almuerzo. No garantiza óptimo global ni usa carreteras, tráfico o un depósito geocodificado.

`POST /api/v1/routes/{id}/reoptimize` acepta `reason` y estos campos opcionales:

| Campo | Uso |
|---|---|
| `expected_version` | Rechaza una pantalla desactualizada con 409. |
| `add_order_ids` | Pedidos pendientes, sin asignar y de la fecha de la ruta. |
| `cancel_order_ids` | Cancela y desasigna pedidos todavía planificados de esa ruta. |
| `order_updates` | Mapa UUID → actualización parcial de pedido validada con el esquema existente. No admite inyectar estado/asignaciones. |
| `driver_id`, `vehicle_id` | Pareja compatible, disponible y sin otra ruta activa en esa fecha. |

El modal de detalle permite incorporar, cancelar y cambiar prioridad, carga, dirección/coordenadas y ventanas. Cambios y nueva planificación se guardan en una transacción; un fallo revierte los cambios solicitados y registra motivo/actor/resultado sin reemplazar el plan anterior. Las peticiones que Pydantic rechaza antes de entrar al servicio no generan una revisión.

Cada éxito aumenta `routes.version` y conserva before/after, pedidos, parámetros, motivo, actor, resultado y duración en `route_revisions`. `GET /api/v1/routes/{id}/history` permite consultar esa evidencia a administración/operaciones. Un fallo por indisponibilidad de la propia base no puede garantizar que su registro de auditoría se persista.

Cancelaciones externas al modal desasignan el pedido y marcan la ruta para reoptimizar. Cambios en recursos de rutas sin iniciar también la marcan. El despacho rechaza rutas pendientes de reoptimización, vacías, sin recursos disponibles o inviables con los límites actuales. Los recursos de rutas en ejecución conservan su protección.

**Límites:** únicamente rutas `pending`/`preparing`; no hay replanificación de rutas iniciadas ni redistribución conjunta entre varias rutas. El reemplazo utiliza parejas compatibles según las asignaciones existentes; no fuerza el cambio de una pareja incompatible. Cancelar todos los pedidos deja una versión vacía que no puede despacharse. Las versiones anteriores siguen disponibles.

## Configuración ambiental

Administración/operaciones configuran en Sostenibilidad → Parámetros ambientales:

- Factor de cada vehículo en Vehículos (`emissions_per_km`, kg CO₂/km) y su fuente documental en la sección ambiental. No se incluyen valores comerciales o científicos por defecto.
- Tarifas por litro documentadas para diésel, gasolina e híbridos; consumo `consumption_km_per_l` del vehículo.
- Mantenimiento PEN/km, cargo adicional PEN/ruta y umbral kg CO₂/ruta, todos con fuente. Si un costo no corresponde, declarar cero con una fuente que lo justifique.
- Porcentaje objetivo de compensación, alternativas, kg CO₂/unidad, horizonte, fuente y precio opcional con su fuente.

`GET/PUT /api/v1/sustainability/config` persiste esta configuración en `sustainability_settings`, con validación Pydantic, autorización y actualización atómica.

No se calculan costos eléctricos ni de GNC usando litros: faltan un modelo de consumo/precio con kWh o la unidad volumétrica/masa adecuada. Se informa esa ausencia. La configuración de emisiones por distancia sí puede utilizar cualquier tipo de vehículo con un factor documentado cuyo alcance se explique en su fuente.

## Emisiones y costos

Al generar/reoptimizar, `routes.environmental_basis` conserva factor, fuente, unidades, combustible, tipo/ID de vehículo, rendimiento y limitaciones. La distancia y las emisiones se almacenan en la ruta. Los informes leen esa versión; no suman versiones históricas ni recálculos repetidos.

- CO₂ estimado en kg = distancia estimada entre paradas en km × factor de esa versión en kg CO₂/km.
- Litros estimados = km / rendimiento en km/L, solo para los combustibles con ese modelo.
- Costo estimado PEN = litros × precio por litro + km × mantenimiento por km + cargo por ruta.
- Cumplimiento = emisiones de la ruta ≤ umbral configurado. El porcentaje informa también cuántas rutas se evaluaron; los valores desconocidos no se consideran cumplimiento.

Las distancias Haversine omiten depósito, regreso y carreteras. La primera parada tiene distancia inicial cero. Una ruta finalizada **no convierte** esa estimación en medición GPS. No hay registros de consumo medido. No se aplica además el factor operativo por litro `parameters.emission_factor` al mismo cálculo por km.

Si falta fuente/metodología, el informe devuelve `null`, muestra parámetros pendientes y no publica un total completo de emisiones/costos. Conserva un subtotal conocido separado. Las rutas antiguas no tienen metodología verificable y podrían proceder del seed: no se reconstruye su factor dividiendo métricas ni se certifican sus distancias.

Los costos y umbrales se evalúan con la configuración **vigente al consultar**, también al comparar periodos. No son contabilidad histórica ni facturas. El reporte JSON y el CSV conservan la configuración usada; los factores de emisión de cada planificación sí permanecen en su versión.

## Reportes y compensación

`GET /api/v1/sustainability/report?start=YYYY-MM-DD&end=YYYY-MM-DD&scope=executed|planned|all`:

- Máximo 367 días, orden de fechas validado; por defecto últimos 30 días según Lima.
- Periodo definido por fecha operativa de la ruta, no por fecha de facturación ni timestamp de entrega.
- `executed`: finalizadas/con incidencias; `planned`: sin iniciar; `all`: incluye en ejecución.
- Consolidado por ruta, vehículo y combustible, entregas efectivamente guardadas como `delivered`, comparación con el intervalo anterior de igual longitud.
- Propuesta de compensación identificada como no ejecutada, con IDs/versiones de origen, objetivo, alternativas y cantidades. Redondea unidades a enteros por exceso; muestra el total propuesto de cada alternativa. No suma alternativas excluyentes ni descuenta emisiones por una operación no realizada.

`GET /api/v1/sustainability/export` acepta los mismos filtros y descarga CSV con metodología, parámetros/fuentes, comparación, propuesta, consolidado y filas de ruta. Protege campos textuales de fórmulas de hoja de cálculo. `GET /api/v1/sustainability/metrics` ofrece el contrato camelCase de métricas y limita los datos a las asignaciones del conductor cuando corresponde. Informes, exportación, configuración e historial requieren personal autorizado.

## Verificación y demostración

```powershell
cd Backend
.venv/Scripts/python.exe -m pytest -q
.venv/Scripts/python.exe -m ruff check app tests
.venv/Scripts/python.exe -m pip check
.venv/Scripts/python.exe -m pip_audit
```

```powershell
cd Frontend
npm run check
npm audit
$env:PLAYWRIGHT_CHANNEL='chrome' # Alternativa con Chrome instalado; omitir si Chromium de Playwright está instalado.
npm run test:e2e
```

La suite E2E inicia Vite, FastAPI, SQLite desechable e identidad HTTP de ensayo. No modifica Supabase remoto. Los datos y tarifas de ensayo están confinados a pruebas y se identifican como tales; no son parámetros de operación. No existe script `npm run test` ni dependencia Vitest en esta descarga; se amplió Playwright, que ya estaba instalado.

La demostración local aislada pasó. Las tres migraciones ya están autorizadas, aplicadas y validadas en Supabase; las lecturas del backend y el reporte ambiental pasaron contra esa base. Para aceptar la operación integral todavía faltan parámetros aprobados y pruebas completas de identidad/RLS/transacciones concurrentes y escritura en ese entorno. Ver el informe de cierre en la raíz.
