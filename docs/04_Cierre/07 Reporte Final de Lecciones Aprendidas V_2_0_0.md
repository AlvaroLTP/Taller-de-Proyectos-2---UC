# Reporte Final de Lecciones Aprendidas (Final Lessons Learned Report)

**Proyecto:** EcoLogística Lima
**Fecha de reunión de cierre:** 30/11/2026 (corte documental)
**Versión:** 2.0.0
**Retorno:** [Volver al README principal](../../README.md)

## 1. Matriz consolidada de aprendizajes

| Categoría de gestión | Prácticas efectivas (qué mantener) | Oportunidades de mejora (qué evitar/ajustar) | Recomendación para futuros equipos |
|---|---|---|---|
| Desempeño del equipo | El cierre de 5 ítems en progreso permitió completar 24/24 ítems técnicos. | Evitar concentrar WIP al final del hito. | Revisar WIP, bloqueos y días de desviación al menos una vez por semana. |
| Evolución y control del alcance | Registro de cambios y trazabilidad de reoptimización, operaciones y sostenibilidad. | Distinguir los porcentajes históricos de la conclusión técnica posterior. | Mantener un conjunto de trabajo estable y vincular cambios a criterios de aceptación. |
| Desempeño e integración del cronograma híbrido | El SPI evolucionó de 0.90 al 17/11 a 1.00 al corte. | El cierre técnico ocurrió 13 días después del H-07. | Mostrar simultáneamente SPI y desviación calendario para evitar interpretaciones incompletas. |
| Gestión del presupuesto y costos | EVM de cierre con BAC/PV/EV S/ 500.00, AC/EAC S/ 480.00 y CPI 1.0417. | Evitar mezclar costos, pruebas y métricas ambientales en un mismo indicador. | Conservar BAC, PV, EV, AC, corte y fórmulas en cada actualización. |
| Técnicas de estimación | El flujo de 24 ítems hizo visible la recuperación de los 5 ítems finales. | El conteo de ítems no debe usarse como sustituto de EV. | Mantener una regla explícita que separe flujo de trabajo y valorización EVM. |
| Procesos de aseguramiento de calidad | 216 pruebas backend, 15 de navegador, checks estáticos y CI aprobados. | Mantener las condiciones de ejecución para comparar resultados. | Versionar ambiente, dataset, suite y resultados de cada validación. |
| Involucramiento de interesados | Se conservaron capturas de CI, RLS e interfaz como evidencia técnica. | No atribuir satisfacción de usuarios sin una fuente registrada. | Planificar una sesión de demostración y registrar asistencia, comentarios y decisiones. |
| Gestión de riesgos, incidentes e impedimentos | La corrección de capacidad, la carga agrupada y el filtro ambiental generaron regresiones y documentación. | Evitar presentar simulaciones como beneficios operativos. | Aplicar IMPS con meta ≥5 %, misma línea base, 100 % de asignaciones factibles y tiempo ≤30 s. |

## 2. Conclusiones de la retrospectiva de cierre

El cierre demuestra una recuperación técnica completa: 24/24 ítems hechos, EV igual a PV (S/ 500.00), SPI 1.00 y CPI 1.0417. La lección principal es que los indicadores deben leerse en conjunto: el SPI de cierre evidencia recuperación del valor, mientras los 13 días de desviación muestran el efecto calendario real. La disciplina de pruebas, migraciones, CI y documentación permitió cerrar el alcance técnico; el siguiente ciclo debe adelantar la gestión de WIP y conservar la misma trazabilidad de métricas.

**Fuentes:** [EVM V_2_1_0](03%20Reporte%20de%20An%C3%A1lisis%20de%20Valor%20Ganado%20-%20EVM%20V_2_1_0.md), [Tableros V_2_1_0](04%20Tableros%20de%20Control%20-%20H%C3%ADbridos%20V_2_1_0.md), [Registro de cambios](Evaluacion_y_Resultados/REGISTRO_CAMBIOS_2026-11-29.md) y [Retrospectiva Sprint 4](../03_Implementacion/Sprint_4/02%20Retrospectiva%20del%20Sprint%20V_1_0_0.md).
