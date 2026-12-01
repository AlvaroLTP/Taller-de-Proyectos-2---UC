# Una entrega y distancia de recorrido pendiente

**Diagnóstico inicial:** el estado final de la jornada incluye origen configurable y una base provisional de demostración. Consultar [recorrido desde el origen](SPRINT_4_ORIGEN_RECORRIDO.md) y el [registro consolidado del 29/11/2026](REGISTRO_CAMBIOS_2026-11-29.md). El contenido siguiente conserva la explicación anterior a esa implementación.

29/11/2026. La implementación vigente calcula Haversine entre pedidos. No hay un almacén georreferenciado ni un servicio de carreteras/GPS configurado. Una sola entrega no tiene un tramo entre pedidos: el valor técnico almacenado es 0 km y el motor solo suma los minutos de atención. Eso no prueba que el traslado desde el almacén tenga cero distancia o emisiones.

Se corrigieron las vistas de planificación/lista/detalle para identificar ese caso como origen faltante y trayecto sin calcular. El tiempo se etiqueta como atención, se retira la leyenda de un depósito que no existe en el mapa y se informa que el esquema es estático. Los informes backend devuelven distancia/emisiones/costo total desconocidos (`null`) en ese caso, en lugar de publicar cero como total operativo. No se modifican versiones históricas para inventar kilómetros.

Para completar el cálculo faltan la dirección/coordenadas reales del almacén y la decisión de incluir o no el regreso. Incorporar el origen permitirá calcular una estimación desde/hacia el almacén; un recorrido por calles o GPS necesita su correspondiente integración y datos. No se añadieron coordenadas, distancias, movimiento ni emisiones simuladas como si fueran registros operativos reales.

Verificación: 169 pruebas backend aprobadas; TypeScript y lint aprobados; prueba de navegador de planificación/detalle aprobada, incluyendo aviso de origen faltante y tiempo identificado como atención. El backend local se reinició. No se alteraron rutas operativas ni sus métricas históricas.
