# Recorrido desde el punto de inicio — 29/11/2026

**Configuración posterior autorizada:** se guardó Base de pruebas — Lima, latitud `-12.060278`, longitud `-77.041389`, sin regreso. Es un origen provisional de demostración. Las menciones a origen pendiente en la comprobación inicial de este documento preceden a esa configuración. Ver el [registro consolidado](REGISTRO_CAMBIOS_2026-11-29.md).

En Parámetros operativos se puede guardar un origen real (nombre, latitud y longitud) y elegir si la ruta regresa al mismo punto. No se cargaron coordenadas de ejemplo en la base operativa.

Al generar o reoptimizar, el motor incluye origen → primera entrega → entregas siguientes → regreso opcional. Calcula distancia Haversine, tiempo estimado con la velocidad configurada, espera, atención y emisiones por kilómetro del vehículo. La estimación no sigue carreteras ni usa tráfico o GPS. La comprobación de turno, duración y distancia máxima reserva también el regreso; la ventana del cliente solo limita su entrega.

El origen y el método quedan guardados en environmental_basis de cada versión. Cambiar los parámetros no altera rutas existentes: se necesita reoptimizar una ruta pendiente/en preparación. El historial conserva el cálculo anterior. Sin origen se conserva el método parcial anterior y sus avisos, incluidos los indicadores desconocidos de una sola entrega.

Se aplicó únicamente la migración aditiva 20261129020000_route_origin.sql para parameters.depot (JSONB nullable). Se conservaron 1 pedido, 3 rutas y 1 fila de parámetros; no se cambiaron permisos, asignaciones ni coordenadas. Comprobante: SPRINT_4_ORIGEN_HABILITADO.json.

Verificación: 179 pruebas backend aprobadas; typecheck y ESLint aprobados (dos avisos previos de Fast Refresh); compilación aprobada; prueba Chrome planning.spec.ts aprobada. El ensayo del navegador guarda un origen exclusivamente en la base aislada, reoptimiza una ruta de una entrega, comprueba distancia/tiempo positivos y marcador del origen, y limpia la configuración. Las pruebas backend verifican ida, regreso, ventanas, turno, duración, distancia máxima, validación de coordenadas y snapshots inmutables antes/después de reoptimizar.

El backend local se reinició y respondió 200 en health/ready; el frontend respondió 200 y OpenAPI expone Depot y ParameterResponse.depot. Esto verifica el despliegue, sin crear rutas operativas de prueba ni suplir el origen real pendiente de configurar.
