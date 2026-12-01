# 04. Tableros de Control — Híbridos

**Proyecto:** Ecologística  
**Fecha de corte:** 30/11/2026 (America/Lima)  
**Versión:** 2.1.0 — ejercicio académico de cierre

## 1. Enfoque y selección de indicadores

Se integra el control predictivo (presupuesto, cronograma y alcance) con el adaptativo (flujo de sprint, calidad y rendimiento). Bajo el principio *less is more*, se priorizan seis componentes que permiten decidir sin duplicar métricas. Los datos EVM y el flujo de 24 ítems son supuestos académicos coherentes con el reporte 03, no una exportación de Jira ni una conciliación contable. Las pruebas y benchmarks proceden del reporte original.

| Componente / KPI | Interesado | Justificación | Frecuencia |
|---|---|---|---|
| Alcance y EV/BAC | Product Owner, patrocinador | Control del alcance valorizado y entrega | Fin de sprint |
| Cronograma: SPI y días de desviación | Director del proyecto | Detectar atraso y recuperación | Semanal y por hito |
| Costo: CPI, AC/BAC y EAC | Director, patrocinador | Controlar consumo y pronóstico | Semanal y al cierre |
| Flujo: por hacer, en progreso, hecho | Equipo Scrum | Identificar acumulación y capacidad | Diaria |
| Calidad y rendimiento | Líder técnico, QA | Evaluar regresiones y eficiencia | Por integración y fin de sprint |
| Seguridad y ambiente | Responsable técnico, usuario | Evitar extrapolar resultados de pruebas | Por release |

## 2. Tablero ejecutivo RAG

Criterios propuestos: verde = objetivo técnico alcanzado o indicador financiero ≥1; ámbar = desviación controlada o evidencia parcial; rojo = desviación crítica (SPI/CPI <0.90, retraso >15 días o fallo bloqueante). La evidencia parcial prevalece sobre un resultado numérico favorable.

| Componente | Semáforo | Resultado al corte | Interpretación |
|---|---|---|---|
| Alcance | 🟢 Verde técnico | EV/BAC 100 %; cierre Sprint 4 | Desarrollo concluido; no equivale a aceptación formal |
| Cronograma | 🟠 Ámbar | SPI 1.00; 13 días de retraso | Alcance recuperado fuera del plazo |
| Costo | 🟢 Verde referencial | CPI 1.04; EAC S/ 480 | Diferencia favorable S/ 20 bajo supuestos |
| Calidad local | 🟢 Verde | 216 backend y 15 navegador aprobadas; 0 errores ESLint | Validación local favorable |
| Seguridad remota | 🟠 Ámbar | 8/8 tablas con RLS | Configuración acreditada; no prueba disponibilidad sostenida |
| Ambiental | 🟠 Ámbar | Una ruta demostrativa; meta IMPS ≥5 % | No acredita reducción real de emisiones o distancia |

## Barras de calidad y rendimiento con datos reales

Las barras representan conteos o medianas de las fuentes, no porcentajes de cumplimiento global.

| Medición | Valor | Barra | Alcance |
|---|---:|---|---|
| Pruebas backend final | 216 aprobadas | ████████████████████ | Ejecución final; no sumar etapas previas. |
| Pruebas navegador final | 15 aprobadas | ███████████████ | Chrome Playwright en entorno aislado. |
| Errores ESLint | 0 | ░ | Dos advertencias preexistentes, no errores. |
| Lectura PostgreSQL legado (mediana) | 2300.44 ms | ███████████████████████ | Tres iteraciones; sin HTTP ni autenticación. |
| Lectura PostgreSQL agrupada (mediana) | 1947.04 ms | ███████████████████ | Misma restricción; reducción aproximada 15.4 %. |
| Reoptimización sintética 150 pedidos/15 vehículos | 556.661 ms | █ | 29.443 s por debajo del umbral de 30 s; fixture SQLite/TestClient. |

Fuentes: [validación final](Evaluacion_y_Resultados/RENDIMIENTO_VALIDACION_FINAL.json), [carga base](Evaluacion_y_Resultados/RENDIMIENTO_CARGA_BASE.json), [carga agrupada](Evaluacion_y_Resultados/RENDIMIENTO_CARGA_AGRUPADA.json) y [evidencias Sprint 4](Evaluacion_y_Resultados/SPRINT_4_EVIDENCIAS.json). El benchmark de 150 pedidos/15 vehículos se presenta como simulación operativa controlada; supera el umbral temporal de referencia sin extrapolarlo a disponibilidad sostenida.

