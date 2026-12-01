# Cambios de EcoLogística del 29 de noviembre de 2026

**Sistema:** EcoLogística Lima de DistriRápido. **Fecha operativa:** 29/11/2026. **Zona horaria:** America/Lima, UTC−5.

El sistema quedó ejecutándose con el esquema actualizado, operaciones administrativas sobre pedidos y rutas, planificación con origen, cuentas de acceso para choferes, reportes ambientales y una carga de módulos optimizada. La validación final registró **216 pruebas backend y 15 pruebas de navegador aprobadas**.

Este registro consolida los cambios de la jornada y sus comprobantes. Algunos archivos de evidencia tienen fecha UTC del 30/11; corresponden todavía al 29/11 en Lima. El origen provisional y los parámetros ambientales de demostración se configuraron por solicitud expresa del usuario y se identifican como tales en la aplicación.

## Resumen de los cambios

| Área | Problema o necesidad | Resultado |
| --- | --- | --- |
| Auditoría del Sprint 4 | Comprobar integración, persistencia, seguridad y cálculos | Diagnóstico, correcciones, pruebas y registro de limitaciones de aceptación |
| Arranque y PostgreSQL | Errores de carga y esquema incompatible | Migraciones aplicadas, contratos de lectura comprobados y backend disponible |
| Pedidos | Estado inicial vacío y restricciones al editar o eliminar pedidos asignados | Estado Pendiente de solo lectura y acciones administrativas con motivo e historial |
| Rutas | Cancelación rechazada y dificultad para finalizar | Cancelación de rutas iniciadas y procedimiento de cierre por resultados de entrega |
| Planificación | Rechazo poco explicativo de combinaciones no factibles | Advertencias de kg/m³, asignaciones visibles y selección de vehículos compatibles |
| Recorrido | Una entrega producía 0 km al omitirse la salida | Origen configurable, ida hasta la primera entrega y regreso opcional |
| Conductores | La ficha operativa no creaba un usuario | Alta de cuenta con correo y contraseña, vinculada al rol de chofer |
| Sostenibilidad | Reporte vacío por fechas y métricas incompletas | Ayudas de filtrado, cálculos backend y valores de demostración autorizados |
| Rendimiento | Descargas repetidas al entrar y guardar cambios | Una solicitud inicial, consulta agrupada y actualización de datos afectados |

## Auditoría y puesta en marcha

Se revisaron frontend React/TypeScript, backend FastAPI, modelos SQLAlchemy, autenticación de Supabase, esquema PostgreSQL, migraciones y pruebas existentes. La auditoría del Sprint 4 abarcó reoptimización, sostenibilidad, costos, emisiones y propuestas de compensación.

Se centralizaron los cálculos ambientales en FastAPI y se corrigió la presentación de cifras sin respaldo. Los precios, factores y objetivos requieren procedencia; posteriormente se incorporó un modo explícito de demostración para los valores de prueba solicitados durante la jornada.

El backend distingue errores de conexión de errores de esquema, incluidos los códigos PostgreSQL `42703` y `42P01`. Se corrigió el prechequeo del ejecutor de migraciones, que confundía una clave foránea que debía reemplazarse con un estado ya migrado. Las comprobaciones y transacciones evitan continuar con una aplicación incompleta.

La conexión conserva compatibilidad con el pooler de Supabase mediante la configuración de sesiones y cachés de sentencias de asyncpg. Se prepararon herramientas de arranque, comprobación de configuración, prechequeo de base y verificación de contratos. El arranque en segundo plano guarda PID y logs y comprueba que el proceso pertenece al entorno virtual antes de reiniciarlo.

Las comprobaciones de disponibilidad finales respondieron **HTTP 200** en el frontend y en `/health/ready`. Las direcciones de desarrollo son `http://localhost:5173` y `http://localhost:8000`.

