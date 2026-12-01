# AUDITORÍA TÉCNICA, VALIDACIÓN Y CIERRE DEL SPRINT 4 — ECOLOGÍSTICA DISTRIRÁPIDO

Fecha: **29/11/2026, America/Lima**. Incluye la auditoría inicial local y remota de solo lectura y la posterior puesta en marcha autorizada. No se modificaron credenciales, `.env` ni cuentas. El esquema y los permisos remotos sí se actualizaron posteriormente con autorización explícita, conservando los registros existentes.

**Registro consolidado al finalizar la jornada:** consultar [todos los cambios del 29/11/2026](docs/REGISTRO_CAMBIOS_2026-11-29.md). Incorpora las ampliaciones posteriores de origen, cuentas de chofer, parámetros de demostración y rendimiento, y la validación final de 216 pruebas backend y 15 de navegador. Las cifras y diagnósticos de las etapas siguientes se conservan con su contexto histórico; la aceptación integral del Sprint sigue pendiente.

**Estado actualizado tras autorización:** las tres migraciones se aplicaron y confirmaron en una sola transacción; 21 restricciones validadas, cero restricciones pendientes y cero tablas con permisos de escritura directa para `authenticated`. Los contadores antes/después de las ocho tablas existentes coinciden. Se comprobaron por lectura 20 clientes, 2 conductores, 20 vehículos, 6 pedidos, 2 rutas y el reporte ambiental contra los modelos del backend. Las consultas antes fallidas (`42703`/`42P01`) ya pasan. Backend reiniciado y frontend disponible en `http://localhost:5173`. Evidencias: `docs/SPRINT_4_MIGRACIONES_EJECUTADAS.json`, `docs/SPRINT_4_POSTGRES_DESPUES_MIGRACIONES.json`, `docs/SPRINT_4_VERIFICACION_ARRANQUE.json`.

**Las menciones a migraciones pendientes y permisos abiertos en las secciones siguientes corresponden al diagnóstico inicial y quedan sustituidas por esta actualización.** El primer intento se revirtió por un falso positivo del ejecutor al detectar una FK original que el SQL reemplaza expresamente; se corrigió y se aprobaron cuatro pruebas focalizadas. El rechazo automático anterior quedó resuelto por la autorización explícita posterior. El cierre integral sigue pendiente de parámetros respaldados, pruebas de escritura/operación real, alcance de replanificación iniciada, PostGIS y disponibilidad.

## A. Resumen ejecutivo

**Actualización operativa posterior:** por solicitud expresa del usuario se habilitaron edición/eliminación administrativa de pedidos en cualquier estado y cancelación de rutas iniciadas. Estas acciones requieren personal autenticado, motivo e historial; no se desactiva la autorización. La migración `20261129010000_route_cancellation.sql` ya está aplicada. Se conservaron los 2 pedidos y 2 rutas existentes al desplegar; las pruebas de eliminación usaron una base desechable. La suite backend actualizada pasó 166 casos. Ver [operaciones administrativas](docs/OPERACIONES_ADMINISTRATIVAS_PEDIDOS_Y_RUTAS.md), que sustituye los bloqueos de edición/eliminación de la interfaz descritos históricamente.

**Resultado: NO APROBADO: REQUIERE CORRECCIONES.** El Sprint tiene flujos locales funcionales y probados y ahora permite probar la aplicación con el esquema Supabase actualizado. Los bloqueos de migraciones/permisos detectados inicialmente se corrigieron; no se declara el cierre integral porque aún faltan parámetros respaldados y pruebas operativas completas de aceptación en PostgreSQL.

**Cumplimiento integral verificado para cierre: 0 de 5 historias = 0%.** Este porcentaje cuenta únicamente historias cuyos criterios completos estén comprobados, incluida la integración persistente en PostgreSQL exigida por la solicitud. No significa ausencia de implementación: las cinco tienen funciones ejecutables localmente. No se utiliza la tasa de pruebas aprobadas ni una estimación subjetiva como porcentaje de aceptación.