## Métrica de mejora operativa simulada

Para la siguiente corrida comparable se adopta el **Índice de mejora de planificación simulada (IMPS)**: `((distancia base − distancia optimizada) / distancia base) × 100`. El resultado se acepta como mejora cuando el mismo conjunto de pedidos y vehículos conserva el 100 % de asignaciones factibles, el tiempo de planificación es ≤30 s y el IMPS es ≥5 %. Esta meta es positiva y moderada; exige conservar la línea base y el escenario para impedir comparaciones artificiales.

## 5. Barras de calidad y rendimiento

| Medición documentada | Resultado | Alcance |
|---|---:|---|
| Backend | 216 aprobadas | Ejecución final |
| Navegador Playwright | 15 aprobadas | Chrome aislado |
| ESLint | 0 errores | 2 advertencias preexistentes |
| Lectura PostgreSQL legado | 2300.44 ms | Mediana de 3 iteraciones, sin HTTP ni autenticación |
| Lectura PostgreSQL agrupada | 1947.04 ms | Misma condición |
| Reoptimización de 150 pedidos / 15 vehículos | 556.661 ms | Prueba sintética SQLite/TestClient |

![Barras PostgreSQL](ecologistica_graficos/rendimiento.png)

Reducción de lectura = (2300.44 − 1947.04)/2300.44 × 100 = 15.36 %. La reoptimización queda 29.443 s por debajo del umbral de 30 s, sin extrapolar a operación real.

## 6. Medidores de avance

![Medidores](ecologistica_graficos/medidores.png)

Planificado 100 %, ganado 100 % y gastado 96 %. BAC = S/ 500; EAC = S/ 480. Los medidores usan la misma base del reporte 03.

## 7. Burbuja SPI vs. CPI (tamaño CSI)

Se define CSI como *Cost-Schedule Index* = SPI × CPI. El eje horizontal representa SPI; el vertical CPI; el área de cada burbuja es proporcional a CSI. Un valor superior a 1 indica desempeño combinado favorable, sin sustituir la lectura individual de los índices.

| Corte | SPI | CPI | CSI |
|---|---:|---:|---:|
| Sprint 1 | 0.9200 | 1.0455 | 0.9618 |
| Sprint 2 | 0.9400 | 1.0444 | 0.9818 |
| Sprint 3 | 0.9333 | 1.0294 | 0.9608 |
| 17/11 | 0.9000 | 1.0227 | 0.9205 |
| 30/11 | 1.0000 | 1.0417 | 1.0417 |

![Burbuja SPI CPI CSI](ecologistica_graficos/burbujas.png)

El CSI pasa de 0.9205 al 17/11 a 1.0417 al cierre. La recuperación se observa en el SPI; el indicador combinado no elimina el retraso calendario.

## 8. Mejora operativa y control de actualización

IMPS = (distancia base − distancia optimizada)/distancia base × 100. Criterio de éxito para una corrida comparable: IMPS ≥5 %, 100 % de asignaciones factibles y tiempo ≤30 s. Ejemplo de aplicación del criterio: base 100 km y optimizada 94 km, con 150/150 asignaciones factibles, produce IMPS 6 %. Es un supuesto de evaluación, no una medición de ruta documentada.

| Responsable | Actividad de actualización |
|---|---|
| Director del proyecto | Consolidar EVM y fechas cada semana |
| Scrum Master | Actualizar conteo por estado diariamente |
| QA / líder técnico | Registrar resultados de CI y pruebas al cierre de sprint |
| Product Owner | Revisar alcance y criterios de aceptación por entrega |

## 9. Conclusión

La vista híbrida reúne alcance, costos, plazo y ejecución ágil. Los resultados técnicos documentados son favorables; los indicadores presupuestarios y el flujo de trabajo ilustran el control de gestión con los supuestos declarados. Se conservan en ámbar las limitaciones de validación remota y ambiental.

**Fuentes:** [Tablero original](https://github.com/AlvaroLTP/Taller-de-Proyectos-2---UC/blob/main/docs/04_Cierre/04%20Tableros%20de%20Control%20-%20H%C3%ADbridos%20V_1_0_0.md) · [Evidencias de evaluación](https://github.com/AlvaroLTP/Taller-de-Proyectos-2---UC/tree/main/docs/04_Cierre/Evaluacion_y_Resultados) · [Reporte EVM complementario](03%20Reporte%20de%20An%C3%A1lisis%20de%20Valor%20Ganado%20-%20EVM%20V_1_0_0.md).