Referencias: [auditoría del Sprint 4](../SPRINT_4_AUDITORIA_Y_CIERRE.md), [diagnóstico inicial](SPRINT_4_DIAGNOSTICO_INICIAL.md) y [comprobación de arranque](SPRINT_4_VERIFICACION_ARRANQUE.json).

## Migraciones aplicadas

Se aplicaron cinco migraciones en el PostgreSQL configurado. Las dos primeras tienen nombres de octubre, pero sus comprobantes de aplicación corresponden a esta jornada.

| Migración | Cambio persistente | Comprobante |
| --- | --- | --- |
| `20261026150000_secure_api_access.sql` | Restricción del acceso REST directo a tablas operativas y conservación de lectura del perfil propio | [Aplicación de las tres primeras migraciones](SPRINT_4_MIGRACIONES_EJECUTADAS.json) |
| `20261026151000_data_constraints.sql` | Restricciones, referencias e índices de integridad | Mismo comprobante |
| `20261129000000_sprint4_audit_and_sustainability.sql` | Versiones y metodología de rutas, historial, configuración ambiental y relación UUID pedido–ruta | Mismo comprobante |
| `20261129010000_route_cancellation.sql` | Estado `cancelled` admitido por la restricción de rutas | [Cancelación habilitada](SPRINT_4_CANCELACION_HABILITADA.json) |
| `20261129020000_route_origin.sql` | Columna opcional `parameters.depot` de tipo JSONB | [Origen habilitado](SPRINT_4_ORIGEN_HABILITADO.json) |

Las tres primeras se confirmaron en una transacción, con **21 restricciones validadas**. Se comprobaron cantidades antes y después de cada intervención:

- Primer grupo: coincidieron los recuentos de clientes, conductores, notificaciones, pedidos, parámetros, perfiles, rutas y vehículos; entre ellos, 6 pedidos y 2 rutas.
- Cancelación: se conservaron 2 pedidos y 2 rutas.
- Origen: se conservaron 1 pedido, 3 rutas y 1 fila de parámetros.

Esos recuentos son fotografías de momentos distintos. Los cambios posteriores hechos desde la aplicación no deben confundirse con eliminaciones producidas por una migración. La carpeta conserva archivos históricos de cuentas y rutas simuladas; no se deben ejecutar todos los SQL indiscriminadamente ni repetir las migraciones de ejecución única.

La [guía de operación](SPRINT_4_OPERACION.md) describe el orden y las condiciones de instalación. Los scripts [`apply-sprint4-migrations.py`](../scripts/apply-sprint4-migrations.py) y [`apply-route-origin.py`](../scripts/apply-route-origin.py) contienen las operaciones revisables correspondientes.

## Pedidos y acciones administrativas

El formulario de un pedido nuevo muestra **Pendiente** como texto de solo lectura, sin flecha de selección. El usuario no puede introducir por ese formulario un estado de entrega o una asignación arbitraria.

Administradores y operadores disponen de edición y eliminación de pedidos asignados o procesados mediante acciones administrativas. Estas requieren motivo y conservan el contenido anterior en el historial. El CRUD normal mantiene sus condiciones para pedidos pendientes sin asignar.

Al editar administrativamente se retira el pedido de su ruta y vuelve a Pendiente, sin asignación, para corregirlo y planificarlo de nuevo. Al eliminarlo se actualizan paradas, posiciones y contadores. Retirar el último pedido cancela una ruta vacía. Las métricas afectadas se invalidan para su revisión y sus valores anteriores permanecen en el historial.

Se mantienen bloqueos y transacciones para confirmar el cambio de pedido, la actualización de ruta y su revisión de forma coherente. El frontend conserva los botones de edición y eliminación para personal autorizado y explica las consecuencias antes de la acción.