**Verificación local actualizada: 150/150 pruebas de backend y 8/8 en la última suite de navegador aprobadas; 0 fallidas, 0 omitidas.** Son 158 casos distintos; no se suman repeticiones incrementales. Los siete casos adicionales cubren diagnóstico de errores y prechequeo del ejecutor. La cobertura Python registrada de 74% corresponde a la ejecución anterior de 143 casos; no se volvió a medir con los siete nuevos.

Correcciones principales:

- Reoptimización con altas, cancelaciones, modificaciones y recursos compatibles; cambios atómicos, control de versión, historial persistente de éxito/fallo y protección del plan anterior.
- Cálculos ambientales centralizados en FastAPI. Periodos, comparación, consolidación, tablas/gráficos, descarga CSV y fuentes de parámetros.
- Eliminación de precios, ahorros y compensaciones prefijados sin evidencia. Los datos insuficientes se presentan explícitamente; no se convierten en resultados cero.
- Emisiones estimadas por distancia con factor, unidad, combustible, tipo de vehículo y fuente conservados en cada versión. Propuestas de compensación separadas de cualquier ejecución real.
- Reducción de consultas repetidas: la carga global pasó de **17 a 8 solicitudes operativas HTTP**, según recorrido del código. Cada informe ambiental usa configuración y una consulta agregada con joins, sin consultas por ruta.
- Migración aditiva preparada: historial/configuración, índices, versiones/metodología y relación UUID pedido–ruta. Ninguna migración remota fue ejecutada.
- Corrección de una vulnerabilidad indirecta de FastAPI; auditorías finales Python y npm sin vulnerabilidades conocidas reportadas.

Problemas críticos encontrados:

1. Políticas PostgreSQL `authenticated` con `USING (true)` / `WITH CHECK (true)` en las siete tablas operativas. La autorización del backend se puede omitir utilizando REST directamente. `profiles` conserva permisos de escritura concedidos, pero actualmente solo tiene una política de lectura propia; no se afirma que esos permisos por sí solos permitan modificar perfiles.
2. Ausencia remota de CHECK, índices únicos y referencias preparadas en octubre; `orders.route_id` todavía es texto sin FK. No se detectaron duplicados ni referencias huérfanas en los contadores revisados, lo que no sustituye restricciones persistentes.
3. El código actual necesita la nueva migración antes de operar contra esa base. No certificar una demostración remota usando el esquema anterior.
4. Distancias geográficas sin depósito/carreteras/GPS y registros históricos de procedencia no verificable, incluyendo un seed de rutas simuladas preservado en la descarga.

El [diagnóstico inicial](docs/SPRINT_4_DIAGNOSTICO_INICIAL.md) se redactó antes de las correcciones. La [guía de operación](docs/SPRINT_4_OPERACION.md) describe contratos, límites y despliegue pendiente.

## B. Matriz de cumplimiento de historias

