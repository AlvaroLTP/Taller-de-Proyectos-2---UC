# Reporte sin resultados tras finalizar una entrega

Diagnóstico de solo lectura sobre la base configurada: el reporte ejecutado para 01/11/2026–29/11/2026 no incluye rutas finalizadas. Existe una ruta finalizada con fecha de planificación 30/11/2026, una entrega completada y distancia geográfica estimada de 3.045 km. Al ampliar el periodo hasta el 30/11, el servicio devuelve esos valores y 0.287 L estimados.

La otra ruta del 29/11 continúa en_route con una entrega aún en_route; no se alteraron sus estados ni se cerraron rutas automáticamente. Los filtros usan Route.date (fecha de planificación), no la fecha de pulsar el botón de entrega.

La versión de la ruta finalizada no contiene fuente documental del factor de emisión. Tampoco hay precios de combustible, mantenimiento, cargo adicional o umbral ambiental configurados. Por ello el reporte devuelve null en emisiones, costos y cumplimiento según las reglas existentes; no se inventaron fuentes, tarifas ni costos, ni se reescribieron snapshots de rutas terminadas.

Se mejoró la pantalla para explicar la fecha de la última ruta finalizada cuando está fuera del periodo vacío y ofrecer Ver última ruta finalizada. También avisa de rutas en curso en el periodo y permite verlas con Todas. Los indicadores de distancia y CO₂ muestran Sin rutas en el filtro cuando el resultado está vacío. Los avisos distinguen falta de fuentes de emisiones de falta de datos de costos y ofrecen acceso a su configuración.

Las fuentes del factor deben documentarse antes de generar o reoptimizar una ruta sin iniciar, para que queden en su versión. Cambiar las fuentes actuales no modifica silenciosamente rutas históricas. Los parámetros vigentes de costos sí se aplican al consultar el informe y se incluyen en la exportación.

Validación: typecheck, ESLint (dos avisos previos) y build aprobados. Se prueban en Chrome el filtro vacío con una ruta terminada fuera del periodo, el acceso a su fecha, la distancia y entregas disponibles, y los avisos de emisiones/costos sin datos, junto a los flujos existentes de reporte, CSV, errores y compensación. Los ensayos utilizan exclusivamente la base y el proveedor de identidad aislados.