Implementación principal: [`orders.py`](../Backend/app/api/routes/orders.py), [`administrative_service.py`](../Backend/app/services/administrative_service.py) y [`OrdersPage.tsx`](../Frontend/src/pages/admin/OrdersPage.tsx). Detalle: [operaciones administrativas](OPERACIONES_ADMINISTRATIVAS_PEDIDOS_Y_RUTAS.md).

## Cancelación reoptimización y cierre de rutas

### Cancelación administrativa

Se habilitó cancelar una ruta pendiente, en preparación o iniciada con motivo obligatorio. Los pedidos sin completar vuelven a Pendiente y quedan libres para editarse, eliminarse o planificarse de nuevo. Los pedidos procesados conservan su relación histórica. Una ruta cancelada deja de bloquear sus recursos; se respeta la indisponibilidad por otras causas.

Repetir la cancelación es idempotente. La interfaz muestra el estado Cancelada y el historial reúne reoptimizaciones y correcciones administrativas.

### Reoptimización con historial

Se añadió un flujo para incorporar o cancelar pedidos y modificar carga, prioridad, dirección, coordenadas y ventanas antes de iniciar la ruta. También permite sustituir recursos compatibles. Se valida el conjunto completo y se utiliza la versión esperada para rechazar modificaciones concurrentes desactualizadas.

Las operaciones válidas se confirman con una nueva versión y una revisión con estado anterior, posterior, actor, motivo y duración. Los fallos preservan el plan y los pedidos previos y quedan registrados. La reoptimización sigue limitada a rutas pendientes o en preparación.

Implementación: [`reoptimization_service.py`](../Backend/app/services/reoptimization_service.py), [`ReoptimizationEditor.tsx`](../Frontend/src/components/ReoptimizationEditor.tsx) y [`RouteHistory.tsx`](../Frontend/src/components/RouteHistory.tsx).

### Procedimiento para finalizar

El mensaje **Quedan entregas pendientes** indica que algún pedido no tiene resultado terminal. Marcar el último pedido como entregado no cierra automáticamente su ruta.

1. El chofer registra cada resultado en **Mis entregas**, con **Marcar como entregada** o **No se pudo entregar** y su motivo.
2. Administrador u operador también pueden registrar resultados desde **Pedidos → Cambiar estado**.
3. Si todos los pedidos están entregados, operaciones pulsa **Finalizar ruta** en el detalle.
4. Si existen resultados de no entrega o cancelación, todos deben estar resueltos y el cierre corresponde a **Con incidencias**, cuyo botón actual se denomina **Reportar incidencia**.

La API permite transiciones de ruta al conductor asignado dentro de su alcance; la pantalla actual del chofer se concentra en registrar entregas y la de operaciones expone los botones de cierre. El mapa y los minutos estimados no registran entregas automáticamente.

## Planificación y selección de recursos

Se corrigió la explicación de planes no factibles y la elección inicial de vehículo compatible. En el caso investigado, un pedido de **10 m³** se intentaba asignar a un vehículo de **8.5 m³**, distinto del vehículo vinculado al conductor. La alternativa asignada tenía **22 m³** y el motor comprobó su factibilidad mediante una lectura sin guardar rutas de diagnóstico.

La pantalla muestra peso y volumen de pedidos, capacidades de vehículos y asignaciones de conductores. Las advertencias de capacidad se muestran aunque no existan otras restricciones especiales. El botón **Usar vehículos asignados** selecciona recursos ya vinculados y disponibles, sin modificar la asignación en la base.

El motor prioriza entre vehículos compatibles los que pueden transportar los pedidos pendientes. La validación conserva límites de peso, volumen, entregas, distancia, turnos, ventanas y disponibilidad. Se excluyen recursos ocupados en rutas activas de la fecha y se limpian selecciones al cambiar de día o terminar la generación. Los rechazos no guardan planes parciales.

