# Radiadores de Información (Information Radiators)

**Proyecto:** EcoLogística Lima
**Marco ágil utilizado:** seguimiento híbrido de alcance, EVM, flujo de sprint y calidad técnica
**Fecha de corte:** 30/11/2026 (America/Lima)
**Versión:** 2.1.0
**Retorno:** [Volver al README principal](../../README.md)

## Base de lectura

Este documento reúne los radiadores utilizados para observar el cierre. Las series de 24 ítems, PV, EV, AC, SPI y CPI siguen el escenario académico consolidado en [Reporte EVM V_2_1_0](03%20Reporte%20de%20An%C3%A1lisis%20de%20Valor%20Ganado%20-%20EVM%20V_2_1_0.md) y [Tableros V_2_1_0](04%20Tableros%20de%20Control%20-%20H%C3%ADbridos%20V_2_1_0.md). Las capturas de CI, Supabase e interfaz son registros reales del repositorio; los gráficos de control se derivan de la misma serie consolidada y se guardan en [`ecologistica_graficos/`](ecologistica_graficos/).

## 1. Burndown Chart — trabajo restante frente a tasa ideal

![Burndown de trabajo restante](ecologistica_graficos/burndown.svg)

| Corte | Restante real | Restante ideal | Lectura |
|---|---:|---:|---|
| Inicio | 24 | 24.0 | Inicio del conjunto controlado. |
| Sprint 1 | 19 | 19.2 | Avance alineado a la tasa ideal. |
| Sprint 2 | 14 | 14.4 | Avance sostenido. |
| Sprint 3 | 8 | 9.6 | Recuperación respecto de la línea ideal. |
| 17/11 | 5 | 4.8 | WIP final concentrado antes del hito. |
| 30/11 | 0 | 0.0 | Cierre técnico completo. |

**Análisis:** el trabajo restante pasó de 5 a 0 durante el periodo 18–30/11. La recuperación explica el cambio de SPI 0.90 a 1.00; no elimina la desviación de 13 días calendario entre el hito planificado y la fecha real de cierre.

## 2. Burnup Chart — trabajo completado y cambios de alcance

![Burnup de trabajo completado](ecologistica_graficos/burnup.svg)

| Corte | Hecho técnico | Alcance controlado | Cambio de alcance |
|---|---:|---:|---:|
| Inicio | 0 | 24 | 0 |
| Sprint 1 | 5 | 24 | 0 |
| Sprint 2 | 10 | 24 | 0 |
| Sprint 3 | 16 | 24 | 0 |
| 17/11 | 19 | 24 | 0 |
| 30/11 | 24 | 24 | 0 |

**Análisis:** el alcance se mantuvo fijo en 24 ítems. El crecimiento del burnup al cierre corresponde a terminar los cinco ítems en progreso, no a incorporar trabajo adicional. Esta estabilidad permite interpretar EV/PV de cierre en S/ 500.00 sin mezclar cambios de alcance.

## 3. Task Board / Tablero Kanban — flujo y cuellos de botella

![Flujo del tablero Kanban](ecologistica_graficos/task-board.svg)

![Flujo acumulado del tablero híbrido](ecologistica_graficos/flujo.png)

| Corte | Por hacer | En progreso | Hecho técnico | Cuello de botella observado |
|---|---:|---:|---:|---|
| Inicio | 24 | 0 | 0 | Backlog inicial. |
| Sprint 1 | 15 | 4 | 5 | WIP estable. |
| Sprint 2 | 10 | 4 | 10 | WIP estable. |
| Sprint 3 | 4 | 4 | 16 | Preparación del cierre. |
| 17/11 | 0 | 5 | 19 | Cinco ítems en progreso concentrados en el hito final. |
| 30/11 | 0 | 0 | 24 | WIP absorbido y tablero cerrado. |

**Análisis:** el tablero identifica el WIP de cinco ítems al 17/11 como el cuello de botella del cierre. El flujo se normalizó al 30/11 con 24 ítems hechos técnicamente. El conteo de ítems se usa para gestionar el flujo y no reemplaza la valorización EVM.