| Historia | Funcionalidad | Estado | Evidencia | Observaciones |
|---|---|---|---|---|
| US-015 | Reoptimización de rutas | PARCIALMENTE IMPLEMENTADO. | `reoptimization_service.py`, `ReoptimizationEditor.tsx`, `RouteHistory.tsx`; pruebas pytest y flujo Playwright de modificación/alta/cancelación, recarga y mapa. | Funciona antes del inicio; preserva snapshots y registra fallos. No replanifica rutas en ejecución ni redistribuye conjuntamente varias rutas. Persistencia nueva en PostgreSQL pendiente de migración/prueba. |
| US-021 | Reportes de sostenibilidad | IMPLEMENTADO, PERO NO VERIFICADO. | `/sustainability/report`, `/export`; `SustainabilityPage.tsx`; CSV descargado y comprobado en navegador. | Verificado localmente con SQLite. Periodos, comparación, gráficos y tablas implementados. Falta ejecución sobre rutas reales en PostgreSQL con estructura actualizada. |
| US-022 | Costos y cumplimiento ambiental | PARCIALMENTE IMPLEMENTADO. | Fórmula y parámetros backend; pruebas de costo y cumplimiento positivo/negativo, UI/CSV. | No se inventan tarifas. Requiere parámetros aprobados. Electricidad/GNC no tienen consumo/precio con sus unidades y quedan sin total; no se tratan como litros. Costos comparados con tarifas vigentes, no facturas históricas. |
| US-023 | Emisiones totales de CO₂ | IMPLEMENTADO, PERO NO VERIFICADO. | Factor por km y snapshot en ruta; tests de fórmula, unidades, consolidación, repetición y conservación del factor histórico. | Verificado localmente. Solo estimaciones identificadas; no hay consumo real/GPS. Falta comprobar persistencia y consulta de las versiones en PostgreSQL. |
| US-024 | Plan de compensación de carbono | IMPLEMENTADO, PERO NO VERIFICADO. | Propuestas backend con IDs/versiones, objetivo, unidades, fuente, horizonte/precio opcional; test y captura Playwright. | Verificado localmente con parámetros de ensayo. No existe ni se afirma compensación ejecutada. Faltan factores/proveedores/precios aprobados y verificación en PostgreSQL. |

La expresión “IMPLEMENTADO, PERO NO VERIFICADO” se refiere aquí a la **verificación integral exigida para cierre en PostgreSQL**. Las pruebas locales realizadas se especifican sin trasladar sus resultados al entorno remoto.

### Recorrido y restricciones comprobados

- **Reoptimización:** UI → servicio HTTP con token → endpoint protegido → bloqueo de recursos/ruta/pedidos → validación del esquema y restricciones → motor existente → actualización y revisión en una transacción → recarga de rutas/pedidos → coordenadas actuales en el mapa → consulta ambiental de la versión resultante.
- Pedidos nuevos deben estar pendientes, sin asignar y en la fecha de la ruta. No se permiten duplicados ni órdenes ya asignadas. Los cambios directos de estado/asignaciones están prohibidos dentro de `order_updates`.
- Cancelaciones externas al modal desasignan el pedido y marcan la ruta; modificaciones de disponibilidad/capacidad/turno en rutas sin iniciar también requieren reoptimización. El despacho rechaza planes vacíos, marcados o inviables con parámetros actuales.
- Reoptimización fallida revierte los cambios solicitados y conserva planificación/pedidos. Se registra actor, motivo, resultado y duración. Un fallo de la propia base puede impedir guardar ese registro; no se promete auditoría durable si no hay almacenamiento disponible.
- **Sostenibilidad:** rutas finalizadas o planificación según filtro → distancias/factores conservados → emisiones backend → costos/umbrales configurados → reporte/CSV → alternativas de compensación. Las entregas provienen de pedidos realmente guardados como `delivered` en la base de ensayo.
- El periodo corresponde a la fecha operativa de la ruta. Un estado finalizado no prueba distancia GPS. Los reportes históricos sin metodología devuelven información insuficiente, no emisiones reconstruidas por suposición.

## C. Cambios realizados

### Archivos creados

- `Backend/app/models/sprint4.py`: configuración ambiental e historial de revisiones.
- `Backend/app/schemas/sustainability.py`: parámetros documentados, alternativas y periodos validados.
- `Backend/app/services/reoptimization_service.py`: orquestación atómica reutilizando el motor existente.
- `Backend/app/services/sustainability_service.py`: cálculo, consolidación, comparación y propuesta.
- `Backend/app/api/routes/sustainability.py`: configuración, métricas, reporte y exportación protegidos.
- `Backend/tests/test_sprint4.py`: **33 casos** contando parametrizaciones.
- `Frontend/src/types/sprint4.ts`.
- `Frontend/src/components/EnvironmentalSettings.tsx`, `ReoptimizationEditor.tsx`, `RouteHistory.tsx`.
- `Frontend/e2e/sprint4.spec.ts`: **2 casos**, incluidos los dos flujos completos exigidos.
- `Frontend/supabase/migrations/20261129000000_sprint4_audit_and_sustainability.sql`.
- `scripts/check-sprint4-database.py`: prechequeo SQL de solo lectura.
- Este informe, diagnóstico inicial, guía de operación y evidencias JSON en `docs`.