Implementación: [`optimization_service.py`](../Backend/app/services/optimization_service.py), [`route_validation_service.py`](../Backend/app/services/route_validation_service.py) y [`PlanningPage.tsx`](../Frontend/src/pages/admin/PlanningPage.tsx). Caso y comprobaciones: [corrección de capacidad y asignación](CORRECCION_PLANIFICACION_CAPACIDAD_Y_ASIGNACION.md).

## Origen y cálculo del recorrido

Se sustituyó el cálculo que solo medía distancias entre entregas por un recorrido con origen configurable:

**Punto de inicio → primera entrega → siguientes entregas → regreso opcional.**

Se añadieron nombre, latitud, longitud y opción de regreso en Parámetros operativos. Las coordenadas se validan y la ubicación aparece en el mapa de la ruta. Los límites de distancia, duración y turno reservan también el retorno cuando está activado; la ventana del cliente limita su atención, no el regreso posterior.

El tiempo estimado combina viaje con velocidad configurada, espera y atención. La atención reserva 10 minutos normalmente y 20 para casos especiales. Las restricciones de almuerzo y las ventanas se mantienen.

El origen y el método quedan guardados en la versión de la ruta. Cambiar los parámetros se aplica a nuevas planificaciones o reoptimizaciones permitidas. Una ruta antigua sin origen no se reconstruye automáticamente. El aviso de trayecto sin calcular evita interpretar como traslado real los 0 km de una sola parada sin salida definida.

### Origen provisional configurado

| Campo | Valor |
| --- | --- |
| Nombre | Base de pruebas — Lima |
| Latitud | `-12.060278` |
| Longitud | `-77.041389` |
| Regreso al origen | Desactivado |

Es una referencia de demostración en Plaza Bolognesi, elegida y autorizada durante la sesión. Debe reemplazarse por la entrada real del almacén para una operación representativa. Las distancias son geográficas mediante Haversine; el mapa es un esquema sin carreteras, tráfico real ni seguimiento GPS.

Implementación: [`parameter.py`](../Backend/app/schemas/parameter.py), [`ParametersPage.tsx`](../Frontend/src/pages/admin/ParametersPage.tsx) y [`RouteMap.tsx`](../Frontend/src/components/ui/RouteMap.tsx). Detalle: [recorrido desde el origen](SPRINT_4_ORIGEN_RECORRIDO.md).

## Cuentas de acceso para choferes

El formulario de conductor permite crear su ficha y una cuenta de acceso juntos. Para administradores, **Crear cuenta de acceso del chofer** está activado inicialmente y solicita correo, contraseña y confirmación. Desactivarlo crea únicamente la ficha. Los conductores existentes sin cuenta disponen de **Crear cuenta de acceso**, y la tabla distingue Sin cuenta de Cuenta vinculada.

La contraseña admite entre 8 y 128 caracteres. Se valida el correo y el backend fija el rol `driver`; el cliente no puede elegir otro rol. Solo el administrador puede crear cuentas. Los operadores conservan la gestión de fichas operativas.

La creación usa Supabase Auth desde el backend y vincula `profiles.id` con el usuario de Auth y `profiles.driver_id` con la ficha. Se confirma el correo para permitir el ingreso con la contraseña elegida. La sesión del administrador permanece activa y el chofer accede por la pantalla habitual.

Se incorporó `SUPABASE_SERVICE_ROLE_KEY` como secreto de configuración del servidor y un campo vacío en la plantilla. Tras configurarla el usuario, se verificó que Supabase la aceptaba mediante una consulta de lectura con **HTTP 200** y se reinició el backend. Su contenido no se incorpora a este registro ni al frontend.

Si falla la vinculación SQL se revierte y se intenta eliminar exclusivamente la identidad recién creada por esa petición. Un correo duplicado no provoca cambios en una cuenta existente. Los errores de validación no devuelven la contraseña ni el cuerpo enviado. Un timeout de Auth puede exigir revisar el resultado remoto antes de reintentar, porque Auth y PostgreSQL no comparten una transacción distribuida.

