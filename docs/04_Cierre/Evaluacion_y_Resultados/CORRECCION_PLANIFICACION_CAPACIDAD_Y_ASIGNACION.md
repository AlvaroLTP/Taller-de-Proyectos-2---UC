# Corrección de la selección de planificación — 29/11/2026

Se reprodujo la selección reportada mediante consultas de solo lectura y el motor existente, sin guardar rutas reales ni modificar pedidos o asignaciones.

## Diagnóstico del caso reportado

- PED-0001: 10 kg y **10 m³**, pendiente y sin ruta, entrega 09:00–12:00.
- VEH-013: **8.5 m³**, insuficiente para ese pedido indivisible.
- El conductor seleccionado tiene asignado **VEH-016**, no VEH-013.
- VEH-016: **22 m³**; con esa selección la validación y el motor devuelven un plan válido. La comprobación no persistió rutas.

El rechazo era correcto para la combinación inicial. La interfaz tenía un defecto: las advertencias de capacidad solo se renderizaban si también existían restricciones especiales. Un pedido sin esas restricciones ocultaba el motivo de capacidad insuficiente y el mensaje genérico no identificaba el conflicto de asignación.

## Cambios

- Backend: errores específicos con volumen/peso requerido, capacidad efectiva y vehículo asignado al conductor. Se mantienen las restricciones de capacidad, horarios y asignaciones.
- Motor existente: selecciona entre vehículos compatibles priorizando los que pueden transportar pedidos pendientes, en lugar de quedarse con el primero aunque sea demasiado pequeño. No es un segundo motor ni una garantía de óptimo global.
- Frontend: muestra kg/m³ por pedido, kg/m³ de capacidad por vehículo y vehículo asignado por conductor; muestra advertencias de capacidad por sí solas y errores persistentes.
- Botón **Usar vehículos asignados**: selecciona los vehículos disponibles ya vinculados a los conductores seleccionados. No modifica esas asignaciones en PostgreSQL.
- Recursos de mantenimiento/no disponibles o asignados a rutas activas de esa fecha no se presentan como disponibles. Se limpian las selecciones al cambiar fecha o terminar la generación.

Para reproducir el caso con los registros actuales: seleccionar el pedido y el conductor, pulsar **Usar vehículos asignados** y después **Generar planificación**. Si se quiere utilizar otro vehículo, cambiar la asignación desde Conductores y comprobar que tenga capacidad suficiente.

## Verificación

168 pruebas backend aprobadas, incluidas las regresiones de capacidad/asignación y selección de un vehículo compatible mayor. TypeScript, lint y build aprobados. La primera ejecución de la prueba de navegador falló por un selector que no contemplaba las iniciales antes del nombre del conductor; se corrigió el selector para comprobar el flujo real.

La repetición de la prueba de navegador pasó: mostró las advertencias, verificó el rechazo detallado, seleccionó el vehículo asignado mediante el botón y generó/persistió la ruta en SQLite desechable con el vehículo y pedido correctos. La ruta de ensayo se canceló al terminar. El backend local se reinició con las correcciones.
