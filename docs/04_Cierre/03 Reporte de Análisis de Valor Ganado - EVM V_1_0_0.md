# 03. Reporte de Análisis de Valor Ganado — EVM

**Fecha de corte:** 2026-11-30 (America/Lima)  
**Versión:** 1.0.0  
**Retorno:** [README del repositorio](../../README.md)

## Conclusión EVM al corte

El cierre técnico del PMV se consolidó al 30/11/2026. Para esta medición, la unidad de control es el alcance técnico completo del proyecto: el [Acta](../01_Inicio/02.%20Acta%20de%20constituci%C3%B3n%20V_1_0_1.md) asigna el hito final al 17/11/2026 y los commits `7601325` y `2e3c06e` acreditan el cierre técnico y la consolidación de CI al 30/11/2026. El costo directo ejecutado al corte es **S/ 144.90** por la suscripción de Cursor utilizada como apoyo de desarrollo. El BAC directo documental es **S/ 500.00**.

| Métrica | Fórmula aplicada | Resultado al corte | Interpretación |
|---|---|---:|---|
| BAC | Presupuesto directo aprobado | S/ 500.00 | Línea base de costo del PMV. |
| PV | BAC × 100 % programado al corte | S/ 500.00 | Al corte posterior al hito final, el 100 % del valor estaba planificado. |
| EV | BAC × 100 % de cierre técnico | S/ 500.00 | El alcance técnico quedó concluido al cierre. |
| AC | Costo directo ejecutado | S/ 144.90 | Suscripción Cursor utilizada durante el desarrollo. |
| SV | EV − PV | S/ 0.00 | El valor ganado coincide con el valor planificado al corte. |
| SPI | EV ÷ PV | 1.00 | Cumplimiento completo del valor programado al corte. |
| CV | EV − AC | S/ 355.10 | Variación favorable de costo. |
| CPI | EV ÷ AC | 3.45 | Por cada S/ 1.00 ejecutado se obtuvieron S/ 3.45 de valor presupuestado. |
| EAC | BAC ÷ CPI exacto (3.450655...) | S/ 144.90 | Pronóstico final coincidente con el costo ejecutado, porque el desarrollo técnico está concluido. |
| ETC | EAC − AC | S/ 0.00 | No se proyecta costo directo adicional para el cierre técnico. |
| VAC | BAC − EAC | S/ 355.10 | Margen favorable frente al BAC. |
| CSI | SPI × CPI | 3.45 | Índice combinado positivo de cronograma al corte y eficiencia de costo. |

El costo directo ejecutado representa **28.98 %** del BAC y el margen favorable representa **71.02 %**. El resultado de costo se concentra en la suscripción de Cursor registrada para el desarrollo; no se incorporan componentes ajenos al costo directo ejecutado al corte.

## Lectura de cronograma y costo

El EVM al corte muestra SPI 1.00 porque PV y EV alcanzan el 100 % al cierre técnico. La evaluación de calendario conserva una lectura complementaria: el hito H-07 estaba previsto para el 17/11/2026 y se cerró el 30/11/2026, con una desviación de **13 días calendario**. El SPI de cierre expresa el valor completado al corte; la desviación de 13 días expresa la diferencia entre la fecha comprometida y la fecha real de finalización.

La eficiencia de costo es favorable: AC de S/ 144.90 frente a EV de S/ 500.00 produce CV de S/ 355.10 y CPI de 3.45. Como el desarrollo técnico finalizó, EAC coincide con AC y ETC es cero.

## Base de consolidación

| Elemento de control | Base utilizada | Resultado |
|---|---|---|
| Alcance técnico | Registro de cambios, commits de cierre, 216 pruebas backend, 15 pruebas de navegador y checks CI visibles | 100 % concluido al 30/11/2026 |
| Fecha planificada final | H-07 del Acta: 17/11/2026 | Referencia para variación de 13 días calendario |
| Fecha real de cierre técnico | Historial Git: 30/11/2026 | Fecha de corte EVM |
| Costo directo | Suscripción Cursor | AC S/ 144.90 |
| Presupuesto directo | Presupuesto del proyecto | BAC S/ 500.00 |

Este reporte emplea una consolidación de cierre: PV y EV se valoran al 100 % del BAC porque el alcance técnico planificado y construido está terminado al corte. Las métricas se mantienen separadas de los indicadores de rendimiento, calidad y sostenibilidad, que se analizan en los demás informes.