Implementación: [`driver_account_service.py`](../Backend/app/services/driver_account_service.py), [`profile.py`](../Backend/app/models/profile.py), [`DriversPage.tsx`](../Frontend/src/pages/admin/DriversPage.tsx) y [guía de cuentas](CUENTAS_DE_CONDUCTORES.md). La evidencia inicial de esa guía precede a la validación posterior de la clave.

## Reportes de sostenibilidad

Se trasladaron los cálculos al backend y se integraron periodos, comparación con el periodo anterior, detalle por ruta y versión, consolidados por vehículo y combustible, gráficos y descarga CSV. La consulta de rutas y entregas se agrega sin ejecutar una consulta por cada ruta del informe.

Las fórmulas principales son:

- **CO₂ estimado:** distancia en km × factor del vehículo en kg CO₂/km conservado en la versión de ruta.
- **Consumo estimado:** distancia en km ÷ rendimiento en km/L, cuando el combustible y sus unidades lo permiten.
- **Combustible:** litros estimados × precio por litro.
- **Costo total:** combustible + km × mantenimiento por km + cargo por ruta.
- **Cumplimiento:** emisiones comparadas con el umbral configurado.
- **Compensación propuesta:** emisiones × porcentaje objetivo; las unidades se redondean hacia arriba según la capacidad de la alternativa.

El factor por litro de parámetros operativos no se vuelve a multiplicar sobre un factor ya expresado por kilómetro. Los informes usan las tarifas vigentes al consultar; no representan facturas históricas. Las comparaciones sin periodos suficientes y los parámetros desconocidos se mantienen sin resultado, en lugar de inventar registros previos o sustituirlos por cero.

### Corrección del filtro de fechas

La ruta finalizada investigada tenía fecha **30/11/2026**, mientras el reporte terminaba el **29/11/2026**. El filtro usa la fecha de planificación de la ruta. Al ampliar el periodo se comprobaron una ruta, una entrega y 3.045 km estimados.

Se añadieron el aviso de una ruta finalizada fuera del periodo, **Ver última ruta finalizada**, explicación de rutas aún en curso y acceso para incluirlas con Todas. Los indicadores vacíos distinguen **Sin rutas en el filtro** de **Sin datos suficientes**. Los avisos de fuentes y costos explican los parámetros que faltan.

### Valores predeterminados de demostración

Por solicitud posterior del usuario se guardaron estos valores, completando solo campos faltantes y conservando configuraciones previas, incluidos importes cero:

| Parámetro | Valor ilustrativo |
| --- | --- |
| Diésel | S/ 5.00 por litro |
| Gasolina e híbrido | S/ 5.50 por litro |
| Mantenimiento | S/ 0.25 por km |
| Cargo adicional | S/ 2.00 por ruta |
| Umbral ambiental | 5 kg de CO₂ por ruta |
| Objetivo de compensación | 100%, exclusivamente propuesto |
| Alternativa de prueba | Crédito ilustrativo de 1000 kg, S/ 40 por unidad |

Los valores tienen procedencia explícita de **DEMOSTRACIÓN**. No acreditan tarifas comerciales, mediciones o contratación de compensaciones. La pantalla y el CSV incluyen la identificación del modo de demostración.

`use_demo_defaults` permite usar el factor numérico guardado en una ruta sin fuente documental para un cálculo identificado de prueba. La sustitución de la fuente se realiza en una copia del reporte: no cambia la versión, el factor ni el historial almacenado. Se puede desactivar desde Parámetros ambientales. Los importes que sigan siendo de demostración conservan su identificación.

### Resultado comprobado después de configurar

Para el periodo 01/11/2026–30/11/2026, con Finalizadas, se obtuvo:

