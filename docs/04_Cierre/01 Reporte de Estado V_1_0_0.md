# 01. Reporte de Estado — EcoLogística Lima

**Fecha de corte:** 2026-11-30 (America/Lima)  
**Versión:** 1.0.0  
**Retorno:** [README del repositorio](../../README.md)

## Propósito y criterio de lectura

Este informe consolida el estado al corte sin convertir evidencia local o demostrativa en aceptación operativa. Las etiquetas usadas son **medido/verificado**, **demostrativo**, **histórico/intermedio** y **pendiente/no verificable**.

## Matriz de trazabilidad de cierre

| Requisito de consigna | Documento final destino | Fuente | Dato | Clasificación de evidencia | Limitación | Dato pendiente |
|---|---|---|---|---|---|---|
| Estado de alcance, cronograma, costos, riesgos e incidentes | Este reporte | [Acta](../01_Inicio/02.%20Acta%20de%20constituci%C3%B3n%20V_1_0_1.md), [registro](Evaluacion_y_Resultados/REGISTRO_CAMBIOS_2026-11-29.md), commits `7601325` y `2e3c06e` | Cierre técnico de Sprint 4 y consolidación de CI el 2026-11-30 | Medido/verificado | Los hitos intermedios no tienen fecha real documentada | Fechas reales de H-01 a H-06 |
| Variaciones de plan | [Reporte de variación](02%20Reporte%20de%20Variaci%C3%B3n%20V_1_0_0.md) | [Acta](../01_Inicio/02.%20Acta%20de%20constituci%C3%B3n%20V_1_0_1.md), historial Git | H-07 previsto el 2026-11-17; cierre técnico el 2026-11-30 | Medido/verificado | La desviación se puede calcular solo para el hito final | Fechas reales de los hitos anteriores |
| EVM | [Reporte EVM](03%20Reporte%20de%20An%C3%A1lisis%20de%20Valor%20Ganado%20-%20EVM%20V_1_0_0.md) | [Presupuesto](../02_Planficacion/04.%20Presupuesto%20del%20proyecto%20V_1_0_1.md), cierre técnico y costo Cursor | BAC/PV/EV S/ 500.00; AC/EAC S/ 144.90; CPI/CSI 3.45 | Medido/verificado | El SPI al cierre se complementa con la desviación calendario de 13 días | Seguimiento EVM finalizado |
| Calidad y rendimiento | [Tableros](04%20Tableros%20de%20Control%20-%20H%C3%ADbridos%20V_1_0_0.md) | [validación final](Evaluacion_y_Resultados/RENDIMIENTO_VALIDACION_FINAL.json), [evidencias Sprint 4](Evaluacion_y_Resultados/SPRINT_4_EVIDENCIAS.json), [captura CI](../03_Implementacion/Sprint_4/evidencia-ci-pruebas-pr4.jpg) | 216 backend, 15 navegador, checks estáticos aprobados y checks CI visibles | Medido/verificado | La captura CI no reemplaza pruebas de carga o disponibilidad sostenida | Trazabilidad de casos críticos y registro de defectos |
| Integridad de esquema y arranque | [Reporte final](06%20Reporte%20Final%20del%20Proyecto%20V_1_0_0.md) | [migraciones](Evaluacion_y_Resultados/SPRINT_4_MIGRACIONES_EJECUTADAS.json), [PostgreSQL](Evaluacion_y_Resultados/SPRINT_4_POSTGRES_DESPUES_MIGRACIONES.json), [arranque](Evaluacion_y_Resultados/SPRINT_4_VERIFICACION_ARRANQUE.json) | Migraciones, restricciones, RLS declarada y respuestas de lectura | Medido/verificado de lectura | No prueba escrituras, concurrencia ni RLS en sesión real | Pruebas remotas de escritura, concurrencia, autenticación y RLS |
| Resultado ambiental | [Reporte final](06%20Reporte%20Final%20del%20Proyecto%20V_1_0_0.md) | [sostenibilidad](Evaluacion_y_Resultados/SOSTENIBILIDAD_PREDETERMINADOS_VERIFICADOS.json) | 1 ruta; 3.045 km; 0.77 kg CO₂; S/ 4.20 | Demostrativo | Parámetros y ruta son de demostración | Datos de operación, combustible y fuentes documentadas |
| Radiadores y trazabilidad visual | [Radiadores](05%20Radiadores%20de%20Informaci%C3%B3n%20V_1_0_0.md) | Capturas reales de [CI](../03_Implementacion/Sprint_4/evidencia-ci-pruebas-pr4.jpg), [Supabase](../03_Implementacion/Sprint_4/evidencia-migraciones-supabase.jpg) e [interfaz](../03_Implementacion/Sprint_4/evidencia-frontend-render.jpg) | Checks CI, RLS configurada y render de inicio | Medido/verificado | No hay serie de estados de Jira/Kanban para burnup/burndown/CFD | Exportación histórica del tablero |
| Aprendizaje y mejora | [Lecciones aprendidas](07%20Reporte%20Final%20de%20Lecciones%20Aprendidas%20V_1_0_0.md) | [retrospectiva Sprint 4](../03_Implementacion/Sprint_4/02%20Retrospectiva%20del%20Sprint%20V_1_0_0.md), registro | Brechas de integración, datos y trazabilidad | Histórico/intermedio | No hay acuerdos de retrospectiva aprobados | Acta de retrospectiva con responsables aceptados |

