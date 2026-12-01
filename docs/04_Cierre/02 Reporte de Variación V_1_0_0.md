# 02. Reporte de Variación — EcoLogística Lima

**Fecha de corte:** 2026-11-30 (America/Lima)  
**Versión:** 1.0.0  
**Retorno:** [README del repositorio](../../README.md)

## Base de comparación

El plan se toma del [Acta de constitución](../01_Inicio/02.%20Acta%20de%20constituci%C3%B3n%20V_1_0_1.md), el [presupuesto](../02_Planficacion/04.%20Presupuesto%20del%20proyecto%20V_1_0_1.md), la [matriz de riesgos](../02_Planficacion/03.%20Matriz%20Evaluacion%20de%20Riesgos%20V_1_0_1.md) y la [revisión del Sprint 4](../03_Implementacion/Sprint_4/01%20Revisi%C3%B3n%20del%20Sprint%20V_1_0_0.md). Los resultados técnicos finales proceden del [registro de cambios](Evaluacion_y_Resultados/REGISTRO_CAMBIOS_2026-11-29.md) y la [validación final](Evaluacion_y_Resultados/RENDIMIENTO_VALIDACION_FINAL.json).

| Área | Plan / referencia | Real verificable al corte | Clasificación | Variación y causa raíz | Impacto | Respuesta requerida |
|---|---|---|---|---|---|---|
| Cronograma | Release v1.0.0 objetivo: 2026-11-17 | Desarrollo técnico Sprint 4 concluido el 2026-11-30; commits `7601325` y `2e3c06e` | Medido/verificado | La entrega técnica ocurrió 13 días calendario después del hito final. No hay fechas reales de hitos previos. | Cierre técnico logrado con desviación puntual documentada. | Registrar fechas reales de H-01 a H-06 para evaluación integral. |
| Costo directo | BAC documental S/ 500.00 | AC Cursor S/ 144.90; EAC S/ 144.90 | Medido/verificado | CV y VAC favorables de S/ 355.10; CPI 3.45. | El costo directo ejecutado equivale a 28.98 % del BAC. | Conservar la consolidación de cierre. |
| Calidad | ≥90 % de casos críticos aprobados; 0 defectos críticos/bloqueantes abiertos | 216 backend y 15 navegador aprobadas; controles estáticos aprobados; dos advertencias ESLint preexistentes; captura CI con checks verdes | Medido/verificado | El universo de casos críticos y el registro de defectos abiertos no están disponibles. | La conclusión técnica se respalda con pruebas; la métrica formal de casos críticos queda incompleta. | Trazar casos críticos, incidencias y severidad al corte. |
| Rendimiento funcional | Hasta 50 entregas/5 vehículos en ≤30 s | Benchmark sintético: 150 pedidos/15 vehículos en 556.661 ms con SQLite/TestClient; lectura PostgreSQL agrupada, mediana 1947.04 ms | Demostrativo y medido acotado | Los escenarios no representan el objetivo completo: excluyen HTTP/autenticación o usan SQLite. | No se afirma cumplimiento del objetivo de 50/5 en el entorno objetivo. | Ejecutar escenario 50/5 repetible, con ambiente y criterio documentados. |
| Datos y seguridad remota | Integración con PostgreSQL/Supabase | Migraciones, restricciones, conteos y lectura verificados | Medido/verificado de lectura | No hubo pruebas de escritura completa, concurrencia, sesión real ni RLS en ejecución real. | Aceptación operativa y seguridad de sesión permanecen abiertas. | Ejecutar matriz remota aislada de autenticación, RLS, escritura y concurrencia. |
| Ambiental | Indicadores para apoyar decisiones | 1 ruta, 3.045 km, 0.77 kg CO₂ y S/ 4.20 | Demostrativo | Ruta y parámetros identificados como demostración; sin GPS, tráfico, combustible o datos operativos reales. | No se declaran ahorros ni desempeño ambiental real. | Sustituir con fuentes, telemetría/operación y periodo definido. |

## Interpretación de variaciones

La variación relevante no es una suma de pruebas históricas. La [evidencia de Sprint 4](Evaluacion_y_Resultados/SPRINT_4_EVIDENCIAS.json) conserva mediciones intermedias separadas, mientras el registro de cambios establece 216 pruebas backend y 15 de navegador como la validación final de la jornada. Por ello, no se agrega 143 + 150 + 166 + 216 ni se transforma la cobertura cercana a 74 % de una ejecución intermedia en cobertura final.

La variación de costo es favorable: frente a BAC/PV/EV de S/ 500.00, el AC Cursor de S/ 144.90 genera CV y VAC de S/ 355.10, CPI de 3.45 y EAC de S/ 144.90. El costo directo ejecutado representa 28.98 % del BAC.

El cambio de carga agrupada sí dispone de una comparación medible y limitada: la mediana de lectura fue 2300.44 ms (legado) frente a 1947.04 ms (agrupada), una reducción aproximada de 15.4 %. Además, el escenario sintético de 150 pedidos/15 vehículos reoptimizó todas las rutas en 556.661 ms: 29.443 s por debajo del umbral de 30 s. Este último resultado muestra capacidad de respuesta en simulación controlada y no reemplaza la medición homologada 50/5. Las fuentes son [carga base](Evaluacion_y_Resultados/RENDIMIENTO_CARGA_BASE.json), [carga agrupada](Evaluacion_y_Resultados/RENDIMIENTO_CARGA_AGRUPADA.json), [roles](Evaluacion_y_Resultados/RENDIMIENTO_DATOS_Y_ROLES.json) y [evidencias Sprint 4](Evaluacion_y_Resultados/SPRINT_4_EVIDENCIAS.json).

## Decisiones de control

1. Mantener el estado de cronograma en rojo hasta registrar aceptación verificable y fechas reales.
2. Mantener el costo directo de cierre en AC/EAC S/ 144.90 y conservar el índice CPI 3.45 como referencia final.
3. Separar el cierre técnico local de la transición remota: las pruebas SQLite e identidad desechable no son homologación de PostgreSQL/Supabase.
4. Mantener el resultado ambiental como demostración y no usarlo en beneficios económicos o ambientales realizados.