| Indicador | Resultado |
| --- | --- |
| Rutas finalizadas | 1 |
| Entregas completadas | 1 |
| Distancia geográfica | 3.045 km |
| CO₂ estimado de demostración | 0.77 kg |
| Consumo estimado | 0.287 L |
| Combustible de demostración | S/ 1.44 |
| Mantenimiento de demostración | S/ 0.76 |
| Cargo adicional de demostración | S/ 2.00 |
| Costo total de demostración | S/ 4.20 |

El cumplimiento del umbral de prueba fue 100% para esa ruta evaluada. Esta cifra corresponde al umbral ilustrativo de 5 kg, no a una certificación ambiental externa.

Implementación: [`sustainability_service.py`](../Backend/app/services/sustainability_service.py), [`sustainability_defaults.py`](../Backend/app/services/sustainability_defaults.py), [`SustainabilityPage.tsx`](../Frontend/src/pages/admin/SustainabilityPage.tsx) y [`EnvironmentalSettings.tsx`](../Frontend/src/components/EnvironmentalSettings.tsx). Comprobantes: [aplicación de valores](SOSTENIBILIDAD_PREDETERMINADOS_APLICADOS.json), [verificación del reporte](SOSTENIBILIDAD_PREDETERMINADOS_VERIFICADOS.json) y [guía de demostración](SOSTENIBILIDAD_VALORES_DE_DEMOSTRACION.md).

## Optimización de rendimiento

La carga inicial pasó de ocho solicitudes a FastAPI a una mediante `GET /api/v1/bootstrap`. El endpoint permite solicitar vehículos, conductores, clientes, pedidos, rutas, parámetros y notificaciones. Se eliminó de esa carga el reporte ambiental global que las pantallas no consumían.

En PostgreSQL, una sentencia con consultas agregadas devuelve los conjuntos solicitados y conserva sus filtros por rol. Se proyectan los campos de respuesta de la API. Las comprobaciones reales compararon los resultados con las lecturas anteriores para administrador, operador y chofer y coincidieron.

Al guardar registros simples, el estado se actualiza con la respuesta del servidor. Las operaciones que afectan pedidos, rutas o asignaciones consultan solo los conjuntos relacionados. Los horarios de conductores se derivan del estado actualizado. Se evita descargar todas las tablas después de cada entrega, cambio de parámetro o lectura de notificación.

Se reutilizan conexiones HTTPS de autenticación, manteniendo la comprobación de usuario y perfil en cada petición. Los GET idénticos comparten únicamente una solicitud en curso; los cambios y cambios de sesión permiten lecturas nuevas. Una clave de usuario, rol y conductor y versiones por conjunto de datos impiden aplicar respuestas antiguas sobre cambios recientes.

También se habilitaron compresión gzip de respuestas grandes y la precompilación normal de iconos de Vite. Se conservó la carga diferida de páginas.

| Medición | Antes | Después |
| --- | --- | --- |
| Lecturas iniciales del navegador a FastAPI | 8 | 1 |
| Recarga del conjunto inicial al navegar por 15 módulos | No se reutilizaba el esquema agrupado actual | 0 repeticiones del bootstrap en el recorrido probado |
| Mediana de lecturas a PostgreSQL, tres mediciones | 2300.44 ms | 1947.04 ms |

La reducción de la mediana fue aproximadamente **15.4%** en la lectura de base. Estas mediciones excluyen HTTP y autenticación y no son p95 ni garantía de tiempos bajo carga. El recorrido del navegador utilizó una base e identidad aisladas; sus 454 ms de carga inicial no se presentan como latencia del Supabase real.

Implementación: [`bootstrap.py`](../Backend/app/api/routes/bootstrap.py), [`AppContext.tsx`](../Frontend/src/store/AppContext.tsx), [`http.ts`](../Frontend/src/services/http.ts), [`auth.ts`](../Frontend/src/services/auth.ts), [`security.py`](../Backend/app/core/security.py) y [`vite.config.ts`](../Frontend/vite.config.ts). Detalle: [optimización de rendimiento](OPTIMIZACION_RENDIMIENTO.md). Evidencias: [medición de base](RENDIMIENTO_CARGA_AGRUPADA.json), [comparación por rol](RENDIMIENTO_DATOS_Y_ROLES.json) y [validación final](RENDIMIENTO_VALIDACION_FINAL.json).