### Archivos modificados

- Backend: `app/main.py`, `app/api/helpers.py`, `app/api/routes/orders.py`, `app/api/routes/routes.py`, `app/models/__init__.py`, `app/models/order.py`, `app/models/route.py`, `app/schemas/route.py`, `app/services/optimization_service.py`, `app/services/route_service.py`, `requirements.txt`.
- Frontend: `src/services/api.ts`, `src/services/http.ts`, `src/store/AppContext.tsx`, `src/types/index.ts`, `src/pages/admin/SustainabilityPage.tsx`, `RouteDetailPage.tsx`, `MonitoringPage.tsx`, `src/components/ui/RouteMap.tsx`, `MultiRouteMap.tsx`.
- Raíz: `.gitignore` y `README.md`.

No se eliminaron tablas, migraciones, pruebas anteriores ni servicios funcionales. Se sustituyeron los cálculos ficticios de las pantallas ambientales y de ahorros porque no tenían evidencia; los mapas conservan paradas reales y dejan de inventar un depósito. Se conservaron el motor, CRUD, preferencias, disponibilidad, despacho, seguimiento, roles y navegación del conductor.

### Contratos, servicios y almacenamiento

| Operación | Cambio |
|---|---|
| `POST /api/v1/routes/{id}/reoptimize` | Mantiene `reason` y respuesta anterior; agrega pedidos/cambios/pareja/versiones y métricas de cambios. |
| `GET /api/v1/routes/{id}/history` | Historial de éxito/fallo y snapshots para personal autorizado. |
| `GET/PUT /api/v1/sustainability/config` | Parámetros sin precios/factores comerciales por defecto. |
| `GET /api/v1/sustainability/report` | Periodo, estado, comparación, rutas/vehículos/combustibles y propuesta. |
| `GET /api/v1/sustainability/export` | CSV con filtros, metodología, configuración/fuentes, comparación y propuesta. |
| `GET /api/v1/sustainability/metrics` | Agregación backend; alcance por conductor cuando corresponde. |

Consumidores actualizados en conjunto. Las nuevas propiedades de rutas no eliminan las anteriores. `order.route_id` se sigue serializando como string UUID; el modelo SQL añade tipo UUID/FK. La generación inserta primero la ruta padre con `flush`, asigna pedidos y confirma todo junto; no introduce commits parciales.

Migración preparada: `routes.version`, `requires_reoptimization`, `environmental_basis`; `orders.route_id` pasa de texto a UUID con referencia a rutas; tablas `route_revisions`, `sustainability_settings`; índices por fecha/estado/ruta; RLS y revocación de acceso cliente en las nuevas tablas. La conversión falla ante UUID inválidos, requiere revisión y puede bloquear/reescribir la tabla. Las nuevas FK `NOT VALID` deben validarse después de revisar históricos. **No se ejecutó esta migración en PostgreSQL.**

La lógica de negocio permanece en FastAPI; PostgreSQL se utiliza para almacenamiento, integridad y consultas. No se agregaron funciones de negocio, triggers de optimización ni servicios simulados de producción.

## D. Resultados de pruebas

