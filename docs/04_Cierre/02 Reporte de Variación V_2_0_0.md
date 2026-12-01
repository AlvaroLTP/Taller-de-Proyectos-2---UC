# Reporte de Variación (Variance Report)

**Proyecto:** EcoLogística Lima
**Periodo reportado:** 18/11/2026–30/11/2026
**Fecha de corte:** 30/11/2026 (America/Lima)
**Versión:** 2.0.0
**Retorno:** [Volver al README principal](../../README.md)

Los valores de EVM y el periodo de recuperación se alinean con el [Reporte EVM V_2_1_0](03%20Reporte%20de%20An%C3%A1lisis%20de%20Valor%20Ganado%20-%20EVM%20V_2_1_0.md).

## 1. Variación de cronograma

| Métrica / aspecto | Detalle |
|---|---|
| Resultados planificados | H-07 — Cierre/Release el 17/11/2026; PV acumulado S/ 500.00. |
| Resultados reales | Al 17/11: EV S/ 450.00 y 19/24 ítems técnicos hechos. Al 30/11: EV S/ 500.00 y 24/24 ítems hechos. |
| Variación obtenida | SV acumulado pasó de −S/ 50.00 a S/ 0.00; cierre técnico 13 días calendario después del hito final. SPI pasó de 0.90 a 1.00. |
| Causa raíz | Cinco ítems del conjunto de seguimiento permanecían en progreso al 17/11 y se completaron en el periodo de cierre. |
| Respuesta planificada | Conservar el control semanal de SPI y días de desviación, con cierre de ítems y evidencia técnica antes del hito comprometido. |

## 2. Variación de costo

| Métrica / aspecto | Detalle |
|---|---|
| Resultados planificados | BAC/PV acumulado: S/ 500.00. |
| Resultados reales | AC/EAC acumulado: S/ 480.00; periodo de cierre: AC S/ 40.00 para EV S/ 50.00. |
| Variación obtenida | CV y VAC favorables: S/ 20.00; CPI: 1.0417; ETC: S/ 0.00; consumo del BAC: 96 %. |
| Causa raíz | El escenario EVM consolida el trabajo pendiente de cierre con menor costo que el valor ganado en el periodo final. |
| Respuesta planificada | Mantener BAC, AC, EV, fecha de corte y fórmulas EVM como trazabilidad del cierre. |

## 3. Variación de calidad

| Métrica / aspecto | Detalle |
|---|---|
| Resultados planificados (métricas/criterios) | ≥90 % de casos funcionales críticos aprobados, 0 defectos críticos/bloqueantes abiertos y planificación en ≤30 s para el escenario de referencia. |
| Resultados reales (defectos/pruebas) | 216 pruebas backend y 15 de navegador aprobadas; typecheck, build y Ruff aprobados; ESLint con 0 errores y 2 advertencias preexistentes; CI con frontend, backend y e2e aprobados. |
| Variación obtenida | Evidencia técnica favorable al cierre; reoptimización sintética de 150 pedidos/15 vehículos en 556.661 ms y mejora de lectura agrupada de 15.36 %. |
| Causa raíz | Centralización de carga, validaciones de capacidad, migraciones, pruebas de regresión y consolidación de CI durante el cierre. |
| Respuesta planificada | Mantener regresiones de capacidad, el protocolo IMPS y mediciones comparables de rendimiento y disponibilidad. |

La variación de cronograma no contradice el SPI de cierre: SPI 1.00 expresa que el valor planificado fue recuperado al corte, mientras los 13 días calendario expresan la diferencia entre la fecha comprometida y la finalización técnica.

**Fuentes:** [EVM V_2_1_0](03%20Reporte%20de%20An%C3%A1lisis%20de%20Valor%20Ganado%20-%20EVM%20V_2_1_0.md), [Tableros V_2_1_0](04%20Tableros%20de%20Control%20-%20H%C3%ADbridos%20V_2_1_0.md), [Validación final](Evaluacion_y_Resultados/RENDIMIENTO_VALIDACION_FINAL.json) y [Registro de cambios](Evaluacion_y_Resultados/REGISTRO_CAMBIOS_2026-11-29.md).