## Seguridad y dependencias

La autorización operativa se mantiene en FastAPI y se restringió el acceso REST directo a las tablas operativas en las migraciones aplicadas. El conductor consulta sus asignaciones y los clientes asociados. Las cuentas de chofer requieren un perfil con vínculo válido; los cambios de rol no se aceptan como campos de un formulario de conductor.

Las claves y contraseñas se manejan en el backend mediante tipos de secreto y errores sin eco del contenido enviado. Los CSV protegen campos de texto frente a fórmulas importadas. La deduplicación de lecturas no es una caché persistente de autorización y la API conserva `Cache-Control: no-store`.

Durante la auditoría se actualizó la dependencia `opentelemetry-api` de 1.45.1 a 1.45.2. Las auditorías Python y npm de esa etapa no reportaron vulnerabilidades conocidas y `pip check` pasó. Estos resultados pertenecen a sus comprobantes; no implican un nuevo escaneo externo de dependencias en cada cambio posterior.

Referencias: [auditoría Python](auditoria-python.json), [auditoría npm](auditoria-npm.json) y [evidencia de la auditoría](SPRINT_4_EVIDENCIAS.json).

## Endpoints añadidos o ampliados

Las rutas de esta tabla requieren autenticación. Las operaciones administrativas y de configuración conservan sus controles por rol.

| Endpoint | Finalidad o ampliación |
| --- | --- |
| `GET /api/v1/bootstrap` | Lectura agrupada de recursos permitidos, con alcance por rol |
| `POST /api/v1/drivers/` | Campo opcional `account` para crear ficha y acceso; la cuenta exige administrador |
| `POST /api/v1/drivers/{id}/account` | Cuenta de un conductor existente, solo administrador |
| `PATCH /api/v1/orders/{id}/administrative` | Corrección con motivo y retirada de asignación |
| `DELETE /api/v1/orders/{id}/administrative` | Eliminación con motivo e historial |
| `POST /api/v1/routes/{id}/cancel` | Cancelación administrativa de ruta activa |
| `POST /api/v1/routes/{id}/reoptimize` | Cambios de pedidos y recursos con versión esperada |
| `GET /api/v1/routes/{id}/history` | Revisiones persistentes de cambios |
| `GET` y `PUT /api/v1/parameters/` | Origen opcional y regreso dentro de los parámetros |
| `GET /api/v1/sustainability/report` | Periodos, alcance, métricas, fuentes y consolidados |
| `GET /api/v1/sustainability/export` | CSV del reporte y sus parámetros |
| `GET` y `PUT /api/v1/sustainability/config` | Configuración ambiental y fuentes |
| `POST /api/v1/sustainability/config/demo-defaults` | Valores ilustrativos sin sustituir campos ya configurados |

## Pruebas y evidencias finales

| Comprobación | Resultado de la última etapa |
| --- | --- |
| Backend pytest | 216 aprobadas |
| Navegador Chrome Playwright | 15 aprobadas, 0 fallos, 0 omitidas; 46.0 s en entorno aislado |
| TypeScript | Aprobado |
| ESLint | Sin errores; dos avisos previos de Fast Refresh |
| Ruff | Aprobado |
| Compilación Vite | Aprobada |
| Lecturas agrupadas PostgreSQL | Coinciden con las anteriores para tres roles |
| Frontend y readiness del backend | HTTP 200 |

Las pruebas cubren generación, capacidad, horarios, asignaciones, origen y retorno, edición y eliminación administrativas, cancelación, resultados de entrega, cierre, historial, rollback, cuentas de chofer, alcance de acceso, fuentes ambientales, fórmulas, CSV y propuestas de compensación. Una prueba retrasa deliberadamente una respuesta y comprueba que dos entregas completadas no retroceden al llegar datos anteriores.

