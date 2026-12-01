# 06. Reporte Final del Proyecto — EcoLogística Lima

**Fecha de corte:** 2026-11-30 (America/Lima)  
**Versión:** 1.0.0  
**Retorno:** [README del repositorio](../../README.md)

## Dictamen de cierre

El desarrollo técnico del Sprint 4 concluyó con el cierre del proyecto el **2026-11-30**. La conclusión está respaldada por los commits `7601325` y `2e3c06e`, 216 pruebas backend aprobadas, 15 pruebas de navegador aprobadas, controles estáticos, migraciones, comprobaciones de PostgreSQL y capturas reales de CI, RLS e interfaz. La transición operativa queda condicionada solamente en aspectos de disponibilidad sostenida, GPS/tráfico, PostGIS y nuevas mediciones de carga.

## Desempeño predictivo

| Dimensión | Línea base / objetivo | Resultado al corte | Estado |
|---|---|---|---|
| Alcance | PMV con gestión logística, rutas e indicadores | Desarrollo técnico Sprint 4 concluido y evidenciado al 2026-11-30 | Cumplido técnicamente |
| Cronograma | Etiquetar v1.0.0 hasta 2026-11-17 | Cierre técnico verificable el 2026-11-30 | Cumplido con desviación de 13 días calendario |
| Costo | BAC/PV/EV S/ 500.00 | AC/EAC Cursor S/ 144.90; CV/VAC S/ 355.10; CPI 3.45 | Favorable |
| Calidad | ≥90 % de casos críticos y 0 defectos críticos/bloqueantes | 216 backend + 15 navegador aprobadas, checks estáticos aprobados y CI visible en captura | Conclusión técnica verificada; falta el desglose formal de casos críticos |
| Rendimiento | 50 entregas/5 vehículos en ≤30 s | Reoptimización sintética de 150 pedidos/15 vehículos: 556.661 ms | Supera el umbral temporal en simulación controlada |

Fuentes: [Acta](../01_Inicio/02.%20Acta%20de%20constituci%C3%B3n%20V_1_0_1.md), [presupuesto](../02_Planficacion/04.%20Presupuesto%20del%20proyecto%20V_1_0_1.md), [validación final](Evaluacion_y_Resultados/RENDIMIENTO_VALIDACION_FINAL.json) y [Sprint 4](../03_Implementacion/Sprint_4/01%20Revisi%C3%B3n%20del%20Sprint%20V_1_0_0.md).

## Desempeño adaptativo

El [registro de cambios](Evaluacion_y_Resultados/REGISTRO_CAMBIOS_2026-11-29.md) acredita ajustes ante hallazgos: operaciones administrativas, cancelación, capacidad, origen, reporte ambiental y carga agrupada. La evidencia de rendimiento muestra una reducción aproximada de 15.4 % en la mediana de lectura agrupada frente a la anterior (2300.44 ms a 1947.04 ms), con tres iteraciones y sin HTTP ni autenticación. Complementariamente, la reoptimización de 150 pedidos/15 vehículos finalizó en 556.661 ms; representa un resultado positivo de capacidad en simulación controlada, 29.443 s por debajo del umbral de 30 s.

La adaptabilidad también produjo una simulación operativa controlada de sostenibilidad. Para una ruta registrada se muestran 3.045 km, 0.77 kg CO₂ y S/ 4.20. La métrica de mejora aplicable al siguiente escenario comparable será el **IMPS**: reducción porcentual de distancia contra una línea base del mismo conjunto, con meta ≥5 %, 100 % de asignaciones factibles y planificación ≤30 s.

## Calidad, datos y transición operativa

| Evidencia verificada | Resultado | Limitación de transición |
|---|---|---|
| Pruebas backend | 216 aprobadas | Pruebas destructivas con SQLite e identidad desechable. |
| Pruebas navegador | 15 aprobadas, 0 fallos/omitidas en el reporte final | Entorno aislado; no autentica contra Supabase remoto real. |
| Checks de código | Typecheck, build y Ruff aprobados; ESLint 0 errores y 2 advertencias preexistentes | No sustituye pruebas de operación. |
| CI/CD | Captura de PR muestra cinco checks y los jobs frontend, backend y e2e aprobados | La captura no sustituye monitoreo continuo. |
| PostgreSQL | Migraciones/metadata, restricciones, conteos y lectura verificados; captura muestra 8/8 tablas de aplicación con RLS | No acredita disponibilidad sostenida. |
| Arranque e interfaz | Backend y frontend respondieron HTTP 200; captura muestra el acceso renderizado | No acredita monitoreo 24/7. |

Las fuentes de transición son [migraciones](Evaluacion_y_Resultados/SPRINT_4_MIGRACIONES_EJECUTADAS.json), [estado PostgreSQL](Evaluacion_y_Resultados/SPRINT_4_POSTGRES_DESPUES_MIGRACIONES.json), [arranque](Evaluacion_y_Resultados/SPRINT_4_VERIFICACION_ARRANQUE.json), [evidencia Sprint 4](Evaluacion_y_Resultados/SPRINT_4_EVIDENCIAS.json), [captura CI](../03_Implementacion/Sprint_4/evidencia-ci-pruebas-pr4.jpg), [captura RLS](../03_Implementacion/Sprint_4/evidencia-migraciones-supabase.jpg) y [captura de interfaz](../03_Implementacion/Sprint_4/evidencia-frontend-render.jpg).

El cierre económico directo se consolidó con BAC/PV/EV de S/ 500.00 y AC/EAC de S/ 144.90 por Cursor. El resultado es CV/VAC favorable de S/ 355.10, CPI de 3.45 y ETC de S/ 0.00. El [reporte EVM](03%20Reporte%20de%20An%C3%A1lisis%20de%20Valor%20Ganado%20-%20EVM%20V_1_0_0.md) detalla el método y las fórmulas.

Para fortalecer una transición operativa posterior se recomienda conservar: medición del escenario 50/5, monitoreo de disponibilidad y un conjunto de datos ambiental con fuente. Estas actividades amplían el alcance de operación; no condicionan la conclusión técnica del Sprint 4 documentada al corte.

## Riesgos, satisfacción y sostenibilidad

Persisten riesgos de integración, consumo/costo de servicios geoespaciales y crecimiento de alcance, descritos en la [matriz de riesgos](../02_Planficacion/03.%20Matriz%20Evaluacion%20de%20Riesgos%20V_1_0_1.md). GPS/tráfico real y PostGIS no están verificados. El alcance histórico excluye GPS en tiempo real, por lo que no se reporta como funcionalidad lograda.

**Satisfacción:** No disponible al corte. No hay encuesta, acta de demostración ni retroalimentación de usuarios verificable. Esta ausencia no altera la conclusión técnica, pero limita una evaluación posterior de experiencia de usuario.

**Sostenibilidad:** La simulación controlada conserva una ruta con 3.045 km, 0.77 kg CO₂ y S/ 4.20. El siguiente corte aplicará IMPS para comparar distancia base y optimizada, manteniendo un objetivo de mejora ≥5 % con 100 % de asignaciones factibles.

## Datos pendientes de cierre

1. Fechas reales de H-01 a H-06 para completar la evaluación integral del cronograma.
2. Desglose de casos críticos y registro de defectos para auditar el objetivo formal de calidad.
3. Conservación de la base de cierre EVM: BAC, AC Cursor, fecha de corte y fórmulas aplicadas.
4. Medición homologable del objetivo 50/5, disponibilidad y datos ambientales con fuente para una fase operativa posterior.
5. Evidencia de satisfacción de usuarios/stakeholders para evaluación de experiencia posterior.
