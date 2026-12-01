# Valores predeterminados de demostración

Se habilitaron a petición expresa del usuario para completar cálculos sin parámetros documentados. No representan tarifas comerciales, mediciones, fuentes técnicas verificadas ni compensaciones ejecutadas.

| Parámetro | Predeterminado ilustrativo |
| --- | --- |
| Diésel | 5.00 PEN/L |
| Gasolina / híbrido | 5.50 PEN/L |
| Mantenimiento | 0.25 PEN/km |
| Cargo adicional | 2.00 PEN/ruta |
| Umbral ambiental | 5 kg CO2/ruta |
| Objetivo de compensación | 100%, exclusivamente propuesto |
| Alternativa de prueba | Crédito ilustrativo de 1000 kg, 40 PEN por unidad, sin proveedor ni contratación |

Solo se completan parámetros faltantes; se conservan importes y fuentes ya configurados, incluidos valores cero. No se cambian factores numéricos de vehículos, rutas ni pedidos. Si una ruta tiene distancia calculada y factor en su snapshot pero carece de fuente, use_demo_defaults permite calcular con ese factor bajo una fuente explícita de demostración. El fallback se aplica a una copia para el reporte; no se modifica el snapshot ni la versión histórica. No se reconstruyen distancias desconocidas, rutas anuladas o métricas invalidadas.

La pantalla y el CSV identifican los valores de demostración. Desactivar el fallback en Parámetros ambientales vuelve a exigir la fuente original del factor; los importes o factores que sigan marcados como demostración conservan el aviso. Para obtener un reporte operativo documentado deben reemplazarse los valores de prueba y registrar fuentes reales antes de nuevas planificaciones.

El endpoint POST /api/v1/sustainability/config/demo-defaults exige rol administrativo u operador, como el resto de la configuración ambiental. El botón Usar valores de demostración guarda el mismo preset. El script scripts/set-demo-sustainability-defaults.py --apply permite aplicar el preset en el entorno autorizado, con comprobación de persistencia, recuentos y huella de snapshots de rutas.

Se verificaron 203 pruebas backend, 3 pruebas Chrome del reporte, typecheck, ESLint (dos avisos previos), build y Ruff. La aplicación real se reinició. Para 01/11/2026–30/11/2026, Finalizadas, el reporte devolvió 1 ruta, 1 entrega, 3.045 km, 0.77 kg CO2 estimados y 4.20 PEN de costo ilustrativo. Comprobantes: SOSTENIBILIDAD_PREDETERMINADOS_APLICADOS.json y SOSTENIBILIDAD_PREDETERMINADOS_VERIFICADOS.json.