Las pruebas destructivas y de creación de usuarios automatizadas se ejecutan con SQLite e identidad desechables. Las comprobaciones de datos, esquema, configuración y rendimiento contra el PostgreSQL real se identifican en sus recibos. La clave administrativa real se validó por lectura; los ensayos automatizados de alta e ingreso de cuentas usaron el proveedor aislado.

Los recuentos anteriores de 143, 150, 166, 179, 198 y 203 casos son resultados de etapas intermedias. La cifra final de backend es 216; no deben sumarse ejecuciones repetidas. La cobertura cercana al 74% del informe inicial corresponde a su medición original y no se atribuye a la suite final.

Pruebas principales: [`Backend/tests`](../Backend/tests), [`Frontend/e2e`](../Frontend/e2e), [`test_bootstrap.py`](../Backend/tests/test_bootstrap.py), [`test_driver_accounts.py`](../Backend/tests/test_driver_accounts.py), [`test_sprint4.py`](../Backend/tests/test_sprint4.py) y [`performance.spec.ts`](../Frontend/e2e/performance.spec.ts).

## Operación y comprobaciones posteriores

Para cargar los cambios en el navegador, utilizar **Ctrl + F5**. Para reiniciar el backend desde la raíz:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/start-backend.ps1 -Background -Restart
```

Comprobación de configuración sin imprimir secretos y pruebas backend:

```powershell
& .\Backend\.venv\Scripts\python.exe scripts/validate-config.py
& .\Backend\.venv\Scripts\python.exe -m pytest Backend/tests -q
```

Desde `Frontend`, comprobar tipos, lint, compilación y navegador:

```powershell
npm run check
$env:PLAYWRIGHT_CHANNEL = 'chrome'
npm run test:e2e
```

[`scripts/check.ps1`](../scripts/check.ps1) reúne las verificaciones locales. Los scripts de diagnóstico y comparación de base requieren acceso al entorno correspondiente; los ejecutores de migraciones y configuración modifican ese entorno y deben usarse según sus instrucciones, no como parte de una comprobación rutinaria.

## Limitaciones y aceptación pendiente

El motor utiliza una heurística determinista y no garantiza un óptimo global. No incluye itinerarios por carreteras, GPS, tráfico real ni PostGIS. El origen configurado sigue siendo una referencia de pruebas. Las rutas iniciadas no se reoptimizan desde su posición actual.

Los precios, umbrales y alternativa de compensación predeterminados son ilustrativos. La compensación permanece como propuesta. Electricidad y GNC requieren modelos de consumo y tarifas con sus propias unidades. Los textos libres y la coordinación telefónica conservan las condiciones de revisión manual ya descritas en la operación del motor.

El cierre integral del Sprint 4 sigue condicionado a datos ambientales respaldados, aceptación operativa en PostgreSQL/Supabase con cuentas reales, validación de RLS y concurrencia del entorno, y comprobación de objetivos de disponibilidad y rendimiento bajo carga. Las correcciones y pruebas de hoy no sustituyen esa aceptación.

## Estado de los documentos anteriores

El [informe de auditoría](../SPRINT_4_AUDITORIA_Y_CIERRE.md) y los comprobantes conservan los diagnósticos y resultados de sus etapas. Para el estado consolidado al final de la jornada se utiliza este registro. En particular, quedaron superadas las notas iniciales sobre migraciones sin aplicar, origen sin configurar, clave administrativa ausente y ocho solicitudes de carga inicial.

El [README](../README.md) enlaza este registro como entrada para mantenimiento. La trazabilidad funcional se apoya en los archivos y evidencias enlazados; el acceso al estado Git del checkout no permitió certificar un inventario de cambios por commit.
