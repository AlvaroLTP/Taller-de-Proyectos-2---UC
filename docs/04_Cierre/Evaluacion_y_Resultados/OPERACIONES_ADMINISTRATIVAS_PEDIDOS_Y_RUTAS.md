# Operaciones administrativas de pedidos y rutas

Actualización solicitada por el usuario el 29/11/2026. Reemplaza la restricción anterior de los botones de edición/eliminación para pedidos asignados o procesados.

## Autoridad y acceso

Administradores y operadores autenticados pueden editar o eliminar pedidos en cualquier estado mediante acciones administrativas con motivo obligatorio. Los conductores no pueden acceder a estas acciones. No se alteraron cuentas, perfiles, autenticación ni permisos REST de Supabase.

Los endpoints normales conservan su restricción de pedidos pendientes sin asignar. Los consumidores frontend utilizan los endpoints administrativos cuando el pedido ya está asignado o procesado. Así no se convierte una petición normal con datos desactualizados en una corrección extraordinaria silenciosa.

| Endpoint | Operación |
|---|---|
| `PATCH /api/v1/orders/{id}/administrative` | `{reason, changes}`. Valida los cambios, retira el pedido de la ruta y lo devuelve a Pendiente sin asignar. Archiva su estado anterior, incluidas fechas/incidencias si se corrige una entrega procesada. No admite inyectar estado ni asignaciones. |
| `DELETE /api/v1/orders/{id}/administrative` | `{reason}`. Elimina el pedido, actualiza paradas/contadores y conserva su contenido anterior en el historial. |
| `POST /api/v1/routes/{id}/cancel` | `{reason}`. Cancela una ruta pendiente, en preparación o iniciada. Libera pedidos sin completar como Pendiente sin asignación. Los pedidos ya procesados conservan su asociación como historial. Repetir una cancelación es idempotente. |

## Consistencia e historial

Se bloquean recursos, ruta y pedidos antes de modificar. Los cambios, retirada de paradas y revisión se confirman en una sola transacción. Si una edición no es válida o falla la persistencia, se revierte todo.

- Eliminar/retirar el último pedido cancela automáticamente la ruta vacía.
- Las paradas restantes se reconstruyen a partir de pedidos existentes y sus posiciones se renumeran.
- `route_revisions` conserva usuario, motivo, acción, contenido anterior/posterior y duración. Se incrementa la versión de la ruta.
- Las métricas previas no se presentan como un nuevo cálculo de un recorrido iniciado. Se conservan en el historial y se invalidan para reportes y vistas hasta revisar/replanificar cuando corresponda.
- Las rutas canceladas dejan de bloquear los recursos para planificaciones/asignaciones posteriores. No se modifica arbitrariamente una indisponibilidad por mantenimiento u otra causa.

## Interfaz

En Pedidos, «Editar» y «Eliminar» están habilitados para administración/operaciones incluso si el pedido está en ruta. El formulario explica la retirada y vuelta a Pendiente y solicita motivo. La eliminación pide confirmación y motivo cuando es administrativa. El Estado del formulario es texto de solo lectura, sin flecha.

El detalle de una ruta activa incluye «Cancelar ruta» y un diálogo con motivo. El nuevo estado se muestra como «Cancelada». El historial ahora se denomina «Historial de cambios» para incluir tanto reoptimización como correcciones administrativas.

## Migración aplicada

`Frontend/supabase/migrations/20261129010000_route_cancellation.sql` amplía y valida únicamente la restricción `route_status` para admitir `cancelled`. Se aplicó transaccionalmente en el PostgreSQL configurado; no cambia permisos ni elimina registros. Constancia: `SPRINT_4_CANCELACION_HABILITADA.json`.

Los contadores se conservaron en 2 pedidos y 2 rutas al aplicar el cambio. No se ejecutó una eliminación administrativa real como parte del despliegue: el usuario puede utilizar los botones con su sesión autenticada.

## Verificación

Suite backend: 166 casos aprobados, incluidos 14 nuevos de operaciones administrativas. Se comprobaron las seis situaciones de edición, borrado de pedidos en ruta con actualización de paradas/cancelación de ruta vacía, cancelación con entregas ya procesadas, replanificación de recursos liberados, rechazo a conductores, motivos obligatorios y rollback de entradas inválidas.

Los flujos nuevos de crear/editar/eliminar un pendiente y de eliminar/editar pedidos en ruta y cancelar una ruta iniciada pasaron en Chrome con FastAPI y SQLite desechable. TypeScript, ESLint y build aprobados; permanecen las dos advertencias anteriores de Fast Refresh.

La suite completa final de navegador pasó **10/10 casos, sin fallos ni omisiones**, incluyendo regresiones de planificación, despacho, entregas, roles y sostenibilidad. El backend local se reinició y publicó los endpoints nuevos; interfaz y readiness respondieron 200.