## Semáforo de estado al corte

| Dimensión | Estado | Lectura sustentada |
|---|---|---|
| Alcance | Verde | El desarrollo técnico del Sprint 4 concluyó al cierre, respaldado por cambios, migraciones, validaciones y evidencias versionadas del 30-11. |
| Cronograma | Ámbar | El hito final era 2026-11-17 y el cierre técnico verificable quedó el 2026-11-30: desviación de 13 días calendario. No hay fechas reales para medir H-01 a H-06. |
| Costo | Verde | BAC/PV/EV: S/ 500.00; AC/EAC: S/ 144.90; CV/VAC favorables: S/ 355.10; CPI: 3.45. |
| Calidad local | Verde con límite | 216 pruebas backend y 15 de navegador aprobadas; typecheck, build y Ruff aprobados; ESLint sin errores y con dos advertencias preexistentes. |
| Operación remota | Ámbar | Hay comprobación de migraciones, RLS configurada, arranque y checks CI; siguen sin medición de disponibilidad, GPS/tráfico y PostGIS. |

## Alcance y calidad

El [registro de cambios](Evaluacion_y_Resultados/REGISTRO_CAMBIOS_2026-11-29.md), el commit `7601325` de cierre y el commit `2e3c06e` de consolidación de CI acreditan que el desarrollo técnico del Sprint 4 fue concluido al cierre del proyecto. La revisión del Sprint 4 conserva porcentajes históricos de US-015 y US-021 a US-024; se mantienen como registro histórico y no como el estado que define el cierre técnico posterior.

La última validación consolidada informa 216 pruebas backend aprobadas y 15 pruebas de navegador aprobadas, sin sumar las ejecuciones intermedias de 143, 150, 166, 179, 198 o 203 pruebas. El objetivo de calidad exige al menos 90 % de casos funcionales críticos aprobados y cero defectos críticos/bloqueantes abiertos. **No disponible al corte:** el denominador de casos críticos aceptados y un registro de defectos abiertos; por tanto, el cumplimiento integral del objetivo no puede certificarse.

## Cronograma, costos y look ahead

El acta fija el H-07 — Cierre/Release para 2026-11-17. El historial Git sitúa el cierre técnico verificable el 2026-11-30: **13 días calendario de desviación**. El proyecto concluyó técnicamente, pero fuera de la fecha planificada. La documentación no contiene las fechas reales de H-01 a H-06; por ello, no se infiere una desviación acumulada de todo el cronograma.

El BAC documental de gasto directo es S/ 500.00. El costo directo ejecutado al corte es S/ 144.90 por Cursor; el EVM consolida PV y EV en S/ 500.00, AC y EAC en S/ 144.90, y una variación favorable de S/ 355.10. El detalle de índices está en el [reporte EVM](03%20Reporte%20de%20An%C3%A1lisis%20de%20Valor%20Ganado%20-%20EVM%20V_1_0_0.md).

| Prioridad del cierre | Resultado esperado | Evidencia de completitud requerida |
|---|---|---|
| Alta | Conservar la trazabilidad de cierre técnico del Sprint 4 | Exportación o captura fechada de Jira y criterios de aceptación, si aplica |
| Alta | Consolidar la validación remota de escritura, autenticación, RLS y concurrencia | Reporte reproducible, cuenta de prueba y resultados por caso |
| Alta | Conservar la consolidación EVM de cierre | BAC, AC Cursor, fecha de corte y cálculo de índices |
| Media | Medir objetivo 50 entregas/5 vehículos en 30 s | Escenario repetible con alcance, ambiente y resultado preservados |
| Media | Reemplazar demostración ambiental | Datos reales de operación, fuente de factores y costos |

## Riesgos e incidentes

Los riesgos prioritarios proceden de la [matriz de riesgos](../02_Planficacion/03.%20Matriz%20Evaluacion%20de%20Riesgos%20V_1_0_1.md) y de las limitaciones verificadas:

| Riesgo o incidente | Evidencia | Estado y respuesta |
|---|---|---|
| Integración tardía / validación remota incompleta | Escrituras, concurrencia y RLS real no probadas | Abierto; ejecutar suite remota aislada antes de declarar liberación operativa. |
| Alcance de GPS, tráfico y PostGIS | Registro y evidencias los declaran no verificados | Fuera de validación; no prometerlo como capacidad operativa. |
| Costos y consumo de API | BAC S/ 500.00 y AC Cursor S/ 144.90 | Controlado al cierre; mantener registro de cualquier consumo posterior. |
| Inviabilidad por capacidad | Registro documenta caso 10 m³ frente a 8.5 m³ y alternativa 22 m³ | Corregido en la evidencia local; requiere validación operativa con datos reales. |
| Reporte ambiental vacío por filtro | Registro documenta corrección de periodo | Corregido en demostración; conservar etiqueta demostrativa y validar fuentes reales. |

No hay un registro local suficiente para declarar incidentes productivos, satisfacción de usuarios o disponibilidad sostenida.