| Prueba | Resultado | Evidencia |
|---|---|---|
| Backend | **150 ejecutadas, 150 aprobadas, 0 fallidas, 0 omitidas**; 110 originales + 33 Sprint 4 + 7 diagnóstico/ejecutor. | `Backend/tests`; JUnit `.tmp/sprint4-postmigration-pytest.xml`; resumen durable `docs/SPRINT_4_EVIDENCIAS.json`. |
| Frontend | TypeScript, ESLint y build aprobados. Dos advertencias previas de Fast Refresh, cero errores. | `npm run check`; compilación Vite de 1664 módulos, 2.68 s en la última ejecución de build. |
| Navegador/integración | **8 ejecutadas, 8 aprobadas, 0 fallidas, 0 omitidas**, con Chrome; 6 originales + 2 nuevas. | `Frontend/e2e`; `Frontend/test-results/results.json`; `Frontend/playwright-report/index.html`. |
| Rendimiento | Caso local de 150 pedidos/15 vehículos aprobado; cifras exactas en evidencias JSON. No certifica servicio remoto. | `test_benchmark_150_orders_15_vehicles`; propiedades JUnit. |
| Persistencia | Inserción/actualización/rollback/historial/FK comprobados en SQLite con claves foráneas activas; persistencia visible tras recargar el navegador. | Tests de planificación/reoptimización, `test_database_rejects_orphan_order_route`, Playwright. PostgreSQL nuevo: pendiente. |
| Seguridad | Roles/asignaciones y negativas API aprobadas. PostgreSQL remoto presenta el bloqueo RLS descrito. | Tests de seguridad; `docs/SPRINT_4_POSTGRES_SOLO_LECTURA.json`. |
| Dependencias | `pip check` aprobado; `pip-audit` final sin vulnerabilidades conocidas; `npm audit` reportó 0. | Auditorías realmente ejecutadas; resumen JSON. |
| Disponibilidad | **No verificada.** | No hay observación del 99.5% durante un horario operativo definido. Un arranque de prueba no acredita el SLO. |

Comando final de backend:

```powershell
cd Backend
.venv/Scripts/python.exe -m ruff check app tests
.venv/Scripts/python.exe -m pytest -q --tb=short --cov=app --cov-report=json:../.tmp/sprint4-coverage.json --junitxml=../.tmp/sprint4-pytest.xml -o junit_family=xunit1
```

Frontend: `npm run check`, `npm audit` y `$env:PLAYWRIGHT_CHANNEL='chrome'; npm run test:e2e`. No se inventó `npm run test`: no existe, y Vitest no está instalado. Se utilizó y amplió Playwright, ya presente.

Los tests usan identidades de ensayo: pytest sustituye la dependencia de identidad y Playwright utiliza el verificador HTTP real contra un emisor local de pruebas. Ambos usan SQL real sobre SQLite desechable. **No verifican autenticación Supabase real, RLS efectivo como conductor ni transacciones/concurrencia PostgreSQL.** La consulta remota sí comprobó conexión, extensiones, permisos, políticas y contadores, sin escrituras.

### Ejecuciones incrementales y limitaciones

- Línea base: 110 tests backend aprobados. Build inicialmente bloqueado por permisos de esbuild en sandbox; aprobado al ejecutarlo con acceso local suficiente.
- Primera corrida de los 29 casos nuevos: 8 fallos/21 aprobados; se corrigieron un helper de prueba con argumento repetido y la afinidad UUID de SQLite para el actor del historial. Posteriormente pasó completa.
- La primera suite E2E de seis casos falló al iniciar el Chromium ausente; no se declaró validación funcional de ese intento. Se ejecutó con el Chrome instalado y pasó.
- Un intento del nuevo flujo E2E tuvo 1 fallo/1 aprobado por solicitar entregas antes de esperar la confirmación del despacho. La prueba ahora espera y verifica su respuesta; ambos flujos pasaron.
- Al añadir la FK pedido–ruta hubo una corrida con 31 fallos/112 aprobados por orden de inserción padre/asignación. Se corrigió el `flush` dentro de la misma transacción, se aprobaron tres pruebas focalizadas y se volvió a ejecutar la suite completa final indicada arriba.
- Permanece una advertencia de deprecación Starlette/TestClient/httpx. No se sustituyó una dependencia funcional solo para ocultarla. Las dos advertencias frontend de Fast Refresh tampoco impiden construir.
- La cobertura registrada es 74%; no demuestra cobertura completa de ramas ni reemplaza las pruebas PostgreSQL pendientes.

### Rendimiento y eficiencia