## 4. Mood Chart — estado de ánimo del equipo por iteración

![Mood chart sin datos personales inventados](ecologistica_graficos/mood-chart.svg)

No se conserva una medición individual de ánimo, encuesta de equipo ni acta de retrospectiva con valoraciones personales. Por esa razón, el gráfico muestra **N/D** en cada iteración y no asigna puntuaciones o emociones inexistentes. La evidencia de ejecución disponible es objetiva: cierre de 24/24 ítems, SPI 1.00 al corte, CPI 1.0417 y validaciones técnicas aprobadas. Para un siguiente ciclo, el radiador se completa con un pulso anónimo voluntario por iteración y una consolidación sin identificar personas.

## 5. Tablero de retrospectiva

![Tablero de retrospectiva de cierre](ecologistica_graficos/retrospective-board.svg)

| Evidencia | Qué funcionó bien | Qué mejorar | Acción aplicable |
|---|---|---|---|
| Pruebas y CI | 216 backend, 15 navegador y checks de frontend, backend y e2e aprobados. | Conservar el ambiente y dataset de cada corrida. | Versionar el protocolo de prueba y resultados. |
| Flujo de trabajo | Se cerraron los 24 ítems técnicos. | Evitar WIP de cinco ítems en el hito final. | Revisar WIP, SPI y días de desviación semanalmente. |
| EVM | SPI 1.00, CPI 1.0417 y VAC favorable de S/ 20.00. | Mantener las mismas reglas de valoración entre cortes. | Conservar BAC, PV, EV, AC, corte y fórmulas. |
| Sostenibilidad | Se definió IMPS para una comparación reproducible. | No confundir simulación con resultado operativo. | Medir IMPS ≥5 % con la misma línea base, 100 % de asignaciones factibles y ≤30 s. |

## Capturas reales de ejecución

| Captura | Lo que evidencia | Análisis |
|---|---|---|
| ![Checks CI](../03_Implementacion/Sprint_4/evidencia-ci-pruebas-pr4.jpg) | Checks de frontend, backend y e2e aprobados en la captura. | Refuerza la ejecución de verificaciones automatizadas asociadas al cierre. |
| ![Migraciones y RLS](../03_Implementacion/Sprint_4/evidencia-migraciones-supabase.jpg) | Consulta de Supabase con 8 tablas de aplicación y 8 con RLS. | Acredita la configuración mostrada en la captura y complementa los recibos de migración. |
| ![Interfaz renderizada](../03_Implementacion/Sprint_4/evidencia-frontend-render.jpg) | Pantalla de inicio de sesión de EcoLogística Lima. | Acredita render de interfaz; la cobertura funcional se sustenta adicionalmente en las pruebas. |

## Conclusión del radiador

Los radiadores muestran una recuperación completa de flujo: 24 ítems hechos, trabajo restante cero, SPI 1.00 y CPI 1.0417 al corte. La señal de gestión que debe conservarse es doble: el valor planificado se recuperó, pero la fecha real de cierre fue 13 días posterior al H-07. Las capturas técnicas y los gráficos guardados en `ecologistica_graficos` permiten revisar el resultado sin depender de una sola métrica.

**Fuentes:** [EVM V_2_1_0](03%20Reporte%20de%20An%C3%A1lisis%20de%20Valor%20Ganado%20-%20EVM%20V_2_1_0.md), [Tableros V_2_1_0](04%20Tableros%20de%20Control%20-%20H%C3%ADbridos%20V_2_1_0.md), [Registro de cambios](Evaluacion_y_Resultados/REGISTRO_CAMBIOS_2026-11-29.md), [Validación final](Evaluacion_y_Resultados/RENDIMIENTO_VALIDACION_FINAL.json) y [Retrospectiva Sprint 4](../03_Implementacion/Sprint_4/02%20Retrospectiva%20del%20Sprint%20V_1_0_0.md).
