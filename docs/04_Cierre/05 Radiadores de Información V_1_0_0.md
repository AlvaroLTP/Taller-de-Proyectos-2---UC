# 05. Radiadores de Información — EcoLogística Lima

**Fecha de corte:** 2026-11-30 (America/Lima)  
**Versión:** 1.0.0  
**Retorno:** [README del repositorio](../../README.md)

## Criterio de uso

Un radiador de información debe ser una captura o registro observable. El cierre cuenta con capturas reales de CI, configuración de RLS y render de interfaz. No existe, sin embargo, una serie fechada de Jira/Kanban que permita reconstruir burndown, burnup, flujo acumulado, mood chart o acuerdos de retrospectiva. Por tanto, no se fabrican esos artefactos.

## Radiadores disponibles al corte

| Radiador / registro | Evidencia local | Estado | Qué comunica | Límite |
|---|---|---|---|---|
| Registro de cambios de jornada | [REGISTRO_CAMBIOS_2026-11-29.md](Evaluacion_y_Resultados/REGISTRO_CAMBIOS_2026-11-29.md) | Disponible | Cambios, migraciones y resultados finales | No es tablero de trabajo. |
| Resultado final de calidad | [RENDIMIENTO_VALIDACION_FINAL.json](Evaluacion_y_Resultados/RENDIMIENTO_VALIDACION_FINAL.json) | Disponible | 216 backend, 15 navegador y checks técnicos | Complementar con cobertura de casos críticos cuando exista. |
| CI/CD | [Captura real de checks](../03_Implementacion/Sprint_4/evidencia-ci-pruebas-pr4.jpg) | Disponible | Cinco checks visibles; frontend, backend y e2e aparecen aprobados | La imagen conserva el resultado visible, no una serie histórica de ejecuciones. |
| Migraciones y RLS | [Captura real de Supabase](../03_Implementacion/Sprint_4/evidencia-migraciones-supabase.jpg) | Disponible | Consulta muestra 8 tablas de aplicación y 8 con RLS | Es una comprobación de configuración; no es una prueba de carga. |
| Render de interfaz | [Captura real de frontend](../03_Implementacion/Sprint_4/evidencia-frontend-render.jpg) | Disponible | Pantalla de inicio de sesión renderizada | No mide por sí sola la cobertura funcional. |
| Cierre técnico Sprint 4 | Commits `7601325` y `2e3c06e` | Disponible | Desarrollo concluido y CI consolidado el 30-11 | No aporta una serie de flujo de trabajo. |
| Riesgos | [Matriz de riesgos](../02_Planficacion/03.%20Matriz%20Evaluacion%20de%20Riesgos%20V_1_0_1.md) | Disponible | Riesgos técnicos, alcance, costo e integración | Sin actualización cuantificada de exposición al cierre. |
| Burnup/burndown/CFD | No disponible | Brecha | Debería mostrar progreso y WIP por fecha | No existe serie real conservada. |
| Mood chart/retrospectiva visual | No disponible | Brecha | Debería mostrar percepción o acuerdos del equipo | La retrospectiva no registra reunión ni acuerdos aprobados. |

## Capturas pendientes para completar el set

| Captura o exportación requerida | Contenido mínimo | Responsable propuesto | Condición de validez |
|---|---|---|---|
| Jira backlog y Sprint 4 | Filtro, fecha, historias, estados y criterios | Scrum Master / equipo de proyecto | Captura fechada o exportación CSV conservada |
| Tablero Kanban | Columnas, WIP, tarjetas y fecha | Scrum Master / equipo de proyecto | No ocultar tarjetas cerradas o bloqueadas |
| Retrospectiva | Participantes, hechos, acciones, responsable y fecha | Facilitador de retrospectiva | Acta aprobada; no atribuir opiniones sin registro |
| Registro de defectos | Severidad, estado, relación con caso crítico y fecha | QA | Exportación al mismo corte del cierre |

## Interpretación

Los archivos disponibles sí funcionan como radiadores técnicos: hacen visible qué se probó y con qué límites. No permiten inferir velocidad, trabajo terminado diario, satisfacción o moral del equipo. Cuando existan los registros solicitados, pueden añadirse como una nueva versión de este artefacto con fecha, fuente y justificación, preservando esta versión histórica.