La prueba prepara 150 pedidos y 15 vehículos/conductores, genera 15 rutas mediante el endpoint real, comprueba que cada pedido aparece una sola vez y reoptimiza las 15 rutas secuencialmente. La última ejecución registró **158.825 ms para generar y 556.661 ms para reoptimizar las 15 rutas** en conjunto. Son tiempos con cobertura y SQLite/TestClient, excluyendo preparación de fixtures. No son p95 ni una prueba de carreteras, tráfico, red remota o carga concurrente; las coordenadas del conjunto de prueba son cercanas y factibles.

Se redujeron solicitudes HTTP duplicadas, se mantuvo una consulta agregada sin N+1 por informe, se prepararon índices y el frontend descarta respuestas antiguas al cambiar filtros. El bundle principal pasó de 456.84 a 451.04 kB y Sostenibilidad de 26.33 a 16.45 kB en las compilaciones observadas. No se atribuye a esas cifras una garantía de latencia del servicio remoto.

## E. Problemas pendientes

| Problema | Historia | Prioridad | Causa | Solución / información necesaria |
|---|---|---|---|---|
| Acceso REST operativo omite FastAPI | Todas | P0 | GRANT y políticas `authenticated` abiertas en PostgreSQL real. | Autorizar, aplicar y verificar `20261026150000_secure_api_access.sql`; comprobar acceso de conductor/operador y perfil propio mediante identidad real. |
| Esquema remoto incompatible con código actual | Todas | P0 | Faltan columnas/tablas de Sprint 4. | Probar migraciones en copia desechable, respaldo y autorización; aplicar octubre seguridad/integridad y luego `20261129000000_sprint4_audit_and_sustainability.sql`; validar FK/CHECK y rol SQL servidor. |
| Integridad sin restricciones suficientes | US-015, US-021–024 | P1 | Falta migración de octubre y relación pedido–ruta. | Ejecutar/validar migraciones preparadas. Los 8 contadores de grupos duplicados y 7 de referencias huérfanas revisados dieron cero, pero no certifican todos los datos. |
| Persistencia nueva, RLS y concurrencia PostgreSQL sin prueba | Todas | P1 | No hubo autorización para modificar base/infraestructura remota; Docker daemon no disponible. | Entorno PostgreSQL/Supabase desechable y cuentas de prueba por rol; ejecutar flujos reales, rollback, bloqueo concurrente y permisos. |
| Tarifas/fuentes/umbrales/alternativas reales ausentes | US-021–024 | P1 | No se proporcionaron parámetros aprobados ni respaldo de mediciones. | Equipo debe aportar tarifas con fecha/fuente, factores kg CO₂/km por vehículo y alcance, rendimiento, costos, meta y proveedores/factores/precios de compensación. Configurarlos en la UI. |
| Rutas históricas o seed sin metodología verificable | US-021–024 | P1 | Métricas previas sin snapshot; migración de demostración en carpeta histórica. | Determinar procedencia con el equipo; no ejecutar el seed ni certificar esas cifras. No borrar/corregir históricos sin autorización. Reoptimizar únicamente planes sin iniciar, con datos respaldados. |
| Replanificación durante operación / distribución entre rutas | US-015 | P1 | El modelo actual no representa posición actual, paradas fijadas ni política de redistribución. | Definir operación segura con el equipo y aportar estado/posición fiables antes de implementar replanificación de rutas iniciadas. La versión local protege esas rutas. |
| Costos eléctricos y GNC | US-022 | P1 | No hay consumo/tarifa en kWh, m³ u otra unidad correspondiente. | Proporcionar modelo y parámetros documentados; no convertirlos a litros por suposición. |
| PostGIS ausente | Arquitectura | P2 | No está instalada la extensión ni hay geometrías/consultas PostGIS. | Confirmar el alcance geoespacial y preparar migración revisada de extensión/SRID si es requisito obligatorio. No instalar infraestructura externa sin autorización. |
| Disponibilidad 99.5% y rendimiento remoto | Transversal | P1 | Sin ventana operativa acordada ni mediciones de servicio. | Definir horario/SLO; medir disponibilidad, p95, fallos y prueba 150/15 con PostgreSQL y carga representativa. |
| Cuentas de demostración históricas | Seguridad | P1 | Script histórico con contraseña compartida. | Responsable de identidad debe comprobar si existen, deshabilitarlas/rotarlas antes de exponer el sistema; no se usaron ni modificaron cuentas remotas. |
| Estado Git y empaquetado | Repositorio | P2 | `git status` falla por acceso a un ancestro; existen dependencias/cachés locales de desarrollo. | Restaurar acceso al checkout y comprobar archivos realmente versionados. No entregar `node_modules`, `.venv`, `dist`, `.env` ni temporales dentro de un paquete fuente. |

