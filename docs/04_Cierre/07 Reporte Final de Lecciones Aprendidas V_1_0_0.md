# 07. Reporte Final de Lecciones Aprendidas — EcoLogística Lima

**Fecha de corte:** 2026-11-30 (America/Lima)  
**Versión:** 1.0.0  
**Retorno:** [README del repositorio](../../README.md)

## Alcance de esta versión

La [retrospectiva de Sprint 4](../03_Implementacion/Sprint_4/02%20Retrospectiva%20del%20Sprint%20V_1_0_0.md) declara que no existe evidencia de una reunión celebrada, observaciones individuales ni acuerdos aprobados. Por ello, estas son **recomendaciones derivadas de hechos verificables**, no compromisos atribuidos al equipo ni evaluación de personas. Los responsables indicados son propuestos y requieren aceptación formal.

| Hecho verificable | Lección | Recomendación accionable | Responsable propuesto | Oportunidad / evidencia de cierre |
|---|---|---|---|---|
| Las pruebas destructivas usaron SQLite e identidad desechable; las remotas de escritura/RLS/concurrencia no se realizaron | Una suite local no equivale a validación de PostgreSQL/Supabase | Añadir una puerta de salida con login por rol, RLS, escritura, rollback y concurrencia en entorno remoto desechable | Responsable técnico y QA | Antes de liberar: reporte reproducible por caso y entorno |
| La revisión inicial informó US-015 al 80 % y US-021–024 al 50 %; el cierre técnico posterior quedó versionado el 30-11 | Los porcentajes de avance deben distinguirse del cierre técnico verificable | Enlazar cada historia a criterios, evidencia, decisión de aceptación y fecha cuando el proceso lo requiera | Product Owner / Scrum Master propuesto | Al cierre de cada sprint: exportación o captura Jira fechada |
| BAC/PV/EV S/ 500.00 y AC/EAC Cursor S/ 144.90 | Consolidar el costo al cierre permite medir eficiencia sin mezclar otros indicadores | Conservar BAC, AC, fecha de corte y fórmulas EVM | Responsable de gestión propuesto | Cierre: CPI/CSI 3.45; CV/VAC S/ 355.10 |
| Mediana de lectura agrupada redujo de 2300.44 a 1947.04 ms, sin HTTP/autenticación | Las mejoras deben conservar alcance de medición | Versionar script, dataset, iteraciones, percentiles y ambiente para cada benchmark | Responsable técnico propuesto | Antes de comparar: protocolo y salida reproducible |
| Simulación ambiental con 3.045 km, 0.77 kg CO₂ y S/ 4.20 | La mejora debe medirse contra el mismo escenario base | Aplicar IMPS: meta ≥5 % de reducción de distancia, 100 % de asignaciones factibles y planificación ≤30 s | Responsable de sostenibilidad propuesto | Próxima corrida: línea base, resultado y fuente conservados |
| Hay capturas reales de CI, configuración RLS y render de interfaz; no hay serie de Jira/Kanban ni acta de retrospectiva | Los radiadores deben nacer del registro operativo y complementarse con evidencias técnicas | Capturar/exportar tableros por sprint; registrar retrospectiva con acciones y fecha | Scrum Master / equipo propuesto | Al cierre de sprint: carpeta de evidencias fechadas |
| Se documentó corrección de capacidad 10 m³ frente a 8.5 m³, con alternativa 22 m³ | Los casos de borde deben llegar a pruebas de regresión | Mantener casos de volumen, peso, turnos y disponibilidad como suite de regresión | QA y responsable técnico propuestos | En cada cambio de planificación: resultado de regresión enlazado |

## Prioridad de aplicación

1. **Alta:** conservar la evidencia de conclusión técnica del Sprint 4 y completar el desglose formal de casos críticos.
2. **Alta:** preservar la trazabilidad de la consolidación EVM de cierre.
3. **Media:** institucionalizar radiadores extraídos de Jira/GitHub y una retrospectiva registrada.
4. **Media:** aplicar IMPS en un escenario repetible y conservar la procedencia de indicadores ambientales.

## Seguimiento

No se declara ninguna recomendación cumplida al corte. La siguiente versión debe agregar fecha de decisión, responsable aceptado, resultado y enlace a la evidencia, preservando este documento como la fotografía de cierre 1.0.0.