### Seguridad del repositorio

Existe `.gitignore`; se añadió exclusión de cachés Ruff. `node_modules` y `.venv` existen localmente y se utilizaron para las verificaciones: están ignorados, pero no se pudo certificar su ausencia del índice Git. No se eliminaron los entornos necesarios ni los artefactos previos del usuario.

Un escaneo de patrones sobre **130 archivos de código/documentación/migraciones/scripts** no encontró bloques de clave privada, URLs de PostgreSQL con contraseña ni JWT `service_role`. Se excluyeron `.env`, dependencias y artefactos generados. No constituye una auditoría exhaustiva de secretos ni del historial Git. No se imprimieron credenciales.

`pip-audit` detectó inicialmente `opentelemetry-api 1.45.1`; se fijó e instaló localmente **1.45.2**, compatible con el requisito de FastAPI. El [aviso oficial GHSA-mf5v-w3w3-f6cg](https://github.com/open-telemetry/opentelemetry-python/security/advisories/GHSA-mf5v-w3w3-f6cg) identifica esa versión corregida. `pip check` y la auditoría posterior pasaron. No se afirma que el proyecto hubiera sido explotado.

## F. Evaluación de cierre

1. **¿Se puede considerar terminado el Sprint 4? No.** Persisten bloqueos P0 de seguridad y esquema remoto y falta aceptación integral PostgreSQL.
2. **¿Las cinco historias cumplen todos sus criterios? No.** La matriz distingue implementación local, carencias funcionales/de datos y verificación remota pendiente.
3. **¿Frontend y backend están integrados correctamente? Sí en los flujos locales ejecutados.** No está validada su operación completa con el Supabase actual; requiere las migraciones.
4. **¿La información se almacena y consulta correctamente? Verificado en SQLite aislado con FK/rollback y recarga.** PostgreSQL respondió a consultas de solo lectura, pero no se probaron escrituras del Sprint 4 ni su historial allí.
5. **¿Está preparado para una demostración funcional? Sí para la demostración local automatizada con datos identificados de ensayo; no para una demostración operativa real con la base actual.** No presentar los datos del emisor/fixtures locales como información de DistriRápido.
6. **¿Qué corregir antes de entrega?** Aplicar/verificar migraciones autorizadas; configurar datos respaldados; comprobar roles/RLS, persistencia y concurrencia reales; resolver alcance de replanificación en curso, costos GNC/eléctricos y PostGIS; medir los objetivos operativos.

## G. Recomendación final

**NO APROBADO: REQUIERE CORRECCIONES.**

La implementación local mejoró y pasó las verificaciones ejecutadas, pero la evidencia de PostgreSQL demuestra que la seguridad y la estructura necesarias todavía no están desplegadas. Dar cierre con esas condiciones confundiría una demostración de ensayo con aceptación operativa.

El siguiente paso que requiere autorización es **aplicar cambios a la base remota**. La solicitud original autoriza correcciones locales reversibles y exige confirmación para modificar infraestructura externa. El conjunto concreto para revisar está documentado en `docs/SPRINT_4_OPERACION.md`; no incluye ejecutar seeds, eliminar datos ni instalar PostGIS automáticamente. Después de autorizarlo, todavía deberán ejecutarse las pruebas PostgreSQL y completarse los parámetros/decisiones pendientes antes de reconsiderar el cierre.
